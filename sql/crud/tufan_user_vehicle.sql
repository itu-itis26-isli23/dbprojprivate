-- CRUD demo for User and Vehicle. The transaction is rolled back, so it can be
-- run again. Duplicate email and plate checks are visible if ROLLBACK is removed.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 2 Dec 2026.
-- Run after init_db.py:  mysql -u root -p abroad < sql/crud/tufan_user_vehicle.sql

START TRANSACTION;

INSERT INTO `User` (first_name, last_name, email, password_hash, phone, role)
VALUES (
  'Demo',
  'Sürücü',
  'demo.surucu@abroad.test',
  '$2b$12$ZnTdt2xW9pg4VuEr5Y53puDL90uU7MUGhp9qx2nJYuToWbBUQ0Phq',
  '+905550000099',
  'user'
);

SET @user_id = LAST_INSERT_ID();

UPDATE `User`
SET phone = '+905550000098'
WHERE user_id = @user_id;

INSERT INTO Vehicle (user_id, plate, make, model, battery_kwh, connector_type)
VALUES (@user_id, '34DEM001', 'Togg', 'T10X', 88.50, 'CCS2');

SELECT user_id, first_name, last_name, email, phone, role
FROM `User`
WHERE user_id = @user_id;

SELECT vehicle_id, plate, make, model, connector_type
FROM Vehicle
WHERE user_id = @user_id;

DELETE FROM Vehicle
WHERE plate = '34DEM001' AND user_id = @user_id;

ROLLBACK;
