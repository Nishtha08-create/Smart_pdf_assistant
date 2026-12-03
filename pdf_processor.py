"""
pdf_processor.py
================
Handles PDF text extraction and recursive text chunking.
Supports multiple PDF files with source tracking per file.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader


def extract_and_chunk_pdf(
    uploaded_file,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list:
    """
    Extract text from a single PDF file and split it into chunks.
    Each chunk's metadata includes the source filename and page number.
    """
    reader = PdfReader(uploaded_file)
    filename = getattr(uploaded_file, "name", "unknown.pdf")

    raw_texts = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            raw_texts.append({"text": text, "page": page_num})

    if not raw_texts:
        return []

    combined_text = ""
    page_map: list[tuple[int, int, int]] = []
    for item in raw_texts:
        start = len(combined_text)
        combined_text += item["text"] + "\n"
        end = len(combined_text)
        page_map.append((start, end, item["page"]))

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    docs = splitter.create_documents(
        texts=[combined_text],
        metadatas=[{"source": filename}],
    )

    # Attach page numbers and source filename to each chunk
    for doc in docs:
        doc.metadata["source"] = filename
        chunk_start = combined_text.find(doc.page_content[:80])
        for start, end, page_num in page_map:
            if start <= chunk_start < end:
                doc.metadata["page"] = page_num
                break

    return docs


def extract_and_chunk_multiple_pdfs(
    uploaded_files: list,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list:
    """
    Extract and chunk text from multiple PDF files.
    Returns a combined list of Document objects with per-file metadata.
    """
    all_docs = []
    for uploaded_file in uploaded_files:
        docs = extract_and_chunk_pdf(uploaded_file, chunk_size, chunk_overlap)
        all_docs.extend(docs)
    return all_docs
