"""Website-accounts: registratie, login (met SQLi auth-bypass) en wallet-dashboard.

Los van de staff-login in auth.py (die voedt het Linux-pad / vlag 2).

Kwetsbaarheid hier (OWASP A03): de /account/login-query plakt user-input direct
in de SQL-string, dus ' OR '1'='1' -- logt je in als het eerste account (admin),
zonder de hele tabel te tonen -> Juice-Shop-achtige auth-bypass.
"""

import sqlite3
from datetime import datetime, timezone

from flask import (
    Blueprint,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from .db import connect, md5, new_wallet_address

bp = Blueprint("accounts", __name__)


def current_account():
    """Het ingelogde account (Row) of None."""
    acc_id = session.get("account_id")
    if acc_id is None:
        return None
    db = connect()
    row = db.execute("SELECT * FROM accounts WHERE id = ?", (acc_id,)).fetchone()
    db.close()
    return row


def _login_session(row) -> None:
    session["account_id"] = row["id"]
    session["username"] = row["username"]


@bp.app_context_processor
def inject_me():
    """Maakt het ingelogde account als `me` beschikbaar in elke template."""
    return {"me": current_account()}


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_account():
        return redirect(url_for("accounts.dashboard"))

    message = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not (username and email and password):
            message = "Please fill in all fields."
        else:
            db = connect()
            exists = db.execute(
                "SELECT 1 FROM accounts WHERE username = ?", (username,)
            ).fetchone()
            if exists:
                db.close()
                message = "That username is already taken."
            else:
                cur = db.execute(
                    "INSERT INTO accounts "
                    "(username, email, pass_hash, role, wallet_addr, balance, secret_flag) "
                    "VALUES (?, ?, ?, 'trader', ?, 0, NULL)",
                    (username, email, md5(password), new_wallet_address()),
                )
                acc_id = cur.lastrowid
                _welcome_deposit(db, acc_id)
                db.commit()
                row = db.execute(
                    "SELECT * FROM accounts WHERE id = ?", (acc_id,)
                ).fetchone()
                db.close()
                _login_session(row)  # auto-login na registratie
                return redirect(url_for("accounts.dashboard"))

    return render_template("register.html", message=message)


@bp.route("/account/login", methods=["GET", "POST"])
def account_login():
    if current_account():
        return redirect(url_for("accounts.dashboard"))

    message = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # KWETSBAAR (OWASP A03): user-input direct in de SQL-string.
        # Auth-bypass:  gebruikersnaam =  ' OR '1'='1' --
        # -> query matcht alle rijen; we nemen de eerste (admin).
        query = (
            "SELECT * FROM accounts "
            "WHERE username = '%s' AND pass_hash = '%s'"
            % (username, md5(password))
        )
        try:
            db = connect()
            row = db.execute(query).fetchone()
            db.close()
        except sqlite3.Error as exc:
            # KWETSBAAR (OWASP A05): verbose fout lekt de query.
            return render_template(
                "account_login.html", message="SQL error: %s" % exc
            )

        if row:
            _login_session(row)
            return redirect(url_for("accounts.dashboard"))
        message = "Invalid username or password."

    return render_template("account_login.html", message=message)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.index"))


@bp.route("/dashboard")
def dashboard():
    acc = current_account()
    if acc is None:
        return redirect(url_for("accounts.account_login"))

    db = connect()
    txs = db.execute(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY id DESC LIMIT 25",
        (acc["id"],),
    ).fetchall()
    db.close()
    return render_template("dashboard.html", acc=acc, txs=txs)


@bp.route("/wallet/transfer", methods=["POST"])
def transfer():
    """Gesimuleerde deposit/withdraw. Alleen nep-saldo, geen echte fondsen."""
    acc = current_account()
    if acc is None:
        return redirect(url_for("accounts.account_login"))

    kind = request.form.get("kind", "deposit")
    try:
        amount = float(request.form.get("amount", "0"))
    except ValueError:
        amount = 0.0

    db = connect()
    balance = acc["balance"]
    if amount > 0:
        if kind == "withdraw":
            amount = min(amount, balance)
            balance -= amount
        else:
            kind = "deposit"
            balance += amount
        db.execute(
            "UPDATE accounts SET balance = ? WHERE id = ?", (balance, acc["id"])
        )
        _add_tx(db, acc["id"], kind, "ETH", amount, "completed")
        db.commit()
    db.close()
    return redirect(url_for("accounts.dashboard"))


# ---------- helpers ----------
def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")


def _add_tx(db, account_id, kind, asset, amount, status) -> None:
    db.execute(
        "INSERT INTO transactions (account_id, kind, asset, amount, status, ts) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (account_id, kind, asset, amount, status, _now()),
    )


def _welcome_deposit(db, account_id) -> None:
    from .config import START_BALANCE

    db.execute(
        "UPDATE accounts SET balance = ? WHERE id = ?", (START_BALANCE, account_id)
    )
    _add_tx(db, account_id, "deposit", "ETH", START_BALANCE, "completed")
