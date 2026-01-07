from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

loader = TextLoader("../data/food_delivery_kb.txt", encoding="utf-8")
documents = loader.load()

print(f"Loaded {len(documents)} document")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

print(f"Total chunks created: {len(chunks)}")

print("\nFirst chunk content:\n")
print(chunks[0].page_content)