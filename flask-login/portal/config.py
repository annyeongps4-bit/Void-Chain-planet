"""Paden en constanten voor het Void-Chain portaal."""

from pathlib import Path

# Projectroot = de flask-login/ map (een niveau boven dit package).
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "void.db"
UPLOAD_DIR = BASE_DIR / "uploads"
