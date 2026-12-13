import os
import time
from datetime import datetime

import mysql.connector
import requests
import schedule

DB_CONFIG = {
    "host": os.environ["MYSQL_HOST"],
    "port": int(os.environ["MYSQL_PORT"]),
    "user": os.environ["MYSQL_USER"],
    "password": os.environ["MYSQL_PASSWORD"],
    "database": os.environ["MYSQL_DATABASE"],
}

SITES = [
    "https://google.com",
    "https://github.com",
    "https://example.com",
]

CHECK_INTERVAL_MIN = 5


def save_result(
    url: str,
    status_code: int | None,
    is_up: bool,
    response_ms: int | None,
    error_text: str | None,
) -> None:
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO site_checks (url, checked_at, status_code, is_up, response_ms, error_text)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (url, datetime.now(), status_code, int(is_up), response_ms, error_text),
    )
    conn.commit()
    cur.close()
    conn.close()


def check_sites() -> None:
    for url in SITES:
        status_code = None
        is_up = False
        error_text = None
        started = time.time()

        try:
            resp = requests.get(url, timeout=8)
            status_code = resp.status_code
            is_up = 200 <= resp.status_code < 400
        except Exception as exc:
            error_text = str(exc)

        response_ms = int((time.time() - started) * 1000)
        save_result(url, status_code, is_up, response_ms, error_text)
        print(f"{url} | up={is_up} | status={status_code} | {response_ms}ms | err={error_text}")


def main() -> None:
    schedule.every(CHECK_INTERVAL_MIN).minutes.do(check_sites)
    print(f"Site monitoring started: every {CHECK_INTERVAL_MIN} min.")
    check_sites()

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
