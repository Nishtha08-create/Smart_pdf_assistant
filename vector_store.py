"""
vector_store.py
===============
Manages the ChromaDB vector store: creation, embedding, and querying.

Uses Google Generative AI Embeddings (same API key as Gemini) to avoid
heavy local model downloads. Embeddings are generated via API call.
"""

import os
import chromadb
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings


def _get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Return Google Generative AI embedding function."""
    api_key = os.getenv("GOOGLE_API_KEY")
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key,
    )


def create_vector_store(docs: list) -> Chroma:
    """
    Create a ChromaDB collection from document chunks.

    Parameters
    ----------
    docs : list[Document]
        LangChain Document objects produced by the PDF processor.

    Returns
    -------
    Chroma
        A LangChain Chroma vector store ready for similarity search.
    """
    embeddings = _get_embeddings()

    # Use an in-memory ephemeral client
    client = chromadb.Client()

    vector_db = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name="pdf_collection",
        client=client,
    )
    return vector_db


def query_vector_store(vector_db: Chroma, query: str, k: int = 3) -> list:
    """
    Perform a similarity search against the vector store.

    Parameters
    ----------
    vector_db : Chroma
        The active ChromaDB vector store.
    query : str
        User's natural-language question.
    k : int
        Number of top relevant chunks to retrieve.

    Returns
    -------
    list[Document]
        The top-k most relevant document chunks.
    """
    results = vector_db.similarity_search(query, k=k)
    return results
