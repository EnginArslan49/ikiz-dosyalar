import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from config import APP_NAME, ASSETS_DIR
from services.language_service import createTranslator
from services.logging_service import logFailure, setupLogging
from services.settings_service import defaultSettingsPath, loadSettings
from ui.main_window import MainWindow


def centerWindow(application, window):
    screen = application.primaryScreen().availableGeometry()
    frame = window.frameGeometry()
    frame.moveCenter(screen.center())
    window.move(frame.topLeft())


def runApplication():
    application = QApplication(sys.argv)
    application.setApplicationName(APP_NAME)
    application.setWindowIcon(QIcon(str(ASSETS_DIR / "icons" / "logo.svg")))
    settingsPath = defaultSettingsPath()
    setupLogging(settingsPath.parent)
    settings = loadSettings(settingsPath)

    def handleError(kind, error, traceback):
        logFailure(error)
        QMessageBox.critical(
            None, APP_NAME, createTranslator(settings["language"])("unexpectedError"))

    sys.excepthook = handleError
    window = MainWindow(application, settings, settingsPath)
    window.show()
    centerWindow(application, window)
    return application.exec()
