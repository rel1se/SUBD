\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.assert_student_active(p_student integer)
RETURNS void LANGUAGE plpgsql STABLE AS $$
DECLARE v_status text;
BEGIN
    SELECT s.status INTO STRICT v_status FROM botoev_5.students s WHERE s.id=p_student;
    IF v_status<>'active' THEN
        RAISE EXCEPTION USING ERRCODE='UC001',
            MESSAGE='Нельзя выставить оценку неактивному студенту',
            DETAIL=format('Студент %s, статус %s',p_student,v_status),
            HINT='Проверьте статус студента в деканате';
    END IF;
END;
$$;
