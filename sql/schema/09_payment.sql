-- Simulated payment and invoice for one charging session.
-- Owner: Mert Arda Duran. Push this file to ABROAD on 30 Nov 2026.
-- session_id is UNIQUE. A failed payment is retried by updating this row.
-- trg_payment_bi rejects a method that belongs to a different user.

CREATE TABLE Payment (
  payment_id INT NOT NULL AUTO_INCREMENT,
  session_id INT NOT NULL,
  method_id INT NOT NULL,
  amount DECIMAL(10,2) NOT NULL,
  status ENUM('pending', 'completed', 'failed', 'refunded') NOT NULL DEFAULT 'pending',
  invoice_no VARCHAR(20) NOT NULL,
  paid_at DATETIME NULL,
  PRIMARY KEY (payment_id),
  CONSTRAINT uq_payment_session UNIQUE (session_id),
  CONSTRAINT uq_payment_invoice UNIQUE (invoice_no),
  CONSTRAINT chk_payment_amount CHECK (amount >= 0),
  CONSTRAINT chk_payment_invoice CHECK (invoice_no REGEXP '^INV-[0-9]{4}-[0-9]{6}$'),
  CONSTRAINT chk_payment_paid_at CHECK (
    status IN ('pending', 'failed') OR paid_at IS NOT NULL
  ),
  CONSTRAINT fk_payment_session FOREIGN KEY (session_id)
    REFERENCES ChargingSession (session_id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_payment_method FOREIGN KEY (method_id)
    REFERENCES PaymentMethod (method_id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX idx_payment_status_paid (status, paid_at),
  INDEX idx_payment_method (method_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
