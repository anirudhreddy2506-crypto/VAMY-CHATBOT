
from pathlib import Path

import chromadb
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "food_delivery_kb.txt"
DB_PATH = PROJECT_ROOT / "data" / "vector_store"

COLLECTION_NAME = "food_delivery_docs"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def main():

    # 1. Verify knowledge base
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Knowledge base not found: {DATA_PATH}"
        )

    print("Loading knowledge base...")

    loader = TextLoader(
        str(DATA_PATH),
        encoding="utf-8"
    )

    documents = loader.load()

    # 2. Split documents
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)
    texts = [chunk.page_content for chunk in chunks]

    if not texts:
        raise ValueError("No chunks generated.")

    print(f"Total chunks: {len(texts)}")

    # 3. Generate embeddings
    print("Loading embedding model...")

    model = SentenceTransformer(EMBEDDING_MODEL)

    embeddings = model.encode(texts)

    # 4. Connect to ChromaDB
    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    # 5. Replace records in this collection
    old_ids = collection.get()["ids"]

    if old_ids:
        collection.delete(ids=old_ids)

    # 6. Store new records
    collection.add(
        ids=[f"doc_{i}" for i in range(len(texts))],
        documents=texts,
        embeddings=embeddings.tolist()
    )

    print("\nKnowledge base successfully stored!")
    print("Collection:", collection.name)
    print("Stored vectors:", collection.count())
    print("Database:", DB_PATH)


if __name__ == "__main__":
    main()
