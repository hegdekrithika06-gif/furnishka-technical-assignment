
from pathlib import Path
import pandas as pd

REFERENCE_DATE = pd.Timestamp("2026-11-16")

data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)


def load_data():

    leads = pd.read_csv(
        data_folder / "leads_deduplicated.csv",
        dtype=str,
        keep_default_na=False
    )

    scores = pd.read_csv(
        data_folder / "lead_scores.csv"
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

    return leads, scores, opportunities, orders, tickets


def assign_lifecycle():

    leads, scores, opportunities, orders, tickets = load_data()

    # Normalize lead statuses
    leads["lead_status"] = (
        leads["lead_status"].str.strip().str.title()
    )

    # Convert dates
    orders["contract_end_date"] = pd.to_datetime(
        orders["contract_end_date"],
        errors="coerce"
    )

    # Identify active opportunities
    active_stages = [
        "Qualification",
        "Proposal",
        "Negotiation"
    ]

    active_opportunity_ids = set(
        opportunities[
            opportunities["stage"].isin(active_stages)
        ]["lead_id"]
    )

    # Identify customers
    customer_ids = set(orders["lead_id"])

    # Identify customers with upcoming renewals
    renewal_end = REFERENCE_DATE + pd.Timedelta("90 days")

    renewal_ids = set(
        orders[
            orders["contract_end_date"].between(
                REFERENCE_DATE,
                renewal_end
            )
        ]["lead_id"]
    )

    # Identify leads with high-severity open or escalated tickets
    ticket_status = tickets["status"].str.strip().str.title()
    ticket_severity = tickets["severity"].str.strip().str.title()

    urgent_tickets = tickets[
        ticket_status.isin(["Open", "Escalated"])
        & (ticket_severity == "High")
    ]

    urgent_lead_ids = set(urgent_tickets["lead_id"])

    # Combine lead and score information
    result = leads.merge(
        scores[["lead_id", "total_score", "total_activities"]],
        on="lead_id",
        how="left"
    )

    result["total_score"] = result["total_score"].fillna(0).astype(int)

    lifecycle_stages = []
    assigned_teams = []
    priorities = []
    reasons = []

    # Assign exactly one lifecycle stage per lead
    for _, lead in result.iterrows():

        lead_id = lead["lead_id"]
        status = lead["lead_status"]

        if lead_id in urgent_lead_ids:

            stage = "Service"
            team = "Support"
            priority = "P1"
            reason = "Open or escalated high-severity support ticket"

        elif lead_id in renewal_ids:

            stage = "Renewal"
            team = "Renewals"
            priority = "P1"
            reason = "Customer contract ending within 90 days"

        elif lead_id in customer_ids:

            stage = "Customer"
            team = "Account Management"
            priority = "P2"
            reason = "Existing customer with at least one order"

        elif lead_id in active_opportunity_ids:

            stage = "Opportunity"
            team = "Sales"
            priority = "P2"
            reason = "Lead has an active sales opportunity"

        elif status == "Qualified":

            stage = "Qualified"
            team = "Sales"
            priority = "P2"
            reason = "Lead status is Qualified"

        elif status == "Working":

            stage = "Nurture"
            team = "Marketing"
            priority = "P3"
            reason = "Lead is currently being worked"

        elif status == "New":

            stage = "New Lead"
            team = "Marketing"
            priority = "P3"
            reason = "New lead awaiting initial engagement"

        else:

            stage = "Inactive"
            team = "Re-engagement"
            priority = "P4"
            reason = f"Lead status is {status}"

        lifecycle_stages.append(stage)
        assigned_teams.append(team)
        priorities.append(priority)
        reasons.append(reason)

    result["lifecycle_stage"] = lifecycle_stages
    result["assigned_team"] = assigned_teams
    result["priority"] = priorities
    result["routing_reason"] = reasons

    # Save lifecycle assignments
    output_file = data_folder / "lifecycle_assignments.csv"

    result.to_csv(output_file, index=False)

    # Generate team queues
    for team, group in result.groupby("assigned_team"):

        queue = group.sort_values(
            by=["priority", "total_score"],
            ascending=[True, False]
        )

        safe_team_name = (
            team.lower()
            .replace(" ", "_")
        )

        queue.to_csv(
            data_folder / f"queue_{safe_team_name}.csv",
            index=False
        )

    # Print report
    print("\n========== LIFECYCLE ROUTING REPORT ==========")

    print("Total leads:", len(result))
    print("Assigned leads:", result["lifecycle_stage"].notna().sum())

    print("\nLifecycle stage distribution:")
    print(result["lifecycle_stage"].value_counts())

    print("\nTeam workload:")
    print(result["assigned_team"].value_counts())

    print("\nPriority distribution:")
    print(result["priority"].value_counts())

    print("\nOutput:", output_file)
    print("\nLifecycle routing completed!")


if __name__ == "__main__":
    assign_lifecycle()
