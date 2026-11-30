-- Station list executed by the Flask /stations route.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 2 Dec 2026.
-- The two placeholders are the same city filter. NULL skips the city predicate.

SELECT s.station_id, s.name, s.city, s.district, s.status,
       COUNT(p.point_id) AS point_count
FROM ChargingStation AS s
LEFT JOIN ChargingPoint AS p ON p.station_id = s.station_id
WHERE s.status = 'active'
  AND (%s IS NULL OR s.city = %s)
GROUP BY s.station_id, s.name, s.city, s.district, s.status
ORDER BY s.city, s.name
