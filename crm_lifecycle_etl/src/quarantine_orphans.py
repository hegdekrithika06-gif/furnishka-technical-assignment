
from pathlib import Path
import pandas as pd


def quarantine_orphan_records():

    # Locate processed data folder
    data_folder = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    # Load deduplicated leads
    leads = pd.read_csv(
        data_folder / "leads_deduplicated.csv",
        dtype=str,
        keep_default_na=False
    )

    # Set of valid lead IDs
    valid_lead_ids = set(leads["lead_id"])

    # Child datasets and their unique ID columns
    child_tables = {
        "activities": "activity_id",
        "opportunities": "opp_id",
        "orders": "order_id",
        "tickets": "ticket_id"
    }

    quarantine_records = []

    print("\n========== ORPHAN RECORD QUARANTINE ==========")

    for table_name, record_id_column in child_tables.items():

        file_path = data_folder / f"{table_name}_deduplicated.csv"

        df = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False
        )

        # Identify records whose lead ID does not exist
        invalid_mask = ~df["lead_id"].isin(valid_lead_ids)

        invalid_records = df[invalid_mask].copy()
        valid_records = df[~invalid_mask].copy()

        # Add invalid records to quarantine
        for _, row in invalid_records.iterrows():

            record = row.to_dict()

            record["source_table"] = table_name
            record["record_id"] = row[record_id_column]
            record["reason"] = (
                f"Unknown lead_id: {row['lead_id']}"
            )

            quarantine_records.append(record)

        # Save records with valid lead references
        valid_records.to_csv(
            data_folder / f"{table_name}_validated.csv",
            index=False
        )

        print(f"\n{table_name.upper()}")
        print("Original records:", len(df))
        print("Valid records:", len(valid_records))
        print("Quarantined records:", len(invalid_records))

    # Save all quarantined records in one file
    quarantine_df = pd.DataFrame(quarantine_records)

    quarantine_df.to_csv(
        data_folder / "quarantine_orphan_records.csv",
        index=False
    )

    print("\n========== FINAL SUMMARY ==========")
    print("Total quarantined records:", len(quarantine_df))
    print(
        "Quarantine file:",
        data_folder / "quarantine_orphan_records.csv"
    )

    print("\nQuarantine completed!")


if __name__ == "__main__":
    quarantine_orphan_records()
