import requests
import chromadb
from chromadb.config import Settings


OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"


def get_embedding(text: str) -> list[float]:
    """Genera l'embedding di un testo via Ollama."""
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
    )
    response.raise_for_status()
    return response.json()["embedding"]


def build_vector_store(
    chunks: list[dict],
    collection_name: str = "documents",
    persist_dir: str = "./chroma_db",
) -> chromadb.Collection:
    """Embedda i chunk e li salva in ChromaDB.
    
    Returns:
        La collection ChromaDB con tutti i chunk indicizzati.
    """
    client = chromadb.PersistentClient(path=persist_dir)
    
    # Se la collection esiste già, la elimina e ricrea
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    
    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},  # cosine similarity
    )
    
    print(f"Embedding di {len(chunks)} chunk in corso...")
    
    # Processa in batch per non sovraccaricare Ollama
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        
        embeddings = [get_embedding(c["text"]) for c in batch]
        
        collection.add(
            ids=[f"chunk_{i + j}" for j in range(len(batch))],
            embeddings=embeddings,
            documents=[c["text"] for c in batch],
            metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"]} for c in batch],
        )
        
        print(f"  {min(i + batch_size, len(chunks))}/{len(chunks)}")
    
    print("Vector store pronto.")
    return collection