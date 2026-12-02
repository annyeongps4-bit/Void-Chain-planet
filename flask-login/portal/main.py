"""Landing-blueprint: publieke homepage van de exchange."""

from flask import Blueprint, Response, render_template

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
