\set ON_ERROR_STOP on
DO $$ BEGIN
    IF NOT EXISTS(SELECT FROM pg_roles WHERE rolname='botoev_reader') THEN
        CREATE ROLE botoev_reader LOGIN PASSWORD 'pr5_reader_password';
    END IF;
    IF NOT EXISTS(SELECT FROM pg_roles WHERE rolname='botoev_editor') THEN
        CREATE ROLE botoev_editor LOGIN PASSWORD 'pr5_editor_password';
    END IF;
END $$;
SET default_tablespace=university_ts;
CREATE TABLE IF NOT EXISTS botoev_5.teacher_access (
    role_name name PRIMARY KEY,
    teacher_id integer NOT NULL REFERENCES botoev_5.teachers(id)
);
INSERT INTO botoev_5.teacher_access VALUES('botoev_reader',1),('botoev_editor',2)
ON CONFLICT(role_name) DO UPDATE SET teacher_id=excluded.teacher_id;
GRANT CONNECT ON DATABASE botoev_5 TO botoev_reader,botoev_editor;
GRANT USAGE ON SCHEMA botoev_5 TO botoev_reader,botoev_editor;
GRANT SELECT ON botoev_5.students,botoev_5.teacher_access,
    botoev_5.grade_sheets TO botoev_reader,botoev_editor;
GRANT INSERT,UPDATE ON botoev_5.grade_sheets TO botoev_editor;
GRANT USAGE ON SEQUENCE botoev_5.grade_sheets_id_seq TO botoev_editor;
ALTER TABLE botoev_5.grade_sheets ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS reader_grades ON botoev_5.grade_sheets;
CREATE POLICY reader_grades ON botoev_5.grade_sheets FOR SELECT TO botoev_reader
USING(teacher_id=(SELECT a.teacher_id FROM botoev_5.teacher_access a WHERE a.role_name=current_user));
DROP POLICY IF EXISTS editor_grades ON botoev_5.grade_sheets;
CREATE POLICY editor_grades ON botoev_5.grade_sheets FOR ALL TO botoev_editor
USING(teacher_id=(SELECT a.teacher_id FROM botoev_5.teacher_access a WHERE a.role_name=current_user))
WITH CHECK(teacher_id=(SELECT a.teacher_id FROM botoev_5.teacher_access a WHERE a.role_name=current_user));
