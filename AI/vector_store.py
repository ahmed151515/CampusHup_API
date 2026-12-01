import os
from supabase import create_client, Client
from typing import List, Dict, Any

# Ensure supabase connection
def get_supabase_client() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY environment variables are required.")
    
    return create_client(url, key)

def insert_chunks(course_id: str, material_id: int, chunks_with_embeddings: List[Dict[str, Any]]) -> bool:
    """
    Inserts a batch of document chunks with their embeddings into Supabase pgvector.
    
    :param course_id: Course code / ID of the course
    :param material_id: ID of the material
    :param chunks_with_embeddings: List of dicts with 'file_name', 'page_number', 'chunk_text', 'embedding'
    """
    supabase = get_supabase_client()
    
    # 1. Delete existing chunks for this material to avoid duplicates on re-upload
    supabase.table("material_chunks").delete().eq("material_id", material_id).execute()
    
    # 2. Prepare payload
    payload = []
    for chunk in chunks_with_embeddings:
        payload.append({
            "course_id": course_id,
            "material_id": material_id,
            "file_name": chunk["file_name"],
            "page_number": chunk["page_number"],
            "chunk_text": chunk["chunk_text"],
            "embedding": chunk["embedding"]
        })
        
    if not payload:
        return True
        
    # 3. Batch insert
    # Supabase Python client handles list inserts via bulk operation automatically
    supabase.table("material_chunks").insert(payload).execute()
    
    return True

def search_chunks(course_id: str, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Searches for the most relevant document chunks within a specific course.
    Calls a PostgreSQL RPC function via Supabase to perform vector similarity search.
    """
    supabase = get_supabase_client()
    
    # Use RPC to call custom vector similarity search function
    response = supabase.rpc("match_material_chunks", {
        "query_embedding": query_embedding,
        "match_threshold": 0.0, # You can adjust threshold if needed
        "match_count": top_k,
        "course_id_filter": course_id
    }).execute()
    
    return response.data
