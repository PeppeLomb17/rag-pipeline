import sys
from pathlib import Path

import chromadb

from ingestion import load_documents
from chunking import chunk_documents
from embeddings import build_vector_store
from retrieval import retrieve
from generation import generate


def index_documents(docs_dir: str, persist_dir: str = "./chroma_db") -> chromadb.Collection:
    """Pipeline completa di indicizzazione."""
    print("=" * 50)
    print("FASE 1: Caricamento documenti")
    print("=" * 50)
    documents = load_documents(docs_dir)
    
    if not documents:
        print(f"Nessun documento trovato in {docs_dir}")
        sys.exit(1)
    
    print(f"\n{'=' * 50}")
    print("FASE 2: Chunking")
    print("=" * 50)
    chunks = chunk_documents(documents, chunk_size=300, overlap=50)
    
    print(f"\n{'=' * 50}")
    print("FASE 3: Embedding + Vector Store")
    print("=" * 50)
    collection = build_vector_store(chunks, persist_dir=persist_dir)
    
    return collection


def query_loop(collection: chromadb.Collection):
    """Loop interattivo di Q&A."""
    print(f"\n{'=' * 50}")
    print("RAG Pipeline pronta. Scrivi una domanda (q per uscire).")
    print("=" * 50)
    
    while True:
        query = input("\n> ").strip()
        
        if query.lower() in ("q", "quit", "exit"):
            print("Ciao.")
            break
        
        if not query:
            continue
        
        # Retrieval
        chunks = retrieve(query, collection, top_k=5)
        
        print(f"\n Chunk recuperati:")
        for i, c in enumerate(chunks, 1):
            print(f"  [{i}] {c['source']} (score: {c['score']:.3f})")
        
        # Generation
        print(f"\n Risposta:")
        answer = generate(query, chunks)
        print(answer)


if __name__ == "__main__":
    docs_dir = sys.argv[1] if len(sys.argv) > 1 else "./documents"
    persist_dir = "./chroma_db"
    
    # Se il vector store esiste già, caricalo
    if Path(persist_dir).exists():
        print("Vector store trovato, caricamento...")
        client = chromadb.PersistentClient(path=persist_dir)
        collection = client.get_collection("documents")
    else:
        collection = index_documents(docs_dir, persist_dir)
    
    query_loop(collection)