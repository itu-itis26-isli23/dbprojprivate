-- Q-01 Available points for a city, a vehicle connector, and a time slot.
-- CCS2 vehicles may use CCS2 and Type2. CCS1 vehicles may use CCS1 and Type1.
-- Expected on the sample seed for 28 Dec 2026 12:00-13:00 in İstanbul:
-- C1, then A1, A2, A3, then B1, B2. Point A2 is booked only at 10:00-11:00.
-- Owner: Muhammed Emin Adıyaman. Push this file to ABROAD on 2 Dec 2026.

SET NAMES utf8mb4 COLLATE utf8mb4_turkish_ci;
SET @city = 'İstanbul';
SET @connector = 'CCS2';
SET @slot_start = '2026-12-28 12:00:00';
SET @slot_end = '2026-12-28 13:00:00';

SELECT s.name AS station_name,
       s.city,
       p.point_no,
       p.power_kw,
       p.price_per_kwh,
       ROUND(AVG(rv.rating), 2) AS avg_rating
FROM ChargingPoint AS p
JOIN ChargingStation AS s ON s.station_id = p.station_id
LEFT JOIN Review AS rv ON rv.station_id = s.station_id
WHERE s.city = @city
  AND s.status = 'active'
  AND p.status = 'operational'
  AND (
       (@connector = 'CCS2' AND p.connector_type IN ('CCS2', 'Type2'))
    OR (@connector = 'CCS1' AND p.connector_type IN ('CCS1', 'Type1'))
    OR (@connector NOT IN ('CCS2', 'CCS1') AND p.connector_type = @connector)
  )
  AND DATE(@slot_start) = DATE(@slot_end)
  AND TIME(@slot_start) >= s.open_time
  AND TIME(@slot_end) <= s.close_time
  AND NOT EXISTS (
    SELECT 1
    FROM Reservation AS r
    WHERE r.point_id = p.point_id
      AND r.status IN ('confirmed', 'in_progress')
      AND r.start_time < @slot_end
      AND r.end_time > @slot_start
  )
GROUP BY s.station_id, s.name, s.city, p.point_id, p.point_no, p.power_kw, p.price_per_kwh
ORDER BY avg_rating IS NULL, avg_rating DESC, p.price_per_kwh ASC;
