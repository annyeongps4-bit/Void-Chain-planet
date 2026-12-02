"""Entry point voor het Void-Chain portaal.

Draaien:  sudo ./venv/bin/python3 app.py   (poort 80 = root nodig)
"""

from portal import create_app

app = create_app()

if __name__ == "__main__":
    # KWETSBAAR (OWASP A05): debug=True is bewust aan: lekt stacktraces /
    # queries bij fouten.
    app.run(host="0.0.0.0", port=80, debug=True)
