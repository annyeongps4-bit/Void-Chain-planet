"""Reviews + progressieve informatie-disclosure.

Twee bewuste lekken, allebei "stukje bij beetje" (geen dump-alles-in-1-keer):

  * /reviews            -> lijst: alleen auteur + tekst (GEEN e-mail).
  * /reviews/<id>       -> detail: lekt de e-mail van die ene reviewer  (A01/A04).
  * /api/profile/<user> -> IDOR: lekt role + pass_hash van die ene user (A01).

Keten: reviews -> gebruikersnamen/e-mails -> /api/profile/<user> -> hash
-> kraken (rockyou) -> inloggen op /account/login = account-overname.
"""

from flask import Blueprint, abort, jsonify, render_template

from .db import connect

bp = Blueprint("reviews", __name__)


@bp.route("/reviews")
def reviews_list():
    db = connect()
    rows = db.execute(
        "SELECT id, author, rating, title, body FROM reviews ORDER BY id"
    ).fetchall()
    db.close()
    return render_template("reviews.html", reviews=rows)


@bp.route("/reviews/<int:review_id>")
def review_detail(review_id):
    db = connect()
    row = db.execute(
        "SELECT * FROM reviews WHERE id = ?", (review_id,)
    ).fetchone()
    db.close()
    if row is None:
        abort(404)
    # KWETSBAAR (OWASP A01/A04): het detail lekt de e-mail van de reviewer.
    return render_template("review_detail.html", review=row)


@bp.route("/api/profile/<username>")
def api_profile(username):
    """KWETSBAAR (OWASP A01 - IDOR): lekt de profielgegevens van 1 user,
    inclusief de (zwakke) MD5 wachtwoord-hash. Geen auth-check."""
    db = connect()
    row = db.execute(
        "SELECT username, email, role, pass_hash FROM accounts WHERE username = ?",
        (username,),
    ).fetchone()
    db.close()
    if row is None:
        abort(404)
    return jsonify(
        username=row["username"],
        email=row["email"],
        role=row["role"],
        password_hash=row["pass_hash"],
    )
