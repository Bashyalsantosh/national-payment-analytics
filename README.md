# National Payment System Analytics

An educational end-to-end data engineering and analytics project built using synthetic Nepal payment transaction data.

> **Disclaimer:** This project uses synthetic data for educational purposes. It is not an official Nepal Rastra Bank system and does not contain real customer payment records.

## Project Objectives

- Generate synthetic payment transaction records.
- Extract raw data using Python.
- Clean and validate data using Pandas.
- Load cleaned data into PostgreSQL.
- Build a dimensional data warehouse.
- Analyze payment channels, transaction status, banks, and provinces.
- Visualize analytical KPIs using Streamlit.

## Architecture


Synthetic Data Generator          |
          v
     Raw CSV (Bronze)
          |
          v
   Python + Pandas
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

Synthetic Data Generator
          |
          v
     Raw CSV (Bronze)
          |
          v
   Python + Pandas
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

## Technology Stack

- Python 3.12
- Pandas
- PostgreSQL
- SQL
- SQLAlchemy
- Streamlit
- Plotly
- Pytest
- Git and GitHub

## Dataset

The project generates 50,100 synthetic raw records, including 100 deliberately duplicated records.

After transformation:

| Metric | Result |
|---|---:|
| Raw records | 50,100 |
| Clean records | 50,000 |
| Duplicate records removed | 100 |
| Payment channels | 7 |
| Banks | 5 |
| Provinces | 7 |

## Data Warehouse Schema

- `dim_bank`
- `dim_date`
- `dim_payment_channel`
- `fact_transactions`

## Analytics Results

| Metric | Result |
|---|---:|
| Total transactions | 50,000 |
| Successful transactions | 45,072 |
| Failed transactions | 3,411 |
| Pending transactions | 1,517 |
| Success rate | 90.14% |
| Total transaction amount | NPR 2,487,767,721.87 |
| Average transaction amount | NPR 49,755.35 |

*All figures above are based on synthetic data.*

## Run Locally

```bash
git clone https://github.com/Bashyalsantosh/national-payment-analytics.git
cd national-payment-analytics

python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Configure PostgreSQL and the local `DATABASE_URL` environment variable before running the loader.

Run the pipeline:

```bash
python src/generate_data.py
python src/extract.py
python src/transform.py
```

Run the dashboard:

```bash
streamlit run dashboard/app.py
```

## Run Tests

```bash
python -m pytest -v
```

## Validation Status

- 5 automated transformation tests passed.
- 50,000 cleaned transaction records.
- Zero duplicate transaction IDs in the cleaned dataset.
- 50,000 fact records loaded into PostgreSQL.
- 9 out of 9 SQL validation checks passed.

## Future Improvements

- Apache Airflow orchestration
- Apache Kafka streaming
- PySpark distributed processing
- Docker deployment
- Cloud data warehouse integration
- GitHub Actions CI/CD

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
