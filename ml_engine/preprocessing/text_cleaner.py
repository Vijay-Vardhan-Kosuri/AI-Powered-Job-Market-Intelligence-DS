"""Text preprocessing utilities for resumes and job descriptions."""
import re
from typing import List

BASIC_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "were",
    "will", "with", "this", "these", "those", "you", "your", "we", "our", "they",
}


def clean_text(text: str) -> str:
    """Normalize whitespace, strip control chars, and preserve tech punctuation (+, #, .)."""
    if not text:
        return ""
    text = text.replace("\x00", " ").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_for_nlp(text: str) -> str:
    """Lowercase and normalize text for TF-IDF and token matching."""
    cleaned = clean_text(text).lower()
    cleaned = re.sub(r"[^a-z0-9+#.\s/-]", " ", cleaned)
    tokens = [t for t in cleaned.split() if t not in BASIC_STOPWORDS and len(t) > 1]
    return " ".join(tokens)


def extract_lines(text: str) -> List[str]:
    return [line.strip() for line in clean_text(text).splitlines() if line.strip()]
