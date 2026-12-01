import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, render_template_string, request

app = Flask(__name__)
app.config["ENABLE_TICKETS_PAGE"] = True
DB_PATH = Path(__file__).resolve().with_name("tickets.db")

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Welcome back</title>
  <style>
    :root {
      --ink: #172033;
      --muted: #667085;
      --line: #dfe3eb;
      --brand: #5166e5;
      --brand-dark: #4054c9;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at 14% 18%, rgba(133, 149, 235, .16), transparent 27rem),
        radial-gradient(circle at 88% 82%, rgba(92, 180, 167, .12), transparent 24rem),
        #f7f8fc;
    }

    .login-card {
      width: min(420px, calc(100% - 32px));
      padding: 44px;
      border: 1px solid rgba(223, 227, 235, .9);
      border-radius: 20px;
      background: rgba(255, 255, 255, .94);
      box-shadow: 0 22px 55px rgba(31, 42, 68, .10);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 34px;
      font-size: 15px;
      font-weight: 760;
      letter-spacing: -.01em;
    }

    .brand-mark {
      width: 34px;
      height: 34px;
      display: grid;
      place-items: center;
      border-radius: 10px;
      color: white;
      background: var(--brand);
      box-shadow: 0 8px 18px rgba(81, 102, 229, .25);
    }

    h1 {
      margin: 0 0 8px;
      font-size: 29px;
      line-height: 1.2;
      letter-spacing: -.035em;
    }

    .subtitle {
      margin: 0 0 28px;
      color: var(--muted);
      font-size: 14px;
    }

    .field {
      margin-bottom: 18px;
    }

    label {
      display: block;
      margin-bottom: 8px;
      font-size: 13px;
      font-weight: 700;
    }

    .input-wrap {
      position: relative;
    }

    input {
      width: 100%;
      height: 48px;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 0 14px;
      font: inherit;
      font-size: 14px;
      color: var(--ink);
      background: white;
      outline: none;
      transition: border-color .15s, box-shadow .15s;
    }

    input:focus {
      border-color: var(--brand);
      box-shadow: 0 0 0 4px rgba(81, 102, 229, .10);
    }

    input::placeholder { color: #a3aabd; }

    #password { padding-right: 82px; }

    .toggle {
      position: absolute;
      right: 10px;
      top: 50%;
      transform: translateY(-50%);
      border: 0;
      padding: 6px;
      color: var(--muted);
      background: transparent;
      font: inherit;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }

    .options {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin: 4px 0 22px;
      font-size: 13px;
    }

    .remember {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #4c5568;
    }

    .remember input {
      width: 16px;
      height: 16px;
      accent-color: var(--brand);
    }

    a {
      color: var(--brand-dark);
      text-decoration: none;
      font-weight: 700;
    }

    a:hover { text-decoration: underline; }

    button[type="submit"] {
      width: 100%;
      height: 48px;
      border: 0;
      border-radius: 10px;
      color: white;
      background: var(--brand);
      font: inherit;
      font-size: 14px;
      font-weight: 750;
      cursor: pointer;
      box-shadow: 0 10px 22px rgba(81, 102, 229, .20);
      transition: background .15s, transform .15s;
    }

    button[type="submit"]:hover { background: var(--brand-dark); }
    button[type="submit"]:active { transform: translateY(1px); }

    .footer {
      margin: 22px 0 0;
      text-align: center;
      color: var(--muted);
      font-size: 13px;
    }

    @media (max-width: 480px) {
      .login-card {
        padding: 32px 24px;
      }
    }
  </style>
</head>
<body>
  <main class="login-card">
    <div class="brand" aria-label="Northstar">
      <span class="brand-mark" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M9 1.5l1.9 5.6L16.5 9l-5.6 1.9L9 16.5l-1.9-5.6L1.5 9l5.6-1.9L9 1.5z" fill="currentColor"/>
        </svg>
      </span>
      Northstar
    </div>

    <h1>Welcome back</h1>
    <p class="subtitle">Sign in to continue to your account.</p>

    <form action="#" method="post">
      <div class="field">
        <label for="email">Email address</label>
        <input id="email" name="email" type="email" placeholder="name@company.com" autocomplete="email" required>
      </div>

      <div class="field">
        <label for="password">Password</label>
        <div class="input-wrap">
          <input id="password" name="password" type="password" placeholder="Enter your password" autocomplete="current-password" required>
          <button class="toggle" type="button" aria-controls="password" aria-label="Show password">Show</button>
        </div>
      </div>

      <div class="options">
        <label class="remember">
          <input type="checkbox" name="remember">
          <span>Remember me</span>
        </label>
        <a href="#">Forgot password?</a>
      </div>

      <button type="submit">Sign in</button>
    </form>

    <p class="footer">Don't have an account? <a href="#">Sign up</a></p>
  </main>

  <script>
    const password = document.querySelector("#password");
    const toggle = document.querySelector(".toggle");

    toggle.addEventListener("click", () => {
      const isHidden = password.type === "password";
      password.type = isHidden ? "text" : "password";
      toggle.textContent = isHidden ? "Hide" : "Show";
      toggle.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
    });
  </script>
</body>
</html>
"""


@app.route("/")
def login():
    return render_template_string(PAGE)

@app.get("/tickets")
def list_tickets():
    if not app.config.get("ENABLE_TICKETS_PAGE"):
        abort(404)

    try:
        with closing(sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            tickets = db.execute(
                "SELECT id, title, created_at FROM tickets ORDER BY id DESC"
            ).fetchall()
    except sqlite3.Error:
        app.logger.exception("Could not read the tickets database")
        abort(503, description="The tickets database is unavailable.")

    return render_template_string(
        """
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <title>Tickets</title>
        </head>
        <body>
          <h1>Tickets</h1>
          <ul>
            {% for ticket in tickets %}
              <li>#{{ ticket["id"] }} — {{ ticket["title"] }}
                  ({{ ticket["created_at"] }})</li>
            {% else %}
              <li>No tickets yet.</li>
            {% endfor %}
          </ul>
        </body>
        </html>
        """,
        tickets=tickets,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)