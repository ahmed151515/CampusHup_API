import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

# We need to see if GoogleGenerativeAIEmbeddings accepts output_dimensionality
# According to some docs, we can pass kwargs or it might not be directly supported in LangChain yet.
# Let's try passing it to kwargs or check if there is an explicit parameter.
# The user asked to force output_dimensionality = 768.
# Maybe we can just pass it directly.
try:
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004", # Let's try this model name first
        google_api_key=os.getenv("GEMINI_API_KEY"),
        client_options={"output_dimensionality": 768}
    )
    vector = embedding_model.embed_query("test")
    print(f"Gemini dimension: {len(vector)}")
except Exception as e:
    print(f"Error: {e}")
