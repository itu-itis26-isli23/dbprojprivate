-- Cross-table rules for a reservation. Called by the reservation triggers.
-- Overlap is intentionally absent: this procedure is called from a trigger,
-- and MySQL error 1442 forbids reading Reservation there.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 30 Nov 2026.

CREATE PROCEDURE sp_assert_reservation_refs(
  IN p_user_id INT,
  IN p_vehicle_id INT,
  IN p_point_id INT,
  IN p_start DATETIME,
  IN p_end DATETIME
)
BEGIN
  DECLARE v_owner INT;
  DECLARE v_vehicle_connector VARCHAR(20);
  DECLARE v_point_connector VARCHAR(20);
  DECLARE v_point_status VARCHAR(20);
  DECLARE v_station_status VARCHAR(20);
  DECLARE v_open TIME;
  DECLARE v_close TIME;

  SET v_owner = (SELECT user_id FROM Vehicle WHERE vehicle_id = p_vehicle_id);
  SET v_vehicle_connector = (
    SELECT connector_type FROM Vehicle WHERE vehicle_id = p_vehicle_id
  );
  SET v_point_connector = (
    SELECT connector_type FROM ChargingPoint WHERE point_id = p_point_id
  );
  SET v_point_status = (SELECT status FROM ChargingPoint WHERE point_id = p_point_id);
  SET v_station_status = (
    SELECT cs.status
    FROM ChargingPoint AS cp
    JOIN ChargingStation AS cs ON cs.station_id = cp.station_id
    WHERE cp.point_id = p_point_id
  );
  SET v_open = (
    SELECT cs.open_time
    FROM ChargingPoint AS cp
    JOIN ChargingStation AS cs ON cs.station_id = cp.station_id
    WHERE cp.point_id = p_point_id
  );
  SET v_close = (
    SELECT cs.close_time
    FROM ChargingPoint AS cp
    JOIN ChargingStation AS cs ON cs.station_id = cp.station_id
    WHERE cp.point_id = p_point_id
  );

  IF v_owner IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Vehicle does not exist';
  END IF;
  IF v_owner <> p_user_id THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Vehicle does not belong to the reserving user';
  END IF;
  IF v_point_connector IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Charging point does not exist';
  END IF;
  IF v_point_status <> 'operational' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Charging point is not operational';
  END IF;
  IF v_station_status <> 'active' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Station is not active';
  END IF;
  IF NOT (
       (v_vehicle_connector = 'CCS2' AND v_point_connector IN ('CCS2', 'Type2'))
    OR (v_vehicle_connector = 'CCS1' AND v_point_connector IN ('CCS1', 'Type1'))
    OR (v_vehicle_connector = v_point_connector)
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Connector is not compatible';
  END IF;
  IF DATE(p_start) <> DATE(p_end)
     OR TIME(p_start) < v_open
     OR TIME(p_end) > v_close THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Reservation is outside station hours';
  END IF;
END
