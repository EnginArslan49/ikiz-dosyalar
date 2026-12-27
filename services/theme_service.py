from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette

from config import ASSETS_DIR

COLORS = {
    "dark": ("#0f172a", "#1e293b", "#e2e8f0"),
    "light": ("#f8fafc", "#ffffff", "#0f172a"),
}


def applyTheme(application, theme):
    # Fusion stili ve palet, Windows temasından bağımsız aynı görünümü sağlar.
    application.setStyle("Fusion")
    background, base, text = (QColor(value) for value in COLORS[theme])
    palette = QPalette()
    for role, color in (
        (QPalette.Window, background), (QPalette.Base, base), (QPalette.Button, base),
        (QPalette.AlternateBase, background), (QPalette.ToolTipBase, base),
        (QPalette.WindowText, text), (QPalette.Text, text), (QPalette.ButtonText, text),
        (QPalette.ToolTipText, text), (QPalette.Highlight, QColor("#4f46e5")),
        (QPalette.HighlightedText, QColor("#ffffff")),
    ):
        palette.setColor(role, color)
    application.setPalette(palette)
    scheme = Qt.ColorScheme.Light if theme == "light" else Qt.ColorScheme.Dark
    application.styleHints().setColorScheme(scheme)
    path = ASSETS_DIR / "styles" / f"{theme}.qss"
    application.setStyleSheet(path.read_text(encoding="utf-8"))
