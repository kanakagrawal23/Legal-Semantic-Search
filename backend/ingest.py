"""
ingest.py — Legal Semantic Search
-----------------------------------
Reads PDFs, chunks them, embeds them, stores in FAISS.
Now extracts court name and year from PDF text content directly.
"""

import os
import json
import pdfplumber
import numpy as np
import faiss
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from pathlib import Path
import re

BASE_DIR   = Path(__file__).resolve().parent.parent
PDF_DIR    = BASE_DIR / "data" / "judgemnets"
INDEX_DIR  = BASE_DIR / "data" / "faiss_index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)

INDEX_FILE    = INDEX_DIR / "index.faiss"
METADATA_FILE = INDEX_DIR / "metadata.json"

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE       = 1000
CHUNK_OVERLAP    = 150

# Known court patterns to search for in PDF text
COURT_PATTERNS = [
    (r"SUPREME COURT OF INDIA",         "Supreme Court of India"),
    (r"HIGH COURT OF ([A-Z ]+)",         "High Court"),
    (r"HIGH COURT AT ([A-Z]+)",          "High Court"),
    (r"NATIONAL CONSUMER",               "National Consumer Commission"),
    (r"CENTRAL ADMINISTRATIVE TRIBUNAL", "Central Administrative Tribunal"),
    (r"INCOME TAX APPELLATE",            "Income Tax Appellate Tribunal"),
]


def extract_metadata_from_text(filename: str, text: str) -> dict:
    """
    Extract court name and year from the first 500 chars of PDF text.
    Much more reliable than trying to parse the filename.
    """
    # Look at just the top of the document
    header = text[:500].upper()

    # Detect court
    court = "Unknown"
    for pattern, label in COURT_PATTERNS:
        if re.search(pattern, header):
            court = label
            break

    # Detect year — find first 4-digit year between 1950 and 2025
    year_match = re.search(r"\b(19[5-9]\d|20[0-2]\d)\b", text[:1000])
    year = year_match.group() if year_match else "Unknown"

    return {"source_file": filename, "court": court, "year": year}


def load_and_chunk_pdfs(pdf_dir: Path) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "],
    )
    all_chunks = []
    pdf_files  = list(pdf_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"⚠  No PDF files found in {pdf_dir}")
        print("   Drop your judgement PDFs into data/judgemnets/ and run again.")
        return []

    print(f"📂  Found {len(pdf_files)} PDF(s). Starting ingestion...\n")

    for pdf_path in pdf_files:
        print(f"  📄  Processing: {pdf_path.name}")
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
            print(f"     ⚠  No text extracted (might be a scanned image PDF)")
            continue

        metadata = extract_metadata_from_text(pdf_path.name, full_text)
        chunks   = splitter.split_text(full_text)
        print(f"     ✓  {len(chunks)} chunks | {metadata['court']} | {metadata['year']}")

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "text":     chunk,
                "metadata": {**metadata, "chunk_index": i},
            })

    print(f"\n✅  Total chunks ready for embedding: {len(all_chunks)}")
    return all_chunks


def embed_and_store(chunks: list[dict]):
    if not chunks:
        return

    print(f"\n🤖  Loading embedding model '{EMBED_MODEL_NAME}'...")
    model = SentenceTransformer(EMBED_MODEL_NAME)

    texts = [c["text"] for c in chunks]
    print(f"\n🔢  Embedding {len(texts)} chunks...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=64)
    embeddings = embeddings.astype("float32")
    faiss.normalize_L2(embeddings)

    dim   = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_FILE))
    print(f"✅  FAISS index saved  ({index.ntotal} vectors)")

    metadata_list = [c["metadata"] | {"text": c["text"]} for c in chunks]
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata_list, f, ensure_ascii=False, indent=2)
    print(f"✅  Metadata saved     ({len(metadata_list)} entries)")
    print(f"\n📁  Index location: {INDEX_DIR}")
    print("\n👉  You can now start the server:  uvicorn backend.main:app --reload")


if __name__ == "__main__":
    chunks = load_and_chunk_pdfs(PDF_DIR)
    embed_and_store(chunks)