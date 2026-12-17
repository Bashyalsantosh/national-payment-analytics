
import os
from pathlib import Path
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
CSV_FILE = PROJECT_ROOT / "data/silver/cleaned_transactions.csv"


def load_data():
    load_dotenv(dotenv_path=ENV_FILE, override=True)

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL missing. Check .env")

    if not CSV_FILE.exists():
        raise FileNotFoundError(CSV_FILE)

    df = pd.read_csv(CSV_FILE)

    required_columns = [
        "transaction_id",
        "transaction_time",
        "sender_bank",
        "receiver_bank",
        "payment_channel",
        "amount_npr",
        "currency",
        "status",
        "merchant_category",
        "province",
        "response_code",
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns in Silver CSV: {sorted(missing)}"
        )

    df["transaction_time"] = pd.to_datetime(
        df["transaction_time"], errors="raise"
    )
    df["transaction_date"] = df["transaction_time"].dt.date

    if df["transaction_id"].duplicated().any():
        raise ValueError("Duplicate transaction IDs found")

    engine = create_engine(database_url)

    try:
        with engine.begin() as conn:

            before_count = conn.execute(
                text("SELECT COUNT(*) FROM fact_transactions")
            ).scalar_one()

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
            channels = sorted(
                df["payment_channel"].dropna().unique()
            )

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
                conn.execute(
                    insert_sql,
                    records[start:start + 1000]
                )

            after_count = conn.execute(
                text("SELECT COUNT(*) FROM fact_transactions")
            ).scalar_one()

            table_counts = {}

            for table in [
                "dim_bank",
                "dim_payment_channel",
                "dim_date",
                "fact_transactions",
            ]:
                table_counts[table] = conn.execute(
                    text(f"SELECT COUNT(*) FROM {table}")
                ).scalar_one()

        result = {
            "silver_records": len(df),
            "inserted_records": after_count - before_count,
            "fact_records": after_count,
            "table_counts": table_counts,
        }

        print("=== GOLD WAREHOUSE LOAD REPORT ===")
        print(f"Silver input records : {result['silver_records']:,}")
        print(f"New records inserted: {result['inserted_records']:,}")
        print(f"Total fact records   : {result['fact_records']:,}")

        for table, count in table_counts.items():
            print(f"{table}: {count:,}")

        return result

    finally:
        engine.dispose()


if __name__ == "__main__":
    load_data()
