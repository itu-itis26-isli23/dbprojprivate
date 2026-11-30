-- Re-check owner, connector, station, and hours when a reservation changes.
-- Overlap on update is not enforced here. MySQL error 1442 blocks a trigger
-- from reading Reservation. Change a slot through application SQL that locks
-- the point and checks overlap before the UPDATE.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 30 Nov 2026.

CREATE TRIGGER trg_reservation_bu
BEFORE UPDATE ON Reservation
FOR EACH ROW
BEGIN
  CALL sp_assert_reservation_refs(
    NEW.user_id, NEW.vehicle_id, NEW.point_id, NEW.start_time, NEW.end_time
  );
END
