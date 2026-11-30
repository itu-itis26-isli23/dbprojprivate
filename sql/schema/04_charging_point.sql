-- One physical charger inside a station.
-- Owner: Muhammed Emin Adıyaman. Push this file to ABROAD on 30 Nov 2026.
-- status is the technical state. Occupancy is derived from Reservation.

CREATE TABLE ChargingPoint (
  point_id INT NOT NULL AUTO_INCREMENT,
  station_id INT NOT NULL,
  point_no VARCHAR(10) NOT NULL,
  connector_type VARCHAR(20) NOT NULL,
  power_kw DECIMAL(6,2) NOT NULL,
  price_per_kwh DECIMAL(6,2) NOT NULL,
  status ENUM('operational', 'maintenance', 'out_of_service') NOT NULL DEFAULT 'operational',
  PRIMARY KEY (point_id),
  CONSTRAINT uq_point_station_no UNIQUE (station_id, point_no),
  CONSTRAINT chk_point_connector CHECK (
    connector_type IN ('Type2', 'CCS2', 'CHAdeMO', 'Type1', 'CCS1', 'GBT')
  ),
  CONSTRAINT chk_point_power CHECK (power_kw > 0 AND power_kw <= 400),
  CONSTRAINT chk_point_price CHECK (price_per_kwh >= 0),
  CONSTRAINT fk_point_station FOREIGN KEY (station_id) REFERENCES ChargingStation (station_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX idx_point_connector_status (connector_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
