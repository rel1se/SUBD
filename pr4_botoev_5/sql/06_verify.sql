\set ON_ERROR_STOP on
SELECT * FROM botoev_5.student_card('BOTOEV@EXAMPLE.ORG');
DO $$
DECLARE v_before bigint; v_after bigint;
BEGIN
    SELECT count(*) INTO v_before FROM botoev_5.call_log;
    BEGIN
        PERFORM botoev_5.student_card('missing@example.org');
        RAISE EXCEPTION 'Ожидалось NO_DATA_FOUND';
    EXCEPTION WHEN NO_DATA_FOUND THEN
        RAISE NOTICE 'Ожидаемая ошибка P0002: студент не найден';
    END;
    SELECT count(*) INTO v_after FROM botoev_5.call_log;
    ASSERT v_after=v_before,'Неудачный вызов не должен остаться в журнале';
    RAISE NOTICE 'Запись неудачного вызова отменена';
END;
$$;
SELECT log_id,func_name,args FROM botoev_5.call_log ORDER BY log_id DESC LIMIT 3;
SELECT * FROM botoev_5.student_grade_report();
WITH actual AS (SELECT * FROM botoev_5.student_grade_report()),
expected AS (
    SELECT s.id,s.full_name,count(*),sum(g.grade)::bigint,round(avg(g.grade),2)
    FROM botoev_5.students s JOIN botoev_5.grade_sheets g ON g.student_id=s.id
    GROUP BY s.id,s.full_name
), differences AS (
    (SELECT * FROM actual EXCEPT ALL SELECT * FROM expected)
    UNION ALL (SELECT * FROM expected EXCEPT ALL SELECT * FROM actual)
)
SELECT count(*) AS cursor_differences FROM differences;
SELECT * FROM botoev_5.group_grade_report(1);
SELECT * FROM botoev_5.group_grade_report(1,'2026-10-01','2026-11-01');
SELECT id,full_name,status FROM botoev_5.search_students('group_id','1');
SELECT count(*) AS injected_value_matches
FROM botoev_5.search_students('email',$x$' OR true --$x$);
DO $$
DECLARE v_count bigint;
BEGIN
    SELECT sum(assessments) INTO v_count FROM botoev_5.student_grade_report();
    ASSERT v_count=(SELECT count(*) FROM botoev_5.grade_sheets);
    ASSERT (SELECT count(*) FROM botoev_5.student_grade_report())=3;
    ASSERT (SELECT average_grade FROM botoev_5.group_grade_report(1))=5;
    ASSERT (SELECT count(*) FROM botoev_5.search_students('email',$x$' OR true --$x$))=0;
    BEGIN
        PERFORM botoev_5.search_students('email OR true --','x');
        RAISE EXCEPTION 'Ожидался отказ по имени столбца';
    EXCEPTION WHEN SQLSTATE '22023' THEN
        RAISE NOTICE 'Опасное имя столбца отклонено: 22023';
    END;
    ASSERT (SELECT count(*) FROM botoev_5.students WHERE 'SQL'=ANY(skills))=2;
    RAISE NOTICE 'Все проверки ПР4 PostgreSQL пройдены';
END;
$$;
