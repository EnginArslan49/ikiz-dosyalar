from dataclasses import dataclass
from enum import Enum

from models.file_entry import FileEntry


class Status(Enum):
    SAME = "same"
    DIFFERENT = "different"
    ONLY_SOURCE = "onlySource"
    ONLY_TARGET = "onlyTarget"
    ERROR = "error"
    SKIPPED = "skipped"


@dataclass(frozen=True)
class ComparisonItem:
    relativePath: str
    status: Status
    reason: str = ""  # çeviri anahtarı
    source: FileEntry | None = None
    target: FileEntry | None = None

    @property
    def hasSizeWarning(self):
        """İki tarafta da bulunan dosyanın boyutları tutmuyorsa True döner."""
        return (self.status == Status.DIFFERENT and self.source is not None
                and self.target is not None and self.source.size != self.target.size)
