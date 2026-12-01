
import os
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from google import genai
from google.genai.errors import ServerError


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

DB_PATH = PROJECT_ROOT / "data" / "vector_store"

COLLECTION_NAME = "food_delivery_docs"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"


# Gemini models in priority order.
# Fallback models are attempted if a server error occurs.

GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite"
]


# --------------------------------------------------
# RAG ENGINE
# --------------------------------------------------

class RAGWithGemini:

    def __init__(self):

        print("Initializing RAG engine...")

        # Load embedding model
        print("Loading Sentence Transformer...")

        self.embed_model = SentenceTransformer(
            EMBEDDING_MODEL
        )

        # Initialize ChromaDB
        print("Connecting to ChromaDB...")

        self.client = chromadb.PersistentClient(
            path=str(DB_PATH)
        )

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME
        )

        # Check knowledge base
        if self.collection.count() == 0:

            raise ValueError(
                "Knowledge base is empty. "
                "Run: python rag/vector_store.py"
            )

        # Load Gemini API key
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:

            raise ValueError(
                "GEMINI_API_KEY missing. "
                "Check your .env file."
            )

        # Initialize Gemini client
        self.client_gemini = genai.Client(
            api_key=api_key
        )

        self.model = GEMINI_MODELS[0]

        print("RAG engine initialized successfully!")
        print("ChromaDB collection:", COLLECTION_NAME)
        print("Stored vectors:", self.collection.count())


    # --------------------------------------------------
    # RETRIEVAL
    # --------------------------------------------------

    def retrieve(self, query, top_k=3):

        if not query or not query.strip():
            return []

        # Convert question into embedding
        embedding = self.embed_model.encode([query])[0]

        # Avoid requesting more results than available
        available_count = self.collection.count()

        result_count = min(top_k, available_count)

        if result_count == 0:
            return []

        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=result_count
        )

        documents = results.get("documents", [])

        if not documents or not documents[0]:
            return []

        return documents[0]


    # --------------------------------------------------
    # GEMINI ANSWER GENERATION WITH FALLBACK
    # --------------------------------------------------

    def generate_answer(self, query, context_chunks):

        if not context_chunks:

            return (
                "I couldn't find relevant information "
                "in the knowledge base."
            )

        # Combine retrieved context
        context_text = "\n\n".join(context_chunks)

        # RAG prompt
        prompt = f"""
You are a food delivery process explainer bot.

Your task is to explain food delivery processes clearly
and politely.

STRICT RULES:

1. Answer using ONLY the provided context.
2. Do not invent information.
3. Do not claim to track actual food orders.
4. Do not claim to access real-time delivery information.
5. If the answer is not available in the context,
   respond with:
   "Not present in the document."

KNOWLEDGE BASE CONTEXT:

{context_text}

USER QUESTION:

{query}

ANSWER:
"""

        # Try each available Gemini model
        for index, model_name in enumerate(GEMINI_MODELS):

            try:

                print(
                    f"Trying Gemini model: {model_name}"
                )

                response = self.client_gemini.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                if response.text:

                    self.model = model_name

                    print(
                        f"Answer generated using {model_name}"
                    )

                    return response.text

                return (
                    "Gemini returned an empty response. "
                    "Please try again."
                )

            except ServerError as error:

                print(
                    f"{model_name} unavailable: {error}"
                )

                # Try next model after a short delay
                if index < len(GEMINI_MODELS) - 1:

                    time.sleep(2)

                    continue

            except Exception as error:

                print(
                    f"Unexpected Gemini error: {error}"
                )

                return (
                    "Sorry, something went wrong while "
                    "generating your answer. Please try again."
                )

        # All models failed
        return (
            "Sorry, all available Gemini models are "
            "temporarily unavailable. Please try again "
            "in a minute."
        )
