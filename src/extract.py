
import pandas as pd
from pathlib import Path

SOURCE = Path("data/raw/payment_transactions.csv")

def extract_data():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Source not found: {SOURCE}")

    df = pd.read_csv(SOURCE)

    print("Extraction completed")
    print("Records extracted:", len(df))
    print("Columns:", list(df.columns))

    return df


if __name__ == "__main__":
    extract_data()
