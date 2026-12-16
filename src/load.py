import os
from pathlib import Path
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent / ".env",
    override=True
)

DATABASE_URL = os.getenv("DATABASE_URL")
CSV_FILE = (
    Path(__file__).resolve().parent.parent
    / "data/silver/cleaned_transactions.csv"
)

if not DATABASE_URL:
    raise ValueError("DATABASE_URL missing. Check .env")

if not CSV_FILE.exists():
    raise FileNotFoundError(CSV_FILE)

df = pd.read_csv(CSV_FILE)
df["transaction_time"] = pd.to_datetime(
    df["transaction_time"], errors="raise"
)
df["transaction_date"] = df["transaction_time"].dt.date

if df["transaction_id"].duplicated().any():
    raise ValueError("Duplicate transaction IDs found")

engine = create_engine(DATABASE_URL)

try:
    with engine.begin() as conn:

        # Bank dimension
        banks = sorted(
            set(df["sender_bank"].dropna())
            | set(df["receiver_bank"].dropna())
        )

        conn.execute(
            text("""
                INSERT INTO dim_bank (bank_code, bank_name)
                VALUES (:code, :name)
                ON CONFLICT (bank_code) DO NOTHING
            """),
            [{"code": b, "name": b} for b in banks]
        )

        # Payment channel dimension
        channels = sorted(df["payment_channel"].dropna().unique())

        conn.execute(
            text("""
                INSERT INTO dim_payment_channel (channel_name)
                VALUES (:channel)
                ON CONFLICT (channel_name) DO NOTHING
            """),
            [{"channel": c} for c in channels]
        )

        # Date dimension
        dates = sorted(df["transaction_date"].unique())

        date_records = [
            {
                "date_key": d,
                "year": d.year,
                "month": d.month,
                "day": d.day,
                "quarter": (d.month - 1) // 3 + 1,
            }
            for d in dates
        ]

        conn.execute(
            text("""
                INSERT INTO dim_date
                    (date_key, year, month, day, quarter)
                VALUES
                    (:date_key, :year, :month, :day, :quarter)
                ON CONFLICT (date_key) DO NOTHING
            """),
            date_records
        )

        # Dimension lookup
        bank_map = dict(
            conn.execute(
                text("SELECT bank_code, bank_id FROM dim_bank")
            ).fetchall()
        )

        channel_map = dict(
            conn.execute(
                text("""
                    SELECT channel_name, channel_id
                    FROM dim_payment_channel
                """)
            ).fetchall()
        )

        # Fact records
        records = []

        for row in df.itertuples(index=False):
            records.append({
                "transaction_id": str(row.transaction_id),
                "transaction_time": row.transaction_time.to_pydatetime(),
                "transaction_date": row.transaction_date,
                "sender_bank_id": bank_map[row.sender_bank],
                "receiver_bank_id": bank_map[row.receiver_bank],
                "channel_id": channel_map[row.payment_channel],
                "amount_npr": Decimal(str(row.amount_npr)),
                "currency": row.currency,
                "status": row.status,
                "merchant_category": row.merchant_category,
                "province": row.province,
                "response_code": row.response_code,
            })

        insert_sql = text("""
            INSERT INTO fact_transactions (
                transaction_id, transaction_time, transaction_date,
                sender_bank_id, receiver_bank_id, channel_id,
                amount_npr, currency, status, merchant_category,
                province, response_code
            )
            VALUES (
                :transaction_id, :transaction_time, :transaction_date,
                :sender_bank_id, :receiver_bank_id, :channel_id,
                :amount_npr, :currency, :status, :merchant_category,
                :province, :response_code
            )
            ON CONFLICT (transaction_id) DO NOTHING
        """)

        for start in range(0, len(records), 1000):
            conn.execute(insert_sql, records[start:start + 1000])

        # Independent count from database
        for table in [
            "dim_bank",
            "dim_payment_channel",
            "dim_date",
            "fact_transactions",
        ]:
            count = conn.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()
            print(f"{table}: {count:,}")

    print(f"\nSilver input records: {len(df):,}")
    print("Gold warehouse load completed.")

finally:
    engine.dispose()
