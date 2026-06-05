"""
main.py — Legal Semantic Search API
--------------------------------------
FastAPI server. Once running, visit:
  http://localhost:8000/docs   ← interactive API documentation (auto-generated!)

Endpoints:
  GET  /              → health check
  GET  /stats         → how many judgements/chunks are in the DB
  POST /search        → main search endpoint
  GET  /search        → same but via URL param (easy to test in browser)
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chromadb
from chromadb.config import Settings
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Import our query engine
from backend.query import search, _collection

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Legal Semantic Search API",
    description="""
AI-powered legal research tool. Upload judgement PDFs, then search them
using natural language queries. Returns cited answers grounded in real case law.

**Built with:** sentence-transformers · ChromaDB · Groq/Ollama · FastAPI
    """,
    version="1.0.0",
)

# CORS = allows your React frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # in production, replace * with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────────────────────
# Pydantic models define exactly what shape of data the API accepts and returns.
# FastAPI uses these to auto-generate docs and validate requests.

class SearchRequest(BaseModel):
    query:  str = "What is the standard for granting anticipatory bail?"
    top_k:  int = 5

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What did the court say about right to fair trial?",
                "top_k": 5,
            }
        }


class SourceChunk(BaseModel):
    text:        str
    source_file: str
    court:       str
    year:        str
    score:       float   # similarity percentage (0–100)


class SearchResponse(BaseModel):
    query:   str
    answer:  str
    sources: list[SourceChunk]
    total_chunks_searched: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    """Health check — confirms the server is running."""
    return {
        "status":  "running",
        "project": "Legal Semantic Search",
        "docs":    "/docs",
    }


@app.get("/stats", tags=["Database"])
def stats():
    """Returns how many document chunks are currently in the vector database."""
    count = _collection.count()
    return {
        "total_chunks": count,
        "status": "ready" if count > 0 else "empty — run python backend/ingest.py first",
    }


@app.post("/search", response_model=SearchResponse, tags=["Search"])
def search_post(request: SearchRequest):
    """
    Main search endpoint. Accepts JSON body.

    Example request:
    ```json
    { "query": "What are grounds for anticipatory bail?", "top_k": 5 }
    ```
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    if not 1 <= request.top_k <= 20:
        raise HTTPException(status_code=400, detail="top_k must be between 1 and 20.")

    result = search(request.query, request.top_k)

    return SearchResponse(
        query=request.query,
        answer=result["answer"],
        sources=[SourceChunk(**s) for s in result["sources"]],
        total_chunks_searched=_collection.count(),
    )


@app.get("/search", response_model=SearchResponse, tags=["Search"])
def search_get(
    q:     str = Query(..., description="Your legal research query"),
    top_k: int = Query(5,   description="Number of source chunks to retrieve (1–20)"),
):
    """
    Search via URL — easy to test directly in the browser or share as a link.

    Example: `/search?q=What+is+anticipatory+bail`
    """
    return search_post(SearchRequest(query=q, top_k=top_k))