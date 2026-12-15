
from pathlib import Path
import pandas as pd


def clean_activities():

    data_folder = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    input_file = data_folder / "activities_validated.csv"

    df = pd.read_csv(
        input_file,
        dtype=str,
        keep_default_na=False
    )

    clean_records = []
    audit_records = []
    conflict_records = []

    # Process each activity ID separately
    for activity_id, group in df.groupby("activity_id", sort=False):

        if len(group) == 1:
            clean_records.append(group.iloc[0].to_dict())

        else:

            # Check whether all rows are exactly identical
            if len(group.drop_duplicates()) == 1:

                # Keep one copy
                clean_records.append(group.iloc[0].to_dict())

                # Record the extra copies in the audit
                for _, row in group.iloc[1:].iterrows():

                    record = row.to_dict()
                    record["reason"] = "Exact duplicate activity record"

                    audit_records.append(record)

            else:

                # Do not arbitrarily choose between conflicting records
                for _, row in group.iterrows():

                    record = row.to_dict()
                    record["reason"] = (
                        "Conflicting records share the same activity ID"
                    )

                    conflict_records.append(record)

    # Convert results into DataFrames
    clean_df = pd.DataFrame(
        clean_records,
        columns=df.columns
    )

    audit_df = pd.DataFrame(audit_records)

    conflict_df = pd.DataFrame(
        conflict_records,
        columns=list(df.columns) + ["reason"]
    )

    # Save output files
    clean_df.to_csv(
        data_folder / "activities_cleaned.csv",
        index=False
    )

    audit_df.to_csv(
        data_folder / "activity_duplicates_audit.csv",
        index=False
    )

    conflict_df.to_csv(
        data_folder / "activity_conflicts_quarantine.csv",
        index=False
    )

    # Print report
    print("\n========== ACTIVITY CLEANING REPORT ==========")

    print("Original records:", len(df))
    print("Clean records:", len(clean_df))
    print("Exact duplicates removed:", len(audit_df))
    print("Conflicting records quarantined:", len(conflict_df))

    print("\nActivity cleaning completed!")


if __name__ == "__main__":
    clean_activities()
