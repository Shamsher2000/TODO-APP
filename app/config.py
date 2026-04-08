from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATABASE_OVERRIDE = os.getenv("DATABASE_PATH")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-before-production")
    DATABASE_PATH = Path(DATABASE_OVERRIDE).resolve() if DATABASE_OVERRIDE else (DATA_DIR / "taskflow.db")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("FLASK_ENV") == "production"
    TEMPLATES_AUTO_RELOAD = True
