"""Magic-byte and file-size validation for uploaded resumes."""
from pathlib import Path
from django.core.exceptions import ValidationError

MAX_BYTES = 5 * 1024 * 1024


def validate_resume_file_signature(filename: str, content_bytes: bytes):
    ext = Path(filename).suffix.lower()
    if ext not in (".pdf", ".docx"):
        raise ValidationError("Only .pdf and .docx files are allowed.")
    if len(content_bytes) > MAX_BYTES:
        raise ValidationError("Resume file exceeds 5 MB maximum size.")
    if ext == ".pdf" and not content_bytes.startswith(b"%PDF"):
        raise ValidationError("Invalid PDF file header signature.")
    if ext == ".docx" and not content_bytes.startswith(b"PK"):
        raise ValidationError("Invalid DOCX archive header signature.")
