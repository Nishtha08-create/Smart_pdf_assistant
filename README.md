# 📄 Smart PDF AI Assistant using RAG

A **Retrieval-Augmented Generation (RAG)** application that lets you upload PDF documents and ask natural language questions about their content. Built with **LangChain**, **ChromaDB**, **Streamlit**, and **Google Gemini**.

> **PBL-VII Co-Op Project (22AI026)**
> Submitted by Nishtha (2310993893) | Guided by Dr. Manu Midha
> Chitkara University, Rajpura — July 2026

---

## ✨ Features

- **PDF Upload** — Drag-and-drop any PDF through the Streamlit interface
- **Smart Chunking** — Text is split into ~1 000 character overlapping chunks using `RecursiveCharacterTextSplitter`
- **Local Embeddings** — Uses HuggingFace `all-MiniLM-L6-v2` model (no data leaves your machine during embedding)
- **Vector Storage** — ChromaDB stores and retrieves embeddings via cosine similarity
- **RAG Pipeline** — Top-3 relevant chunks are fed to Google Gemini to generate grounded, hallucination-free answers
- **Chat Interface** — Conversational UI with source-chunk visibility

---

## 🏗️ Architecture

```
User uploads PDF
      │
      ▼
Read & Split into Chunks (RecursiveCharacterTextSplitter)
      │
      ▼
Convert Chunks → Vector Embeddings (HuggingFace all-MiniLM-L6-v2)
      │
      ▼
Store in Local Vector DB (ChromaDB)
      │
      ▼
User asks a Natural Language Question
      │
      ▼
Similarity Search → Top-K Relevant Chunks (Cosine Distance)
      │
      ▼
LLM generates answer using ONLY retrieved context (Google Gemini)
      │
      ▼
Display answer on Streamlit chat interface
```

---

## 🚀 Quick Start

### 1. Clone & enter the project

```bash
cd PBL7
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

1. Get a **free** Google Gemini API key from [AI Studio](https://aistudio.google.com/app/apikey)
2. Create a `.env` file:

```bash
cp .env.example .env
# Then edit .env and paste your key
```

### 5. Run the app

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

---

## 📁 Project Structure

```
PBL7/
├── app.py              # Streamlit UI & main orchestration
├── pdf_processor.py    # PDF reading & text chunking
├── vector_store.py     # ChromaDB vector store management
├── llm_chain.py        # RAG prompt template & LLM chain
├── requirements.txt    # Python dependencies
├── .env.example        # Template for API key
├── .gitignore
└── README.md
```

---

## 🛠️ Tech Stack

| Component       | Technology                          |
| --------------- | ----------------------------------- |
| Frontend        | Streamlit                           |
| RAG Framework   | LangChain                           |
| Vector Database | ChromaDB                            |
| Embeddings      | HuggingFace `all-MiniLM-L6-v2`     |
| LLM             | Google Gemini 1.5 Flash             |
| PDF Parsing     | PyPDF                               |

---

## 📚 References

- [RAG Paper (NeurIPS)](https://arxiv.org/abs/2005.11401)
- [LangChain Docs](https://python.langchain.com)
- [ChromaDB Docs](https://docs.trychroma.com)
- [Streamlit Docs](https://docs.streamlit.io)
