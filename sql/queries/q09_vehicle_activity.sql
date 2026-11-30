-- Q-09 Charging activity per vehicle for one user.
-- Vehicles with no completed session still appear, with zero energy and spend.
-- Try @user_id = 12 to see that case. The default is Elif Yılmaz, who has two cars.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 2 Dec 2026.

SET @user_id = 6;

SELECT v.vehicle_id,
       v.plate,
       v.make,
       v.model,
       COALESCE(SUM(cs.energy_kwh), 0) AS total_kwh,
       COALESCE(SUM(CASE WHEN p.status = 'completed' THEN p.amount END), 0) AS total_spend_try,
       ROUND(AVG(TIMESTAMPDIFF(MINUTE, cs.start_time, cs.end_time)), 0) AS avg_minutes
FROM Vehicle AS v
LEFT JOIN Reservation AS r ON r.vehicle_id = v.vehicle_id
LEFT JOIN ChargingSession AS cs
  ON cs.reservation_id = r.reservation_id AND cs.status = 'completed'
LEFT JOIN Payment AS p ON p.session_id = cs.session_id
WHERE v.user_id = @user_id
GROUP BY v.vehicle_id, v.plate, v.make, v.model
ORDER BY v.vehicle_id;
