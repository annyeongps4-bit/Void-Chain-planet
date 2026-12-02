"""Void-Chain portaal -- Flask app factory.

INTENTIONALLY VULNERABLE web app voor de TryHackMe-room "Void-Chain".
Alleen draaien op de geisoleerde oefen-VM. NIET op een echt netwerk.

Kwetsbaarheden (OWASP Top 10, editie 2021):
  1. Unrestricted file upload + SSTI op /careers -> RCE   (OWASP A04/A01 + A03)
  2. SQL-injectie op de login /login                      (OWASP A03)
  3. Ongesalte MD5-hashes in de users-tabel               (OWASP A02)
  4. debug=True + verbose SQL-fouten                      (OWASP A05)

Dwaalsporen (doodlopend, geen echte lekken): zie main.py en de README.
"""

from flask import Flask

from . import auth, careers, main
from .config import UPLOAD_DIR
from .db import init_db


def create_app() -> Flask:
    app = Flask(__name__)

    # Bouw de database en de uploadmap bij de eerste start.
    init_db()
    UPLOAD_DIR.mkdir(exist_ok=True)

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(careers.bp)

    return app
