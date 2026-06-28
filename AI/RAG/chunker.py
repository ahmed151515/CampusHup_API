import os
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import io
from pypdf import PdfReader
from langchain_core.documents import Document

def chunker(directory_path):
    """
    Scans a directory path, automatically loads all PDF files found inside,
    and splits them into clean semantic chunks with source tracking.
    """
    # 1. Structural Guardrail: Make sure the folder path actually exists
    if not os.path.exists(directory_path):
        print(f"❌ Error: The directory '{directory_path}' does not exist.")
        return []

    print(f"📁 Scanning directory: '{directory_path}' for academic PDFs...")

    # 2. Configure the Directory Loader
    # glob="**/*.pdf" searches for any PDF files inside this folder or subfolders
    # loader_cls=PyPDFLoader tells it to use your preferred PDF reader for each file found
    loader = DirectoryLoader(
        directory_path,
        glob="**/*.pdf",
        loader_cls=PyPDFLoader # type: ignore
    )

    # 3. Load all documents at once
    documents = loader.load()
    
    if not documents:
        print(f"⚠️ Warning: No PDF files were found inside '{directory_path}'.")
        return []
        
    print(f"📚 Successfully loaded {len(documents)} pages across the directory.")

    # 4. Split all documents into chunks (Your exact size parameters)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)
    print(f"✂️ Created a total of {len(chunks)} chunks across all course materials.")
    
    return chunks

# # --- Local Verification Test ---
# if __name__ == "__main__":
#     # Create a mock folder path to test (e.g., a folder named 'course_files' containing your PDFs)
#     test_dir = "./materials"
    
#     # Quick fallback for your local test if you haven't made a folder yet:
#     if not os.path.exists(test_dir):
#         os.makedirs(test_dir)
#         print(f"Created a dummy folder at '{test_dir}'. Put your PDFs there to test!")
        
#     all_chunks = chunker(test_dir)

def chunker_from_bytes(pdf_bytes: bytes, source_name: str = "document.pdf") -> list:
    """
    Parse a PDF from raw bytes, split into semantic chunks with source tracking.
    Accepts bytes so the pipeline works with any storage backend (local or S3).
    Drop-in replacement for chunker() when a filesystem path is not available.
    """
    reader = PdfReader(io.BytesIO(pdf_bytes))
    raw_docs = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"source": source_name, "page": i},
        )
        for i, page in enumerate(reader.pages)
        if page.extract_text()
    ]

    if not raw_docs:
        return []

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    return splitter.split_documents(raw_docs)