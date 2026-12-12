\set ON_ERROR_STOP on
CREATE SCHEMA IF NOT EXISTS botoev_5;
SET search_path = botoev_5;
SET default_tablespace = university_ts;
CREATE TABLE IF NOT EXISTS departments (
 id smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 code varchar(12) NOT NULL UNIQUE, name text NOT NULL CHECK (btrim(name) <> '')
);
CREATE TABLE IF NOT EXISTS student_groups (
 id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 name varchar(20) NOT NULL UNIQUE,
 department_id smallint NOT NULL REFERENCES departments
);
CREATE TABLE IF NOT EXISTS teachers (
 id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 full_name text NOT NULL CHECK (btrim(full_name) <> ''),
 department_id smallint NOT NULL REFERENCES departments
);
CREATE TABLE IF NOT EXISTS disciplines (
 id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 code varchar(12) NOT NULL UNIQUE, name text NOT NULL,
 credits numeric(4,1) NOT NULL CHECK (credits > 0 AND credits <= 60)
);
CREATE TABLE IF NOT EXISTS students (
 id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 full_name text NOT NULL CHECK (btrim(full_name) <> ''),
 email varchar(254) NOT NULL UNIQUE CHECK (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
 group_id integer NOT NULL REFERENCES student_groups,
 status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','academic_leave','graduated')),
 status_changed_at timestamptz NOT NULL DEFAULT now()
) WITH (fillfactor=70);
CREATE TABLE IF NOT EXISTS student_cards (
 student_id integer PRIMARY KEY REFERENCES students,
 card_number varchar(20) NOT NULL UNIQUE,
 issued_on date NOT NULL, expires_on date NOT NULL CHECK (expires_on > issued_on)
);
CREATE TABLE IF NOT EXISTS curriculum (
 group_id integer REFERENCES student_groups,
 discipline_id integer REFERENCES disciplines,
 semester smallint NOT NULL CHECK (semester BETWEEN 1 AND 12),
 PRIMARY KEY (group_id,discipline_id)
);
CREATE TABLE IF NOT EXISTS grade_sheets (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 student_id integer NOT NULL REFERENCES students,
 discipline_id integer NOT NULL REFERENCES disciplines,
 teacher_id integer NOT NULL REFERENCES teachers,
 assessed_on date NOT NULL DEFAULT CURRENT_DATE,
 grade smallint NOT NULL CHECK (grade BETWEEN 2 AND 5),
 UNIQUE (student_id,discipline_id,assessed_on)
);
CREATE TABLE IF NOT EXISTS timetable (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 group_id integer NOT NULL REFERENCES student_groups,
 discipline_id integer NOT NULL REFERENCES disciplines,
 teacher_id integer NOT NULL REFERENCES teachers,
 starts_at timestamptz NOT NULL,
 room varchar(20) NOT NULL,
 UNIQUE (group_id,starts_at), UNIQUE (teacher_id,starts_at)
);
