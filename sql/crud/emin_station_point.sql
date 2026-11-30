-- CRUD demo for ChargingStation and ChargingPoint.
-- The station and its first points are inserted in one transaction, which is
-- the Milestone 2 rule for the mandatory one-to-many relationship.
-- Owner: Muhammed Emin Adıyaman. Push this file to ABROAD on 2 Dec 2026.
-- Run: mysql -u root -p abroad < sql/crud/emin_station_point.sql

START TRANSACTION;

INSERT INTO ChargingStation (
  operator_id, name, address, city, district,
  latitude, longitude, open_time, close_time, status
) VALUES (
  1,
  'Demo İstasyon',
  'Demo Cad. No:1',
  'İstanbul',
  'Beşiktaş',
  41.100000,
  29.100000,
  '08:00:00',
  '22:00:00',
  'active'
);

SET @station_id = LAST_INSERT_ID();

INSERT INTO ChargingPoint (
  station_id, point_no, connector_type, power_kw, price_per_kwh, status
) VALUES
  (@station_id, 'Z1', 'CCS2', 50.00, 8.00, 'operational'),
  (@station_id, 'Z2', 'Type2', 22.00, 6.00, 'operational');

UPDATE ChargingPoint
SET price_per_kwh = 8.40
WHERE station_id = @station_id AND point_no = 'Z1';

SELECT s.station_id, s.name, p.point_no, p.connector_type, p.price_per_kwh
FROM ChargingStation AS s
JOIN ChargingPoint AS p ON p.station_id = s.station_id
WHERE s.station_id = @station_id
ORDER BY p.point_no;

ROLLBACK;
