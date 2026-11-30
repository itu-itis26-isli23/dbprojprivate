-- A user may review a station only after completing a session there.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 30 Nov 2026.

CREATE TRIGGER trg_review_bi
BEFORE INSERT ON Review
FOR EACH ROW
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM ChargingSession AS s
    JOIN Reservation AS r ON r.reservation_id = s.reservation_id
    JOIN ChargingPoint AS cp ON cp.point_id = r.point_id
    WHERE r.user_id = NEW.user_id
      AND cp.station_id = NEW.station_id
      AND s.status = 'completed'
      AND r.status = 'completed'
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A review requires a completed session at that station';
  END IF;
END
