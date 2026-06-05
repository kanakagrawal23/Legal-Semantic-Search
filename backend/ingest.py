"""
ingest.py — Legal Semantic Search
-----------------------------------
This script does 3 things:
  1. Reads all PDF judgements from data/judgements/
  2. Splits them into small chunks of text
  3. Converts each chunk into an embedding (a list of numbers that captures meaning)
     and stores everything in ChromaDB (a local vector database on your disk)

Run this ONCE before starting the server:
  python backend/ingest.py
"""

import os
import pdfplumber
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import re
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent.parent          # project root
PDF_DIR     = BASE_DIR / "data" / "judgements"                # your PDFs go here
CHROMA_DIR  = BASE_DIR / "data" / "chroma_db"                 # ChromaDB saves here
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# ── Embedding model (runs 100% locally, no API key needed) ───────────────────
# "all-MiniLM-L6-v2" is small (80 MB), fast, and good for semantic similarity.
# First run downloads it automatically. Subsequent runs use the cached copy.
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

# ── Chunking settings ────────────────────────────────────────────────────────
# CHUNK_SIZE   : how many characters per chunk (~300-400 words)
# CHUNK_OVERLAP: how many characters the next chunk re-uses from the previous one
#                (overlap helps so a sentence split across chunks isn't lost)
CHUNK_SIZE    = 1000
CHUNK_OVERLAP = 150


def extract_metadata_from_filename(filename: str) -> dict:
    """
    Try to pull court name and year out of the PDF filename.
    Expected filename format (flexible):  'CaseName_Court_Year.pdf'
    Examples:
      'Siddharam_SupremeCourt_2011.pdf'  →  court='SupremeCourt', year='2011'
      'RandomJudgement.pdf'              →  court='Unknown',       year='Unknown'
    """
    name = Path(filename).stem          # remove .pdf
    parts = name.split("_")

    year_match = re.search(r"\b(19|20)\d{2}\b", name)
    year  = year_match.group() if year_match else "Unknown"

    # Heuristic: a part that contains 'Court' or 'HC' or 'SC' is the court name
    court = "Unknown"
    for part in parts:
        if any(kw in part.lower() for kw in ["court", " hc", "sc", "tribunal", "high", "supreme"]):
            court = part
            break

    return {"source_file": filename, "court": court, "year": year}


def load_and_chunk_pdfs(pdf_dir: Path) -> list[dict]:
    """
    Reads every PDF in pdf_dir, extracts raw text page-by-page,
    then splits the full text into overlapping chunks.
    Returns a list of dicts: {text, metadata}
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "],   # tries to split on paragraph → sentence → word
    )

    all_chunks = []
    pdf_files  = list(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"⚠  No PDF files found in {pdf_dir}")
        print("   Drop your judgement PDFs into data/judgements/ and run again.")
        return []

    print(f"📂  Found {len(pdf_files)} PDF(s). Starting ingestion...\n")

    for pdf_path in pdf_files:
        print(f"  📄  Processing: {pdf_path.name}")
        metadata = extract_metadata_from_filename(pdf_path.name)

        # Extract text from every page
        full_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        full_text += page_text + "\n\n"
        except Exception as e:
            print(f"     ⚠  Could not read {pdf_path.name}: {e}")
            continue

        if not full_text.strip():
            print(f"     ⚠  No text extracted from {pdf_path.name} (might be a scanned image PDF)")
            continue

        # Split into chunks
        chunks = splitter.split_text(full_text)
        print(f"     ✓  {len(chunks)} chunks created")

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "text": chunk,
                "metadata": {**metadata, "chunk_index": i},
                # unique ID for ChromaDB: filename + chunk number
                "id": f"{Path(pdf_path.name).stem}__chunk_{i}",
            })

    print(f"\n✅  Total chunks ready for embedding: {len(all_chunks)}")
    return all_chunks


def embed_and_store(chunks: list[dict]):
    """
    Takes all chunks, converts each to a vector embedding,
    and saves them into ChromaDB.
    ChromaDB stores: the text, the embedding, and the metadata (source file, court, year).
    """
    if not chunks:
        return

    print(f"\n🤖  Loading embedding model '{EMBED_MODEL_NAME}'...")
    print("    (First run downloads ~80 MB. Subsequent runs are instant.)")
    model = SentenceTransformer(EMBED_MODEL_NAME)

    # Connect to (or create) the local ChromaDB database
    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=Settings(anonymized_telemetry=False),
    )

    # A "collection" is like a table in a regular database
    # get_or_create_collection means: use it if it exists, create it if not
    collection = client.get_or_create_collection(
        name="legal_judgements",
        metadata={"hnsw:space": "cosine"},   # cosine similarity = standard for text search
    )

    # Embed in batches of 64 so we don't run out of memory
    batch_size = 64
    texts     = [c["text"]     for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    ids       = [c["id"]       for c in chunks]

    print(f"\n🔢  Embedding {len(texts)} chunks in batches of {batch_size}...")

    for start in range(0, len(texts), batch_size):
        end        = min(start + batch_size, len(texts))
        batch_texts = texts[start:end]

        embeddings = model.encode(batch_texts, show_progress_bar=False).tolist()

        collection.upsert(          # upsert = insert or update if ID already exists
            ids=ids[start:end],
            documents=batch_texts,
            embeddings=embeddings,
            metadatas=metadatas[start:end],
        )
        print(f"    Stored chunks {start+1}–{end}")

    print(f"\n✅  Ingestion complete!")
    print(f"    Database saved at: {CHROMA_DIR}")
    print(f"    Total vectors in DB: {collection.count()}")
    print("\n👉  You can now start the server:  uvicorn backend.main:app --reload")


if __name__ == "__main__":
    chunks = load_and_chunk_pdfs(PDF_DIR)
    embed_and_store(chunks)