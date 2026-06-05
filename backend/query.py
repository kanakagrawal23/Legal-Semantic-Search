"""
query.py — Legal Semantic Search
-----------------------------------
Given a user's question, this module:
  1. Converts it to an embedding (same model used during ingestion)
  2. Searches the FAISS index for the most similar chunks
  3. Sends those chunks + the question to Groq or Ollama
  4. Returns the answer + the source judgements it used
"""

import os
import json
import numpy as np
import faiss
from pathlib import Path
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent
INDEX_FILE    = BASE_DIR / "data" / "faiss_index" / "index.faiss"
METADATA_FILE = BASE_DIR / "data" / "faiss_index" / "metadata.json"

# ── Settings ──────────────────────────────────────────────────────────────────
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K            = 5
LLM_PROVIDER     = os.getenv("LLM_PROVIDER", "groq").lower()
GROQ_API_KEY     = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL       = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
OLLAMA_BASE_URL  = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL     = os.getenv("OLLAMA_MODEL", "llama3.2")


# ── Load resources once at startup ───────────────────────────────────────────
print("🤖  Loading embedding model...")
_embed_model = SentenceTransformer(EMBED_MODEL_NAME)

_index    = None
_metadata = []

def _load_index():
    global _index, _metadata
    if not INDEX_FILE.exists():
        print("⚠  No FAISS index found. Run: python -m backend.ingest")
        return
    print("📂  Loading FAISS index...")
    _index = faiss.read_index(str(INDEX_FILE))
    with open(METADATA_FILE, "r", encoding="utf-8") as f:
        _metadata = json.load(f)
    print(f"✅  Loaded. {_index.ntotal} chunks in index.\n")

_load_index()


# ── Retrieval ─────────────────────────────────────────────────────────────────
def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    if _index is None or _index.ntotal == 0:
        return []

    embedding = _embed_model.encode([query]).astype("float32")
    faiss.normalize_L2(embedding)

    scores, indices = _index.search(embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        meta = _metadata[idx]
        results.append({
            "text":        meta["text"],
            "source_file": meta.get("source_file", "Unknown"),
            "court":       meta.get("court",       "Unknown"),
            "year":        meta.get("year",         "Unknown"),
            "score":       round(float(score) * 100, 1),   # 0–100 similarity %
        })
    return results


# ── Prompt builder ────────────────────────────────────────────────────────────
def _build_prompt(query: str, chunks: list[dict]) -> str:
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i}] {chunk['source_file']} | {chunk['court']} | {chunk['year']}\n"
            f"{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    return f"""You are a legal research assistant helping Indian lawyers find relevant case law.
You have been given excerpts from court judgements as context.

CONTEXT (retrieved judgement excerpts):
{context}

QUESTION: {query}

INSTRUCTIONS:
- Answer based ONLY on the provided context.
- Cite which source(s) you are drawing from (e.g. "As held in Source 2...").
- If the context does not contain enough information, say so clearly.
- Be precise and use proper legal language.
- Keep the answer concise but complete (3–6 sentences).

ANSWER:"""


# ── LLM calls ─────────────────────────────────────────────────────────────────
def _call_groq(prompt: str) -> str:
    try:
        from groq import Groq
        client   = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=512,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Groq API error: {e}"


def _call_ollama(prompt: str) -> str:
    try:
        import requests
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False, "options": {"temperature": 0.2}},
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except Exception as e:
        return f"Ollama error: {e}. Is Ollama running? Try: ollama serve"


def generate_answer(query: str, chunks: list[dict]) -> str:
    prompt = _build_prompt(query, chunks)
    return _call_ollama(prompt) if LLM_PROVIDER == "ollama" else _call_groq(prompt)


# ── Main entry point ──────────────────────────────────────────────────────────
def search(query: str, top_k: int = TOP_K) -> dict:
    if _index is None or _index.ntotal == 0:
        return {
            "answer":  "No documents ingested yet. Run: python -m backend.ingest",
            "sources": [],
        }
    chunks = retrieve(query, top_k)
    answer = generate_answer(query, chunks)
    return {"answer": answer, "sources": chunks}


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    q      = "What are the conditions for granting bail?"
    result = search(q)
    print(f"Query: {q}\n\nAnswer:\n{result['answer']}\n\nSources:")
    for s in result["sources"]:
        print(f"  • {s['source_file']} ({s['court']}, {s['year']}) — {s['score']}% match")