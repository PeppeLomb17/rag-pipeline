def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Divide il testo in chunk con overlap.
    
    Args:
        text: testo completo del documento
        chunk_size: numero di parole per chunk
        overlap: parole di sovrapposizione tra chunk consecutivi
    
    Returns:
        Lista di chunk di testo.
    """
    words = text.split()
    chunks = []
    start = 0
    
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        
        # Scarta chunk troppo corti (< 30 parole)
        if len(chunk.split()) >= 30:
            chunks.append(chunk)
        
        start += chunk_size - overlap
    
    return chunks


def chunk_documents(documents: list[dict], chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    """Chunka tutti i documenti mantenendo i metadati.
    
    Returns:
        Lista di dict con 'text', 'source' e 'chunk_index'.
    """
    all_chunks = []
    
    for doc in documents:
        chunks = chunk_text(doc["text"], chunk_size, overlap)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "text": chunk,
                "source": doc["source"],
                "chunk_index": i,
            })
    
    print(f"Totale chunk generati: {len(all_chunks)}")
    return all_chunks