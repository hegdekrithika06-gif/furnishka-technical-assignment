
from pathlib import Path
import pandas as pd

from crm_lifecycle_etl.src.cleaning import clean_email, clean_date
from crm_lifecycle_etl.src.extract import load_csv_files


def deduplicate_leads(datasets):

    # Get the original leads dataset
    leads = datasets["leads"].copy()

    # Normalize email addresses
    leads["normalized_email"] = leads["email"].apply(clean_email)

    # Normalize creation dates
    leads["clean_created_date"] = leads["created_date"].apply(clean_date)

    # Initially, every lead maps to itself
    lead_mapping = {
        lead_id: lead_id
        for lead_id in leads["lead_id"]
    }

    duplicate_audit_records = []

    # Consider only leads with valid email addresses
    valid_email_leads = leads[
        leads["normalized_email"].notna()
    ].copy()

    # Group leads by normalized email
    for email, group in valid_email_leads.groupby("normalized_email"):

        # Continue only if duplicate emails exist
        if len(group) > 1:

            # Sort by creation date and then lead ID
            # The earliest record becomes the canonical lead
            group = group.sort_values(
                by=["clean_created_date", "lead_id"],
                na_position="last"
            )

            canonical_id = group.iloc[0]["lead_id"]

            # Map every duplicate lead ID to the canonical ID
            for _, row in group.iterrows():

                original_id = row["lead_id"]

                lead_mapping[original_id] = canonical_id

                duplicate_audit_records.append({
                    "normalized_email": email,
                    "original_lead_id": original_id,
                    "canonical_lead_id": canonical_id,
                    "is_canonical": original_id == canonical_id
                })

    # Keep only canonical lead records
    clean_leads = leads[
        leads["lead_id"].map(lead_mapping) == leads["lead_id"]
    ].copy()

    # Remove helper columns
    clean_leads = clean_leads.drop(
        columns=["normalized_email", "clean_created_date"]
    )

    # Remap child records to their canonical lead IDs
    child_tables = [
        "activities",
        "opportunities",
        "orders",
        "tickets"
    ]

    for table_name in child_tables:

        df = datasets[table_name].copy()

        df["lead_id"] = df["lead_id"].map(
            lambda lead_id: lead_mapping.get(lead_id, lead_id)
        )

        datasets[table_name] = df

    # Create duplicate audit report
    duplicate_audit = pd.DataFrame(
        duplicate_audit_records
    )

    # Calculate duplicate group count
    duplicate_group_count = sum(
        1
        for _, group in valid_email_leads.groupby("normalized_email")
        if len(group) > 1
    )

    # Save processed files
    output_folder = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    clean_leads.to_csv(
        output_folder / "leads_deduplicated.csv",
        index=False
    )

    duplicate_audit.to_csv(
        output_folder / "duplicate_leads_audit.csv",
        index=False
    )

    mapping_df = pd.DataFrame(
        list(lead_mapping.items()),
        columns=["original_lead_id", "canonical_lead_id"]
    )

    mapping_df.to_csv(
        output_folder / "lead_id_mapping.csv",
        index=False
    )

    for table_name in child_tables:

        datasets[table_name].to_csv(
            output_folder / f"{table_name}_deduplicated.csv",
            index=False
        )

    # Print summary
    print("\n========== DEDUPLICATION REPORT ==========")

    print("Original leads:", len(leads))
    print("Final unique leads:", len(clean_leads))
    print("Duplicate groups:", duplicate_group_count)
    print(
        "Duplicate records merged:",
        len(leads) - len(clean_leads)
    )
    print(
        "Canonical lead IDs:",
        len(set(lead_mapping.values()))
    )

    print("\nDeduplication completed!")

    return datasets, lead_mapping


if __name__ == "__main__":

    # Load the original CSV files
    datasets = load_csv_files()

    # Run deduplication
    datasets, lead_mapping = deduplicate_leads(datasets)
