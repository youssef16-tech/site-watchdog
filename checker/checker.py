import os
import time
import psycopg
import requests

url = "https://example.com"

while True:
    status_code = None
    error = None

    try:
        answer = requests.get(url, timeout=5)
        status_code = answer.status_code
    except requests.RequestException as problem:
        error = str(problem)

    try:
        with psycopg.connect(
            host="db",
            dbname=os.environ["POSTGRES_DB"],
            user="postgres",
            password=os.environ["POSTGRES_PASSWORD"],
        ) as conn:
            conn.execute(
                "INSERT INTO checks (url, status_code, error) VALUES (%s, %s, %s)",
                (url, status_code, error),
            )
    except psycopg.Error as problem:
        print("could not save:", problem, flush=True)

    time.sleep(60)
