import sys
from pathlib import Path

APP_NAME = "İkiz Dosyalar"
DEVELOPER = "Engin ARSLAN"
PROJECT_URL = "https://github.com/EnginArslan49/ikiz-dosyalar"
# PyInstaller tek dosya modunda kaynaklar geçici _MEIPASS klasörüne açılır.
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[0]))
ASSETS_DIR = BASE_DIR / "assets"
LINKS = [
    ("github", "GitHub", "https://github.com/EnginArslan49?tab=repositories"),
    ("email", "E-mail", "mailto:arslanengin3175@gmail.com"),
    ("instagram", "Instagram", "https://www.instagram.com/49engn04"),
    ("youtube", "YouTube", "https://www.youtube.com/@ramkafe"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/engin-arslan-49e04/"),
]
