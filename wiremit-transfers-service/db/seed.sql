INSERT INTO customers (full_name, email) VALUES
  ('Amina Bello', 'amina@example.com'),
  ('Chinedu Okafor', 'chinedu@example.com'),
  ('Maya Johnson', 'maya@example.com'),
  ('Noah Williams', 'noah@example.com')
ON CONFLICT (email) DO NOTHING;

INSERT INTO recipients (customer_id, full_name, account_number, bank_details)
SELECT c.id, 'Lagos Market', '1000000001', 'Sample Bank, Lagos'
FROM customers c WHERE c.email = 'amina@example.com'
ON CONFLICT DO NOTHING;
INSERT INTO recipients (customer_id, full_name, account_number, bank_details)
SELECT c.id, 'Asha Patel', '1000000002', 'Meridian Bank, Mumbai'
FROM customers c WHERE c.email = 'amina@example.com'
ON CONFLICT DO NOTHING;
INSERT INTO recipients (customer_id, full_name, account_number, bank_details)
SELECT c.id, 'Liam Smith', '1000000003', 'Royal Bank, London'
FROM customers c WHERE c.email = 'chinedu@example.com'
ON CONFLICT DO NOTHING;
INSERT INTO recipients (customer_id, full_name, account_number, bank_details)
SELECT c.id, 'Sofia Martinez', '1000000004', 'Banco Sol, Madrid'
FROM customers c WHERE c.email = 'maya@example.com'
ON CONFLICT DO NOTHING;

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at)
SELECT c.id, r.id, v.amount, v.fee, v.amount + v.fee, v.status, v.created_at
FROM (VALUES
  ('amina@example.com','Lagos Market',100.00::NUMERIC,3.00::NUMERIC,'PAID',CURRENT_TIMESTAMP - INTERVAL '5 days'),
  ('amina@example.com','Asha Patel',50.00::NUMERIC,2.00::NUMERIC,'PENDING',CURRENT_TIMESTAMP - INTERVAL '3 hours'),
  ('amina@example.com','Asha Patel',66.67::NUMERIC,2.00::NUMERIC,'FAILED',CURRENT_TIMESTAMP - INTERVAL '40 days'),
  ('chinedu@example.com','Liam Smith',200.00::NUMERIC,6.00::NUMERIC,'PENDING',CURRENT_TIMESTAMP - INTERVAL '2 hours'),
  ('chinedu@example.com','Liam Smith',1000.00::NUMERIC,30.00::NUMERIC,'PAID',CURRENT_TIMESTAMP - INTERVAL '10 days'),
  ('maya@example.com','Sofia Martinez',25.00::NUMERIC,2.00::NUMERIC,'CANCELLED',CURRENT_TIMESTAMP - INTERVAL '2 days'),
  ('maya@example.com','Sofia Martinez',75.00::NUMERIC,2.25::NUMERIC,'PAID',CURRENT_TIMESTAMP - INTERVAL '20 hours'),
  ('amina@example.com','Lagos Market',10.00::NUMERIC,2.00::NUMERIC,'PENDING',CURRENT_TIMESTAMP - INTERVAL '3 hours'),
  ('chinedu@example.com','Liam Smith',500.00::NUMERIC,15.00::NUMERIC,'FAILED',CURRENT_TIMESTAMP - INTERVAL '1 day'),
  ('maya@example.com','Sofia Martinez',300.00::NUMERIC,9.00::NUMERIC,'PENDING',CURRENT_TIMESTAMP - INTERVAL '30 minutes')
) AS v(email, recipient_name, amount, fee, status, created_at)
JOIN customers c ON c.email = v.email
JOIN recipients r ON r.full_name = v.recipient_name AND r.customer_id = c.id;
