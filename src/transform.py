import pandas as pd
from pathlib import Path

RAW_FILE = Path("data/raw/payment_transactions.csv")
SILVER_FILE = Path("data/silver/cleaned_transactions.csv")

REQUIRED_COLUMNS = [
    "transaction_id",
    "transaction_time",
    "payment_channel",
    "sender_bank",
    "receiver_bank",
    "amount_npr",
    "currency",
    "status",
    "merchant_category",
    "province",
    "response_code",
]

def transform():
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Raw file not found: {RAW_FILE}")

    df = pd.read_csv(RAW_FILE)

    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    original_count = len(df)

    # Remove duplicate transaction IDs
    df = df.drop_duplicates(subset=["transaction_id"], keep="first").copy()

    # Convert data types
    df["transaction_time"] = pd.to_datetime(
        df["transaction_time"], errors="coerce"
    )
    df["amount_npr"] = pd.to_numeric(
        df["amount_npr"], errors="coerce"
    )

    # Remove invalid required values
    df = df.dropna(
        subset=[
            "transaction_id",
            "transaction_time",
            "payment_channel",
            "sender_bank",
            "receiver_bank",
            "amount_npr",
            "currency",
            "status",
        ]
    )

    # Business validation
    df = df[df["amount_npr"] > 0]
    df = df[df["currency"] == "NPR"]
    df = df[
        df["status"].isin(["SUCCESS", "FAILED", "PENDING"])
    ]

    valid_channels = [
        "QR",
        "MOBILE_BANKING",
        "INTERNET_BANKING",
        "WALLET",
        "CONNECTIPS",
        "ATM",
        "POS",
    ]
    df = df[df["payment_channel"].isin(valid_channels)]

    # Save Silver data
    SILVER_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SILVER_FILE, index=False)

    print("=== DATA TRANSFORMATION REPORT ===")
    print(f"Raw records       : {original_count:,}")
    print(f"Clean records     : {len(df):,}")
    print(f"Removed records   : {original_count - len(df):,}")
    print(f"Output file       : {SILVER_FILE}")
    print(f"Duplicate IDs     : {df['transaction_id'].duplicated().sum()}")
    print(f"Invalid amounts   : {(df['amount_npr'] <= 0).sum()}")
    print(f"Null transaction IDs: {df['transaction_id'].isna().sum()}")

if __name__ == "__main__":
    transform()
