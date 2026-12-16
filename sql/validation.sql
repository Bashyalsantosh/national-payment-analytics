
-- 1. Total transaction count
SELECT
    'Total Transactions' AS validation,
    COUNT(*) AS result
FROM fact_transactions

UNION ALL

-- 2. Duplicate transaction IDs
SELECT
    'Duplicate Transaction IDs',
    COUNT(*)
FROM (
    SELECT transaction_id
    FROM fact_transactions
    GROUP BY transaction_id
    HAVING COUNT(*) > 1
) duplicates

UNION ALL

-- 3. Null transaction dates
SELECT
    'Null Transaction Dates',
    COUNT(*)
FROM fact_transactions
WHERE transaction_date IS NULL

UNION ALL

-- 4. Invalid transaction amounts
SELECT
    'Invalid Transaction Amounts',
    COUNT(*)
FROM fact_transactions
WHERE amount_npr <= 0

UNION ALL

-- 5. Invalid transaction statuses
SELECT
    'Invalid Transaction Statuses',
    COUNT(*)
FROM fact_transactions
WHERE status NOT IN ('SUCCESS', 'FAILED', 'PENDING')

UNION ALL

-- 6. Missing sender bank dimension
SELECT
    'Missing Sender Bank',
    COUNT(*)
FROM fact_transactions f
LEFT JOIN dim_bank b
    ON f.sender_bank_id = b.bank_id
WHERE b.bank_id IS NULL

UNION ALL

-- 7. Missing payment channel dimension
SELECT
    'Missing Payment Channel',
    COUNT(*)
FROM fact_transactions f
LEFT JOIN dim_payment_channel c
    ON f.channel_id = c.channel_id
WHERE c.channel_id IS NULL;
-- 8. Missing receiver bank dimension
SELECT
    'Missing Receiver Bank' AS validation,
    COUNT(*) AS result
FROM fact_transactions f
LEFT JOIN dim_bank b
    ON f.receiver_bank_id = b.bank_id
WHERE b.bank_id IS NULL;

-- 9. Missing date dimension
SELECT
    'Missing Date Dimension' AS validation,
    COUNT(*) AS result
FROM fact_transactions f
LEFT JOIN dim_date d
    ON f.transaction_date = d.date_key
WHERE d.date_key IS NULL;
