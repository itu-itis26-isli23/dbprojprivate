-- A station operator row can point only at a user with role operator.
-- Owner: Muhammed Eymen Aydın. Push this file to ABROAD on 30 Nov 2026.

CREATE TRIGGER trg_operator_role
BEFORE INSERT ON StationOperator
FOR EACH ROW
BEGIN
  DECLARE v_role VARCHAR(20);
  SET v_role = (SELECT role FROM `User` WHERE user_id = NEW.user_id);
  IF v_role IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Operator profile requires a user';
  END IF;
  IF v_role <> 'operator' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Operator profile requires role operator';
  END IF;
END
