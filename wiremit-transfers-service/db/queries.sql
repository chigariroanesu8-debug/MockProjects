-- (a) PENDING transfers older than 1 hour, with customer name and recipient name.
SELECT t.id, c.full_name AS customer_name, r.full_name AS recipient_name,
       t.amount, t.fee, t.total, t.created_at
FROM transfers t
JOIN customers c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY t.created_at ASC;

-- (b) Total amount and total fees per customer for the current month, highest total first.
SELECT c.id, c.full_name,
       COALESCE(SUM(t.amount), 0) AS total_amount,
       COALESCE(SUM(t.fee), 0) AS total_fees
FROM customers c
LEFT JOIN transfers t
  ON t.customer_id = c.id
 AND t.created_at >= date_trunc('month', CURRENT_TIMESTAMP)
 AND t.created_at < date_trunc('month', CURRENT_TIMESTAMP) + INTERVAL '1 month'
GROUP BY c.id, c.full_name
ORDER BY COALESCE(SUM(t.amount), 0) DESC;

-- (c) Customers who have never sent a transfer.
SELECT c.id, c.full_name, c.email
FROM customers c
LEFT JOIN transfers t ON t.customer_id = c.id
WHERE t.id IS NULL
ORDER BY c.id;
