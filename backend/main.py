"""
main.py — Legal Semantic Search API
--------------------------------------
FastAPI server. Once running, visit:
  http://localhost:8000/docs

Endpoints:
  GET  /              → health check
  GET  /stats         → chunks in the FAISS index
  POST /search        → main search (returns answer + sources + metrics + citations)
  GET  /search        → same via URL param
  GET  /metrics/demo  → sample metrics for testing without a query
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from backend.query   import search, _index
from backend.metrics import compute_metrics, highlight_citations

app = FastAPI(
    title="Legal Semantic Search API",
    description="""
AI-powered legal research. Search court judgements in natural language.
Returns cited answers with **retrieval confidence scores** grounded in real case law.

**Stack:** sentence-transformers · FAISS · Groq/Ollama · FastAPI
    """,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ────────────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str = "What is the standard for granting anticipatory bail?"
    top_k: int = 5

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
    score:       float       # similarity % (0–100)


class Citation(BaseModel):
    source_index: int         # matches [Source N] in the answer text
    source_file:  str
    court:        str
    year:         str
    score:        float
    excerpt:      str         # first ~200 chars of the matched chunk


class RetrievalMetrics(BaseModel):
    mean_score:        float   # average similarity of retrieved chunks (0–100)
    top_score:         float   # best single chunk similarity
    score_spread:      float   # std deviation — low = consistent results
    confidence_band:   str     # "High" / "Medium" / "Low"
    confidence_pct:    int     # 0–100 for UI progress bar
    num_sources:       int     # number of chunks retrieved
    unique_judgements: int     # how many distinct PDFs were sourced


class SearchResponse(BaseModel):
    query:                 str
    answer:                str
    sources:               list[SourceChunk]
    citations:             list[Citation]
    metrics:               RetrievalMetrics
    total_chunks_searched: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {
        "status":  "running",
        "project": "Legal Semantic Search",
        "docs":    "/docs",
    }


@app.get("/stats", tags=["Database"])
def stats():
    count = _index.ntotal if _index else 0
    return {
        "total_chunks": count,
        "status": "ready" if count > 0 else "empty — run: python -m backend.ingest",
    }


@app.post("/search", response_model=SearchResponse, tags=["Search"])
def search_post(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    if not 1 <= request.top_k <= 20:
        raise HTTPException(status_code=400, detail="top_k must be between 1 and 20.")

    result    = search(request.query, request.top_k)
    sources   = result["sources"]
    metrics   = compute_metrics(sources)
    citations = highlight_citations(result["answer"], sources)
    count     = _index.ntotal if _index else 0

    return SearchResponse(
        query=request.query,
        answer=result["answer"],
        sources=[SourceChunk(**s) for s in sources],
        citations=[Citation(**c) for c in citations],
        metrics=RetrievalMetrics(**metrics),
        total_chunks_searched=count,
    )


@app.get("/search", response_model=SearchResponse, tags=["Search"])
def search_get(
    q:     str = Query(..., description="Your legal research query"),
    top_k: int = Query(5,   description="Number of chunks to retrieve (1–20)"),
):
    return search_post(SearchRequest(query=q, top_k=top_k))


@app.get("/metrics/demo", tags=["Metrics"])
def metrics_demo():
    """Returns a sample metrics object — useful for frontend development without a live index."""
    sample_sources = [
        {"score": 91.4, "source_file": "Siddharam_SupremeCourt_2011.pdf", "text": "sample", "court": "SupremeCourt", "year": "2011"},
        {"score": 87.2, "source_file": "Gurbaksh_Singh_SupremeCourt_1980.pdf", "text": "sample", "court": "SupremeCourt", "year": "1980"},
        {"score": 79.5, "source_file": "Sushila_Aggarwal_SupremeCourt_2020.pdf", "text": "sample", "court": "SupremeCourt", "year": "2020"},
    ]
    return compute_metrics(sample_sources)