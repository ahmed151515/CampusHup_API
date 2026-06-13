import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004", 
    google_api_key=os.getenv("GEMINI_API_KEY")
)

vector = embedding_model.embed_query("test")
print(f"Gemini dimension: {len(vector)}")
