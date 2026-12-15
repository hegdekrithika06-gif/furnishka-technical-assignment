
from pathlib import Path
import pandas as pd

data_folder = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
)

files = [
    "activities_validated.csv",
    "opportunities_validated.csv",
    "orders_validated.csv",
    "tickets_validated.csv"
]

for filename in files:

    df = pd.read_csv(
        data_folder / filename,
        dtype=str,
        keep_default_na=False
    )

    print("\n" + "=" * 50)
    print(filename.upper())
    print("=" * 50)

    for column in df.columns:

        print(f"\n{column}")
        print("Unique values:", df[column].nunique())
        print(df[column].value_counts().head(15).to_dict())
