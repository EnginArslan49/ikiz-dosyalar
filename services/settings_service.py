import json
import os
import tempfile
from pathlib import Path

DEFAULTS = {"language": "tr", "theme": "dark", "includeSubfolders": True,
            "comparisonMode": "sha256"}
ALLOWED = {"language": {"tr", "en", "fr", "es"}, "theme": {"dark", "light"},
           "includeSubfolders": {True, False}, "comparisonMode": {"sha256", "quick"}}


def defaultSettingsPath():
    base = os.environ.get("APPDATA") or Path.home() / ".config"
    return Path(base) / "IkizDosyalar" / "preferences.json"


def loadSettings(path):
    settings = dict(DEFAULTS)
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for key, values in ALLOWED.items():
            value = data.get(key)
            if type(value) is type(DEFAULTS[key]) and value in values:
                settings[key] = value
    except (OSError, ValueError, AttributeError):
        pass  # Eksik veya bozuk dosyada güvenli varsayılanlar kullanılır.
    return settings


def saveSettings(path, settings):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(settings, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)
