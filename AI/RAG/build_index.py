import os
from .chunker import chunker
from .embedder import embedder

def build_course_index(document_path: str, db_output_name: str = "faiss_campus_hub_index"):
    """
    Unified pipeline function for the Campus Hub backend.
    Automatically parses a PDF file, splits it into safe semantic chunks, 
    generates vector embeddings, and saves the FAISS index cleanly to disk.
    
    :param document_path: Absolute or relative path to the professor's lecture PDF.
    :param db_output_name: The target folder name where the vector files should save.
    :return: Dict containing execution status metrics or error message.
    """
    print(f"\n🚀 Starting Campus Hub Index Builder Pipeline...")
    print(f"📄 Target File: {document_path}")
    
    # 1. Structural Guardrail: Make sure the professor's file actually exists
    if not os.path.exists(document_path):
        error_msg = f"Ingestion Error: The file '{document_path}' could not be located."
        print(f"❌ {error_msg}")
        return {"status": "error", "message": error_msg}
        
    try:
        # 2. Execute Phase 1: Clean parsing & semantic character chunking
        print("--------------------------------------------------")
        print("Executing Chunker Phase...")
        document_chunks = chunker(document_path)
        print(f"✓ Successfully extracted {len(document_chunks)} chunks.")
        
        # 3. Execute Phase 2: Math Vector Generation & Storage
        print("--------------------------------------------------")
        print("Executing Embedder Phase...")
        vector_store = embedder(document_chunks, db_path=db_output_name)
        print(f"✓ FAISS exact-matching index built successfully.")
        print("--------------------------------------------------")
        
        # 4. Return unified data block to backend team
        return {
            "status": "success",
            "message": f"Course index successfully initialized at '{db_output_name}'",
            "total_chunks_processed": len(document_chunks),
            "database_directory": db_output_name
        }
        
    except Exception as e:
        error_msg = f"Pipeline execution failed due to system error: {str(e)}"
        print(f"❌ {error_msg}")
        return {"status": "error", "message": error_msg}

# # --- Local Verification Test ---
# if __name__ == "__main__":
#     # Simulate a backend team executing an upload hook
#     upload_sample = "Chapter-3-1.pdf"
    
#     pipeline_result = build_course_index(upload_sample)
    
#     print("\n================ PIPELINE RETURN METRICS ================")
#     print(pipeline_result)
#     print("=========================================================")