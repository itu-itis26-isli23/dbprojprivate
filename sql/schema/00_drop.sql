-- Wipe ABROAD tables so init_db.py can be run again on a local MySQL 8 server.
-- Child tables go first. FOREIGN_KEY_CHECKS covers any order mistake.
-- Owner: Tufan Kaan İsli. Push with the loader on 1 Dec 2026.

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS Review;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS ChargingSession;
DROP TABLE IF EXISTS Reservation;
DROP TABLE IF EXISTS PaymentMethod;
DROP TABLE IF EXISTS Vehicle;
DROP TABLE IF EXISTS ChargingPoint;
DROP TABLE IF EXISTS ChargingStation;
DROP TABLE IF EXISTS StationOperator;
DROP TABLE IF EXISTS `User`;

SET FOREIGN_KEY_CHECKS = 1;
