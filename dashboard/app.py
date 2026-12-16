
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    dotenv_path=BASE_DIR / ".env",
    override=True
)

DATABASE_URL = os.getenv("DATABASE_URL")

st.set_page_config(
    page_title="National Payment Analytics",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 National Payment System Analytics")
st.caption(
    "Educational NRB-style analytics dashboard | Synthetic data"
)

if not DATABASE_URL:
    st.error("DATABASE_URL not found. Check your .env file.")
    st.stop()

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# --------------------------------------------------
# 2. Database Query Function
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_data(query):
    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


# --------------------------------------------------
# 3. Load KPI Data
# --------------------------------------------------

kpi_query = """
SELECT
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (
        WHERE status = 'SUCCESS'
    ) AS successful_transactions,
    COUNT(*) FILTER (
        WHERE status = 'FAILED'
    ) AS failed_transactions,
    COUNT(*) FILTER (
        WHERE status = 'PENDING'
    ) AS pending_transactions,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status = 'SUCCESS'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS success_rate,
    ROUND(SUM(amount_npr), 2) AS total_amount,
    ROUND(AVG(amount_npr), 2) AS average_amount
FROM fact_transactions;
"""

channel_query = """
SELECT
    c.channel_name,
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (
        WHERE f.status = 'SUCCESS'
    ) AS successful_transactions,
    ROUND(SUM(f.amount_npr), 2) AS total_amount_npr,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE f.status = 'SUCCESS'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS success_rate
FROM fact_transactions f
JOIN dim_payment_channel c
    ON f.channel_id = c.channel_id
GROUP BY c.channel_name
ORDER BY total_transactions DESC;
"""

daily_query = """
SELECT
    transaction_date,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_npr), 2) AS total_amount_npr
FROM fact_transactions
GROUP BY transaction_date
ORDER BY transaction_date;
"""

province_query = """
SELECT
    province,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_npr), 2) AS total_amount_npr,
    ROUND(AVG(amount_npr), 2) AS average_amount_npr
FROM fact_transactions
GROUP BY province
ORDER BY total_amount_npr DESC;
"""

bank_query = """
SELECT
    b.bank_name,
    COUNT(*) AS transactions_sent,
    ROUND(SUM(f.amount_npr), 2) AS total_amount_npr
FROM fact_transactions f
JOIN dim_bank b
    ON f.sender_bank_id = b.bank_id
GROUP BY b.bank_name
ORDER BY total_amount_npr DESC;
"""

status_query = """
SELECT
    status,
    COUNT(*) AS transaction_count
FROM fact_transactions
GROUP BY status
ORDER BY transaction_count DESC;
"""


# --------------------------------------------------
# 4. Dashboard Rendering
# --------------------------------------------------

try:
    kpi = load_data(kpi_query).iloc[0]
    channel_df = load_data(channel_query)
    daily_df = load_data(daily_query)
    province_df = load_data(province_query)
    bank_df = load_data(bank_query)
    status_df = load_data(status_query)

    # KPI Cards
    st.subheader("Payment Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Transactions",
        f"{int(kpi['total_transactions']):,}"
    )

    c2.metric(
        "Successful",
        f"{int(kpi['successful_transactions']):,}"
    )

    c3.metric(
        "Failed",
        f"{int(kpi['failed_transactions']):,}"
    )

    c4.metric(
        "Success Rate",
        f"{float(kpi['success_rate']):.2f}%"
    )

    c5, c6 = st.columns(2)

    c5.metric(
        "Total Transaction Amount",
        f"NPR {float(kpi['total_amount']):,.2f}"
    )

    c6.metric(
        "Average Transaction Amount",
        f"NPR {float(kpi['average_amount']):,.2f}"
    )

    st.divider()

    # Status Analysis
    st.subheader("Transaction Status Analysis")

    fig_status = px.pie(
        status_df,
        names="status",
        values="transaction_count",
        hole=0.45,
        title="Transaction Status Distribution"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

    # Payment Channel
    st.subheader("Payment Channel Performance")

    col1, col2 = st.columns(2)

    with col1:
        fig_channel = px.bar(
            channel_df,
            x="channel_name",
            y="total_transactions",
            title="Transactions by Payment Channel",
            labels={
                "channel_name": "Payment Channel",
                "total_transactions": "Transactions"
            }
        )

        st.plotly_chart(
            fig_channel,
            use_container_width=True
        )

    with col2:
        fig_success = px.bar(
            channel_df,
            x="channel_name",
            y="success_rate",
            title="Success Rate by Channel",
            labels={
                "channel_name": "Payment Channel",
                "success_rate": "Success Rate (%)"
            }
        )

        st.plotly_chart(
            fig_success,
            use_container_width=True
        )

    st.dataframe(
        channel_df,
        use_container_width=True,
        hide_index=True
    )

    # Daily Trends
    st.subheader("Daily Payment Trends")

    fig_daily = px.line(
        daily_df,
        x="transaction_date",
        y="transaction_count",
        title="Daily Transaction Volume",
        markers=True
    )

    st.plotly_chart(
        fig_daily,
        use_container_width=True
    )

    # Province Analysis
    st.subheader("Province-wise Payment Analytics")

    fig_province = px.bar(
        province_df,
        x="province",
        y="total_amount_npr",
        title="Transaction Amount by Province",
        labels={
            "province": "Province",
            "total_amount_npr": "Amount (NPR)"
        }
    )

    st.plotly_chart(
        fig_province,
        use_container_width=True
    )

    st.dataframe(
        province_df,
        use_container_width=True,
        hide_index=True
    )

    # Bank Analysis
    st.subheader("Bank-wise Transaction Analysis")

    st.dataframe(
        bank_df,
        use_container_width=True,
        hide_index=True
    )

    # Footer
    st.divider()

    st.caption(
        "Data source: Local PostgreSQL Gold Warehouse | "
        "Educational synthetic dataset"
    )

except Exception as error:
    st.error(f"Dashboard database error: {error}")
    st.info(
        "Check PostgreSQL service, database credentials, "
        "table names and SQL queries."
    )
