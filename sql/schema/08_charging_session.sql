-- The charging session that starts from one reservation. reservation_id is
-- UNIQUE, so the relationship is one-to-one.
-- Owner: Tuna Yıldız. Push this file to ABROAD on 30 Nov 2026.
-- cost is the snapshot energy_kwh * price_per_kwh taken when the session ends.

CREATE TABLE ChargingSession (
  session_id INT NOT NULL AUTO_INCREMENT,
  reservation_id INT NOT NULL,
  start_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  end_time DATETIME NULL,
  energy_kwh DECIMAL(7,3) NOT NULL DEFAULT 0.000,
  cost DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  status ENUM('active', 'completed', 'interrupted') NOT NULL DEFAULT 'active',
  PRIMARY KEY (session_id),
  CONSTRAINT uq_session_reservation UNIQUE (reservation_id),
  CONSTRAINT chk_session_energy CHECK (energy_kwh >= 0),
  CONSTRAINT chk_session_cost CHECK (cost >= 0),
  CONSTRAINT chk_session_time CHECK (end_time IS NULL OR end_time > start_time),
  CONSTRAINT chk_session_end CHECK (
    (status = 'active' AND end_time IS NULL)
    OR (status <> 'active' AND end_time IS NOT NULL)
  ),
  CONSTRAINT fk_session_reservation FOREIGN KEY (reservation_id)
    REFERENCES Reservation (reservation_id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX idx_session_start (start_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
