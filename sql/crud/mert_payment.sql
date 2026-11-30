-- CRUD demo for PaymentMethod and Payment.
-- Setting a new default clears the previous default in the same transaction.
-- The payment update is rolled back, so invoice 1 stays completed.
-- Owner: Mert Arda Duran. Push this file to ABROAD on 2 Dec 2026.
-- Run: SOURCE sql/crud/mert_payment.sql;

START TRANSACTION;

UPDATE PaymentMethod
SET is_default = FALSE
WHERE user_id = 6;

INSERT INTO PaymentMethod (user_id, type, label, masked_ref, is_default)
VALUES (6, 'credit_card', 'Demo Kart', '**** **** **** 9999', TRUE);

UPDATE `User`
SET balance = balance + 100.00
WHERE user_id = 6;

UPDATE Payment
SET status = 'refunded', paid_at = paid_at
WHERE payment_id = 1 AND status = 'completed';

SELECT method_id, label, is_default
FROM PaymentMethod
WHERE user_id = 6
ORDER BY method_id;

SELECT user_id, balance FROM `User` WHERE user_id = 6;

SELECT payment_id, status, invoice_no FROM Payment WHERE payment_id = 1;

ROLLBACK;
