from crm_lifecycle_etl.src.extract import load_csv_files
from crm_lifecycle_etl.src.cleaning import clean_email, clean_phone

datasets = load_csv_files()

leads = datasets["leads"]

print("\n========== LEAD DATA QUALITY REPORT ==========")

# Missing values
print("\nMissing values:")
for column in leads.columns:
    missing = (leads[column].str.strip() == "").sum()
    if missing > 0:
        print(f"{column}: {missing}")

# Invalid emails
invalid_emails = leads["email"].apply(
    lambda value: clean_email(value) is None
)

print("\nInvalid or missing emails:", invalid_emails.sum())

# Invalid phone numbers
invalid_phones = leads["phone"].apply(
    lambda value: clean_phone(value) is None
)

print("Invalid or missing phone numbers:", invalid_phones.sum())

# Duplicate emails after normalization
normalized_emails = leads["email"].apply(clean_email)

duplicate_emails = normalized_emails[
    normalized_emails.notna()
    & normalized_emails.duplicated(keep=False)
]

print("Records belonging to duplicate email groups:", len(duplicate_emails))
print("Unique duplicate email groups:", duplicate_emails.nunique())

print("\n========== END OF REPORT ==========")