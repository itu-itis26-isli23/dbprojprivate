-- Company profile for a user whose role is operator. One profile per user.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 30 Nov 2026.
-- The role = 'operator' rule is enforced by trg_operator_role.

CREATE TABLE StationOperator (
  operator_id INT NOT NULL AUTO_INCREMENT,
  user_id INT NOT NULL,
  company_name VARCHAR(100) NOT NULL,
  tax_no VARCHAR(11) NOT NULL,
  contact_phone VARCHAR(20) NOT NULL,
  PRIMARY KEY (operator_id),
  CONSTRAINT uq_operator_user UNIQUE (user_id),
  CONSTRAINT uq_operator_tax UNIQUE (tax_no),
  CONSTRAINT chk_operator_tax CHECK (tax_no REGEXP '^[0-9]{10,11}$'),
  CONSTRAINT chk_operator_phone CHECK (contact_phone REGEXP '^[+]?[0-9]{10,15}$'),
  CONSTRAINT fk_operator_user FOREIGN KEY (user_id) REFERENCES `User` (user_id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
