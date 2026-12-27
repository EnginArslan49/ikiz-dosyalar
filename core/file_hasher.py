import hashlib
import os

from core.scanner import checkCancelled

BLOCK_SIZE = 1024 * 1024


class FileChangedError(Exception):
    pass


def isUnchanged(entry, info):
    return info.st_size == entry.size and info.st_mtime_ns == entry.modifiedNs


def hashFile(entry, isCancelled=None, onBytes=None):
    digest = hashlib.sha256()
    # Dosya, bellek kullanımını sınırlandırmak amacıyla bloklar hâlinde okunur.
    with open(entry.fullPath, "rb") as stream:
        if not isUnchanged(entry, os.fstat(stream.fileno())):
            raise FileChangedError()
        while block := stream.read(BLOCK_SIZE):
            checkCancelled(isCancelled)
            digest.update(block)
            if onBytes:
                onBytes(len(block))
    if not isUnchanged(entry, os.stat(entry.fullPath)):
        raise FileChangedError()
    return digest.hexdigest()
