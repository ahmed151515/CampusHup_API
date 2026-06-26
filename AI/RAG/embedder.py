import os

_embedding_model = None

def get_embedding_model():
    """
    Lazy-loads the SentenceTransformer model to avoid importing/loading weights 
    at module import time (which slows down Django startup and management commands).
    """
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        # all-MiniLM-L6-v2 is fast, free, produces 384d vectors, and has no API rate limits.
        # The model weights will be automatically downloaded and cached by huggingface_hub.
        _embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _embedding_model

# Eagerly load model on import if in production
if os.getenv("ENV") == "prod":
    get_embedding_model()

def embedder(chunks):
    """
    Takes a list of document chunks, embeds them using all-MiniLM-L6-v2 locally,
    and returns a list of dictionaries with text and embeddings.
    
    :param chunks: List of Document objects from your text splitter
    :return: List of dicts containing 'chunk_text', 'file_name', 'page_number', and 'embedding'
    """
    print(f"Generating local embeddings for {len(chunks)} chunks using all-MiniLM-L6-v2...")
    
    # 2. Extract texts to embed
    texts = [chunk.page_content for chunk in chunks]
    
    # 3. Embed the texts locally (sentence-transformers batches automatically)
    print("   -> Encoding vectors locally...")
    model = get_embedding_model()
    embeddings = model.encode(texts, normalize_embeddings=True).tolist()
            
    # 4. Map back to source documents
    chunks_with_embeddings = []
    for chunk, emb in zip(chunks, embeddings):
        raw_source = chunk.metadata.get("source", "Unknown_Document")
        file_name = os.path.basename(raw_source)
        # Standardize 0-indexed slide numbers to 1-indexed
        page_num = chunk.metadata.get("page", 0) + 1
        
        chunks_with_embeddings.append({
            "file_name": file_name,
            "page_number": page_num,
            "chunk_text": chunk.page_content,
            "embedding": emb
        })
        
    print("✓ Successfully generated MiniLM embeddings.")
    
    return chunks_with_embeddings