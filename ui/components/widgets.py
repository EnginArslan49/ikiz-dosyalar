from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout


def makeLabel(text, name=""):
    label = QLabel(text)
    label.setObjectName(name)
    label.setWordWrap(True)
    return label


def makeButton(text, onClick, primary=False):
    button = QPushButton(text)
    if primary:
        button.setObjectName("primary")
    button.clicked.connect(lambda: onClick())
    return button


def makeCard():
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 14)
    return card, layout
