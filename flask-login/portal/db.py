"""Database: aanmaken en vullen van void.db.

De users-tabel gebruikt bewust ongesalte MD5 (OWASP A02).
'dev' matcht het ontwerpdocument:
  21232f297a57a5a743894a0e4a801fc3 = md5("admin")  -> kraakt met rockyou.
"""

import hashlib
import sqlite3

from .config import DB_PATH


# KWETSBAAR (OWASP A02): ongesalte MD5 is in seconden te kraken met een
# wordlist als rockyou. In het echt gebruik je bcrypt of argon2.
def md5(text: str) -> str:
    """Zwakke, ongesalte hashing. Bewust onveilig."""
    return hashlib.md5(text.encode()).hexdigest()


def connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Maak void.db aan en vul hem, als hij nog niet bestaat."""
    if DB_PATH.exists():
        return

    db = connect()
    db.executescript(
        """
        CREATE TABLE users (
            id        INTEGER PRIMARY KEY,
            user      TEXT NOT NULL,
            pass_hash TEXT NOT NULL,
            role      TEXT NOT NULL
        );

        CREATE TABLE wallets (
            id      INTEGER PRIMARY KEY,
            owner   TEXT NOT NULL,
            address TEXT NOT NULL,
            balance TEXT NOT NULL
        );
        """
    )

    users = [
        ("admin", md5("Sup3rS3cr3t!2026"), "administrator"),
        ("dev", "21232f297a57a5a743894a0e4a801fc3", "developer"),
        ("support", md5("letmein"), "support"),
        ("j.navarro", md5("voidchain"), "trader"),
    ]
    db.executemany(
        "INSERT INTO users (user, pass_hash, role) VALUES (?, ?, ?)", users
    )

    wallets = [
        ("Void-Chain HOT", "0x9f1c...a77e", "842.19 ETH"),
        ("Void-Chain COLD", "0x4b20...0e31", "15310.00 ETH"),
        ("fees", "0x77aa...9c04", "61.40 ETH"),
    ]
    db.executemany(
        "INSERT INTO wallets (owner, address, balance) VALUES (?, ?, ?)", wallets
    )

    db.commit()
    db.close()
