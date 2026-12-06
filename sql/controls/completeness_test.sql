-- DATA-001: Data Completeness Test
-- Identify rental transactions with no corresponding customer record
-- A rental MUST have a valid customer. This tests referential integrity.

SELECT
    r.rental_id,
    r.customer_id,
    r.rental_date,
    CONCAT('Rental ID ', r.rental_id, ' references non-existent customer ', r.customer_id) as exception_description
FROM rental r
LEFT JOIN customer c ON r.customer_id = c.customer_id
WHERE c.customer_id IS NULL
ORDER BY r.rental_id;
