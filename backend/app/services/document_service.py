from __future__ import annotations

from io import BytesIO
import mimetypes

from fastapi import UploadFile, HTTPException, status
from pypdf import PdfReader
from docx import Document as DocxDocument

from app.utils.prompt_safety import clamp_text


MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5MB (adjust via env if needed)


ALLOWED_MIME = {
    "text/plain",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def _sniff_mime(data: bytes, filename: str) -> str:
    """Best-effort MIME sniffing without heavy dependencies."""
    # PDF magic
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    # DOCX is a ZIP container (PK..)
    if data.startswith(b"PK"):
        # Could be other ZIP; accept only if extension indicates docx
        if filename.lower().endswith(".docx"):
            return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    # Fallback to filename-based mime
    guess, _ = mimetypes.guess_type(filename)
    return guess or "application/octet-stream"


async def extract_text_from_upload(file: UploadFile) -> tuple[str, str]:
    """Validate and extract plain text from an uploaded file.

    Returns (content_type, text_content).
    """
    data = await file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File too large (max 5MB).")

    sniffed = _sniff_mime(data, file.filename or "upload")
    if sniffed not in ALLOWED_MIME:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported file type: {sniffed}")

    try:
        if sniffed == "text/plain":
            text = data.decode("utf-8", errors="replace")

        elif sniffed == "application/pdf":
            reader = PdfReader(BytesIO(data))
            parts: list[str] = []
            for page in reader.pages:
                parts.append(page.extract_text() or "")
            text = "\n".join(parts)

        else:  # docx
            doc = DocxDocument(BytesIO(data))
            parts = [p.text for p in doc.paragraphs if p.text]
            text = "\n".join(parts)

    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not parse file contents.")

    text = clamp_text(text, max_chars=200_000)
    if len(text.strip()) < 20:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Document text is too short after extraction.")

    return sniffed, text
