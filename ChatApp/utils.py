import os
import re
import tempfile
from typing import List, Dict

import docx
import pdfplumber
from langchain_core.documents import Document


def process_uploaded_file(uploaded_file):
    """
    Save uploaded file temporarily, extract text, chunk it,
    and return LangChain Document objects with metadata.
    """
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    source_name = uploaded_file.name

    tmp_dir = tempfile.mkdtemp()
    tmp_path = os.path.join(tmp_dir, source_name)

    try:
        # Save uploaded file to temp path
        with open(tmp_path, "wb") as f:
            for chunk in uploaded_file.chunks():
                f.write(chunk)

        # Extract text
        raw_text = extract_text_from_file(tmp_path, ext)

        if not raw_text or not raw_text.strip():
            raise ValueError("File contains no extractable text")

        # Chunk text
        chunks = chunk_course_data(raw_text)

        # Convert chunks to LangChain Documents
        documents = [
            Document(
                page_content=c["content"],
                metadata={
                    **c.get("metadata", {}),
                    "source": source_name
                }
            )
            for c in chunks
        ]

        return documents, source_name

    finally:
        # Always clean up temp files
        try:
            os.remove(tmp_path)
            os.rmdir(tmp_dir)
        except Exception:
            pass


def extract_text_from_file(path: str, ext: str) -> str:
    """
    Extract text from TXT, PDF, or DOCX files.
    """
    ext = ext.lower()

    if ext == ".txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    if ext == ".pdf":
        # Validate PDF header
        with open(path, "rb") as f:
            if f.read(5) != b"%PDF-":
                raise ValueError("Uploaded file is not a valid PDF")

        text_parts = []
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            print(f"Extracted {len(text_parts)} pages from PDF")
        except Exception as e:
            raise ValueError(f"Unable to read PDF: {e}")

        return "\n".join(text_parts)

    if ext == ".docx":
        doc = docx.Document(path)
        return "\n".join(p.text for p in doc.paragraphs if p.text)

    raise ValueError(f"Unsupported file type: {ext}")


def chunk_course_data(text: str) -> List[Dict]:
    """
    Chunk text into fixed-size chunks of 200 characters.
    """
    chunks = []

    chunk_size = 900
    overlap = 150  # small overlap helps retrieval
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)

        chunk_text = text[start:end].strip()
        if chunk_text:
            chunks.append({
                "content": chunk_text,
                "metadata": {"section": "bulk"}
            })

        start = end - overlap if end - overlap > start else end

    return chunks
