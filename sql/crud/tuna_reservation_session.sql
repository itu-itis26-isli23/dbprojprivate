-- CRUD demo for Reservation and ChargingSession.
-- sp_create_reservation locks the charger and rejects an overlapping active slot.
-- The free slot below does not collide with the seed. The SELECT before it shows
-- the 28 Dec 10:00 booking that blocks point 2. Both changes roll back.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 2 Dec 2026.
-- Run inside the mysql client so the SELECT result is visible:
--   SOURCE sql/crud/tuna_reservation_session.sql;

START TRANSACTION;

SELECT reservation_id, start_time, end_time, status
FROM Reservation
WHERE point_id = 2
  AND status IN ('confirmed', 'in_progress')
  AND start_time < '2026-12-28 11:30:00'
  AND end_time > '2026-12-28 10:30:00';

CALL sp_create_reservation(6, 1, 2, '2026-12-20 15:00:00', '2026-12-20 16:00:00');
SET @reservation_id = LAST_INSERT_ID();

INSERT INTO ChargingSession (reservation_id, start_time, energy_kwh, cost, status)
VALUES (@reservation_id, '2026-12-20 15:00:00', 0.000, 0.00, 'active');

UPDATE Reservation
SET status = 'in_progress'
WHERE reservation_id = @reservation_id AND status = 'confirmed';

SELECT reservation_id, status, start_time, end_time
FROM Reservation
WHERE reservation_id = @reservation_id;

SELECT session_id, reservation_id, status, end_time
FROM ChargingSession
WHERE reservation_id = @reservation_id;

ROLLBACK;
