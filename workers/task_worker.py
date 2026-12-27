import threading
import time

from PySide6.QtCore import QThread, Signal

from core.scanner import CancelledError
from services.logging_service import logFailure


class TaskWorker(QThread):
    """task(isCancelled, onProgress) işlevini arayüzden ayrı bir iş parçacığında çalıştırır."""

    progressed = Signal(int, int, int)  # yüzde (-1: belirsiz), işlenen, toplam
    succeeded = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, task, parent=None):
        super().__init__(parent)
        self.task = task
        self.lastEmit = 0.0
        self.pauseRequested = threading.Event()

    def checkpoint(self):
        # Duraklatıldığında işlem burada bekler; iptal isteği beklemeyi sonlandırır.
        while self.pauseRequested.is_set() and not self.isInterruptionRequested():
            self.msleep(50)
        return self.isInterruptionRequested()

    def reportProgress(self, percent, done, total):
        # Arayüzün sinyal yağmuruna tutulmaması için güncellemeler seyreltilir.
        if percent == 100 or time.monotonic() - self.lastEmit > 0.05:
            self.lastEmit = time.monotonic()
            self.progressed.emit(-1 if percent is None else percent, done, total)

    def run(self):
        try:
            result = self.task(self.checkpoint, self.reportProgress)
        except CancelledError:
            self.cancelled.emit()
        except ValueError as error:
            self.failed.emit(str(error))
        except Exception as error:  # noqa: BLE001 - hata uygulamayı çökertmemelidir.
            logFailure(error)
            self.failed.emit("unexpectedError")
        else:
            self.succeeded.emit(result)
