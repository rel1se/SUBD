\set ON_ERROR_STOP on
CREATE TABLE IF NOT EXISTS departments (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS student_groups (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL UNIQUE,
  department_id integer NOT NULL REFERENCES departments
);
CREATE TABLE IF NOT EXISTS teachers (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  full_name text NOT NULL,
  department_id integer NOT NULL REFERENCES departments
);
CREATE TABLE IF NOT EXISTS disciplines (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text NOT NULL UNIQUE,
  department_id integer NOT NULL REFERENCES departments
);
CREATE TABLE IF NOT EXISTS students (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  full_name text NOT NULL,
  group_id integer NOT NULL REFERENCES student_groups,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','academic_leave','graduated'))
);
CREATE TABLE IF NOT EXISTS grade_sheets (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  student_id integer NOT NULL REFERENCES students,
  discipline_id integer NOT NULL REFERENCES disciplines,
  teacher_id integer NOT NULL REFERENCES teachers,
  assessed_at date NOT NULL,
  grade smallint NOT NULL CHECK (grade BETWEEN 2 AND 5)
);
CREATE TABLE IF NOT EXISTS timetable (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  group_id integer NOT NULL REFERENCES student_groups,
  discipline_id integer NOT NULL REFERENCES disciplines,
  teacher_id integer NOT NULL REFERENCES teachers,
  starts_at timestamp NOT NULL,
  room text NOT NULL,
  UNIQUE (group_id, starts_at),
  UNIQUE (teacher_id, starts_at)
);
INSERT INTO departments(name) VALUES ('Инструментальное и прикладное программное обеспечение') ON CONFLICT DO NOTHING;
INSERT INTO student_groups(name,department_id) VALUES ('ИКМО-06-25',1) ON CONFLICT DO NOTHING;
INSERT INTO teachers(full_name,department_id)
SELECT 'Маличенко С. В.',1 WHERE NOT EXISTS (SELECT FROM teachers);
INSERT INTO disciplines(name,department_id)
VALUES ('Системы управления реляционными и нереляционными базами данных',1) ON CONFLICT DO NOTHING;
INSERT INTO students(full_name,group_id)
SELECT 'Ботоев В. П.',1 WHERE NOT EXISTS (SELECT FROM students);
INSERT INTO students(full_name,group_id)
SELECT 'Студент '||i,1 FROM generate_series(2,30) i WHERE NOT EXISTS (SELECT FROM students WHERE id=2);
INSERT INTO grade_sheets(student_id,discipline_id,teacher_id,assessed_at,grade)
SELECT 1+(i-1)%30,1,1,DATE '2026-09-01'+(i%60),2+(i%4)
FROM generate_series(1,20000) i WHERE NOT EXISTS (SELECT FROM grade_sheets);
INSERT INTO timetable(group_id,discipline_id,teacher_id,starts_at,room)
VALUES (1,1,1,'2026-11-28 10:40','А-301') ON CONFLICT DO NOTHING;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
ANALYZE;
SELECT 'departments' AS relation,count(*) FROM departments
UNION ALL SELECT 'student_groups',count(*) FROM student_groups
UNION ALL SELECT 'teachers',count(*) FROM teachers
UNION ALL SELECT 'disciplines',count(*) FROM disciplines
UNION ALL SELECT 'students',count(*) FROM students
UNION ALL SELECT 'grade_sheets',count(*) FROM grade_sheets
UNION ALL SELECT 'timetable',count(*) FROM timetable;
