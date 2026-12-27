import time
from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from config import APP_NAME, DEVELOPER
from core.comparator import compareFiles, compareFolders
from core.export_manager import buildReport, saveReport
from services.language_service import createTranslator
from services.settings_service import saveSettings
from services.theme_service import applyTheme
from ui.comparison_page import ComparisonPage
from ui.components.widgets import makeButton, makeCard, makeLabel
from ui.result_page import ResultPage
from ui.settings_dialog import AboutDialog, SettingsDialog
from ui.welcome_page import WelcomePage
from workers.task_worker import TaskWorker


class MainWindow(QMainWindow):
    def __init__(self, application, settings, settingsPath):
        super().__init__()
        self.application = application
        self.settings = settings
        self.settingsPath = settingsPath
        self.worker = None
        self.results = None  # (öğeler, yollar, alt klasör, doğrulama, süre, dosya kipi)
        self.paths = ("", "")
        self.fileMode = False
        self.pausedAt = None
        self.pausedTotal = 0.0
        self.startedAt = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateElapsed)
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(900, 620)
        self.resize(1180, 760)
        applyTheme(application, settings["theme"])
        self.buildUi("welcome")

    def buildUi(self, page):
        # Dil değiştiğinde bütün metinlerin yenilenmesi için sayfalar yeniden kurulur.
        self.translate = createTranslator(self.settings["language"])
        t = self.translate
        central = QWidget()
        layout = QVBoxLayout(central)
        top = QHBoxLayout()
        top.addWidget(makeLabel(APP_NAME, "heading"), 1)
        self.navigation = [
            makeButton(t("home"), lambda: self.showPage("welcome")),
            makeButton(t("settings"), self.openSettings),
            makeButton(t("about"), self.openAbout),
        ]
        for button in self.navigation:
            top.addWidget(button)
        layout.addLayout(top)
        self.stack = QStackedWidget()
        self.welcomePage = WelcomePage(t, lambda: self.showPage("compare"))
        self.comparePage = ComparisonPage(
            t, self.settings, self.paths, self.fileMode, self.startCompare)
        self.stack.addWidget(self.welcomePage)
        self.stack.addWidget(self.comparePage)
        self.resultPage = None
        if self.results:
            self.createResultPage()
        layout.addWidget(self.stack, 1)
        self.progressCard, progress = makeCard()
        self.progressLabel = makeLabel("")
        self.progressBar = QProgressBar()
        self.pauseButton = makeButton(t("pause"), self.togglePause)
        self.cancelButton = makeButton(t("cancel"), self.cancelTask)
        progress.addWidget(self.progressLabel)
        row = QHBoxLayout()
        row.addWidget(self.progressBar, 1)
        row.addWidget(self.pauseButton)
        row.addWidget(self.cancelButton)
        progress.addLayout(row)
        self.progressCard.hide()
        layout.addWidget(self.progressCard)
        layout.addWidget(makeLabel(f"{t('developer')}: {DEVELOPER}", "muted"))
        central.setFocusPolicy(Qt.StrongFocus)
        self.setCentralWidget(central)
        self.showPage(page)

    def createResultPage(self):
        items, roots, _, _, elapsed, _ = self.results
        if self.resultPage:
            self.stack.removeWidget(self.resultPage)
            self.resultPage.deleteLater()
        self.resultPage = ResultPage(
            self.translate, items, roots, elapsed, self.exportReport,
            lambda: self.showPage("compare"))
        self.stack.addWidget(self.resultPage)

    def showPage(self, name):
        pages = {"welcome": self.welcomePage, "compare": self.comparePage,
                 "result": self.resultPage}
        self.page = name
        self.navigation[0].setVisible(name != "welcome")
        self.stack.setCurrentWidget(pages[name])
        self.clearButtonFocus()

    def clearButtonFocus(self):
        # Açılışta ve sayfa geçişinde hiçbir düğme seçili görünmemelidir.
        self.centralWidget().setFocus()

    def showMessage(self, text):
        box = QMessageBox(self)
        box.setWindowTitle(APP_NAME)
        box.setText(text)
        box.addButton(self.translate("close"), QMessageBox.AcceptRole)
        box.exec()

    def openAbout(self):
        AboutDialog(self, self.translate).exec()
        self.clearButtonFocus()

    def openSettings(self):
        dialog = SettingsDialog(self, self.translate, self.settings)
        if not dialog.exec():
            self.clearButtonFocus()
            return
        self.settings["language"] = dialog.language.currentData()
        self.settings["theme"] = dialog.theme.currentData()
        self.paths = self.comparePage.paths()
        self.fileMode = self.comparePage.fileMode
        self.persistSettings()
        applyTheme(self.application, self.settings["theme"])
        self.buildUi(self.page)

    def persistSettings(self):
        try:
            saveSettings(self.settingsPath, self.settings)
        except OSError:
            self.showMessage(self.translate("settingsNotSaved"))

    def startTask(self, label, task, onSuccess, pausable=False):
        if self.worker:
            return
        self.worker = TaskWorker(task, self)
        self.taskLabel = self.translate(label)
        self.progressText = ""
        self.startedAt = time.monotonic()
        self.pausedAt, self.pausedTotal = None, 0.0
        self.progressBar.setRange(0, 0)  # Toplam bilinene kadar belirsiz ilerleme.
        self.pauseButton.setText(self.translate("pause"))
        self.pauseButton.setVisible(pausable)
        self.cancelButton.setVisible(pausable)
        self.progressCard.show()
        self.setBusy(True)
        self.worker.progressed.connect(self.updateProgress)
        self.worker.succeeded.connect(lambda result: self.finishTask(onSuccess, result))
        self.worker.failed.connect(
            lambda key: self.finishTask(self.showMessage, self.translate(key)))
        self.worker.cancelled.connect(
            lambda: self.finishTask(self.showMessage, self.translate("cancelled")))
        self.updateElapsed()
        self.timer.start(200)
        self.worker.start()

    def finishTask(self, handler, value):
        self.worker.wait()
        self.worker.deleteLater()
        self.worker = None
        self.timer.stop()
        self.progressCard.hide()
        self.setBusy(False)
        handler(value)

    def setBusy(self, busy):
        self.stack.setEnabled(not busy)
        for button in self.navigation:
            button.setEnabled(not busy)

    def updateProgress(self, percent, done, total):
        if percent < 0:
            self.progressText = f"{self.translate('found')}: {done}"
        else:
            self.progressBar.setRange(0, 100)
            self.progressBar.setValue(percent)
            self.progressText = f"%{percent}  —  {done} / {total}"
        self.updateElapsed()

    def elapsedSeconds(self):
        # Duraklatılan süre, geçen süreye eklenmez.
        now = self.pausedAt or time.monotonic()
        return now - self.startedAt - self.pausedTotal

    def updateElapsed(self):
        state = self.translate("paused") if self.pausedAt else self.taskLabel
        self.progressLabel.setText(
            f"{state}  {self.progressText}  ({self.elapsedSeconds():.0f} s)")

    def togglePause(self):
        if not self.worker:
            return
        if self.pausedAt:
            self.pausedTotal += time.monotonic() - self.pausedAt
            self.pausedAt = None
            self.worker.pauseRequested.clear()
        else:
            self.pausedAt = time.monotonic()
            self.worker.pauseRequested.set()
        self.pauseButton.setText(self.translate("resume" if self.pausedAt else "pause"))
        self.updateElapsed()

    def cancelTask(self):
        if self.worker:
            self.worker.requestInterruption()

    def startCompare(self):
        source, target = self.comparePage.paths()
        fileMode = self.comparePage.fileMode
        if not source or not target:
            self.showMessage(self.translate("invalidFile" if fileMode else "invalidFolder"))
            return
        include = self.comparePage.subfolders.isChecked()
        verify = self.comparePage.mode.currentData() == "sha256"
        self.paths, self.fileMode = (source, target), fileMode
        self.settings["includeSubfolders"] = include
        self.settings["comparisonMode"] = self.comparePage.mode.currentData()
        self.persistSettings()

        def task(isCancelled, onProgress):
            if fileMode:
                return compareFiles(source, target, verify, isCancelled, onProgress)
            return compareFolders(source, target, include, verify, isCancelled, onProgress)

        def done(items):
            elapsed = self.elapsedSeconds()
            self.results = (items, (source, target), include, verify, elapsed, fileMode)
            self.createResultPage()
            self.showPage("result")

        self.startTask("comparing", task, done, pausable=True)

    def exportReport(self):
        items, roots, include, verify, _, fileMode = self.results
        box = QMessageBox(self)
        box.setWindowTitle(self.translate("export"))
        box.setText(self.translate("exportQuestion"))
        full = box.addButton(self.translate("fullReport"), QMessageBox.AcceptRole)
        differences = box.addButton(self.translate("differencesOnly"), QMessageBox.AcceptRole)
        box.addButton(self.translate("cancel"), QMessageBox.RejectRole)
        box.exec()
        if box.clickedButton() not in (full, differences):
            return
        name = f"rapor-{datetime.now():%Y%m%d-%H%M%S}.txt"
        # Üzerine yazma zaten engellendiğinden sistemin "değiştir" sorusu kapatılır.
        path, _ = QFileDialog.getSaveFileName(
            self, self.translate("export"), name, "TXT (*.txt)",
            options=QFileDialog.DontConfirmOverwrite)
        if not path:
            return
        only = box.clickedButton() == differences
        translate = self.translate
        protected = () if fileMode else roots

        def task(isCancelled, onProgress):
            text = buildReport(items, *roots, translate, include, verify, only, fileMode)
            saveReport(path, text, protected)

        self.startTask("exporting", task,
                       lambda _: self.showMessage(self.translate("reportSaved")))

    def closeEvent(self, event):
        if not self.worker:
            event.accept()
            return
        # Çalışan iş parçacığı yarıda kesilmez; iptal istenir ve kullanıcı bilgilendirilir.
        self.cancelTask()
        self.showMessage(self.translate("closeWhileBusy"))
        event.ignore()
