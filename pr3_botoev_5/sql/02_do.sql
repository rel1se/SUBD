\set ON_ERROR_STOP on
SET client_min_messages = notice;
DO $$
DECLARE
    r record;
    v_count integer := 0;
    v_average numeric;
BEGIN
    FOR r IN
        SELECT s.id, s.full_name, round(avg(g.grade), 2) AS average_grade
        FROM botoev_5.students s
        JOIN botoev_5.grade_sheets g ON g.student_id = s.id
        WHERE g.assessed_on >= DATE '2026-11-01'
          AND g.assessed_on < DATE '2026-12-01'
        GROUP BY s.id, s.full_name
        ORDER BY s.id
    LOOP
        v_average := r.average_grade;
        v_count := v_count + 1;
        IF v_average < 4 THEN
            RAISE WARNING 'Студент %: средняя оценка %, требуется внимание',
                r.full_name, v_average;
        ELSE
            RAISE NOTICE 'Студент %: средняя оценка %',
                r.full_name, v_average;
        END IF;
    END LOOP;
    RAISE NOTICE 'Обработано студентов: %', v_count;
END;
$$;
SHOW client_min_messages;
SHOW log_min_messages;
