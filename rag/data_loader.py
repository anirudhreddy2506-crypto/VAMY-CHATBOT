from langchain_community.document_loaders import TextLoader
loader=TextLoader("../data/food_delivery_kb.txt",encoding="utf-8")

document=loader.load()

print(document)