\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.exception_details_demo()
RETURNS TABLE(test_name text,caught_by text,error_code text,message text,detail text,hint text)
LANGUAGE plpgsql AS $$
DECLARE v_before bigint;
BEGIN
    SELECT count(*) INTO v_before FROM botoev_5.call_log;
    BEGIN
        PERFORM botoev_5.student_card('missing');
    EXCEPTION WHEN no_data_found THEN
        test_name:='Нет студента'; caught_by:='WHEN no_data_found';
        GET STACKED DIAGNOSTICS
            error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT,
            detail=PG_EXCEPTION_DETAIL,hint=PG_EXCEPTION_HINT;
        RETURN NEXT;
    END;
    BEGIN
        PERFORM botoev_5.student_card('');
    EXCEPTION WHEN too_many_rows THEN
        test_name:='Несколько студентов'; caught_by:='WHEN too_many_rows';
        GET STACKED DIAGNOSTICS
            error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT,
            detail=PG_EXCEPTION_DETAIL,hint=PG_EXCEPTION_HINT;
        RETURN NEXT;
    END;
    BEGIN
        UPDATE botoev_5.students SET status='academic_leave' WHERE id=1;
        INSERT INTO botoev_5.grade_sheets
            (student_id,discipline_id,teacher_id,assessed_on,grade)
        VALUES(1,1,1,'2026-12-15',4);
    EXCEPTION WHEN SQLSTATE 'UC001' THEN
        test_name:='Студент неактивен'; caught_by:='WHEN SQLSTATE UC001';
        GET STACKED DIAGNOSTICS
            error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT,
            detail=PG_EXCEPTION_DETAIL,hint=PG_EXCEPTION_HINT;
        RETURN NEXT;
    END;
    ASSERT (SELECT count(*) FROM botoev_5.call_log)=v_before;
    ASSERT (SELECT status FROM botoev_5.students WHERE id=1)='active';
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets)=3003;
END;
$$;
SELECT test_name,caught_by,error_code,message
FROM botoev_5.exception_details_demo();
SELECT test_name,detail,hint FROM botoev_5.exception_details_demo();
SELECT status FROM botoev_5.students WHERE id=1;
SELECT count(*) AS grades_after_errors FROM botoev_5.grade_sheets;
