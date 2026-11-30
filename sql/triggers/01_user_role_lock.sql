-- Block a role change while the user still has an operator profile.
-- Owner: Tufan Kaan İsli. Push this file to ABROAD on 30 Nov 2026.

CREATE TRIGGER trg_user_role_lock
BEFORE UPDATE ON `User`
FOR EACH ROW
BEGIN
  IF NEW.role <> OLD.role AND EXISTS (
    SELECT 1 FROM StationOperator WHERE user_id = NEW.user_id
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Cannot change role while an operator profile exists';
  END IF;
END
