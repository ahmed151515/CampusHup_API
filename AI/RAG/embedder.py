from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

# 1. Initialize the Ollama Embedding Model (all-minilm:33m)
# This will handle converting your text chunks into numbers
embedding_model = OllamaEmbeddings(model="all-minilm:33m")

def embedder(chunks, db_path="faiss_campus_hub_index"):
    """
    Takes a list of document chunks, embeds them using all-minilm via Ollama,
    builds a local FAISS index, and saves it to disk.
    
    :param chunks: List of Document objects from your text splitter
    :param db_path: The folder name where the FAISS index files will be saved
    :return: The initialized FAISS vector store object
    """
    print(f"Embedding {len(chunks)} chunks and building FAISS index...")
    
    # 2. Build the FAISS vector store directly from your chunks
    vector_db = FAISS.from_documents(chunks, embedding_model)
    
    # 3. Save the FAISS index locally (creates a folder with 'index.faiss' and 'index.pkl')
    # This ensures you don't have to re-embed the PDF every time you run a query!
    vector_db.save_local(db_path)
    
    print(f"FAISS Index successfully saved locally to folder: '{db_path}'")
    
    return vector_db