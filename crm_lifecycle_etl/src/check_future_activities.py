
from pathlib import Path
import pandas as pd

REFERENCE_DATE = pd.Timestamp("2026-11-16")


def check_future_activities():

    data_folder = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    input_file = data_folder / "activities_normalized.csv"

    df = pd.read_csv(
        input_file,
        dtype=str,
        keep_default_na=False
    )

    df["activity_date"] = pd.to_datetime(
        df["activity_date"],
        errors="coerce"
    )

    # Activities after the fixed reference date
    future_mask = df["activity_date"] > REFERENCE_DATE

    future_activities = df[future_mask].copy()
    valid_activities = df[~future_mask].copy()

    # Add a reason for excluding future activities from scoring
    future_activities["reason"] = (
        "Activity date is after the reference date 2026-11-16"
    )

    # Save both datasets
    valid_activities.to_csv(
        data_folder / "activities_for_scoring.csv",
        index=False
    )

    future_activities.to_csv(
        data_folder / "future_activity_audit.csv",
        index=False
    )

    print("\n========== FUTURE ACTIVITY CHECK ==========")
    print("Total activities:", len(df))
    print("Activities on or before reference date:", len(valid_activities))
    print("Future activities:", len(future_activities))

    if len(future_activities) > 0:
        print("\nFuture activity samples:")
        print(
            future_activities[
                ["activity_id", "lead_id", "activity_date"]
            ].head(10).to_string(index=False)
        )

    print("\nFuture activity check completed!")


if __name__ == "__main__":
    check_future_activities()
