"""Landing-blueprint: publieke homepage van de exchange + de dwaalsporen."""

from flask import Blueprint, Response, abort, jsonify, render_template

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("home.html")


# ---- Decoy 1a: robots.txt met een lokkend dwaalspoor ----
@bp.route("/robots.txt")
def robots():
    tekst = "User-agent: *\nDisallow: /admin-backup/\n"
    return Response(tekst, mimetype="text/plain")


# ---- Decoy 1b: /admin-backup/ ziet eruit als een gelekte map ----
@bp.route("/admin-backup/")
def admin_backup():
    bestanden = ["config.old", "settings.bak", "users_export.csv"]
    return render_template("decoy.html", bestanden=bestanden)


# ---- Decoy 2: /backup/ met "gelekte" oude configbestanden ----
# DWAALSPOOR (geen echte kwetsbaarheid): admin:Winter2024! werkt nergens.
# Het echte admin-wachtwoord in db.py is anders, dus inloggen faalt.
BACKUP_BESTANDEN = {
    "config.old": (
        "# Void-Chain portal config (oude versie)\n"
        "DB_HOST=127.0.0.1\n"
        "DB_NAME=voidchain_prod\n"
        "ADMIN_USER=admin\n"
        "ADMIN_PASS=Winter2024!\n"
    ),
    "settings.bak": (
        "[portal]\n"
        "debug = false\n"
        "admin_login = admin:Winter2024!\n"
        "; TODO: wachtwoord roteren na go-live\n"
    ),
}


@bp.route("/backup/")
def backup_index():
    lijst = "\n".join(BACKUP_BESTANDEN) + "\n"
    return Response(lijst, mimetype="text/plain")


@bp.route("/backup/<naam>")
def backup_bestand(naam):
    if naam not in BACKUP_BESTANDEN:
        abort(404)
    return Response(BACKUP_BESTANDEN[naam], mimetype="text/plain")


# ---- Decoy 3: /api/debug met valse interne hints ----
# DWAALSPOOR (geen echte kwetsbaarheid): root:toor bestaat niet in void.db.
@bp.route("/api/debug")
def api_debug():
    return jsonify(
        status="ok",
        build="internal-2026.11",
        database="void.db",
        workers=2,
        todo="testgebruiker root:toor verwijderen voor go-live",
    )
