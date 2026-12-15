
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def test_all_leads_are_assigned_once():
    df = pd.read_csv(PROCESSED_DIR / "lifecycle_assignments.csv")

    assert len(df) == 249
    assert df["lead_id"].nunique() == 249


def test_no_missing_routing_fields():
    df = pd.read_csv(PROCESSED_DIR / "lifecycle_assignments.csv")

    required_columns = [
        "lifecycle_stage",
        "assigned_team",
        "priority",
        "routing_reason",
    ]

    assert not df[required_columns].isnull().any().any()
    assert not df[required_columns].astype(str).apply(
        lambda column: column.str.strip().eq("")
    ).any().any()


def test_valid_priorities():
    df = pd.read_csv(PROCESSED_DIR / "lifecycle_assignments.csv")

    assert set(df["priority"]).issubset({"P1", "P2", "P3", "P4"})


def test_valid_lifecycle_stages():
    df = pd.read_csv(PROCESSED_DIR / "lifecycle_assignments.csv")

    allowed_stages = {
        "New Lead", "Customer", "Qualified", "Opportunity",
        "Nurture", "Inactive", "Renewal", "Service"
    }

    assert set(df["lifecycle_stage"]).issubset(allowed_stages)


def test_team_queues_contain_all_assigned_leads():
    assignments = pd.read_csv(
        PROCESSED_DIR / "lifecycle_assignments.csv"
    )

    queue_files = list(PROCESSED_DIR.glob("queue_*.csv"))
    assert len(queue_files) > 0

    queued_leads = pd.concat(
        [pd.read_csv(file) for file in queue_files],
        ignore_index=True
    )

    assert len(queued_leads) == len(assignments)
    assert queued_leads["lead_id"].nunique() == len(assignments)
