import os
import sys

# Fix relative import issues when running as a standalone script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from AI.RAG.chunker import chunker
from AI.RAG.embedder import embedder

# Mock IDs for testing
TEST_COURSE_ID = 999
TEST_MATERIAL_ID = 9999

test_dir = "./materials"

print("1. Running Chunker...")
chunks = chunker(test_dir)
print(f"-> Extracted {len(chunks)} chunks.")

if chunks:
    print("\n2. Running Embedder (Gemini)...")
    chunks_with_embeddings = embedder(chunks)
    print(f"-> Generated embeddings for {len(chunks_with_embeddings)} chunks.")
    
    # We won't insert them into Supabase here to avoid polluting the DB,
    # but you could import `insert_chunks` from AI.vector_store if you wanted to test insertion directly.
    print("\nTest completed successfully! (Did not insert into Supabase)")
else:
    print("No chunks found. Make sure there are PDFs in the materials directory.")