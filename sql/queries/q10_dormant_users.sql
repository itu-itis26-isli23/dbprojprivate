-- Q-10 Active registered users with no reservation in the last 90 days.
-- Expected through 22 Dec 2026: Derya Uçar (no bookings) and Cem Aslan (July only).
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 2 Dec 2026.

SET time_zone = '+03:00';

SELECT u.user_id, u.first_name, u.last_name, u.email, u.created_at
FROM `User` AS u
WHERE u.role = 'user'
  AND u.is_active = TRUE
  AND NOT EXISTS (
    SELECT 1
    FROM Reservation AS r
    WHERE r.user_id = u.user_id
      AND r.start_time >= NOW() - INTERVAL 90 DAY
  )
ORDER BY u.created_at, u.user_id;
