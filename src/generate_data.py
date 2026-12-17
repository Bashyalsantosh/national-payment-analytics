
import pandas as pd
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

OUTPUT = Path("data/raw/payment_transactions.csv")


def generate_data():
    random.seed(42)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    channels = [
        "QR", "MOBILE_BANKING", "INTERNET_BANKING",
        "WALLET", "CONNECTIPS", "ATM", "POS"
    ]

    banks = [
        "BANK_A", "BANK_B", "BANK_C", "BANK_D", "BANK_E"
    ]

    provinces = [
        "Koshi", "Madhesh", "Bagmati", "Gandaki",
        "Lumbini", "Karnali", "Sudurpashchim"
    ]

    categories = [
        "Retail", "Restaurant", "Grocery",
        "Travel", "Education", "Healthcare"
    ]

    records = []
    start_date = datetime(2026, 1, 1)

    for i in range(50000):
        transaction_time = start_date + timedelta(
            seconds=random.randint(0, 180 * 24 * 60 * 60)
        )

        status = random.choices(
            ["SUCCESS", "FAILED", "PENDING"],
            weights=[90, 7, 3]
        )[0]

        response_code = {
            "SUCCESS": "00",
            "FAILED": random.choice(["05", "51", "91"]),
            "PENDING": "09"
        }[status]

        records.append({
            "transaction_id": str(uuid.uuid4()),
            "transaction_time": transaction_time,
            "payment_channel": random.choice(channels),
            "sender_bank": random.choice(banks),
            "receiver_bank": random.choice(banks),
            "amount_npr": round(random.uniform(10, 100000), 2),
            "currency": "NPR",
            "status": status,
            "merchant_category": random.choice(categories),
            "province": random.choice(provinces),
            "response_code": response_code
        })

    df = pd.DataFrame(records)

    # Intentionally introduce 100 duplicate records
    duplicates = df.sample(100, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    df.to_csv(OUTPUT, index=False)

    print("Synthetic payment data generated!")
    print("Total records:", len(df))
    print("Output:", OUTPUT)
    print(df.head())

    return OUTPUT


if __name__ == "__main__":
    generate_data()
