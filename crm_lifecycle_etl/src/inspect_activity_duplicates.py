
from pathlib import Path
import pandas as pd

data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)

df = pd.read_csv(
    data_folder / "activities_validated.csv",
    dtype=str,
    keep_default_na=False
)

# Find every row with a duplicate activity ID
duplicates = df[
    df.duplicated(subset=["activity_id"], keep=False)
].sort_values("activity_id")

print("\n========== DUPLICATE ACTIVITY IDs ==========")
print("Duplicate rows:", len(duplicates))
print("Duplicate IDs:", duplicates["activity_id"].nunique())

print("\nDuplicate records:")
print(duplicates.to_string(index=False))
