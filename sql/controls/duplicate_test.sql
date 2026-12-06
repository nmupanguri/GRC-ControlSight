-- DATA-002: Duplicate Transaction Detection
-- Identify potentially duplicate payment transactions
-- A duplicate is defined as: same customer_id, payment_amount, and payment_date
-- (This would be unusual in a real system and suggests data entry error or system issue)

SELECT
    p.payment_id,
    p.customer_id,
    p.amount,
    p.payment_date,
    dup_count.occurrence_count,
    dup_count.duplicate_payment_ids,
    CONCAT('Customer ', p.customer_id, ' has ', dup_count.occurrence_count, ' identical payments of $', p.amount, ' on ', DATE(p.payment_date)) as exception_description
FROM payment p
INNER JOIN (
    SELECT
        customer_id,
        amount,
        DATE(payment_date) as payment_date_only,
        COUNT(*) as occurrence_count,
        GROUP_CONCAT(payment_id ORDER BY payment_id) as duplicate_payment_ids
    FROM payment
    GROUP BY customer_id, amount, DATE(payment_date)
    HAVING COUNT(*) > 1
) dup_count ON p.customer_id = dup_count.customer_id
    AND p.amount = dup_count.amount
    AND DATE(p.payment_date) = dup_count.payment_date_only
ORDER BY p.customer_id, p.payment_date;
