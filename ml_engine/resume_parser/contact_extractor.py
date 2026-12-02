"""Extract candidate contact details and professional profile URLs from resume text."""
import re
from typing import Dict, List

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4}")
URL_RE = re.compile(r"https?://[^\s),;]+", re.I)


def extract_contact_metadata(text: str) -> Dict[str, List[str]]:
    if not text:
        return {"emails": [], "phones": [], "links": []}
    emails = list(dict.fromkeys(EMAIL_RE.findall(text)))
    phones = [p.strip() for p in dict.fromkeys(PHONE_RE.findall(text)) if len(re.sub(r"\D", "", p)) >= 10]
    links = list(dict.fromkeys(URL_RE.findall(text)))
    return {"emails": emails[:3], "phones": phones[:3], "links": links[:10]}
