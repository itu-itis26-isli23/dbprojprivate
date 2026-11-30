-- Q-03 Top 3 clock hours per station by reservation count.
-- Confirmed, in-progress, and completed bookings are counted. Cancelled and
-- no-show rows are not. RANK keeps ties.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 2 Dec 2026.

WITH hourly AS (
  SELECT s.station_id,
         s.name AS station_name,
         HOUR(r.start_time) AS hour_of_day,
         COUNT(*) AS reservation_count
  FROM Reservation AS r
  JOIN ChargingPoint AS p ON p.point_id = r.point_id
  JOIN ChargingStation AS s ON s.station_id = p.station_id
  WHERE r.status IN ('confirmed', 'in_progress', 'completed')
  GROUP BY s.station_id, s.name, HOUR(r.start_time)
),
ranked AS (
  SELECT station_id,
         station_name,
         hour_of_day,
         reservation_count,
         RANK() OVER (
           PARTITION BY station_id
           ORDER BY reservation_count DESC, hour_of_day
         ) AS hour_rank
  FROM hourly
)
SELECT station_id, station_name, hour_of_day, reservation_count, hour_rank
FROM ranked
WHERE hour_rank <= 3
ORDER BY station_id, hour_rank, hour_of_day;
