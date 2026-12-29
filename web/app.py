import os
import psycopg
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    with psycopg.connect(
        host="db",
        dbname=os.environ["POSTGRES_DB"],
        user="postgres",
        password=os.environ["POSTGRES_PASSWORD"],
    ) as conn:
        row = conn.execute(
            "SELECT url, status_code, error, checked_at FROM checks ORDER BY id DESC LIMIT 1"
        ).fetchone()

    if row is None:
        return "no checks yet"

    url, status_code, error, checked_at = row

    if status_code == 200:
        return f"🟢 {url} is up ({status_code}), checked at {checked_at}"
    return f"🔴 {url} is down ({status_code or error}), checked at {checked_at}"

app.run(host="0.0.0.0", port=5000)
