\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.student_grade_report()
RETURNS TABLE(student_id integer,full_name text,assessments bigint,
              total_points bigint,average_grade numeric)
LANGUAGE plpgsql STABLE AS $$
DECLARE
    cur CURSOR FOR
        SELECT s.id,s.full_name AS name,g.grade
        FROM botoev_5.grade_sheets g
        JOIN botoev_5.students s ON s.id=g.student_id
        ORDER BY s.id,g.assessed_on,g.id;
    r record;
BEGIN
    OPEN cur;
    FETCH cur INTO r;
    WHILE FOUND LOOP
        student_id:=r.id;
        full_name:=r.name;
        assessments:=0;
        total_points:=0;
        WHILE FOUND AND r.id=student_id LOOP
            assessments:=assessments+1;
            total_points:=total_points+r.grade;
            FETCH cur INTO r;
        END LOOP;
        average_grade:=round(total_points::numeric/assessments,2);
        RETURN NEXT;
    END LOOP;
    CLOSE cur;
END;
$$;
CREATE OR REPLACE FUNCTION botoev_5.group_grade_report(
    p_group integer,p_from date DEFAULT DATE '2026-11-01',
    p_to date DEFAULT DATE '2026-12-01')
RETURNS TABLE(full_name text,assessments bigint,average_grade numeric)
LANGUAGE plpgsql STABLE AS $$
DECLARE
    cur_students CURSOR(c_group integer) FOR
        SELECT s.id,s.full_name AS name FROM botoev_5.students s
        WHERE s.group_id=c_group ORDER BY s.id;
BEGIN
    IF p_from>=p_to THEN
        RAISE EXCEPTION 'Некорректный период' USING ERRCODE='22023';
    END IF;
    FOR r IN cur_students(p_group) LOOP
        full_name:=r.name;
        SELECT count(*),coalesce(round(avg(g.grade),2),0)
        INTO assessments,average_grade
        FROM botoev_5.grade_sheets g
        WHERE g.student_id=r.id AND g.assessed_on>=p_from
          AND g.assessed_on<p_to;
        RETURN NEXT;
    END LOOP;
END;
$$;
