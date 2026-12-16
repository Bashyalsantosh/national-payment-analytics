
CREATE TABLE IF NOT EXISTS dim_bank (
    bank_id SERIAL PRIMARY KEY,
    bank_code VARCHAR(30) UNIQUE NOT NULL,
    bank_name VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_payment_channel (
    channel_id SERIAL PRIMARY KEY,
    channel_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key DATE PRIMARY KEY,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL,
    quarter INT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id UUID PRIMARY KEY,
    transaction_time TIMESTAMP NOT NULL,
    sender_bank_id INT REFERENCES dim_bank(bank_id),
    receiver_bank_id INT REFERENCES dim_bank(bank_id),
    channel_id INT REFERENCES dim_payment_channel(channel_id),
    amount_npr NUMERIC(18,2) NOT NULL CHECK (amount_npr > 0),
    currency VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL,
    merchant_category VARCHAR(50),
    province VARCHAR(50),
    response_code VARCHAR(10)
);

CREATE INDEX IF NOT EXISTS idx_transaction_time
ON fact_transactions(transaction_time);

CREATE INDEX IF NOT EXISTS idx_payment_status
ON fact_transactions(status);

CREATE INDEX IF NOT EXISTS idx_payment_channel
ON fact_transactions(channel_id);
