
from pathlib import Path
import pandas as pd

from crm_lifecycle_etl.src.cleaning import clean_date, clean_amount

data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)

date_columns = {
    "activities_validated.csv": ["activity_date"],
    "opportunities_validated.csv": ["close_date"],
    "orders_validated.csv": ["order_date", "contract_end_date"],
    "tickets_validated.csv": ["opened_date"]
}

amount_columns = {
    "opportunities_validated.csv": ["amount"],
    "orders_validated.csv": ["amount"]
}

print("\n========== DATA QUALITY CHECK ==========")

for filename, columns in date_columns.items():

    df = pd.read_csv(
        data_folder / filename,
        dtype=str,
        keep_default_na=False
    )

    print(f"\n{filename}")

    for column in columns:

        cleaned = df[column].apply(clean_date)
        invalid_count = cleaned.isna().sum()

        print(
            f"{column}: {invalid_count} invalid or missing dates"
        )

for filename, columns in amount_columns.items():

    df = pd.read_csv(
        data_folder / filename,
        dtype=str,
        keep_default_na=False
    )

    print(f"\n{filename}")

    for column in columns:

        cleaned = df[column].apply(clean_amount)
        invalid_count = cleaned.isna().sum()

        print(
            f"{column}: {invalid_count} invalid or missing amounts"
        )

print("\nQuality check completed!")
