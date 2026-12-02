"""Extract candidate contact details and professional profile URLs from resume text."""
import re
from typing import Dict, List

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4}")
URL_RE = re.compile(r"https?://[^\s),;]+", re.I)


def extract_contact_metadata(text: str) -> Dict[str, object]:
    if not text:
        return {"emails": [], "phones": [], "github": [], "linkedin": [], "other_links": []}
    emails = list(dict.fromkeys(EMAIL_RE.findall(text)))
    phones = [p.strip() for p in dict.fromkeys(PHONE_RE.findall(text)) if len(re.sub(r"\D", "", p)) >= 10]
    raw_links = [u.rstrip(".,)") for u in dict.fromkeys(URL_RE.findall(text))]
    github = [u for u in raw_links if "github.com" in u.lower()]
    linkedin = [u for u in raw_links if "linkedin.com" in u.lower()]
    other = [u for u in raw_links if u not in github and u not in linkedin]
    return {
        "emails": emails[:3],
        "phones": phones[:3],
        "github": github[:3],
        "linkedin": linkedin[:3],
        "other_links": other[:5],
    }
