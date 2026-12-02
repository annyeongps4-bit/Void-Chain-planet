"""Login-blueprint met de SQL-injectie (OWASP A03)."""

import sqlite3

from flask import Blueprint, render_template, request

from .db import connect, md5

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    message = ok = None
    rows = None

    if request.method == "POST":
        user = request.form.get("user", "")
        password = request.form.get("password", "")

        # KWETSBAAR (OWASP A03): user-input direct in de SQL-string.
        # Werkt met: ' UNION SELECT user,pass_hash,3 FROM users-- -
        query = (
            "SELECT id, user, pass_hash FROM users "
            "WHERE user = '%s' AND pass_hash = '%s'" % (user, md5(password))
        )
        try:
            db = connect()
            rows = db.execute(query).fetchall()
            db.close()
        except sqlite3.Error as exc:
            # KWETSBAAR (OWASP A05): verbose DB-fouten lekken de query
            # (handig voor de speler).
            return render_template(
                "login.html", message="SQL error: %s" % exc, ok=False, rows=None
            )

        if rows:
            ok = True
            message = "Welcome back, %s." % rows[0][1]
        else:
            message = "Invalid username or password."
            rows = None

    return render_template("login.html", message=message, ok=ok, rows=rows)
