# National Payment System Analytics

An educational end-to-end data engineering and analytics project built using synthetic Nepal payment transaction data.

The project demonstrates an ETL pipeline, dimensional data warehousing, SQL analytics, automated testing, and interactive dashboard development.

**Disclaimer:** This is an educational simulation using synthetic data. It is not an official Nepal Rastra Bank (NRB) system and does not contain real customer or payment transaction records.

## Project Objectives

- Generate synthetic Nepal payment transaction records.
- Extract raw data using Python.
- Clean and validate data using Pandas.
- Load transformed data into PostgreSQL.
- Build a dimensional data warehouse.
- Analyze payment channels, transaction status, banks, and provinces.
- Visualize analytical KPIs using Streamlit.
- Orchestrate ETL operations through a Python pipeline.
- Implement logging and exception handling.
- Validate application behavior using automated tests.

## Architecture

### End-to-End Data Pipeline

![Architecture Diagram](https://github.com/user-attachments/assets/131a6e71-1d04-42fb-8f2f-c2c6ff9a3da8)

```text
Synthetic Data Generator
          |
          v
     Raw CSV (Bronze)
          |
          v
     Python Extract
          |
          v
   Pandas Transformation
          |
          v
    Clean CSV (Silver)
          |
          v
 PostgreSQL Warehouse (Gold)
          |
          v
       SQL Analytics
          |
          v
   Streamlit Dashboard
```

### ETL Orchestration

The pipeline is orchestrated through `src/pipeline.py`.

Execution sequence:

1. Generate synthetic payment transactions.
2. Extract raw transaction records.
3. Transform and validate the data.
4. Load dimension and fact records into PostgreSQL.
5. Generate execution logs and a pipeline summary.

Pipeline logs are stored locally in `logs/pipeline.log` and excluded from Git.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | ETL development |
| Pandas | Data transformation |
| PostgreSQL | Data warehouse |
| SQL | Analytics and validation |
| SQLAlchemy | Database connectivity |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Dataset

The synthetic generator creates 50,100 raw records per execution, including 100 deliberately duplicated transaction records.

After transformation:

| Metric | Result |
|---|---:|
| Raw records per batch | 50,100 |
| Clean records per batch | 50,000 |
| Duplicate records removed | 100 |
| Payment channels | 7 |
| Banks | 5 |
| Provinces | 7 |

### Data Quality

The transformation process includes:

- Duplicate transaction ID removal.
- Required field validation.
- Transaction timestamp conversion.
- Numeric amount validation.
- Positive transaction amount validation.
- NPR currency validation.
- Transaction status validation.
- Payment channel validation.

## Data Warehouse Schema

The Gold layer uses a dimensional data warehouse structure.

| Table | Description |
|---|---|
| `dim_bank` | Bank dimension |
| `dim_date` | Date dimension |
| `dim_payment_channel` | Payment channel dimension |
| `fact_transactions` | Transaction fact table |

The fact table references bank, date, and payment channel dimensions.

### Incremental Loading

The loader uses PostgreSQL conflict handling:

`ON CONFLICT (transaction_id) DO NOTHING`

This prevents duplicate transaction IDs from being inserted when the same Silver dataset is loaded again.

Each newly generated dataset contains new UUIDs. Therefore, each successful pipeline execution can add another 50,000 transactions.

This is duplicate-safe loading, not full idempotency across regenerated datasets.

## Analytics Results

The following figures represent one 50,000-record synthetic transaction batch:

| Metric | Result |
|---|---:|
| Total transactions | 50,000 |
| Successful transactions | 45,072 |
| Failed transactions | 3,411 |
| Pending transactions | 1,517 |
| Success rate | 90.14% |
| Total transaction amount | NPR 2,487,767,721.87 |
| Average transaction amount | NPR 49,755.35 |

All figures are based on synthetic data.

### Warehouse Validation

At the latest local validation, the PostgreSQL warehouse contained:

| Metric | Result |
|---|---:|
| Total fact records | 200,000 |
| Unique transaction IDs | 200,000 |
| Duplicate transaction IDs | 0 |
| Banks | 5 |
| Payment channels | 7 |
| Date dimension records | 180 |

This is the observed local database state, not a guaranteed initial state for a fresh installation.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Bashyalsantosh/national-payment-analytics.git
cd national-payment-analytics
```

### 2. Create a Python environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create the PostgreSQL database and configure the schema:

```bash
psql -h 127.0.0.1 -U YOUR_DB_USER -d YOUR_DB_NAME -f sql/schema.sql
```

Configure a local `.env` file:

```text
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/DB_NAME
```

Do not commit `.env` or expose database credentials.

### 5. Run the complete ETL pipeline

```bash
python -m src.pipeline
```

The pipeline executes Generate, Extract, Transform, and Load sequentially.

### 6. Run the dashboard

```bash
streamlit run dashboard/app.py
```

## Automated Testing

Run all tests:

```bash
python -m pytest -v
```

### Test Coverage

| Test Area | Tests |
|---|---:|
| Pipeline execution and failure handling | 4 |
| Data transformation and validation | 5 |
| Total | 9 |

**Latest verified result: 9 passed.**

Pipeline tests cover:

- Successful execution.
- Generator failure.
- Transformation failure.
- Database loading failure.

The pipeline tests use mocked functions to avoid modifying the actual database.

## Validation Status

- 50,100 raw records generated per batch.
- 50,000 clean records produced per batch.
- 100 duplicate records removed per batch.
- 200,000 unique fact records verified in the local warehouse.
- Zero duplicate transaction IDs in the verified warehouse.
- 9 automated tests passed.
- 9 out of 9 SQL validation checks passed.
- Pipeline execution logging verified.

## Future Improvements

- Apache Airflow orchestration.
- Apache Kafka streaming.
- PySpark distributed processing.
- Docker deployment.
- Cloud data warehouse integration.
- GitHub Actions CI/CD.
- Advanced data quality monitoring.
- Pipeline retry and recovery mechanisms.

## Author

**Bashyalsantosh**

GitHub: https://github.com/Bashyalsantosh

## Dashboard Screenshots

### Dashboard Overview

![Dashboard 01](screenshots/dashboard-01.jpeg)

### Dashboard Analysis

![Dashboard 02](screenshots/dashboard-02.jpeg)

![Dashboard 03](screenshots/dashboard-03.jpeg)

![Dashboard 04](screenshots/dashboard-04.jpeg)

![Dashboard 05](screenshots/dashboard-05.jpeg)
