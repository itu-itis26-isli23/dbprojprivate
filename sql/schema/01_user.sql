-- Accounts for drivers, station operators, and admins.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 30 Nov 2026.
-- password_hash stores bcrypt only. balance is the simulated wallet in TRY.

CREATE TABLE `User` (
  user_id INT NOT NULL AUTO_INCREMENT,
  first_name VARCHAR(50) NOT NULL,
  last_name VARCHAR(50) NOT NULL,
  email VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  phone VARCHAR(20) NULL,
  role ENUM('user', 'operator', 'admin') NOT NULL DEFAULT 'user',
  balance DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  CONSTRAINT uq_user_email UNIQUE (email),
  CONSTRAINT chk_user_email CHECK (email LIKE '%_@_%._%'),
  CONSTRAINT chk_user_phone CHECK (phone IS NULL OR phone REGEXP '^[+]?[0-9]{10,15}$'),
  CONSTRAINT chk_user_balance CHECK (balance >= 0),
  INDEX idx_user_role_active (role, is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
