\set ON_ERROR_STOP on
SELECT * FROM botoev_5.student_card('BOTOEV');
CREATE OR REPLACE FUNCTION botoev_5.exception_demo()
RETURNS TABLE(test_name text,error_code text,message text)
LANGUAGE plpgsql AS $$
DECLARE v_before bigint; v_after bigint;
BEGIN
    SELECT count(*) INTO v_before FROM botoev_5.call_log;
    BEGIN
        PERFORM botoev_5.student_card('missing');
        RAISE EXCEPTION 'Ожидалось P0002';
    EXCEPTION WHEN no_data_found THEN
        test_name:='Missing student';
        GET STACKED DIAGNOSTICS error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT;
        RETURN NEXT;
    END;
    BEGIN
        PERFORM botoev_5.student_card('');
        RAISE EXCEPTION 'Ожидалось P0003';
    EXCEPTION WHEN too_many_rows THEN
        test_name:='Several students';
        GET STACKED DIAGNOSTICS error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT;
        RETURN NEXT;
    END;
    SELECT count(*) INTO v_after FROM botoev_5.call_log;
    ASSERT v_before=v_after,'Неудачные вызовы должны откатываться';
    BEGIN
        UPDATE botoev_5.students SET status='academic_leave' WHERE id=1;
        INSERT INTO botoev_5.grade_sheets(student_id,discipline_id,teacher_id,assessed_on,grade)
        VALUES(1,1,1,'2026-12-15',4);
        RAISE EXCEPTION 'Ожидалось UC001';
    EXCEPTION WHEN SQLSTATE 'UC001' THEN
        test_name:='Student on leave';
        GET STACKED DIAGNOSTICS error_code=RETURNED_SQLSTATE,message=MESSAGE_TEXT;
        RETURN NEXT;
    END;
    ASSERT (SELECT status FROM botoev_5.students WHERE id=1)='active';
END;
$$;
SELECT * FROM botoev_5.exception_demo();
DO $$ DECLARE v_id bigint; v_history bigint;
BEGIN
    SELECT count(*) INTO v_history FROM botoev_5.grade_history;
    INSERT INTO botoev_5.grade_sheets(student_id,discipline_id,teacher_id,assessed_on,grade)
    VALUES(1,1,1,'2026-12-15',4) RETURNING id INTO v_id;
    UPDATE botoev_5.grade_sheets SET grade=5 WHERE id=v_id;
    DELETE FROM botoev_5.grade_sheets WHERE id=v_id;
    ASSERT (SELECT count(*) FROM botoev_5.grade_history)=v_history+3;
    ASSERT (SELECT count(*) FROM botoev_5.grade_history WHERE grade_sheet_id=v_id)=3;
END $$;
SELECT history_id,operation,old_row->>'grade' AS old_grade,
       new_row->>'grade' AS new_grade,changed_by
FROM (SELECT * FROM botoev_5.grade_history ORDER BY history_id DESC LIMIT 3) h
ORDER BY history_id;
DO $$ BEGIN
    ASSERT (SELECT sum(assessments) FROM botoev_5.student_grade_report())=3003;
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets)=3003;
    RAISE NOTICE 'Все проверки PostgreSQL ПР5 пройдены';
END $$;
