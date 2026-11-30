-- CRUD demo for StationOperator and Review.
-- The new operator user is required because every existing operator already
-- has a profile. The review uses Nazlı Er (user 14), who finished a session
-- at station 1 and has not reviewed it yet.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 2 Dec 2026.
-- Run: SOURCE sql/crud/eymen_operator_review.sql;

START TRANSACTION;

INSERT INTO `User` (first_name, last_name, email, password_hash, phone, role)
VALUES (
  'Demo',
  'Operatör',
  'demo.operator@abroad.test',
  '$2b$12$ZnTdt2xW9pg4VuEr5Y53puDL90uU7MUGhp9qx2nJYuToWbBUQ0Phq',
  '+905550000097',
  'operator'
);

SET @user_id = LAST_INSERT_ID();

INSERT INTO StationOperator (user_id, company_name, tax_no, contact_phone)
VALUES (@user_id, 'Demo Enerji A.Ş.', '9999999990', '+902121110099');

SET @operator_id = LAST_INSERT_ID();

INSERT INTO Review (user_id, station_id, rating, comment)
VALUES (14, 1, 5, 'Demo yorumu. İstasyon ikinci ziyarette de düzgündü.');

UPDATE Review
SET comment = 'Demo yorumu güncellendi.'
WHERE user_id = 14 AND station_id = 1;

SELECT operator_id, company_name, tax_no
FROM StationOperator
WHERE operator_id = @operator_id;

SELECT review_id, user_id, station_id, rating, comment
FROM Review
WHERE user_id = 14 AND station_id = 1;

ROLLBACK;
