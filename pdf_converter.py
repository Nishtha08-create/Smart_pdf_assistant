"""
pdf_converter.py
================
Converts PDF files to DOCX and TXT formats.
"""

import io
from pypdf import PdfReader
from docx import Document as DocxDocument


def pdf_to_docx(uploaded_file) -> bytes:
    """
    Convert a PDF file to DOCX format.

    Parameters
    ----------
    uploaded_file : UploadedFile
        Streamlit file-uploader object.

    Returns
    -------
    bytes
        The DOCX file content as bytes, ready for download.
    """
    reader = PdfReader(uploaded_file)
    doc = DocxDocument()

    # Add title
    filename = getattr(uploaded_file, "name", "document.pdf")
    doc.add_heading(f"Converted from: {filename}", level=1)
    doc.add_paragraph("")

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            doc.add_heading(f"Page {page_num}", level=2)
            # Split by paragraphs and add each
            paragraphs = text.split("\n")
            for para in paragraphs:
                if para.strip():
                    doc.add_paragraph(para.strip())

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def pdf_to_txt(uploaded_file) -> str:
    """
    Convert a PDF file to plain text.

    Parameters
    ----------
    uploaded_file : UploadedFile
        Streamlit file-uploader object.

    Returns
    -------
    str
        The full text content of the PDF.
    """
    reader = PdfReader(uploaded_file)
    full_text = ""

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            full_text += f"\n--- Page {page_num} ---\n\n"
            full_text += text + "\n"

    return full_text
