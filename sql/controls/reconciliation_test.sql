-- DATA-003: Payment Reconciliation Test
-- Aggregate payment totals by customer and month
-- This provides data that will be independently calculated in Python/Pandas
-- The two calculations must agree (SQL vs Python reconciliation)

SELECT
    agg.customer_id,
    agg.payment_year,
    agg.payment_month,
    CONCAT(agg.payment_year, '-', LPAD(agg.payment_month, 2, '0'), '-01') as reporting_period,
    agg.transaction_count,
    agg.total_amount,
    agg.first_payment_date,
    agg.last_payment_date
FROM (
    SELECT
        p.customer_id,
        YEAR(p.payment_date) as payment_year,
        MONTH(p.payment_date) as payment_month,
        COUNT(*) as transaction_count,
        SUM(p.amount) as total_amount,
        MIN(p.payment_date) as first_payment_date,
        MAX(p.payment_date) as last_payment_date
    FROM payment p
    GROUP BY p.customer_id, YEAR(p.payment_date), MONTH(p.payment_date)
) agg
ORDER BY agg.customer_id, agg.payment_year, agg.payment_month;
