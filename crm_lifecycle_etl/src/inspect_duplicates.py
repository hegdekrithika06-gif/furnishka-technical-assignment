from crm_lifecycle_etl.src.extract import load_csv_files
from crm_lifecycle_etl.src.cleaning import clean_email

datasets = load_csv_files()
leads = datasets["leads"].copy()

# Normalize email addresses
leads["normalized_email"] = leads["email"].apply(clean_email)

# Select records with duplicate valid emails
duplicates = leads[
    leads["normalized_email"].notna()
    & leads["normalized_email"].duplicated(keep=False)
].copy()

duplicates = duplicates.sort_values(
    by=["normalized_email", "created_date"]
)

print("\n========== DUPLICATE LEAD DETAILS ==========")

columns = [
    "lead_id",
    "first_name",
    "last_name",
    "normalized_email",
    "created_date",
    "lead_status",
    "owner"
]

print(duplicates[columns].to_string(index=False))

print("\nTotal duplicate records:", len(duplicates))
print("Duplicate email groups:", duplicates["normalized_email"].nunique())