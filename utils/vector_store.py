import os
import json
from langchain_community.vectorstores import FAISS
from utils.embeddings import get_embeddings

VECTOR_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "faiss_index")

def create_vector_db(data_path: str):
    with open(data_path, 'r') as f:
        data = json.load(f)
    texts = []
    metadatas = []
    for item in data:
        text = f"Entity: {item['entity']}, Supplier: {item['supplier']}, Region: {item['region']}, Route: {item['route']}, Criticality: {item['criticality']}"
        texts.append(text)
        metadatas.append(item)
    embeddings = get_embeddings()
    vector_store = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
    vector_store.save_local(VECTOR_DB_PATH)
    return vector_store

def get_vector_db():
    embeddings = get_embeddings()
    if os.path.exists(VECTOR_DB_PATH):
        return FAISS.load_local(VECTOR_DB_PATH, embeddings, allow_dangerous_deserialization=True)
    else:
        # Resolve real path relative to this file
        current_dir = os.path.dirname(__file__)
        data_path = os.path.join(current_dir, "..", "data", "internal_logistics.json")
        return create_vector_db(data_path)

def query_vector_db(query: str, k: int = 3):
    db = get_vector_db()
    docs = db.similarity_search(query, k=k)
    return docs
