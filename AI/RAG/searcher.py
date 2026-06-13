import os
from sentence_transformers import SentenceTransformer
from AI.vector_store import search_chunks

# Initialize the exact same local embedding model used during ingestion
embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def search_course_material(query: str, course_id: int, k: int = 3):
    """
    Searches Supabase pgvector for the top 'k' most relevant chunks 
    matching the student's question within the specific course.
    """
    try:
        # 1. Embed the search query locally
        query_embedding = embedding_model.encode(query, normalize_embeddings=True).tolist()

        
        # 2. Perform the exact similarity search via Supabase RPC
        matches = search_chunks(course_id=course_id, query_embedding=query_embedding, top_k=k)
        
        # Return format matched to what grader expects
        return matches

    except Exception as e:
        print(f"Error loading or searching vector database: {e}")
        return []

# # --- Local Verification Test ---
# if __name__ == "__main__":
#     # Let's test it using a topic explicitly found in your uploaded materials!
#     test_query = "What is replication transparency?"
#     
#     print(f"Searching for: '{test_query}'...")
#     matches = search_course_material(test_query, course_id=1, k=2)
#     
#     print("\n================ DETECTED MATCHES ================")
#     for i, match in enumerate(matches):
#         page_num = match.get("page_number")
#         score = match.get("similarity", 0.0)
#         print(f"\n🎯 Match {i+1} | (Slide Page {page_num}) | [Cosine Similarity: {score:.4f}]")
#         print(f"Content snippet: {match.get('chunk_text', '')[:250]}...")
#     print("==================================================")