-- One review per user and station. This table resolves the many-to-many
-- link between User and ChargingStation.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 30 Nov 2026.
-- trg_review_bi allows the insert only after a completed session at that station.

CREATE TABLE Review (
  review_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  station_id INT NOT NULL,
  rating TINYINT UNSIGNED NOT NULL,
  comment TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (review_id),
  CONSTRAINT uq_review_user_station UNIQUE (user_id, station_id),
  CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
  CONSTRAINT fk_review_user FOREIGN KEY (user_id) REFERENCES `User` (user_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_review_station FOREIGN KEY (station_id)
    REFERENCES ChargingStation (station_id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX idx_review_station (station_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
