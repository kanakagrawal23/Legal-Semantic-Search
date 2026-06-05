"""
query.py — Legal Semantic Search
-----------------------------------
This is the brain of the search system. Given a user's question, it:
  1. Converts the question into an embedding (same model used during ingestion)
  2. Finds the most similar chunks in ChromaDB  (this is the "retrieval" in RAG)
  3. Sends those chunks + the question to an LLM  (this is the "generation" in RAG)
  4. Returns the answer + the source judgements it used

Two LLM options (configured in .env):
  - Groq  (free API, fast, good for demos)
  - Ollama (fully local, no internet needed, requires ollama installed)
"""

import os
from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv

load_dotenv()

# ── Paths (same as ingest.py) ────────────────────────────────────────────────
BASE_DIR   = Path(__file__).resolve().parent.parent
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

# ── Settings ─────────────────────────────────────────────────────────────────
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K            = 5        # how many chunks to retrieve per query
LLM_PROVIDER     = os.getenv("LLM_PROVIDER", "groq").lower()   # "groq" or "ollama"

# Groq settings
GROQ_API_KEY  = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL    = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")   # free & fast

# Ollama settings (local)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL    = os.getenv("OLLAMA_MODEL", "llama3.2")


# ── Load resources once (cached at module level) ──────────────────────────────
# These load when the server starts, not on every request — keeps responses fast.
print("🤖  Loading embedding model...")
_embed_model = SentenceTransformer(EMBED_MODEL_NAME)

print("📂  Connecting to ChromaDB...")
_chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR),
    settings=Settings(anonymized_telemetry=False),
)
_collection = _chroma_client.get_or_create_collection(
    name="legal_judgements",
    metadata={"hnsw:space": "cosine"},
)
print(f"✅  Connected. {_collection.count()} chunks in database.\n")


# ── Retrieval ─────────────────────────────────────────────────────────────────

def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Converts the query to an embedding, then finds the top_k
    most semantically similar chunks in the vector database.

    Returns a list of dicts with keys: text, source_file, court, year, distance
    'distance' is cosine distance — lower = more similar (0.0 is a perfect match).
    """
    query_embedding = _embed_model.encode([query]).tolist()

    results = _collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({
            "text":        doc,
            "source_file": meta.get("source_file", "Unknown"),
            "court":       meta.get("court",       "Unknown"),
            "year":        meta.get("year",         "Unknown"),
            "score":       round((1 - dist) * 100, 1),   # convert to 0–100 similarity %
        })

    return chunks


# ── LLM calls ─────────────────────────────────────────────────────────────────

def _build_prompt(query: str, chunks: list[dict]) -> str:
    """
    Builds the prompt we send to the LLM.
    We give it the retrieved judgement excerpts as context,
    then ask it to answer based only on those.
    """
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
- If the context does not contain enough information to answer, say so clearly.
- Be precise and use proper legal language.
- Keep the answer concise but complete (3–6 sentences).

ANSWER:"""


def _call_groq(prompt: str) -> str:
    """Calls Groq API (free tier). Requires GROQ_API_KEY in .env"""
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,    # low temperature = more factual, less creative
            max_tokens=512,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Groq API error: {e}. Check your GROQ_API_KEY in .env"


def _call_ollama(prompt: str) -> str:
    """
    Calls a locally running Ollama model.
    Requires: ollama installed + model pulled (e.g. 'ollama pull llama3.2')
    See README for setup instructions.
    """
    try:
        import requests
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model":  OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2},
            },
            timeout=120,    # local models can be slow on first run
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except Exception as e:
        return f"Ollama error: {e}. Is Ollama running? Try: ollama serve"


def generate_answer(query: str, chunks: list[dict]) -> str:
    """Picks the right LLM and generates an answer."""
    prompt = _build_prompt(query, chunks)

    if LLM_PROVIDER == "ollama":
        return _call_ollama(prompt)
    else:
        return _call_groq(prompt)


# ── Main search function (called by main.py) ──────────────────────────────────

def search(query: str, top_k: int = TOP_K) -> dict:
    """
    Full RAG pipeline in one call:
      retrieve relevant chunks → generate answer → return both

    Returns:
      {
        "answer":  "...",
        "sources": [ {text, source_file, court, year, score}, ... ]
      }
    """
    if _collection.count() == 0:
        return {
            "answer":  "No documents ingested yet. Run: python backend/ingest.py",
            "sources": [],
        }

    chunks = retrieve(query, top_k)
    answer = generate_answer(query, chunks)

    return {
        "answer":  answer,
        "sources": chunks,
    }


# ── Quick test (run directly: python backend/query.py) ───────────────────────
if __name__ == "__main__":
    test_query = "What are the conditions for granting bail?"
    print(f"Query: {test_query}\n")
    result = search(test_query)
    print(f"Answer:\n{result['answer']}\n")
    print("Sources:")
    for s in result["sources"]:
        print(f"  • {s['source_file']}  ({s['court']}, {s['year']})  — {s['score']}% match")