\set ON_ERROR_STOP on
SELECT current_user,count(*) AS visible_grades,min(teacher_id),max(teacher_id)
FROM botoev_5.grade_sheets;
DO $$ BEGIN
    ASSERT current_user='botoev_reader';
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets)=1001;
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets WHERE teacher_id<>1)=0;
    BEGIN
        UPDATE botoev_5.grade_sheets SET grade=5 WHERE student_id=1;
        RAISE EXCEPTION 'Ожидался отказ UPDATE';
    EXCEPTION WHEN insufficient_privilege THEN
        RAISE NOTICE 'Ожидаемый отказ UPDATE для reader: 42501';
    END;
END $$;
