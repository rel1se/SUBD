-- Выполнять запросы по одному в DBeaver после run.ps1.
SELECT count(*) FROM botoev_5.grade_sheets;
SELECT * FROM botoev_5.student_card('BOTOEV@EXAMPLE.ORG');
SELECT * FROM botoev_5.student_grade_report();
SELECT * FROM botoev_5.group_grade_report(1);
SELECT * FROM botoev_5.group_grade_report(1,'2026-10-01','2026-11-01');
SELECT id,full_name,status FROM botoev_5.search_students('group_id','1');
SELECT count(*) AS injected_value_matches
FROM botoev_5.search_students('email',$x$' OR true --$x$);
SELECT full_name,skills::text,'SQL'=ANY(skills) AS knows_sql,
       skills @> ARRAY['SQL','Python'] AS both_skills
FROM botoev_5.students ORDER BY id;
SELECT u.skill,array_agg(s.full_name ORDER BY s.id)::text AS students
FROM botoev_5.students s
CROSS JOIN LATERAL unnest(s.skills) AS u(skill)
GROUP BY u.skill ORDER BY u.skill;
