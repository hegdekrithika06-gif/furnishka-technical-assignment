
from pathlib import Path
import pandas as pd


# Activity weights based on buying intent
ACTIVITY_WEIGHTS = {
    "web_visit": 1,
    "email_open": 2,
    "form_submit": 5,
    "call": 4,
    "meeting": 6,
    "demo_request": 8
}


def calculate_lead_scores():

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

    # Load activities eligible for scoring
    activities = pd.read_csv(
        data_folder / "activities_for_scoring.csv",
        dtype=str,
        keep_default_na=False
    )

    # Assign points to each activity
    activities["activity_score"] = (
        activities["activity_type"]
        .map(ACTIVITY_WEIGHTS)
        .fillna(0)
    )

    # Group activities by lead
    scores = activities.groupby("lead_id").agg(
        total_score=("activity_score", "sum"),
        total_activities=("activity_id", "count")
    ).reset_index()

    # Count each activity type separately
    activity_counts = pd.crosstab(
        activities["lead_id"],
        activities["activity_type"]
    ).reset_index()

    # Combine scores and activity counts
    scores = scores.merge(
        activity_counts,
        on="lead_id",
        how="left"
    )

    # Include leads with no activities
    lead_scores = leads[["lead_id", "first_name", "last_name", "email"]].merge(
        scores,
        on="lead_id",
        how="left"
    )

    # Leads without activities receive zero
    numeric_columns = [
        "total_score",
        "total_activities"
    ] + list(ACTIVITY_WEIGHTS.keys())

    for column in numeric_columns:
        if column not in lead_scores.columns:
            lead_scores[column] = 0

        lead_scores[column] = (
            lead_scores[column].fillna(0).astype(int)
        )

    # Sort by highest score
    lead_scores = lead_scores.sort_values(
        by="total_score",
        ascending=False
    )

    # Save results
    output_file = data_folder / "lead_scores.csv"

    lead_scores.to_csv(
        output_file,
        index=False
    )

    print("\n========== LEAD SCORING REPORT ==========")
    print("Total unique leads:", len(leads))
    print("Leads scored:", len(lead_scores))
    print(
        "Leads with activities:",
        (lead_scores["total_activities"] > 0).sum()
    )
    print(
        "Leads without activities:",
        (lead_scores["total_activities"] == 0).sum()
    )

    print("\nTop 10 leads by score:")

    print(
        lead_scores[
            ["lead_id", "first_name", "total_score", "total_activities"]
        ].head(10).to_string(index=False)
    )

    print("\nLead scoring completed!")
    print("Output file:", output_file)


if __name__ == "__main__":
    calculate_lead_scores()
