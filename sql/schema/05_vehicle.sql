-- Electric vehicles registered by a user.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 30 Nov 2026.
-- plate is stored uppercase and without spaces, for example 34ABC123.

CREATE TABLE Vehicle (
  vehicle_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  plate VARCHAR(15) NOT NULL,
  make VARCHAR(50) NOT NULL,
  model VARCHAR(50) NOT NULL,
  battery_kwh DECIMAL(5,2) NOT NULL,
  connector_type VARCHAR(20) NOT NULL,
  PRIMARY KEY (vehicle_id),
  CONSTRAINT uq_vehicle_plate UNIQUE (plate),
  CONSTRAINT chk_vehicle_battery CHECK (battery_kwh > 0 AND battery_kwh <= 250),
  CONSTRAINT chk_vehicle_connector CHECK (
    connector_type IN ('Type2', 'CCS2', 'CHAdeMO', 'Type1', 'CCS1', 'GBT')
  ),
  CONSTRAINT fk_vehicle_user FOREIGN KEY (user_id) REFERENCES `User` (user_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX idx_vehicle_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
