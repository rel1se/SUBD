\set ON_ERROR_STOP on
SELECT botoev_5.average_grade('2026-11-01','2026-12-01') AS november,
       botoev_5.average_grade('2026-10-01','2026-11-01') AS empty_period;
SELECT * FROM botoev_5.student_results(1);
SELECT botoev_5.count_students(1) AS default_status,
       botoev_5.count_students(p_status => 'active', p_group_id => 1) AS named,
       botoev_5.count_students(1,'graduated') AS graduated;
SELECT id, full_name FROM botoev_5.group_students_sql(1);
SELECT count(*) AS differences FROM (
    (SELECT * FROM botoev_5.group_students_sql(1)
     EXCEPT ALL SELECT * FROM botoev_5.group_students_pl(1))
    UNION ALL
    (SELECT * FROM botoev_5.group_students_pl(1)
     EXCEPT ALL SELECT * FROM botoev_5.group_students_sql(1))
) d;
EXPLAIN (COSTS OFF)
SELECT * FROM botoev_5.group_students_sql(1) WHERE id=1;
EXPLAIN (COSTS OFF)
SELECT * FROM botoev_5.group_students_pl(1) WHERE id=1;
SELECT botoev_5.get_student_brief(1) AS composite;
SELECT * FROM botoev_5.get_student_brief(1);
SELECT (botoev_5.get_student_brief(1)).average_grade AS average_grade;
SELECT botoev_5.student_label(botoev_5.get_student_brief(1));
SELECT botoev_5.student_label(
    ROW(10,'Тестовый студент','ИКМО-06-25','active',4.5)
    ::botoev_5.student_brief) AS by_row;
BEGIN;
ALTER TABLE botoev_5.students ADD COLUMN pr3_note text;
SELECT * FROM botoev_5.get_student_brief(1);
ROLLBACK;
DO $$
BEGIN
    ASSERT botoev_5.average_grade('2026-11-01','2026-12-01') = 4.00;
    ASSERT botoev_5.average_grade('2026-10-01','2026-11-01') = 0;
    ASSERT botoev_5.count_students(1) = 1;
    ASSERT (botoev_5.get_student_brief(1)).average_grade = 5.00;
    BEGIN
        PERFORM botoev_5.get_student_brief(-1);
        RAISE EXCEPTION 'Ожидалась ошибка отсутствующего студента';
    EXCEPTION WHEN SQLSTATE '22023' THEN
        RAISE NOTICE 'Проверена ошибка 22023 для отсутствующего студента';
    END;
    BEGIN
        PERFORM botoev_5.average_grade('2026-12-01','2026-11-01');
        RAISE EXCEPTION 'Ожидалась ошибка периода';
    EXCEPTION WHEN SQLSTATE '22023' THEN
        RAISE NOTICE 'Проверена ошибка 22023 для обратного периода';
    END;
    RAISE NOTICE 'Все проверки функций пройдены';
END;
$$;
SELECT p.proname, l.lanname, p.provolatile, p.proretset
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='botoev_5' ORDER BY p.proname;
