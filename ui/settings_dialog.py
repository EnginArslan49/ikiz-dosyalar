from PySide6.QtCore import QSize, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import QComboBox, QDialog, QFormLayout, QHBoxLayout, QVBoxLayout

from config import APP_NAME, ASSETS_DIR, DEVELOPER, LINKS, PROJECT_URL
from ui.components.widgets import makeButton, makeLabel

LANGUAGES = (("tr", "Türkçe"), ("en", "English"), ("fr", "Français"), ("es", "Español"))


class SettingsDialog(QDialog):
    def __init__(self, parent, translate, settings):
        super().__init__(parent)
        self.setWindowTitle(translate("settings"))
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.language = QComboBox()
        for code, name in LANGUAGES:
            self.language.addItem(name, code)
        self.theme = QComboBox()
        for theme in ("dark", "light"):
            self.theme.addItem(translate(theme), theme)
        self.language.setCurrentIndex(self.language.findData(settings["language"]))
        self.theme.setCurrentIndex(self.theme.findData(settings["theme"]))
        form.addRow(translate("language"), self.language)
        form.addRow(translate("theme"), self.theme)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(makeButton(translate("cancel"), self.reject))
        buttons.addWidget(makeButton(translate("save"), self.accept, primary=True))
        layout.addLayout(buttons)


class AboutDialog(QDialog):
    def __init__(self, parent, translate):
        super().__init__(parent)
        self.setWindowTitle(translate("about"))
        self.setMinimumWidth(560)
        layout = QVBoxLayout(self)
        layout.addWidget(makeLabel(APP_NAME, "title"))
        layout.addWidget(makeLabel(translate("developerMessage")))
        layout.addWidget(makeLabel(f"{translate('developer')}: {DEVELOPER}", "heading"))
        row = QHBoxLayout()
        for icon, name, url in LINKS:
            button = makeButton(name, lambda u=url: QDesktopServices.openUrl(QUrl(u)))
            button.setIcon(QIcon(str(ASSETS_DIR / "images" / f"{icon}.svg")))
            button.setIconSize(QSize(18, 18))
            button.setToolTip(url)
            row.addWidget(button)
        layout.addLayout(row)
        layout.addWidget(makeButton(
            translate("projectPage"), lambda: QDesktopServices.openUrl(QUrl(PROJECT_URL))))
        layout.addWidget(makeButton(translate("close"), self.accept))
