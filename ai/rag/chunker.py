from app.core.logging import get_logger

logger = get_logger(__name__)

CHUNK_SIZE = 400      # tokens approx (words)
CHUNK_OVERLAP = 50


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks


def extract_text_from_pdf(pdf_bytes: bytes) -> list[dict]:
    import fitz  # PyMuPDF
    pages = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": page_num, "text": text})
    logger.info("pdf_extracted", total_pages=len(pages))
    return pages


def build_chunks(pdf_bytes: bytes) -> list[dict]:
    pages = extract_text_from_pdf(pdf_bytes)
    chunks = []
    chunk_idx = 0
    for page_data in pages:
        for chunk_text_str in chunk_text(page_data["text"]):
            chunks.append({
                "chunk_idx": chunk_idx,
                "page": page_data["page"],
                "text": chunk_text_str,
            })
            chunk_idx += 1
    logger.info("chunks_built", total_chunks=len(chunks))
    return chunks
