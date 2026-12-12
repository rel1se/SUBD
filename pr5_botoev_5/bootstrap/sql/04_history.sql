\set ON_ERROR_STOP on
INSERT INTO botoev_5.grade_sheets
    (student_id,discipline_id,teacher_id,assessed_on,grade)
SELECT s.id,s.id,s.id,DATE '2023-09-01'+d,
       2+(d % (s.id+1))
FROM botoev_5.students s CROSS JOIN generate_series(1,1000) AS d
WHERE s.id BETWEEN 1 AND 3
ON CONFLICT (student_id,discipline_id,assessed_on) DO NOTHING;
ANALYZE botoev_5.grade_sheets;
SELECT count(*) AS assessments, min(assessed_on),max(assessed_on)
FROM botoev_5.grade_sheets;
