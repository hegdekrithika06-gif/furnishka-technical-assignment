
from pathlib import Path
import pandas as pd

# Processed data folder
data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)

# Load deduplicated leads
leads = pd.read_csv(
    data_folder / "leads_deduplicated.csv",
    dtype=str
)

# Get all valid lead IDs
valid_lead_ids = set(leads["lead_id"].dropna())

# Child datasets
child_tables = [
    "activities",
    "opportunities",
    "orders",
    "tickets"
]

print("\n========== LEAD MAPPING VALIDATION ==========")

for table in child_tables:

    df = pd.read_csv(
        data_folder / f"{table}_deduplicated.csv",
        dtype=str
    )

    # Find records whose lead ID does not exist
    invalid_records = df[
        ~df["lead_id"].isin(valid_lead_ids)
    ]

    print(f"\n{table.upper()}")
    print("Total records:", len(df))
    print("Invalid lead references:", len(invalid_records))

    if len(invalid_records) > 0:
        print("Sample invalid records:")
        print(invalid_records.head())

print("\nValidation completed!")
