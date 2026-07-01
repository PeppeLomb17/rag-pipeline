import chromadb
from embeddings import get_embedding


def retrieve(
    query: str,
    collection: chromadb.Collection,
    top_k: int = 3,
) -> list[dict]:
    """Recupera i top-k chunk più simili alla query.
    
    Returns:
        Lista di dict con 'text', 'source', 'score'.
    """
    query_embedding = get_embedding(query)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    
    retrieved = []
    for i in range(len(results["documents"][0])):
        retrieved.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "score": 1 - results["distances"][0][i],  # cosine: distance → similarity
        })
    
    return retrieved