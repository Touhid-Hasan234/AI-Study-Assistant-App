"""PDF text extraction and chunking."""
from pypdf import PdfReader


def extract_text_from_pdf(pdf_file):
    """Extract text from a PDF file (path or file-like object)."""
    reader = PdfReader(pdf_file)
    parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            parts.append(page_text)
    return "\n".join(parts)


def split_text(text, chunk_size=400, overlap=80):
    """Split text into word-based chunks with overlap between them."""
    words = text.split()
    if not words:
        return []

    step = max(chunk_size - overlap, 1)
    chunks = []
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
    return chunks
