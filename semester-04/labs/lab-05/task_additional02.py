import os
from typing import Any

import mysql.connector
from mysql.connector import Error


def select_to_html_table(connection: Any, query: str) -> str:
    cursor = connection.cursor()
    cursor.execute(query)

    headers = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()

    html = ["<table border='1'>", "  <tr>"]
    for header in headers:
        html.append(f"    <th>{header}</th>")
    html.append("  </tr>")

    for row in rows:
        html.append("  <tr>")
        for value in row:
            html.append(f"    <td>{value}</td>")
        html.append("  </tr>")
    html.append("</table>")

    return "\n".join(html)


if __name__ == "__main__":
    db_config = {
        "host": "localhost",
        "user": "root",
        "password": os.environ["MYSQL_PASSWORD"],
        "database": "test_db",
    }
    try:
        conn = mysql.connector.connect(**db_config)
        print(select_to_html_table(conn, "SELECT * FROM users"))
        conn.close()
    except Error as e:
        print(e)
