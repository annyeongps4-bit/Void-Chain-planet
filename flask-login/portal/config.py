"""Paden en constanten voor het Void-Chain portaal."""

from pathlib import Path

# Projectroot = de flask-login/ map (een niveau boven dit package).
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "void.db"
UPLOAD_DIR = BASE_DIR / "uploads"

# Sessie-sleutel voor Flask-sessions (login-state van geregistreerde users).
# Bewust een vaste, zwakke waarde: dit is een oefen-VM, geen productie.
SECRET_KEY = "void-chain-dev-secret-not-for-production"

# Startsaldo (ETH) van een nieuw geregistreerde wallet.
START_BALANCE = 2.5
