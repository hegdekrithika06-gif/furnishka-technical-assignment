
from pathlib import Path
import pandas as pd

from crm_lifecycle_etl.src.cleaning import clean_date, clean_amount


def normalize_datasets():

    data_folder = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    datasets = {
        "activities": {
            "input": "activities_cleaned.csv",
            "dates": ["activity_date"],
            "amounts": []
        },
        "opportunities": {
            "input": "opportunities_validated.csv",
            "dates": ["close_date"],
            "amounts": ["amount"]
        },
        "orders": {
            "input": "orders_validated.csv",
            "dates": ["order_date", "contract_end_date"],
            "amounts": ["amount"]
        },
        "tickets": {
            "input": "tickets_validated.csv",
            "dates": ["opened_date"],
            "amounts": []
        }
    }

    print("\n========== DATA NORMALIZATION ==========")

    for name, config in datasets.items():

        df = pd.read_csv(
            data_folder / config["input"],
            dtype=str,
            keep_default_na=False
        )

        # Normalize date columns
        for column in config["dates"]:
            df[column] = df[column].apply(clean_date)

        # Normalize amount columns
        for column in config["amounts"]:
            df[column] = df[column].apply(clean_amount)

        # Standardize text fields
        if name == "activities":
            df["activity_type"] = (
                df["activity_type"].str.strip().str.lower()
            )

        elif name == "opportunities":
            df["stage"] = df["stage"].str.strip().str.title()

        elif name == "tickets":
            df["status"] = df["status"].str.strip().str.title()
            df["severity"] = df["severity"].str.strip().str.title()

        # Save normalized dataset
        output_file = data_folder / f"{name}_normalized.csv"

        df.to_csv(output_file, index=False)

        print(f"\n{name.upper()}")
        print("Records normalized:", len(df))
        print("Output:", output_file.name)

    print("\nNormalization completed!")


if __name__ == "__main__":
    normalize_datasets()
