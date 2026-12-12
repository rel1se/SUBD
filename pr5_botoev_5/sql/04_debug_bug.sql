\set ON_ERROR_STOP on
SET client_min_messages=notice;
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
        assessments:=1;
        RAISE NOTICE 'student=%, initial_count=%',student_id,assessments;
        total_points:=0;
        WHILE FOUND AND r.id=student_id LOOP
            assessments:=assessments+1;
            total_points:=total_points+r.grade;
            FETCH cur INTO r;
        END LOOP;
        RAISE NOTICE 'student=%, final_count=%, sum=%',student_id,assessments,total_points;
        average_grade:=round(total_points::numeric/assessments,2);
        RETURN NEXT;
    END LOOP;
    CLOSE cur;
END;
$$;
SELECT * FROM botoev_5.student_grade_report();
SELECT r.student_id,r.assessments AS cursor_count,
 (SELECT count(*) FROM botoev_5.grade_sheets g WHERE g.student_id=r.student_id) AS actual_count,
 r.assessments-(SELECT count(*) FROM botoev_5.grade_sheets g WHERE g.student_id=r.student_id) AS difference
FROM botoev_5.student_grade_report() r;
SET client_min_messages=notice;
