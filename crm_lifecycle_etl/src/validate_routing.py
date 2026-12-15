
from pathlib import Path
import pandas as pd

# Load lifecycle assignments
file_path = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "lifecycle_assignments.csv"
)

df = pd.read_csv(file_path)

print("\n========== ROUTING VALIDATION ==========")

# 1. Check total and unique assignments
print("Total assignments:", len(df))
print("Unique lead IDs:", df["lead_id"].nunique())

# 2. Check missing values
required_columns = [
    "lead_id",
    "lifecycle_stage",
    "assigned_team",
    "priority",
    "routing_reason"
]

print("\nMissing values:")
print(df[required_columns].isnull().sum())

# 3. Check duplicate lead assignments
duplicates = df[df.duplicated(subset=["lead_id"], keep=False)]
print("\nDuplicate lead assignments:", len(duplicates))

# 4. Check valid priorities
print("\nPriority values:")
print(df["priority"].value_counts())

# 5. Check lifecycle stages
print("\nLifecycle stages:")
print(df["lifecycle_stage"].value_counts())

# 6. Check assigned teams
print("\nAssigned teams:")
print(df["assigned_team"].value_counts())

# 7. Check empty routing reasons
empty_reasons = df["routing_reason"].fillna("").str.strip().eq("").sum()
print("\nEmpty routing reasons:", empty_reasons)

# 8. Final validation
if (
    len(df) == 249
    and df["lead_id"].nunique() == 249
    and df[required_columns].notnull().all().all()
    and len(duplicates) == 0
    and empty_reasons == 0
):
    print("\nSUCCESS: All routing validations passed!")
else:
    print("\nWARNING: Some routing validations need attention.")
