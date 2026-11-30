-- Q-04 Users whose cancellation or no-show rate is above 30 percent,
-- among users with at least 5 reservations.
-- Expected on the sample seed: Hakan Çelik, 4 bad rows out of 6.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 2 Dec 2026.

SELECT u.user_id,
       u.first_name,
       u.last_name,
       COUNT(*) AS total_reservations,
       SUM(CASE WHEN r.status IN ('cancelled', 'no_show') THEN 1 ELSE 0 END) AS bad_reservations,
       ROUND(
         SUM(CASE WHEN r.status IN ('cancelled', 'no_show') THEN 1 ELSE 0 END) / COUNT(*),
         2
       ) AS bad_rate
FROM `User` AS u
JOIN Reservation AS r ON r.user_id = u.user_id
GROUP BY u.user_id, u.first_name, u.last_name
HAVING COUNT(*) >= 5
   AND SUM(CASE WHEN r.status IN ('cancelled', 'no_show') THEN 1 ELSE 0 END) / COUNT(*) > 0.30
ORDER BY bad_rate DESC, u.user_id;
