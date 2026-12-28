import os
import chromadb

# 1. Start a local ChromaDB database stored in a folder called ./chroma_db
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="it_runbooks")

# 2. Load every .md / .txt file from ./docs into ChromaDB
docs_dir = "./docs"
documents, ids, metadatas = [], [], []

for filename in os.listdir(docs_dir):
    if filename.endswith((".md", ".txt")):
        path = os.path.join(docs_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append(f.read())
            ids.append(filename)
            metadatas.append({"source": filename})

collection.upsert(documents=documents, ids=ids, metadatas=metadatas)
print(f"Loaded {len(documents)} guides into ChromaDB!\n")

# 3. Search by meaning (notice we use different words than the guide!)
ticket = "My remote work connection keeps cutting out on my MacBook"
results = collection.query(query_texts=[ticket], n_results=1)

print(f"Ticket: {ticket}")
print(f"Best Match: {results['metadatas'][0][0]['source']}\n")
print(results["documents"][0][0])