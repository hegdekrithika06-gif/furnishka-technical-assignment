
from pathlib import Path
import pandas as pd

REFERENCE_DATE = pd.Timestamp("2026-11-16")

data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)


def inspect_routing_inputs():

    leads = pd.read_csv(
        data_folder / "leads_deduplicated.csv",
        dtype=str,
        keep_default_na=False
    )

    opportunities = pd.read_csv(
        data_folder / "opportunities_normalized.csv",
        dtype=str,
        keep_default_na=False
    )

    orders = pd.read_csv(
        data_folder / "orders_normalized.csv",
        dtype=str,
        keep_default_na=False
    )

    tickets = pd.read_csv(
        data_folder / "tickets_normalized.csv",
        dtype=str,
        keep_default_na=False
    )

    scores = pd.read_csv(
        data_folder / "lead_scores.csv"
    )

    print("\n========== LEAD STATUS ==========")
    print(leads["lead_status"].str.strip().str.title().value_counts())

    print("\n========== OPPORTUNITY STAGES ==========")
    print(opportunities["stage"].value_counts())

    print("\n========== CUSTOMER ORDERS ==========")
    orders["contract_end_date"] = pd.to_datetime(
        orders["contract_end_date"],
        errors="coerce"
    )

    renewal_end = REFERENCE_DATE + pd.Timedelta(days=90)

    upcoming_renewals = orders[
        orders["contract_end_date"].between(
            REFERENCE_DATE,
            renewal_end
        )
    ]

    print("Total orders:", len(orders))
    print("Unique customers:", orders["lead_id"].nunique())
    print("Orders expiring within 90 days:", len(upcoming_renewals))
    print("Customers with upcoming renewals:",
          upcoming_renewals["lead_id"].nunique())

    print("\n========== TICKET STATUS AND SEVERITY ==========")
    print(pd.crosstab(tickets["status"], tickets["severity"]))

    print("\n========== LEAD SCORE DISTRIBUTION ==========")
    print(scores["total_score"].describe())

    print("\nScore ranges:")
    print("Zero score:", (scores["total_score"] == 0).sum())
    print("1 to 10:", scores["total_score"].between(1, 10).sum())
    print("11 to 20:", scores["total_score"].between(11, 20).sum())
    print("Above 20:", (scores["total_score"] > 20).sum())

    print("\nRouting input inspection completed!")


if __name__ == "__main__":
    inspect_routing_inputs()
