\set ON_ERROR_STOP on
CREATE OR REPLACE FUNCTION botoev_5.search_students(
    p_column text,p_value text,p_order text DEFAULT 'id')
RETURNS SETOF botoev_5.students LANGUAGE plpgsql STABLE AS $$
DECLARE
    v_sql text;
    v_allowed text[]:=ARRAY['id','full_name','email','status','group_id'];
BEGIN
    IF p_column IS NULL OR p_order IS NULL
       OR NOT p_column=ANY(v_allowed) OR NOT p_order=ANY(v_allowed) THEN
        RAISE EXCEPTION 'Недопустимое имя столбца' USING ERRCODE='22023';
    END IF;
    v_sql:=format('SELECT * FROM botoev_5.students WHERE %I::text=$1 ORDER BY %I',
                  p_column,p_order);
    RAISE NOTICE '% [значение: %]',v_sql,quote_literal(p_value);
    RETURN QUERY EXECUTE v_sql USING p_value;
END;
$$;
