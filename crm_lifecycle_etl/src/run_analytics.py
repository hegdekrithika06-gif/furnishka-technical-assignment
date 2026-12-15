
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "warehouse" / "crm_warehouse.db"
SQL_PATH = BASE_DIR / "sql" / "analytics.sql"

def run_analytics():
    connection = sqlite3.connect(DB_PATH)

    try:
        sql_text = SQL_PATH.read_text(encoding="utf-8")

        queries = [
            query.strip()
            for query in sql_text.split(";")
            if query.strip()
        ]

        for number, query in enumerate(queries, start=1):
            print(f"\n========== ANALYTICS QUERY {number} ==========")

            cursor = connection.execute(query)

            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()

            print(" | ".join(columns))
            print("-" * 90)

            for row in rows:
                print(" | ".join(str(value) for value in row))

            print(f"\nRows returned: {len(rows)}")

    finally:
        connection.close()


if __name__ == "__main__":
    run_analytics()
