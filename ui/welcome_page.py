from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from config import APP_NAME
from ui.components.animated_logo import AnimatedLogo
from ui.components.widgets import makeButton, makeCard, makeLabel


def makeTopics(translate, prefix, count):
    browser = QTextBrowser()
    browser.setHtml("".join(
        f"<h4>{translate(f'{prefix}{i}Title')}</h4><p>{translate(f'{prefix}{i}Text')}</p>"
        for i in range(1, count + 1)))
    return browser


class WelcomePage(QWidget):
    def __init__(self, translate, onStart):
        super().__init__()
        layout = QHBoxLayout(self)
        intro = QVBoxLayout()
        intro.addStretch()
        intro.addWidget(AnimatedLogo())
        intro.addWidget(makeLabel(APP_NAME, "title"))
        intro.addWidget(makeLabel(translate("tagline"), "muted"))
        for icon, key in (("⇄", "featureCompare"), ("✓", "featureVerify"),
                          ("⛨", "featureSafe"), ("▤", "featureReport")):
            card, cardLayout = makeCard()
            cardLayout.addWidget(makeLabel(f"{icon}  {translate(key)}"))
            intro.addWidget(card)
        start = makeButton(translate("start"), onStart, primary=True)
        intro.addWidget(start, alignment=Qt.AlignLeft)
        intro.addStretch()
        tabs = QTabWidget()
        tabs.addTab(makeTopics(translate, "guide", 7), translate("guide"))
        tabs.addTab(makeTopics(translate, "faq", 5), translate("faq"))
        layout.addLayout(intro, 2)
        layout.addWidget(tabs, 3)
