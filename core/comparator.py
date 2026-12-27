import os
from pathlib import Path

from core.file_hasher import FileChangedError, hashFile
from core.scanner import checkCancelled, isLink, scanFolder
from models.comparison_result import ComparisonItem, Status
from models.file_entry import FileEntry

# FAT32 değiştirilme zamanını 2 saniye hassasiyetle saklar.
TIME_TOLERANCE_NS = 2_000_000_000


def validateFolders(source, target):
    source, target = Path(source), Path(target)
    if not source.is_dir() or not target.is_dir():
        raise ValueError("invalidFolder")
    if os.path.samefile(source, target):
        raise ValueError("sameFolder")
    first, second = source.resolve(), target.resolve()
    if first in second.parents or second in first.parents:
        raise ValueError("nestedFolders")


class ProgressTracker:
    """Yüzdeyi hem dosya sayısına hem okunan bayta göre hesaplar."""

    def __init__(self, files, byteCount, callback):
        self.files, self.byteCount, self.callback = files, byteCount, callback
        self.done = 0
        self.readBytes = 0

    def report(self):
        if self.callback:
            total = self.files + self.byteCount
            value = self.done + min(self.readBytes, self.byteCount)
            percent = value * 100 // total if total else 100
            self.callback(percent, self.done, self.files)

    def addBytes(self, count):
        self.readBytes += count
        self.report()


def bytesToRead(first, second, verifyContent):
    if verifyContent and first and second and first.size == second.size:
        return first.size + second.size
    return 0


def isUnderProblem(key, problems):
    parts = key.split("/")
    return any("/".join(parts[:index]) in problems for index in range(1, len(parts)))


def compareEntries(source, target, verifyContent, isCancelled, onBytes=None):
    def item(status, reason=""):
        return ComparisonItem(source.relativePath, status, reason, source, target)

    if source.size != target.size:
        return item(Status.DIFFERENT, "sizeDiffers")
    if not verifyContent:
        if abs(source.modifiedNs - target.modifiedNs) <= TIME_TOLERANCE_NS:
            return item(Status.SAME, "metadataOnly")
        return item(Status.DIFFERENT, "timeDiffers")
    try:
        first = hashFile(source, isCancelled, onBytes)
        same = first == hashFile(target, isCancelled, onBytes)
    except FileChangedError:
        return item(Status.ERROR, "changedDuringRead")
    except OSError:
        return item(Status.ERROR, "readFailed")
    return item(Status.SAME) if same else item(Status.DIFFERENT, "contentDiffers")


def compareFolders(source, target, includeSubfolders=True, verifyContent=True,
                   isCancelled=None, onProgress=None):
    validateFolders(source, target)
    found = 0

    def onFound():
        nonlocal found
        found += 1
        if onProgress:
            onProgress(None, found, 0)  # Tarama sırasında toplam henüz bilinmez.

    left = scanFolder(source, includeSubfolders, isCancelled, onFound)
    right = scanFolder(target, includeSubfolders, isCancelled, onFound)
    problems = {**left.problems, **right.problems}
    keys = sorted(set(left.files) | set(right.files) | set(problems))
    planned = {
        key: bytesToRead(left.files.get(key), right.files.get(key), verifyContent)
        for key in keys if key not in problems
    }
    tracker = ProgressTracker(len(keys), sum(planned.values()), onProgress)
    items = []
    finishedBytes = 0
    for key in keys:
        checkCancelled(isCancelled)
        first, second = left.files.get(key), right.files.get(key)
        if key in problems:
            relative, status, reason = problems[key]
            items.append(ComparisonItem(relative, status, reason, first, second))
        elif first and second:
            items.append(compareEntries(
                first, second, verifyContent, isCancelled, tracker.addBytes))
        else:
            entry = first or second
            # Okunamayan bir klasörün altındaki dosyaya "eksik" denemez.
            if isUnderProblem(key, problems):
                status, reason = Status.SKIPPED, "otherSideUnreadable"
            else:
                status = Status.ONLY_SOURCE if first else Status.ONLY_TARGET
                reason = ""
            items.append(ComparisonItem(entry.relativePath, status, reason, first, second))
        finishedBytes += planned.get(key, 0)
        tracker.readBytes = finishedBytes
        tracker.done += 1
        tracker.report()
    return items


def readEntry(path):
    info = os.stat(path)
    return FileEntry(path.name, path, info.st_size, info.st_mtime_ns)


def validateFiles(source, target):
    if not source.is_file() or not target.is_file():
        raise ValueError("invalidFile")
    # Kullanıcının seçtiği bağlantılar da izlenmez.
    if isLink(os.lstat(source)) or isLink(os.lstat(target)):
        raise ValueError("linkNotAllowed")
    if os.path.samefile(source, target):
        raise ValueError("sameFile")


def compareFiles(source, target, verifyContent=True, isCancelled=None, onProgress=None):
    """Seçilen iki dosyayı, adları farklı olsa da birbiriyle karşılaştırır."""
    source, target = Path(source), Path(target)
    validateFiles(source, target)
    checkCancelled(isCancelled)
    first, second = readEntry(source), readEntry(target)
    tracker = ProgressTracker(1, bytesToRead(first, second, verifyContent), onProgress)
    item = compareEntries(first, second, verifyContent, isCancelled, tracker.addBytes)
    tracker.done = 1
    tracker.readBytes = tracker.byteCount
    tracker.report()
    name = first.relativePath
    if second.relativePath != name:
        name = f"{name} ↔ {second.relativePath}"
    return [ComparisonItem(name, item.status, item.reason, first, second)]
