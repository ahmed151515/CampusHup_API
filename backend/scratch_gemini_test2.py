import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

try:
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001", 
        google_api_key=os.getenv("GEMINI_API_KEY"),
        client_options={"output_dimensionality": 768}
    )
    vector = embedding_model.embed_query("test")
    print(f"Gemini dimension: {len(vector)}")
except Exception as e:
    print(f"Error 1: {e}")

try:
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001", 
        google_api_key=os.getenv("GEMINI_API_KEY"),
        output_dimensionality=768
    )
    vector = embedding_model.embed_query("test")
    print(f"Gemini dimension 2: {len(vector)}")
except Exception as e:
    print(f"Error 2: {e}")
