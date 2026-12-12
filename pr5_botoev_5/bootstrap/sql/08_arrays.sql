\set ON_ERROR_STOP on
ALTER TABLE botoev_5.students ADD COLUMN IF NOT EXISTS skills text[]
    NOT NULL DEFAULT '{}' CHECK (skills <@ ARRAY['SQL','Python','MongoDB']);
UPDATE botoev_5.students SET skills=CASE id
    WHEN 1 THEN ARRAY['SQL','Python']
    WHEN 2 THEN ARRAY['SQL','MongoDB']
    WHEN 3 THEN ARRAY['Python','MongoDB'] END
WHERE id BETWEEN 1 AND 3;
CREATE INDEX IF NOT EXISTS students_skills_gin
ON botoev_5.students USING gin(skills);
SELECT full_name,skills FROM botoev_5.students ORDER BY id;
SELECT s.full_name,u.skill FROM botoev_5.students s
CROSS JOIN LATERAL unnest(s.skills) AS u(skill) ORDER BY s.id,u.skill;
SELECT u.skill,array_agg(s.full_name ORDER BY s.id) AS students
FROM botoev_5.students s CROSS JOIN LATERAL unnest(s.skills) AS u(skill)
GROUP BY u.skill ORDER BY u.skill;
SELECT full_name FROM botoev_5.students WHERE 'SQL'=ANY(skills) ORDER BY id;
SELECT full_name FROM botoev_5.students
WHERE skills @> ARRAY['SQL','Python'] ORDER BY id;
