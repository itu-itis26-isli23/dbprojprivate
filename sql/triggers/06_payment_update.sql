-- Re-check method ownership when a payment row changes.
-- Owner: Mert Arda Duran. Push this file to ABROAD on 30 Nov 2026.

CREATE TRIGGER trg_payment_bu
BEFORE UPDATE ON Payment
FOR EACH ROW
BEGIN
  CALL sp_assert_payment_owner(NEW.session_id, NEW.method_id);
END
