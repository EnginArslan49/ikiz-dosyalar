from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class FileEntry:
    relativePath: str
    fullPath: Path
    size: int
    modifiedNs: int


@dataclass
class ScanResult:
    root: Path
    files: dict = field(default_factory=dict)  # anahtar -> FileEntry
    # Okunamayan veya atlanan yollar: anahtar -> (göreli yol, durum, neden)
    problems: dict = field(default_factory=dict)
