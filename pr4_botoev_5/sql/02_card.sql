\set ON_ERROR_STOP on
SET default_tablespace=university_ts;
CREATE TABLE IF NOT EXISTS botoev_5.call_log (
    log_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    func_name text NOT NULL, args text,
    called_by text NOT NULL DEFAULT current_user,
    called_at timestamptz NOT NULL DEFAULT now()
);
CREATE OR REPLACE FUNCTION botoev_5.log_call(p_func text,p_args text)
RETURNS bigint LANGUAGE sql VOLATILE AS $$
    INSERT INTO botoev_5.call_log(func_name,args)
    VALUES(p_func,p_args) RETURNING log_id;
$$;
CREATE OR REPLACE FUNCTION botoev_5.student_card(
    p_email text, OUT full_name text, OUT group_name text,
    OUT assessments bigint, OUT average_grade numeric,
    OUT last_assessed date, OUT has_excellent boolean)
LANGUAGE plpgsql VOLATILE AS $$
DECLARE
    v botoev_5.students%ROWTYPE;
BEGIN
    PERFORM botoev_5.log_call('student_card',p_email);
    SELECT s.* INTO STRICT v FROM botoev_5.students s
    WHERE s.email=lower(p_email);
    full_name:=v.full_name;
    SELECT g.name INTO group_name FROM botoev_5.student_groups g
    WHERE g.id=v.group_id;
    SELECT count(*),round(avg(g.grade),2),max(g.assessed_on)
    INTO assessments,average_grade,last_assessed
    FROM botoev_5.grade_sheets g WHERE g.student_id=v.id;
    PERFORM 1 FROM botoev_5.grade_sheets g
    WHERE g.student_id=v.id AND g.grade=5;
    has_excellent:=FOUND;
END;
$$;
