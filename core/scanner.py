import os
import stat
from pathlib import Path

from models.comparison_result import Status
from models.file_entry import FileEntry, ScanResult

TEMP_PREFIX = ".ikiz-"
TEMP_SUFFIX = ".ikiztmp"
LINK_TAGS = {0xA000000C, 0xA0000003}  # Windows sembolik bağlantı ve junction


class CancelledError(Exception):
    pass


def checkCancelled(isCancelled):
    if isCancelled and isCancelled():
        raise CancelledError()


def makeKey(relativePath):
    # Windows dosya adlarında büyük/küçük harf ayrımı yapmaz.
    return relativePath.casefold() if os.name == "nt" else relativePath


def isLink(info):
    return stat.S_ISLNK(info.st_mode) or getattr(info, "st_reparse_tag", 0) in LINK_TAGS


def scanFolder(root, includeSubfolders=True, isCancelled=None, onFound=None):
    root = Path(root)
    result = ScanResult(root)
    pending = [(root, "")]
    while pending:
        checkCancelled(isCancelled)
        folder, prefix = pending.pop()
        try:
            with os.scandir(folder) as iterator:
                entries = list(iterator)
        except OSError:
            if not prefix:
                raise  # Kök klasör okunamıyorsa karşılaştırma yapılamaz.
            relative = prefix.rstrip("/")
            result.problems[makeKey(relative)] = (relative, Status.ERROR, "accessDenied")
            continue
        for entry in entries:
            checkCancelled(isCancelled)
            relative = prefix + entry.name
            key = makeKey(relative)
            try:
                info = entry.stat(follow_symlinks=False)
            except OSError:
                result.problems[key] = (relative, Status.ERROR, "accessDenied")
                continue
            if isLink(info):
                result.problems[key] = (relative, Status.SKIPPED, "linkSkipped")
            elif stat.S_ISDIR(info.st_mode):
                if includeSubfolders:
                    pending.append((Path(entry.path), relative + "/"))
            elif not stat.S_ISREG(info.st_mode):
                result.problems[key] = (relative, Status.SKIPPED, "specialFile")
            elif entry.name.startswith(TEMP_PREFIX) and entry.name.endswith(TEMP_SUFFIX):
                result.problems[key] = (relative, Status.SKIPPED, "leftoverTemp")
            elif key in result.files:
                result.problems[key] = (relative, Status.ERROR, "nameCollision")
            else:
                result.files[key] = FileEntry(
                    relative, Path(entry.path), info.st_size, info.st_mtime_ns
                )
                if onFound:
                    onFound()
    return result
