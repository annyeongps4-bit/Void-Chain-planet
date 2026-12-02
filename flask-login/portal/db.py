"""Database: aanmaken en vullen van void.db.

Twee gescheiden werelden in dezelfde SQLite-DB:

  * users      -> de FICTIEVE staff/legacy-accounts. Voedt het Linux-pad
                  (SQL-injectie op /login -> dev-hash -> vlag 2). ONGEWIJZIGD.
  * accounts   -> de WEBSITE-accounts (register + wallet-dashboard, en de
                  Juice-Shop-achtige auth-bypass). Los van 'users'.

De users-tabel gebruikt bewust ongesalte MD5 (OWASP A02).
'dev' matcht het ontwerpdocument:
  21232f297a57a5a743894a0e4a801fc3 = md5("admin")  -> kraakt met rockyou.
"""

import hashlib
import secrets
import sqlite3

from .config import DB_PATH, START_BALANCE


# KWETSBAAR (OWASP A02): ongesalte MD5 is in seconden te kraken met een
# wordlist als rockyou. In het echt gebruik je bcrypt of argon2.
def md5(text: str) -> str:
    """Zwakke, ongesalte hashing. Bewust onveilig."""
    return hashlib.md5(text.encode()).hexdigest()


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def new_wallet_address() -> str:
    """Nep wallet-adres in 0x...-stijl."""
    return "0x" + secrets.token_hex(20)


def init_db() -> None:
    """Zorg dat alle tabellen bestaan en gevuld zijn.

    Idempotent: bestaande data (users/wallets voor vlag 2) blijft intact,
    nieuwe tabellen worden toegevoegd als ze nog ontbreken.
    """
    db = connect()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id        INTEGER PRIMARY KEY,
            user      TEXT NOT NULL,
            pass_hash TEXT NOT NULL,
            role      TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS wallets (
            id      INTEGER PRIMARY KEY,
            owner   TEXT NOT NULL,
            address TEXT NOT NULL,
            balance TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS accounts (
            id            INTEGER PRIMARY KEY,
            username      TEXT NOT NULL UNIQUE,
            email         TEXT NOT NULL,
            pass_hash     TEXT NOT NULL,
            role          TEXT NOT NULL DEFAULT 'trader',
            wallet_addr   TEXT NOT NULL,
            balance       REAL NOT NULL DEFAULT 0,
            secret_flag   TEXT
        );

        CREATE TABLE IF NOT EXISTS reviews (
            id       INTEGER PRIMARY KEY,
            author   TEXT NOT NULL,
            email    TEXT NOT NULL,
            rating   INTEGER NOT NULL,
            title    TEXT NOT NULL,
            body     TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id         INTEGER PRIMARY KEY,
            account_id INTEGER NOT NULL,
            kind       TEXT NOT NULL,
            asset      TEXT NOT NULL,
            amount     REAL NOT NULL,
            status     TEXT NOT NULL,
            ts         TEXT NOT NULL
        );
        """
    )

    _seed_users(db)
    _seed_accounts(db)
    _seed_reviews(db)

    db.commit()
    db.close()


def _seed_users(db: sqlite3.Connection) -> None:
    """Fictieve staff-accounts voor het Linux-pad (vlag 2). ONGEWIJZIGD."""
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        return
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


def _seed_accounts(db: sqlite3.Connection) -> None:
    """Website-accounts: 1 admin + een paar 'slachtoffer'-traders.

    De zwakke wachtwoorden staan in rockyou, zodat een gekraakte hash (via de
    IDOR op /api/profile) leidt tot account-overname.
    """
    if db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]:
        return
    # (username, email, wachtwoord, role, balance, secret_flag)
    seed = [
        ("admin", "admin@void-chain.io", "N3ptune!Admin2026", "administrator",
         128.40, "VOID{admin_sqli_bypass}"),
        ("l.carter", "lucas.carter@void-chain.io", "sunshine", "trader",
         14.82, "VOID{account_takeover}"),
        ("m.okafor", "mariam.okafor@voidmail.io", "princess", "trader",
         3.19, "VOID{account_takeover}"),
        ("d.volkov", "dmitri.volkov@void-chain.io", "qwerty123", "trader",
         41.07, "VOID{account_takeover}"),
    ]
    for username, email, pw, role, balance, flag in seed:
        db.execute(
            "INSERT INTO accounts "
            "(username, email, pass_hash, role, wallet_addr, balance, secret_flag) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (username, email, md5(pw), role, new_wallet_address(), balance, flag),
        )


def _seed_reviews(db: sqlite3.Connection) -> None:
    """Reviews met progressieve e-mail-disclosure (OWASP A01/A04).

    De lijst toont alleen auteur + tekst; het detail (/reviews/<id>) lekt de
    e-mail. Zo ontdek je gebruikersnamen/e-mails stukje bij beetje.
    """
    if db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]:
        return
    reviews = [
        ("l.carter", "lucas.carter@void-chain.io", 5,
         "Fast withdrawals", "Got my ETH out in seconds. Great exchange."),
        ("m.okafor", "mariam.okafor@voidmail.io", 4,
         "Good support", "Support helped me reset 2FA quickly."),
        ("d.volkov", "dmitri.volkov@void-chain.io", 2,
         "Fees too high", "Spreads are wide on small pairs."),
        ("admin", "admin@void-chain.io", 5,
         "Staff note", "Internal: migrate legacy /login to SSO. "
         "VOID{pii_disclosure}"),
    ]
    db.executemany(
        "INSERT INTO reviews (author, email, rating, title, body) "
        "VALUES (?, ?, ?, ?, ?)",
        reviews,
    )
