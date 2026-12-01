
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "smart-parking-development-key"
    )

    DATABASE_PATH = Path(
        os.environ.get(
            "PARKING_DATABASE_PATH",
            BASE_DIR / "instance" / "parking.db"
        )
    )

    DEBUG = True
