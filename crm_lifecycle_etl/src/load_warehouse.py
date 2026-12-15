
from pathlib import Path
import sqlite3
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
WAREHOUSE_DIR = BASE_DIR / "warehouse"

# Create warehouse folder if it does not exist
WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database location
DB_PATH = WAREHOUSE_DIR / "crm_warehouse.db"

# Processed CSV files to load
files = {
    "leads": "leads_deduplicated.csv",
    "activities": "activities_normalized.csv",
    "opportunities": "opportunities_normalized.csv",
    "orders": "orders_normalized.csv",
    "tickets": "tickets_normalized.csv",
    "lifecycle_assignments": "lifecycle_assignments.csv"
}

def load_warehouse():
    connection = sqlite3.connect(DB_PATH)

    try:
        print("\n========== LOADING SQLITE WAREHOUSE ==========")

        for table_name, filename in files.items():
            file_path = PROCESSED_DIR / filename

            if not file_path.exists():
                raise FileNotFoundError(f"Missing file: {file_path}")

            # Read processed CSV
            df = pd.read_csv(file_path)

            # Replace the table so repeated runs do not create duplicates
            df.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False
            )

            print(f"{table_name}: {len(df)} rows loaded")

        # Create indexes to improve query performance
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_activities_lead ON activities(lead_id)",
            "CREATE INDEX IF NOT EXISTS idx_opportunities_lead ON opportunities(lead_id)",
            "CREATE INDEX IF NOT EXISTS idx_orders_lead ON orders(lead_id)",
            "CREATE INDEX IF NOT EXISTS idx_tickets_lead ON tickets(lead_id)",
            "CREATE INDEX IF NOT EXISTS idx_assignments_lead ON lifecycle_assignments(lead_id)"
        ]

        for statement in indexes:
            connection.execute(statement)

        connection.commit()

        print("\nWarehouse created successfully!")
        print("Database:", DB_PATH)

    finally:
        connection.close()


if __name__ == "__main__":
    load_warehouse()
