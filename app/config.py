
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = "smart-parking-development-key"

    DATABASE_PATH = BASE_DIR / "instance" / "parking.db"

    DEBUG = True
