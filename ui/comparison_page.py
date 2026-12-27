from pathlib import Path

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.components.widgets import makeButton, makeCard, makeLabel


class ComparisonPage(QScrollArea):
    def __init__(self, translate, settings, paths, fileMode, onCompare):
        super().__init__()
        self.translate = translate
        content = QWidget()
        self.setWidget(content)
        self.setWidgetResizable(True)
        layout = QVBoxLayout(content)
        layout.addWidget(makeLabel(translate("selectItems"), "title"))
        self.kind = QComboBox()
        self.kind.addItem(translate("folderCompare"), False)
        self.kind.addItem(translate("fileCompare"), True)
        self.kind.setCurrentIndex(self.kind.findData(fileMode))
        layout.addWidget(self.kind)
        self.fields, self.headings = [], []
        for value in paths:
            card, cardLayout = makeCard()
            heading = makeLabel("", "heading")
            cardLayout.addWidget(heading)
            row = QHBoxLayout()
            field = QLineEdit(value)
            field.setReadOnly(True)
            field.setAcceptDrops(True)
            field.installEventFilter(self)
            row.addWidget(field)
            row.addWidget(makeButton(translate("browse"), lambda f=field: self.browse(f)))
            cardLayout.addLayout(row)
            layout.addWidget(card)
            self.fields.append(field)
            self.headings.append(heading)
        self.subfolders = QCheckBox(translate("includeSubfolders"))
        self.subfolders.setChecked(settings["includeSubfolders"])
        layout.addWidget(self.subfolders)
        self.mode = QComboBox()
        self.mode.addItem(translate("sha256"), "sha256")
        self.mode.addItem(translate("quick"), "quick")
        self.mode.setCurrentIndex(self.mode.findData(settings["comparisonMode"]))
        row = QHBoxLayout()
        row.addWidget(self.mode, 1)
        self.helpButton = makeButton(translate("modeHelp"), self.toggleHelp)
        row.addWidget(self.helpButton)
        layout.addLayout(row)
        self.helpCard, helpLayout = makeCard()
        for key in ("sha256", "quick"):
            helpLayout.addWidget(makeLabel(translate(key), "heading"))
            helpLayout.addWidget(makeLabel(translate(f"{key}Help"), "muted"))
        self.helpCard.hide()
        layout.addWidget(self.helpCard)
        compare = makeButton(translate("compare"), onCompare, primary=True)
        compare.setShortcut("Ctrl+Return")
        compare.setToolTip("Ctrl+Enter")
        layout.addWidget(compare)
        layout.addStretch()
        self.kind.currentIndexChanged.connect(self.changeKind)
        self.updateLabels()

    @property
    def fileMode(self):
        return self.kind.currentData()

    def toggleHelp(self):
        self.helpCard.setVisible(self.helpCard.isHidden())

    def changeKind(self):
        for field in self.fields:
            field.clear()
        self.updateLabels()

    def updateLabels(self):
        keys = ("sourceFile", "targetFile") if self.fileMode else ("source", "target")
        for key, heading, field in zip(keys, self.headings, self.fields):
            heading.setText(self.translate(key))
            field.setAccessibleName(self.translate(key))
            field.setPlaceholderText(
                self.translate("fileHint" if self.fileMode else "folderHint"))
        self.subfolders.setVisible(not self.fileMode)

    def eventFilter(self, field, event):
        if field not in getattr(self, "fields", []):
            return super().eventFilter(field, event)
        # Boş alana tıklamak seçim penceresini açar.
        if (event.type() == QEvent.MouseButtonRelease and not field.text()
                and event.button() == Qt.LeftButton):
            self.browse(field)
            return True
        # Dosya veya klasör, gezginden alanın üzerine sürüklenip bırakılabilir.
        if event.type() in (QEvent.DragEnter, QEvent.DragMove, QEvent.Drop):
            urls = event.mimeData().urls()
            path = Path(urls[0].toLocalFile()) if len(urls) == 1 else None
            if path and (path.is_file() if self.fileMode else path.is_dir()):
                if event.type() == QEvent.Drop:
                    field.setText(str(path))
                event.acceptProposedAction()
                return True
        return super().eventFilter(field, event)

    def browse(self, field):
        title = self.translate("browse")
        if self.fileMode:
            chosen, _ = QFileDialog.getOpenFileName(self, title, field.text())
        else:
            chosen = QFileDialog.getExistingDirectory(self, title, field.text())
        if chosen:
            field.setText(chosen)

    def paths(self):
        return tuple(field.text() for field in self.fields)
