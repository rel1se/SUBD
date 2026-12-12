\set ON_ERROR_STOP on
SET search_path = botoev_5;
UPDATE grade_sheets SET grade = 6 - student_id
WHERE student_id BETWEEN 1 AND 3 AND assessed_on = DATE '2026-11-28';
SELECT student_id, assessed_on, grade FROM grade_sheets ORDER BY student_id;
