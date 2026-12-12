\set ON_ERROR_STOP on
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT FROM pg_type t JOIN pg_namespace n ON n.oid = t.typnamespace
        WHERE n.nspname = 'botoev_5' AND t.typname = 'student_brief'
    ) THEN
        CREATE TYPE botoev_5.student_brief AS (
            student_id integer, full_name text, group_name varchar(20),
            status text, average_grade numeric
        );
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION botoev_5.get_student_brief(p_student_id integer)
RETURNS botoev_5.student_brief LANGUAGE plpgsql STABLE STRICT AS $$
DECLARE
    v_student botoev_5.students%ROWTYPE;
    v_group botoev_5.student_groups.name%TYPE;
    v_status botoev_5.students.status%TYPE;
    v_average numeric;
    v_result botoev_5.student_brief;
BEGIN
    SELECT s.* INTO v_student FROM botoev_5.students s
    WHERE s.id = p_student_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Студент % не найден', p_student_id
            USING ERRCODE = '22023';
    END IF;
    SELECT g.name INTO v_group FROM botoev_5.student_groups g
    WHERE g.id = v_student.group_id;
    v_status := v_student.status;
    SELECT coalesce(round(avg(g.grade), 2), 0) INTO v_average
    FROM botoev_5.grade_sheets g WHERE g.student_id = v_student.id;
    v_result := ROW(v_student.id, v_student.full_name, v_group,
                    v_status, v_average)::botoev_5.student_brief;
    RETURN v_result;
END;
$$;

CREATE OR REPLACE FUNCTION botoev_5.student_label(p botoev_5.student_brief)
RETURNS text LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
    RETURN format('%s | %s | средняя оценка %s',
                  p.full_name, p.group_name, p.average_grade);
END;
$$;
