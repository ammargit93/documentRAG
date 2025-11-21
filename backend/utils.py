# utils.py
import os
import io
from typing import List
from pathlib import Path

# PDF extraction
from pdfminer.high_level import extract_text as pdf_extract_text

# DOCX extraction
import docx

# basic text/md reading
def extract_text_from_file(path: str, filename: str) -> str:
    """
    Determine file type from filename and extract text.
    Supports: .pdf, .docx, .txt, .md
    """
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return _extract_pdf(path)
    elif ext == ".docx":
        return _extract_docx(path)
    elif ext in [".txt", ".md"]:
        return _extract_plain_text(path)
    else:
        # try pdf fallback
        try:
            return _extract_pdf(path)
        except Exception:
            return _extract_plain_text(path)


def _extract_pdf(path: str) -> str:
    # pdfminer.six high-level API
    text = pdf_extract_text(path)
    return text


def _extract_docx(path: str) -> str:
    doc = docx.Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip() != ""]
    return "\n".join(paragraphs)


def _extract_plain_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Simple sliding window chunker using characters.
    Returns list of text chunks.

    You can replace this with a smarter splitter (sentence-split + tokens) as needed.
    """
    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        if end >= text_len:
            break
        start = end - overlap  # move back by overlap
    return chunks
