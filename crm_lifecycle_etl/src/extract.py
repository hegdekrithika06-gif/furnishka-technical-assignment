from pathlib import Path
import pandas as pd

def load_csv_files():
    # Locate the raw data folder
    data_folder = Path(__file__).resolve().parents[1] / "data" / "raw"

    files = {
        "leads": "leads.csv",
        "activities": "activities.csv",
        "opportunities": "opportunities.csv",
        "orders": "orders.csv",
        "tickets": "tickets.csv"
    }

    datasets = {}

    for name, filename in files.items():
        file_path = data_folder / filename

        if not file_path.exists():
            raise FileNotFoundError(f"Missing file: {file_path}")

        # Read everything as text to preserve original values
        df = pd.read_csv(file_path, dtype=str, keep_default_na=False)

        datasets[name] = df

        print(f"\n{name.upper()}")
        print("Rows:", len(df))
        print("Columns:", list(df.columns))

    return datasets