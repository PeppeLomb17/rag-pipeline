# RAG Pipeline: Local Document Q&A

Pipeline di Retrieval-Augmented Generation completamente locale per fare domande in linguaggio naturale ai tuoi documenti. Nessuna API esterna, nessun dato che esce dalla macchina.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black)](https://ollama.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-orange)](https://www.trychroma.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Overview

Questo progetto implementa una pipeline RAG da zero, senza framework come LangChain, per mantenere pieno controllo su ogni componente:

1. **Ingestion** — estrazione testo da PDF e TXT
2. **Chunking** — segmentazione con overlap per preservare il contesto
3. **Embedding** — vettorizzazione dei chunk tramite modello locale (Ollama)
4. **Storage** — indicizzazione in un vector database persistente (ChromaDB)
5. **Retrieval** — ricerca semantica via cosine similarity
6. **Generation** — risposta del LLM basata esclusivamente sul contesto recuperato

```
Documents (PDF/TXT)
        │
        ▼
  INGESTION ── estrazione testo
        │
        ▼
  CHUNKING ── 500 words, 50 overlap
        │
        ▼
  EMBEDDING ── nomic-embed-text (Ollama)
        │
        ▼
  STORAGE ── ChromaDB (cosine similarity)
        │
        ▼
  RETRIEVAL ── query → top-k chunk
        │
        ▼
  GENERATION ── Qwen 2.5 7B (Ollama) → risposta
```

---

## Requisiti

- **Python** 3.11+
- **Ollama** installato e funzionante
- ~5 GB di spazio disco per i modelli

---

## Installazione

### 1. Clona il repository

```bash
git clone https://github.com/PeppeLomb17/rag-pipeline.git
cd rag-pipeline
```

### 2. Crea il virtual environment

```bash
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
```

### 3. Installa le dipendenze

```bash
pip install -r requirements.txt
```

### 4. Scarica i modelli Ollama

```bash
# Avvia Ollama (se non è già attivo)
ollama serve

# In un altro terminale, scarica i modelli
ollama pull nomic-embed-text    # embedding model (~274 MB)
ollama pull qwen2.5:7b          # LLM per la generazione (~4.4 GB)
```

---

## Utilizzo

### Indicizzazione + Q&A interattivo

```bash
# Metti i tuoi PDF/TXT nella cartella documents/
cp /path/to/tuoi/documenti.pdf documents/

# Avvia la pipeline
python main.py
```

Al primo avvio, la pipeline:
1. Carica tutti i documenti dalla cartella `documents/`
2. Li spezza in chunk
3. Genera gli embedding e li salva in ChromaDB

Alle esecuzioni successive, il vector store viene caricato da disco senza re-indicizzare.

### Esempio di sessione

```
==================================================
FASE 1: Caricamento documenti
==================================================
Caricato: Master_thesis.pdf (45230 caratteri)

FASE 2: Chunking
Totale chunk generati: 94

FASE 3: Embedding + Vector Store
Embedding di 94 chunk in corso...
  20/94
  40/94
  60/94
  80/94
  94/94
Vector store pronto.

==================================================
RAG Pipeline pronta. Scrivi una domanda (q per uscire).
==================================================

> Quali cluster sono stati identificati nell'analisi?

📄 Chunk recuperati:
  [1] Master_thesis.pdf (score: 0.847)
  [2] Master_thesis.pdf (score: 0.792)
  [3] Master_thesis.pdf (score: 0.756)

💬 Risposta:
L'analisi ha identificato 4 cluster principali tramite K-Means...
```

### Re-indicizzazione

Se aggiungi nuovi documenti, cancella il vector store e riesegui:

```bash
rm -rf chroma_db/
python main.py
```

### Cartella documenti personalizzata

```bash
python main.py /path/to/altra/cartella
```

---

## Struttura del progetto

```
rag-pipeline/
├── documents/          # Documenti da indicizzare (PDF, TXT)
├── chroma_db/          # Vector store persistente (auto-generato)
├── ingestion.py        # Caricamento ed estrazione testo
├── chunking.py         # Segmentazione con overlap
├── embeddings.py       # Embedding via Ollama + storage ChromaDB
├── retrieval.py        # Ricerca semantica (cosine similarity)
├── generation.py       # Prompt engineering + generazione LLM
├── main.py             # Orchestrazione e loop Q&A
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Scelte tecniche

| Decisione | Scelta | Motivazione |
|---|---|---|
| Framework | Nessuno (raw Python) | Pieno controllo su ogni componente, niente dipendenze opache |
| Chunking | 500 parole, 50 overlap | Bilancio tra contesto sufficiente e precisione del retrieval |
| Embedding | `nomic-embed-text` | Buone performance, completamente locale, leggero |
| Vector store | ChromaDB (cosine) | Puro Python, persistenza su disco, zero infrastruttura |
| LLM | Qwen 2.5 7B | Ottimo rapporto qualità/dimensione per hardware consumer |
| Temperature | 0.3 | Task fattuale: bassa creatività, alta aderenza al contesto |
| Top-k | 3 | Pochi chunk rilevanti > molti chunk rumorosi |

---

## Prompt Engineering

Il system prompt è progettato per minimizzare le allucinazioni:

- Il modello risponde **solo** basandosi sul contesto fornito
- Se la risposta non è nei documenti, lo dichiara esplicitamente
- Ogni chunk arriva al LLM con il nome del documento sorgente e lo score di rilevanza, permettendo citazioni

---

## Possibili estensioni

- Chunking semantico (sentence boundaries invece di word count)
- Re-ranking dei chunk con un cross-encoder
- Supporto a formati aggiuntivi (DOCX, HTML, Markdown)
- Interfaccia web con Streamlit o Gradio
- Hybrid search (keyword BM25 + semantic)
- Evaluation automatica con dataset di Q&A ground truth

---

## Autore

**Giuseppe Lombardia**
MSc in Data Science for Management (LM-91), Università di Catania

[LinkedIn](https://www.linkedin.com/in/giuseppe-lombardia-3490411ab/) · [GitHub](https://github.com/PeppeLomb17)

---

## Licenza

Questo progetto è distribuito sotto licenza [MIT](LICENSE).
