\set VERBOSITY verbose
SET search_path=botoev_5;
SELECT c.relname,c.relkind,t.spcname,c.reloptions FROM pg_class c
JOIN pg_namespace n ON n.oid=c.relnamespace
JOIN pg_tablespace t ON t.oid=c.reltablespace
WHERE n.nspname='botoev_5' AND c.relkind IN ('r','i') ORDER BY c.relkind,c.relname;
SELECT pg_tablespace_location(oid) FROM pg_tablespace WHERE spcname='university_ts';
SELECT pg_relation_filepath('botoev_5.students');
SELECT conname,contype FROM pg_constraint WHERE conrelid='botoev_5.student_cards'::regclass;
SELECT s.full_name,g.name,c.card_number FROM students s JOIN student_groups g ON g.id=s.group_id JOIN student_cards c ON c.student_id=s.id ORDER BY s.id;
BEGIN;
INSERT INTO students(full_name,email,group_id) VALUES ('Test','botoev@example.org',1);
ROLLBACK;
BEGIN;
INSERT INTO students(full_name,email,group_id) VALUES ('Test','valid@example.org',999);
ROLLBACK;
BEGIN;
UPDATE students SET status='wrong' WHERE id=1;
ROLLBACK;
BEGIN;
INSERT INTO student_cards VALUES(1,'OTHER','2025-09-01','2029-08-31');
ROLLBACK;
