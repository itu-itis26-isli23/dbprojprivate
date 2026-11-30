-- Charging station locations. Availability is not stored here.
-- Owner: Muhammed Emin Adıyaman. Push this file to ABROAD on 30 Nov 2026.
-- Hours that cross midnight are out of scope, so open_time must be before close_time.

CREATE TABLE ChargingStation (
  station_id INT NOT NULL AUTO_INCREMENT,
  operator_id INT NOT NULL,
  name VARCHAR(100) NOT NULL,
  address TEXT NOT NULL,
  city VARCHAR(50) NOT NULL,
  district VARCHAR(50) NOT NULL,
  latitude DECIMAL(9,6) NOT NULL,
  longitude DECIMAL(9,6) NOT NULL,
  open_time TIME NOT NULL DEFAULT '00:00:00',
  close_time TIME NOT NULL DEFAULT '23:59:59',
  status ENUM('active', 'maintenance', 'closed') NOT NULL DEFAULT 'active',
  PRIMARY KEY (station_id),
  CONSTRAINT uq_station_location UNIQUE (latitude, longitude),
  CONSTRAINT chk_station_latitude CHECK (latitude BETWEEN -90 AND 90),
  CONSTRAINT chk_station_longitude CHECK (longitude BETWEEN -180 AND 180),
  CONSTRAINT chk_station_hours CHECK (open_time < close_time),
  CONSTRAINT fk_station_operator FOREIGN KEY (operator_id) REFERENCES StationOperator (operator_id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX idx_station_city_district (city, district),
  INDEX idx_station_operator (operator_id),
  FULLTEXT INDEX ft_station_search (name, address)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
