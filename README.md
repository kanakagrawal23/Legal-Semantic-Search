# ⚖️ Legal Semantic Search Engine

A vector-based semantic search system that retrieves relevant paragraphs from Supreme Court judgments using Sentence Embeddings and FAISS.

---

## 📌 Project Overview

This project implements a semantic retrieval engine for legal case documents.

Instead of traditional keyword-based search, it uses **sentence embeddings** to understand contextual meaning and return the most relevant legal paragraphs.

The system:

- Extracts text from Supreme Court PDF judgments  
- Splits documents into overlapping chunks  
- Converts text into vector embeddings  
- Retrieves top-k semantically relevant results  
- Supports filtering by source file  
- Highlights matched keywords
  
The focus of this project is **retrieval quality and system engineering**, not text generation.

---

## 🚀 Technologies Used

- Python  
- Sentence Transformers (`all-MiniLM-L6-v2`)  
- FAISS (Facebook AI Similarity Search)  
- NumPy  
- PyPDF  

---

## 🧠 System Architecture

The retrieval pipeline consists of:

- PDF Text Extraction  
- Custom Text Chunking (800 characters with overlap)  
- Embedding Generation using MiniLM  
- Vector Storage using FAISS  
- Cosine Similarity Search  
- Metadata-Based Filtering  
- Highlighted Result Display  

---

## 🔎 Core Features

### ✅ Semantic Search
Retrieves results based on contextual similarity instead of exact keyword matches.

### ✅ Cosine Similarity Ranking
Embeddings are normalized and searched using FAISS Inner Product for accurate similarity scoring.

### ✅ Source File Filtering
Allows restricting search results to a specific case file.

### ✅ Keyword Highlighting
Highlights query terms within retrieved text for improved readability.

---

## 📊 Retrieval Details

- Embedding Model: `all-MiniLM-L6-v2`  
- Similarity Metric: Cosine Similarity  
- Default Top-K Results: 5  
- Chunk Size: 800 characters  
- Chunk Overlap: 150 characters  

---

## ▶️ Example Usage

```python
display_results("bail rejected")
```

---

## 📌 Author

Kanak Agrawal  
B.Tech CSE (Data Science)
