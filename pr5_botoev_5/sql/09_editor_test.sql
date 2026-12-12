\set ON_ERROR_STOP on
SELECT current_user,count(*) AS visible_grades,min(teacher_id),max(teacher_id)
FROM botoev_5.grade_sheets;
BEGIN;
UPDATE botoev_5.grade_sheets SET grade=5
WHERE student_id=2 AND assessed_on='2026-11-28' RETURNING student_id,teacher_id,grade;
UPDATE botoev_5.grade_sheets SET grade=5
WHERE student_id=1 AND assessed_on='2026-11-28';
DO $$ BEGIN
    ASSERT current_user='botoev_editor';
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets)=1001;
    ASSERT (SELECT count(*) FROM botoev_5.grade_sheets WHERE teacher_id<>2)=0;
    BEGIN
        INSERT INTO botoev_5.grade_sheets(student_id,discipline_id,teacher_id,assessed_on,grade)
        VALUES(1,1,1,'2026-12-16',4);
        RAISE EXCEPTION 'Ожидался отказ RLS';
    EXCEPTION WHEN insufficient_privilege THEN
        RAISE NOTICE 'Ожидаемый отказ INSERT чужой строки RLS: 42501';
    END;
END $$;
ROLLBACK;
