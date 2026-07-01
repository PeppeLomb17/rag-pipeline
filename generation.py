import requests

OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "qwen2.5:7b"

SYSTEM_PROMPT = """Sei un assistente che risponde alle domande basandosi ESCLUSIVAMENTE 
sul contesto fornito. 

Regole:
- Rispondi SOLO usando le informazioni presenti nel contesto
- Se il contesto non contiene la risposta, di' chiaramente "Non ho trovato questa 
  informazione nei documenti forniti"
- Cita il documento di provenienza quando possibile
- Rispondi in modo conciso e diretto
- Non inventare informazioni"""


def build_prompt(query: str, retrieved_chunks: list[dict]) -> str:
    """Assembla il prompt con contesto e query."""
    context_parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        context_parts.append(
            f"[Documento: {chunk['source']} | Rilevanza: {chunk['score']:.2f}]\n"
            f"{chunk['text']}"
        )
    
    context = "\n\n---\n\n".join(context_parts)
    
    return f"""CONTESTO:
{context}

DOMANDA: {query}

RISPOSTA:"""


def generate(query: str, retrieved_chunks: list[dict]) -> str:
    """Genera la risposta usando il LLM con il contesto recuperato."""
    prompt = build_prompt(query, retrieved_chunks)
    
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": LLM_MODEL,
            "system": SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,  # bassa: vogliamo risposte fattuali
                "top_p": 0.9,
            },
        },
    )
    response.raise_for_status()
    return response.json()["response"]