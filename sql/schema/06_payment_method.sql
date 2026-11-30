-- Saved payment methods. Only a masked reference is stored, never a full card number.
-- Owner: Mert Arda Duran. Push this file to ABROAD on 30 Nov 2026.
-- At most one default method per user is applied in the CRUD transaction.
-- MySQL error 1442 forbids a trigger on this table from updating its other rows.

CREATE TABLE PaymentMethod (
  method_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  type VARCHAR(20) NOT NULL,
  label VARCHAR(50) NOT NULL,
  masked_ref VARCHAR(25) NOT NULL,
  is_default BOOLEAN NOT NULL DEFAULT FALSE,
  PRIMARY KEY (method_id),
  CONSTRAINT uq_method_user_ref UNIQUE (user_id, type, masked_ref),
  CONSTRAINT chk_method_type CHECK (type IN ('credit_card', 'debit_card', 'wallet')),
  CONSTRAINT fk_method_user FOREIGN KEY (user_id) REFERENCES `User` (user_id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
