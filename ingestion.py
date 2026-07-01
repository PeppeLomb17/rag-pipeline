import fitz 
from pathlib import Path 


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Estrae il testo da un PDF pagina per pagina."""
    doc = fitz.open(pdf_path)
    pages = [page.get_text() for page in doc]
    doc.close()
    return "\n".join(pages)

def extract_text_from_txt(txt_path: str) -> str:
    return Path(txt_path).read_text(encoding="utf-8")


def load_documents(docs_dir: str) -> list[dict]:
    """Carica tutti i documenti da una directory.
    
    Returns:
        Lista di dict con 'source' (nome file) e 'text' (contenuto).
    """
    docs = []
    docs_path = Path(docs_dir)
    
    for file in docs_path.iterdir():
        if file.suffix.lower() == ".pdf":
            text = extract_text_from_pdf(str(file))
        elif file.suffix.lower() == ".txt":
            text = extract_text_from_txt(str(file))
        else:
            continue
        
        docs.append({"source": file.name, "text": text})
        print(f"Caricato: {file.name} ({len(text)} caratteri)")
    
    return docs
