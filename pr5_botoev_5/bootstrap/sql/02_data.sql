\set ON_ERROR_STOP on
SET search_path=botoev_5;
INSERT INTO departments(code,name) VALUES ('IIPPO','ИиППО'),('MATH','Математика'),('LANG','Иностранные языки') ON CONFLICT DO NOTHING;
INSERT INTO student_groups(name,department_id) SELECT CASE WHEN id=1 THEN 'ИКМО-06-25' ELSE 'ИКМО-0'||id||'-25' END,id FROM departments ON CONFLICT DO NOTHING;
UPDATE student_groups SET name='ИКМО-06-25' WHERE id=1;
INSERT INTO teachers(full_name,department_id) SELECT name||' — преподаватель',id FROM departments WHERE NOT EXISTS(SELECT FROM teachers);
INSERT INTO disciplines(code,name,credits) VALUES ('DB','Базы данных',5.0),('MATH','Математика',4.5),('ENG','Английский язык',3.0) ON CONFLICT DO NOTHING;
INSERT INTO students(full_name,email,group_id) VALUES ('Ботоев В. П.','botoev@example.org',1),('Иванов И. И.','ivanov@example.org',2),('Петров П. П.','petrov@example.org',3) ON CONFLICT DO NOTHING;
INSERT INTO student_cards SELECT id,'CARD-2025-'||id,'2025-09-01','2029-08-31' FROM students ON CONFLICT DO NOTHING;
INSERT INTO curriculum VALUES (1,1,3),(1,2,3),(2,1,3),(2,2,3),(3,3,3) ON CONFLICT DO NOTHING;
INSERT INTO grade_sheets(student_id,discipline_id,teacher_id,assessed_on,grade) SELECT id,id,id,'2026-11-28',5 FROM students ON CONFLICT DO NOTHING;
INSERT INTO timetable(group_id,discipline_id,teacher_id,starts_at,room) SELECT id,id,id,'2026-11-28 10:40+03','А-'||(300+id) FROM student_groups ON CONFLICT DO NOTHING;
SELECT 'departments' AS relation,count(*) FROM departments
UNION ALL SELECT 'student_groups',count(*) FROM student_groups
UNION ALL SELECT 'teachers',count(*) FROM teachers
UNION ALL SELECT 'disciplines',count(*) FROM disciplines
UNION ALL SELECT 'students',count(*) FROM students
UNION ALL SELECT 'student_cards',count(*) FROM student_cards
UNION ALL SELECT 'curriculum',count(*) FROM curriculum
UNION ALL SELECT 'grade_sheets',count(*) FROM grade_sheets
UNION ALL SELECT 'timetable',count(*) FROM timetable;
