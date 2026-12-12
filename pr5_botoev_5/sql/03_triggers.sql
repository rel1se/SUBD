\set ON_ERROR_STOP on
SET default_tablespace=university_ts;
CREATE TABLE IF NOT EXISTS botoev_5.grade_history (
    history_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    operation text NOT NULL CHECK(operation IN ('INSERT','UPDATE','DELETE')),
    grade_sheet_id bigint NOT NULL,
    old_row jsonb,new_row jsonb,
    changed_by name NOT NULL DEFAULT session_user,
    changed_at timestamptz NOT NULL DEFAULT now()
);
CREATE OR REPLACE FUNCTION botoev_5.grades_before()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    PERFORM botoev_5.assert_student_active(NEW.student_id);
    RETURN NEW;
END;
$$;
CREATE OR REPLACE TRIGGER grades_before
BEFORE INSERT OR UPDATE ON botoev_5.grade_sheets
FOR EACH ROW EXECUTE FUNCTION botoev_5.grades_before();

CREATE OR REPLACE FUNCTION botoev_5.grades_after()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER
SET search_path=pg_catalog,botoev_5 AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        INSERT INTO botoev_5.grade_history(operation,grade_sheet_id,new_row)
        VALUES(TG_OP,NEW.id,to_jsonb(NEW));
    ELSIF TG_OP='UPDATE' THEN
        INSERT INTO botoev_5.grade_history(operation,grade_sheet_id,old_row,new_row)
        VALUES(TG_OP,NEW.id,to_jsonb(OLD),to_jsonb(NEW));
    ELSE
        INSERT INTO botoev_5.grade_history(operation,grade_sheet_id,old_row)
        VALUES(TG_OP,OLD.id,to_jsonb(OLD));
    END IF;
    RETURN NULL;
END;
$$;
REVOKE ALL ON FUNCTION botoev_5.grades_after() FROM PUBLIC;
CREATE OR REPLACE TRIGGER grades_after
AFTER INSERT OR UPDATE OR DELETE ON botoev_5.grade_sheets
FOR EACH ROW EXECUTE FUNCTION botoev_5.grades_after();
