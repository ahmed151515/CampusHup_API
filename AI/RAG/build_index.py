import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path so direct execution works without ImportErrors
if __name__ == "__main__":
    project_root = str(Path(__file__).resolve().parent.parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

from AI.RAG.chunker import chunker, chunker_from_bytes
from AI.RAG.embedder import embedder
from AI.vector_store import insert_chunks


class IndexingError(Exception):
    """Raised when the AI indexing pipeline fails for a known, recoverable reason."""


def build_course_index(document_path: str, course_id: int, material_id: int):
    """
    Unified pipeline function for the Campus Hub backend.
    Automatically parses a PDF file, splits it into safe semantic chunks,
    generates vector embeddings using Gemini, and saves them to Supabase pgvector.

    :param document_path: Absolute or relative path to the professor's lecture PDF.
    :param course_id: The ID of the course this material belongs to.
    :param material_id: The ID of the material.
    :return: Dict containing execution status metrics or error message.
    """
    print(f"\n🚀 Starting Campus Hub Index Builder Pipeline...")
    print(f"📄 Target File: {document_path}")

    # 1. Structural Guardrail: Make sure the professor's file actually exists
    if not os.path.exists(document_path):
        error_msg = f"Ingestion Error: The file '{document_path}' could not be located."
        print(f"❌ {error_msg}")
        raise IndexingError(error_msg)

    try:
        # 2. Execute Phase 1: Clean parsing & semantic character chunking
        print("--------------------------------------------------")
        print("Executing Chunker Phase...")
        document_chunks = chunker(document_path)
        print(f"✓ Successfully extracted {len(document_chunks)} chunks.")

        # 3. Execute Phase 2: Vector Generation via Gemini
        print("--------------------------------------------------")
        print("Executing Embedder Phase...")
        chunks_with_embeddings = embedder(document_chunks)
        print(f"✓ Embeddings generated successfully.")

        # 4. Execute Phase 3: Insert into Supabase (handles old chunks cleanup)
        print("--------------------------------------------------")
        print("Executing Vector Store Insertion Phase...")
        insert_chunks(
            course_id=course_id,
            material_id=material_id,
            chunks_with_embeddings=chunks_with_embeddings,
        )
        print(f"✓ Inserted chunks into Supabase pgvector successfully.")
        print("--------------------------------------------------")

        # 5. Return unified data block to backend team
        return {
            "status": "success",
            "message": "Course index successfully initialized in Supabase",
            "total_chunks_processed": len(document_chunks),
        }

    except Exception as e:
        error_msg = f"Pipeline execution failed due to system error: {str(e)}"
        print(f"❌ {error_msg}")
        raise IndexingError(error_msg)


def build_course_index_from_bytes(pdf_bytes: bytes, file_name: str, course_id: int, material_id: int):
    """
    Unified pipeline function for the Campus Hub backend.
    Accepts raw PDF bytes directly to support cloud storage (like S3).
    Automatically parses a PDF file, splits it into safe semantic chunks,
    generates vector embeddings using Gemini, and saves them to Supabase pgvector.

    :param pdf_bytes: The raw bytes of the PDF file.
    :param file_name: The name of the file (used for source tracking).
    :param course_id: The ID of the course this material belongs to.
    :param material_id: The ID of the material.
    :return: Dict containing execution status metrics or error message.
    """
    print(f"\n🚀 Starting Campus Hub Index Builder Pipeline (Bytes Mode)...")
    print(f"📄 Target File: {file_name}")

    try:
        # 2. Execute Phase 1: Clean parsing & semantic character chunking
        print("--------------------------------------------------")
        print("Executing Chunker Phase...")
        document_chunks = chunker_from_bytes(pdf_bytes, source_name=file_name)
        print(f"✓ Successfully extracted {len(document_chunks)} chunks.")

        # 3. Execute Phase 2: Vector Generation via Gemini
        print("--------------------------------------------------")
        print("Executing Embedder Phase...")
        chunks_with_embeddings = embedder(document_chunks)
        print(f"✓ Embeddings generated successfully.")

        # 4. Execute Phase 3: Insert into Supabase (handles old chunks cleanup)
        print("--------------------------------------------------")
        print("Executing Vector Store Insertion Phase...")
        insert_chunks(
            course_id=course_id,
            material_id=material_id,
            chunks_with_embeddings=chunks_with_embeddings,
        )
        print(f"✓ Inserted chunks into Supabase pgvector successfully.")
        print("--------------------------------------------------")

        # 5. Return unified data block to backend team
        return {
            "status": "success",
            "message": "Course index successfully initialized in Supabase",
            "total_chunks_processed": len(document_chunks),
        }

    except Exception as e:
        error_msg = f"Pipeline execution failed due to system error: {str(e)}"
        print(f"❌ {error_msg}")
        raise IndexingError(error_msg)


# --- Local Verification Test ---
if __name__ == "__main__":
    # Simulate a backend team executing an upload hook
    upload_sample = "C:\\Users\\ahmed\\Desktop\\chi\\Distributed"

    pipeline_result = build_course_index(upload_sample, course_id=1, material_id=10)

    print("\n================ PIPELINE RETURN METRICS ================")
    print(pipeline_result)
    print("=========================================================")
