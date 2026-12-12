\set ON_ERROR_STOP on
GRANT CONNECT ON DATABASE botoev_5 TO botoev_reader,botoev_editor;
GRANT USAGE ON SCHEMA botoev_5 TO botoev_reader,botoev_editor;
GRANT SELECT ON botoev_5.students,botoev_5.teacher_access,
    botoev_5.grade_sheets TO botoev_reader,botoev_editor;
GRANT INSERT,UPDATE ON botoev_5.grade_sheets TO botoev_editor;
GRANT USAGE ON SEQUENCE botoev_5.grade_sheets_id_seq TO botoev_editor;
SELECT rolname,rolcanlogin FROM pg_roles
WHERE rolname IN ('botoev_reader','botoev_editor') ORDER BY rolname;
SELECT grantee,table_name,string_agg(privilege_type,', ' ORDER BY privilege_type) AS rights
FROM information_schema.role_table_grants
WHERE grantee IN ('botoev_reader','botoev_editor')
AND table_schema='botoev_5' AND table_name='grade_sheets'
GROUP BY grantee,table_name ORDER BY grantee;
SELECT policyname,roles,cmd FROM pg_policies
WHERE schemaname='botoev_5' AND tablename='grade_sheets';
