from datetime import date
from pathlib import Path

from core.tree_generator import buildTree
from models.comparison_result import Status


def buildReport(items, source, target, translate, includeSubfolders, verifyContent,
                onlyDifferences=False, fileMode=False):
    counts = {status: sum(item.status == status for item in items) for status in Status}
    shown = [item for item in items if not onlyDifferences or item.status != Status.SAME]
    mode = "sha256" if verifyContent else "quick"
    lines = [
        translate("reportTitle"), "=" * 40, "",
        f"{translate('source')}: {source}",
        f"{translate('target')}: {target}",
        f"{translate('date')}: {date.today().isoformat()}",
        f"{translate('mode')}: {translate(mode)}",
        "", translate("summary"), "-" * 20,
        f"{translate('scanned')}: {len(items)}",
    ]
    if not fileMode:
        answer = translate("yes" if includeSubfolders else "no")
        lines.insert(7, f"{translate('subfolders')}: {answer}")
    lines += [f"{translate(status.value)}: {count}" for status, count in counts.items()]
    warnings = [item for item in items if item.hasSizeWarning]
    if warnings:
        lines += ["", f"!!! {translate('sizeWarning')} ({len(warnings)})", "-" * 20]
        lines += [
            f"{item.relativePath}: {translate('source')} {item.source.size} B, "
            f"{translate('target')} {item.target.size} B"
            for item in warnings
        ]
    lines += ["", translate("tree"), "-" * 20]
    lines += buildTree(shown, translate)
    problems = [i for i in items if i.status in (Status.ERROR, Status.SKIPPED)]
    if problems:
        lines += ["", translate("problems"), "-" * 20]
        lines += [f"{i.relativePath}: {translate(i.reason)}" for i in problems]
    return "\n".join(lines) + "\n"


def saveReport(path, text, protectedFolders=()):
    """Yalnızca yeni bir dosya oluşturur; var olan dosyaya asla dokunmaz."""
    path = Path(path)
    resolved = path.resolve()
    for folder in protectedFolders:
        if Path(folder).resolve() in resolved.parents:
            raise ValueError("reportInsideCompared")
    try:
        # "x" kipi, dosya zaten varsa yazmayı işletim sistemi düzeyinde engeller.
        # utf-8-sig, eski Windows araçlarında da Türkçe karakterleri korur.
        with open(path, "x", encoding="utf-8-sig") as stream:
            stream.write(text)
    except FileExistsError as error:
        raise ValueError("reportExists") from error
    except OSError as error:
        raise ValueError("writeFailed") from error
