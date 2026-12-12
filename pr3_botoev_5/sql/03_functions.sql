\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.average_grade(p_from date, p_to date)
RETURNS numeric LANGUAGE plpgsql STABLE STRICT AS $$
DECLARE
    v_average numeric;
BEGIN
    IF p_from >= p_to THEN
        RAISE EXCEPTION 'Начало периода должно быть раньше конца'
            USING ERRCODE = '22023';
    END IF;
    SELECT coalesce(round(avg(g.grade), 2), 0) INTO v_average
    FROM botoev_5.grade_sheets g
    WHERE g.assessed_on >= p_from AND g.assessed_on < p_to;
    RETURN v_average;
END;
$$;

CREATE OR REPLACE FUNCTION botoev_5.student_results(p_group_id integer)
RETURNS TABLE(student_id integer, full_name text, average_grade numeric)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    RETURN QUERY
    SELECT s.id, s.full_name, coalesce(round(avg(g.grade), 2), 0)
    FROM botoev_5.students s
    LEFT JOIN botoev_5.grade_sheets g ON g.student_id = s.id
    WHERE s.group_id = p_group_id
    GROUP BY s.id, s.full_name
    ORDER BY s.id;
END;
$$;

CREATE OR REPLACE FUNCTION botoev_5.count_students(
    p_group_id integer, p_status text DEFAULT 'active')
RETURNS bigint LANGUAGE plpgsql STABLE AS $$
DECLARE
    v_count bigint;
BEGIN
    SELECT count(*) INTO v_count FROM botoev_5.students s
    WHERE s.group_id = p_group_id AND s.status = p_status;
    RETURN v_count;
END;
$$;

CREATE OR REPLACE FUNCTION botoev_5.group_students_sql(p_group_id integer)
RETURNS SETOF botoev_5.students LANGUAGE sql STABLE AS $$
    SELECT s.* FROM botoev_5.students s
    WHERE s.group_id = p_group_id ORDER BY s.id;
$$;

CREATE OR REPLACE FUNCTION botoev_5.group_students_pl(p_group_id integer)
RETURNS SETOF botoev_5.students LANGUAGE plpgsql STABLE AS $$
BEGIN
    RETURN QUERY SELECT s.* FROM botoev_5.students s
    WHERE s.group_id = p_group_id ORDER BY s.id;
END;
$$;
