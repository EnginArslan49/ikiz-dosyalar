import json

from config import ASSETS_DIR

TRANSLATIONS_DIR = ASSETS_DIR / "translations"


def readLanguage(code):
    try:
        return json.loads((TRANSLATIONS_DIR / f"{code}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def createTranslator(code):
    texts = {**readLanguage("tr"), **readLanguage(code)}
    return lambda key: texts.get(key, key)
