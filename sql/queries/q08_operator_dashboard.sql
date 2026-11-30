-- Q-08 Per-station summary for one operator.
-- Sessions and reviews are aggregated before the join so the totals are not
-- multiplied by each other.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 2 Dec 2026.
-- Change @operator_id to 2 or 3 to show the other companies.

SET @operator_id = 1;

SELECT s.station_id,
       s.name AS station_name,
       COALESCE(sess.session_count, 0) AS session_count,
       COALESCE(sess.total_kwh, 0) AS total_kwh,
       rev.avg_rating
FROM StationOperator AS so
JOIN ChargingStation AS s ON s.operator_id = so.operator_id
LEFT JOIN (
  SELECT cp.station_id,
         COUNT(*) AS session_count,
         SUM(cs.energy_kwh) AS total_kwh
  FROM ChargingSession AS cs
  JOIN Reservation AS r ON r.reservation_id = cs.reservation_id
  JOIN ChargingPoint AS cp ON cp.point_id = r.point_id
  WHERE cs.status = 'completed'
  GROUP BY cp.station_id
) AS sess ON sess.station_id = s.station_id
LEFT JOIN (
  SELECT station_id,
         ROUND(AVG(rating), 2) AS avg_rating
  FROM Review
  GROUP BY station_id
) AS rev ON rev.station_id = s.station_id
WHERE so.operator_id = @operator_id
ORDER BY s.station_id;
