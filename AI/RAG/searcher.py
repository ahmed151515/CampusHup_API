from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

# Initialize the exact same embedding model used during ingestion
embedding_model = OllamaEmbeddings(model="all-minilm:33m")

def search_course_material(query: str, k: int = 3, db_path="faiss_campus_hub_index"):
    """
    Loads the local FAISS IndexFlatL2 store and searches for the top 'k' 
    most relevant chunks matching the student's question.
    """
    try:
        # 1. Load the index from your local folder
        # (allow_dangerous_deserialization is required to load local pickle/FAISS files safely)
        vector_db = FAISS.load_local(
            db_path, 
            embedding_model, 
            allow_dangerous_deserialization=True
        )
        
        # 2. Perform the exact similarity search
        # similarity_search_with_score returns a tuple: (Document, L2_Distance_Score)
        # Note: With L2 distance, a LOWER score means the text is CLOSER/more similar!
        results_with_scores = vector_db.similarity_search_with_score(query, k=k)
        
        return results_with_scores

    except Exception as e:
        print(f"Error loading or searching vector database: {e}")
        return []

# # --- Local Verification Test ---
# if __name__ == "__main__":
#     # Let's test it using a topic explicitly found in your uploaded index.pkl file!
#     test_query = "What is replication transparency?"
#     # test_query = "What is a distributed system?"
    
#     print(f"Searching for: '{test_query}'...")
#     matches = search_course_material(test_query, k=2)
    
#     print("\n================ DETECTED MATCHES ================")
#     for i, (doc, score) in enumerate(matches):
#         page_num = doc.metadata.get("page", 0) + 1  # 0-indexed to 1-indexed for humans
#         print(f"\n🎯 Match {i+1} | (Slide Page {page_num}) | [L2 Distance Score: {score:.4f}]")
#         print(f"Content snippet: {doc.page_content[:250]}...")
#     print("==================================================")