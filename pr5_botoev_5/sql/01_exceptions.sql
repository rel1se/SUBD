\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.student_card(
    p_email text, OUT full_name text, OUT group_name text,
    OUT assessments bigint, OUT average_grade numeric,
    OUT last_assessed date, OUT has_excellent boolean)
LANGUAGE plpgsql VOLATILE AS $$
DECLARE
    v botoev_5.students%ROWTYPE;
    v_list text;
BEGIN
    PERFORM botoev_5.log_call('student_card',p_email);
    SELECT s.* INTO STRICT v FROM botoev_5.students s
    WHERE starts_with(s.email,lower(p_email));
    full_name:=v.full_name;
    SELECT g.name INTO group_name FROM botoev_5.student_groups g
    WHERE g.id=v.group_id;
    SELECT count(*),round(avg(g.grade),2),max(g.assessed_on)
    INTO assessments,average_grade,last_assessed
    FROM botoev_5.grade_sheets g WHERE g.student_id=v.id;
    PERFORM 1 FROM botoev_5.grade_sheets g
    WHERE g.student_id=v.id AND g.grade=5;
    has_excellent:=FOUND;
EXCEPTION
    WHEN no_data_found THEN
        RAISE EXCEPTION USING ERRCODE='P0002',
            MESSAGE=format('Студент с началом e-mail "%s" не найден',p_email),
            HINT='Проверьте адрес или введите только его начало';
    WHEN too_many_rows THEN
        SELECT string_agg(s.email,', ' ORDER BY s.id) INTO v_list
        FROM botoev_5.students s WHERE starts_with(s.email,lower(p_email));
        RAISE EXCEPTION USING ERRCODE='P0003',
            MESSAGE='Под запрос подходит несколько студентов',
            DETAIL='Найдены: '||v_list,HINT='Введите адрес точнее';
END;
$$;
