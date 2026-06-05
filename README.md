# ⚖️ Legal Semantic Search

> AI-powered legal research tool that lets lawyers search through court judgements using natural language — instead of keyword matching.

Built with a full **Retrieval-Augmented Generation (RAG)** pipeline:
PDF ingestion → semantic chunking → local embeddings → vector search → LLM-synthesised answers with citations.

---

## 🎯 Problem It Solves

Lawyers spend hours manually reading through past judgements to research case law. This tool lets them ask questions in plain English and instantly get answers grounded in real judgements — with exact source citations.

**Example query:**
> *"What is the standard for granting anticipatory bail under Section 438 CrPC?"*

**Output:** A precise answer citing the relevant judgements, courts, and years.

---

## 🏗️ Architecture

```
PDFs
 └─► pdfplumber          (text extraction)
      └─► LangChain       (recursive chunking, ~1000 chars + 150 overlap)
           └─► sentence-transformers  (local embeddings, all-MiniLM-L6-v2)
                └─► ChromaDB          (vector storage, cosine similarity)
                     └─► Groq / Ollama (LLM answer generation)
                          └─► FastAPI  (REST API)
```

---

## 🛠️ Tech Stack

| Layer | Tool | Notes |
|---|---|---|
| PDF Parsing | `pdfplumber` | Handles digital PDFs |
| Chunking | `LangChain RecursiveCharacterTextSplitter` | Legal-aware splitting |
| Embeddings | `sentence-transformers` (all-MiniLM-L6-v2) | Runs **100% locally** |
| Vector DB | `ChromaDB` | Persistent local storage |
| LLM (cloud) | `Groq` — Llama 3.1 8B | Free tier, ~1s response |
| LLM (local) | `Ollama` — Llama 3.2 | Fully offline option |
| API | `FastAPI` | Auto-generates `/docs` |

---

## 🚀 Setup & Usage

### 1. Clone and create virtual environment

```bash
git clone https://github.com/kanakagrawal23/Legal-Semantic-Search.git
cd Legal-Semantic-Search

python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 3. Configure environment

```bash
# Copy the example file
cp .env.example .env
```

Open `.env` and add your Groq API key (free at [console.groq.com](https://console.groq.com)):

```
GROQ_API_KEY=your_key_here
```

### 4. Add your PDF judgements

Drop your PDF files into `data/judgements/`.

**Tip — name files descriptively for better metadata extraction:**
```
Siddharam_Mhetre_SupremeCourt_2011.pdf
Gurbaksh_Singh_Sibbia_SupremeCourt_1980.pdf
```

### 5. Run ingestion (one-time setup)

```bash
python -m backend.ingest
```

This reads all PDFs, chunks them, embeds them, and saves to ChromaDB locally.
Output example:
```
📂  Found 50 PDF(s). Starting ingestion...
  📄  Processing: Siddharam_Mhetre_SupremeCourt_2011.pdf
     ✓  47 chunks created
  ...
✅  Total chunks ready for embedding: 3241
✅  Ingestion complete! Total vectors in DB: 3241
```

### 6. Start the API server

```bash
uvicorn backend.main:app --reload
```

Server runs at `http://localhost:8000`

### 7. Try it out

**Option A — Browser UI (auto-generated docs):**
Open `http://localhost:8000/docs` → click `/search` → click **Try it out**

**Option B — Quick browser test:**
```
http://localhost:8000/search?q=What are the conditions for granting bail?
```

**Option C — curl / Postman:**
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "What is anticipatory bail?", "top_k": 5}'
```

---

## 🔌 Using Ollama Instead (Fully Local, No Internet)

1. Install Ollama: [ollama.com](https://ollama.com)
2. Pull a model: `ollama pull llama3.2`
3. In your `.env`, set: `LLM_PROVIDER=ollama`
4. Start Ollama: `ollama serve`
5. Run the server as normal

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/stats` | Chunks in database |
| `POST` | `/search` | Main search (JSON body) |
| `GET` | `/search?q=...` | Search via URL param |

**POST /search — Request body:**
```json
{
  "query": "What are the principles for sentencing in murder cases?",
  "top_k": 5
}
```

**Response:**
```json
{
  "query": "...",
  "answer": "As held in Source 1 (Bachan Singh v. State of Punjab, Supreme Court, 1980)...",
  "sources": [
    {
      "text": "...excerpt from judgement...",
      "source_file": "Bachan_Singh_SupremeCourt_1980.pdf",
      "court": "SupremeCourt",
      "year": "1980",
      "score": 91.4
    }
  ],
  "total_chunks_searched": 3241
}
```

---

## 🗂️ Project Structure

```
Legal-Semantic-Search/
├── backend/
│   ├── ingest.py          # PDF → chunks → embeddings → ChromaDB
│   ├── query.py           # Retrieval + LLM answer generation
│   ├── main.py            # FastAPI server + endpoints
│   └── requirements.txt
├── data/
│   ├── judgements/        # Drop your PDFs here (gitignored)
│   └── chroma_db/         # Auto-generated vector DB (gitignored)
├── .env.example           # Environment variable template
├── .gitignore
└── README.md
```

---

## 🔮 Roadmap

- [ ] React frontend with source citation UI
- [ ] Hybrid search (semantic + BM25 keyword)
- [ ] Metadata filters (court, year, legal domain)
- [ ] Case similarity — "find cases like this one"
- [ ] Timeline view of evolving judgements on a topic
- [ ] Docker deployment

---

## 👨‍💻 Author

**Kanak Agrawal**
[GitHub](https://github.com/kanakagrawal23) · [LinkedIn](https://linkedin.com/in/agrawalkanak23)
