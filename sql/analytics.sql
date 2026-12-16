SELECT
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (WHERE status = 'SUCCESS') AS successful_transactions,
    COUNT(*) FILTER (WHERE status = 'FAILED') AS failed_transactions,
    COUNT(*) FILTER (WHERE status = 'PENDING') AS pending_transactions,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'SUCCESS')
        / NULLIF(COUNT(*), 0), 2
    ) AS success_rate_percent,
    ROUND(SUM(amount_npr), 2) AS total_transaction_amount_npr,
    ROUND(AVG(amount_npr), 2) AS average_transaction_amount_npr
FROM fact_transactions;

-- 2. Payment Channel Performance
SELECT
    c.channel_name,
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (WHERE f.status = 'SUCCESS') AS successful_transactions,
    ROUND(SUM(f.amount_npr), 2) AS total_amount_npr,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE f.status = 'SUCCESS')
        / NULLIF(COUNT(*), 0), 2
    ) AS success_rate_percent
FROM fact_transactions f
JOIN dim_payment_channel c
    ON f.channel_id = c.channel_id
GROUP BY c.channel_name
ORDER BY total_transactions DESC;

-- 3. Daily Payment Trends
SELECT
    transaction_date,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_npr), 2) AS total_amount_npr,
    COUNT(*) FILTER (WHERE status = 'SUCCESS') AS successful_count
FROM fact_transactions
GROUP BY transaction_date
ORDER BY transaction_date;

-- 4. Bank-wise Transaction Analysis
SELECT
    b.bank_name,
    COUNT(*) AS transactions_sent,
    ROUND(SUM(f.amount_npr), 2) AS total_amount_npr
FROM fact_transactions f
JOIN dim_bank b
    ON f.sender_bank_id = b.bank_id
GROUP BY b.bank_name
ORDER BY total_amount_npr DESC;

-- 5. Province-wise Payment Analytics
SELECT
    province,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_npr), 2) AS total_amount_npr,
    ROUND(AVG(amount_npr), 2) AS average_amount_npr
FROM fact_transactions
GROUP BY province
ORDER BY total_amount_npr DESC;
