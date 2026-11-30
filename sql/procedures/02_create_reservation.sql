-- Insert one confirmed reservation after locking the charger and rejecting
-- an overlapping confirmed or in_progress booking. The caller owns the
-- transaction. The INSERT then runs trg_reservation_bi for the other rules.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 30 Nov 2026.

CREATE PROCEDURE sp_create_reservation(
  IN p_user_id INT,
  IN p_vehicle_id INT,
  IN p_point_id INT,
  IN p_start DATETIME,
  IN p_end DATETIME
)
BEGIN
  DECLARE v_overlap INT DEFAULT 0;
  DECLARE v_locked INT DEFAULT NULL;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_locked = NULL;

  SELECT point_id
  INTO v_locked
  FROM ChargingPoint
  WHERE point_id = p_point_id
  FOR UPDATE;

  IF v_locked IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Charging point does not exist';
  END IF;

  SELECT COUNT(*)
  INTO v_overlap
  FROM Reservation
  WHERE point_id = p_point_id
    AND status IN ('confirmed', 'in_progress')
    AND start_time < p_end
    AND end_time > p_start;

  IF v_overlap > 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Overlapping active reservation';
  END IF;

  INSERT INTO Reservation (user_id, vehicle_id, point_id, start_time, end_time, status)
  VALUES (p_user_id, p_vehicle_id, p_point_id, p_start, p_end, 'confirmed');
END
