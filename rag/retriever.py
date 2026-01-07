import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import chromadb
from google import genai

load_dotenv()

class RAGWithGemini:
    def __init__(self):
        # Embedding model
        self.embed_model = SentenceTransformer("all-MiniLM-L6-v2")

        # Vector DB
        self.client = chromadb.PersistentClient(path="data/vector_store")
        self.collection = self.client.get_or_create_collection(
            name="food_delivery_docs"
        )

        # Gemini setup
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY missing in .env")

        self.client_gemini = genai.Client(api_key=api_key)

        # ✅ SUPPORTED MODEL
        self.model = "gemini-flash-lite-latest"

    def retrieve(self, query, top_k=3):
        embedding = self.embed_model.encode([query])[0]

        results = self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=top_k
        )

        return results["documents"][0] if results["documents"] else []

    def generate_answer(self, query, context_chunks):
        context_text = "\n\n".join(context_chunks)

        prompt = f"""
You are a food delivery process explainer bot.

Use ONLY the context below to answer.

Context:
{context_text}

Question:
{query}

If the answer is not found, say:
"Not present in the document."
"""

        response = self.client_gemini.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text

