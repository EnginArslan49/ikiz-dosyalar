import math

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget


class AnimatedLogo(QWidget):
    """İki belgenin birbirine yaklaşıp uzaklaştığı hareketli logo."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(128, 120)
        self.phase = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)

    def advance(self):
        self.phase = (self.phase + 0.06) % (2 * math.pi)
        self.update()

    # Sayfa görünmüyorken animasyon durdurularak işlemci boşa çalıştırılmaz.
    def showEvent(self, event):
        self.timer.start(30)

    def hideEvent(self, event):
        self.timer.stop()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        shift = math.sin(self.phase) * 9
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#6366f1"))
        painter.drawRoundedRect(QRectF(16 + shift, 8 - shift / 2 + 4, 64, 80), 12, 12)
        painter.setBrush(QColor("#14b8a6"))
        front = QRectF(46 - shift, 28 + shift / 2, 64, 80)
        painter.drawRoundedRect(front, 12, 12)
        painter.setPen(QPen(QColor("#ffffff"), 7, Qt.SolidLine, Qt.RoundCap))
        for offset in (31, 49):
            y = front.top() + offset
            painter.drawLine(int(front.left() + 16), int(y), int(front.right() - 16), int(y))
