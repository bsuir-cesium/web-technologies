import csv
import os

import mysql.connector

DB_CONFIG = {
    "host": os.environ["MYSQL_HOST"],
    "port": int(os.environ["MYSQL_PORT"]),
    "user": os.environ["MYSQL_USER"],
    "password": os.environ["MYSQL_PASSWORD"],
    "database": os.environ["MYSQL_DATABASE"],
}

CSV_PATH = "sample_import.csv"
TABLE_NAME = "your_table"


def import_csv(csv_path: str, table_name: str) -> None:
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute(f"SHOW COLUMNS FROM `{table_name}`")
    table_columns = [row[0] for row in cur.fetchall()]
    table_set = set(table_columns)

    with open(csv_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        csv_columns = reader.fieldnames or []
        common_cols = [c for c in csv_columns if c in table_set]

        if not common_cols:
            print("No matching CSV/table columns.")
            cur.close()
            conn.close()
            return

        placeholders = ", ".join(["%s"] * len(common_cols))
        columns_sql = ", ".join([f"`{c}`" for c in common_cols])
        query = f"INSERT INTO `{table_name}` ({columns_sql}) VALUES ({placeholders})"

        inserted = 0
        for row in reader:
            values = [row.get(col) for col in common_cols]
            cur.execute(query, values)
            inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Import complete. Rows inserted: {inserted}")


if __name__ == "__main__":
    import_csv(CSV_PATH, TABLE_NAME)
