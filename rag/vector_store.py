from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb

loader = TextLoader("../data/food_delivery_kb.txt", encoding="utf-8")
documents = loader.load()

print(f"Loaded {len(documents)} document")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

# Load embedding model
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded successfully")

texts = [chunk.page_content for chunk in chunks]

print(f"Generating embeddings for {len(texts)} chunks...")
embeddings = model.encode(texts)

# ChromaDB
client = chromadb.PersistentClient(path="../data/vector_store")
collection = client.get_or_create_collection(name="sop_collection")

print(f"Existing vectors in collection: {collection.count()}")

# Clear old data (important when you change text)
existing_count = collection.count()

if existing_count > 0:
    ids = [f"doc_{i}" for i in range(existing_count)]
    collection.delete(ids=ids)


# Store
print("Storing embeddings in ChromaDB...")
for i, (text, emb) in enumerate(zip(texts, embeddings)):
    collection.add(
        documents=[text],
        embeddings=[emb.tolist()],
        ids=[f"doc_{i}"]
    )

print("✅ All chunks stored successfully in vector database")
print(f"Total vectors in collection now: {collection.count()}")