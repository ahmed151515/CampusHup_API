-- 1. Alter the embedding column to support 384 dimensions (all-MiniLM-L6-v2 standard)
-- NOTE: This will drop existing data in the embedding column. You will need to re-index all materials.
ALTER TABLE material_chunks 
ALTER COLUMN embedding TYPE vector(384);

-- 2. Create the Vector Similarity Search RPC Function
-- This function allows Supabase to securely perform similarity search and filter by course_id
CREATE OR REPLACE FUNCTION match_material_chunks (
  query_embedding vector(384),
  match_threshold float,
  match_count int,
  course_id_filter int
)
RETURNS TABLE (
  id bigint,
  course_id int,
  material_id int,
  file_name text,
  page_number int,
  chunk_text text,
  similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
  RETURN QUERY
  SELECT
    mc.id,
    mc.course_id,
    mc.material_id,
    mc.file_name,
    mc.page_number,
    mc.chunk_text,
    1 - (mc.embedding <=> query_embedding) AS similarity
  FROM material_chunks mc
  WHERE mc.course_id = course_id_filter
    -- Note: <=> is the cosine distance operator in pgvector. 
    -- 1 - cosine_distance = cosine_similarity.
    AND 1 - (mc.embedding <=> query_embedding) > match_threshold
  ORDER BY mc.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
