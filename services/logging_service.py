import logging
from logging.handlers import RotatingFileHandler


def setupLogging(folder):
    logger = logging.getLogger("ikizDosyalar")
    logger.setLevel(logging.INFO)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            folder / "app.log", maxBytes=500_000, backupCount=2, encoding="utf-8")
    except OSError:
        handler = logging.NullHandler()  # Günlük yazılamasa da uygulama açılır.
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.handlers = [handler]


def logFailure(error):
    # Dosya yolları ve içerikler hassas olabileceğinden yalnızca hata türü yazılır.
    logging.getLogger("ikizDosyalar").error("Beklenmeyen hata: %s", type(error).__name__)
