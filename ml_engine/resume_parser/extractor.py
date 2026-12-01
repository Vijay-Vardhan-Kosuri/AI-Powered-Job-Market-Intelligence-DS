"""PDF and DOCX resume text extraction and structured section parsing."""
import io
import re
from pathlib import Path
from typing import Any, Dict, List

import pdfplumber
from docx import Document

from ml_engine.preprocessing.text_cleaner import clean_text, extract_lines


SECTION_HEADERS = {
    "education": re.compile(r"^(education|academic|qualifications|degrees?)\b", re.I),
    "experience": re.compile(r"^(experience|work history|employment|internships?|career)\b", re.I),
    "projects": re.compile(r"^(projects?|academic projects?|key projects?)\b", re.I),
    "certifications": re.compile(r"^(certifications?|licenses?|credentials|achievements?)\b", re.I),
    "skills": re.compile(r"^(skills|technical skills|core competencies|technologies)\b", re.I),
}

DEGREE_PATTERN = re.compile(
    r"\b(B\.?Tech|M\.?Tech|B\.?E\.?|M\.?E\.?|B\.?Sc|M\.?Sc|BCA|MCA|MBA|BBA|Ph\.?D|Bachelor(?:'s)?|Master(?:'s)?|Diploma)\b",
    re.I,
)
CERT_PATTERN = re.compile(
    r"\b(AWS Certified|Azure|Google Cloud|Coursera|Udemy|TensorFlow|PMP|Scrum|CISSP|CompTIA|Oracle Certified|Microsoft Certified|IBM Data|NPTEL)\b",
    re.I,
)
YEARS_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\b", re.I)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    pages_text: List[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_txt = page.extract_text() or ""
            if page_txt.strip():
                pages_text.append(page_txt)
    return clean_text("\n".join(pages_text))


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    parts: List[str] = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return clean_text("\n".join(parts))


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    if ext == ".docx":
        return extract_text_from_docx(file_bytes)
    raise ValueError(f"Unsupported resume file extension: {ext}")


def parse_resume_sections(raw_text: str) -> Dict[str, Any]:
    """Identify education, certifications, experience, and project sections from resume text."""
    lines = extract_lines(raw_text)
    sections: Dict[str, List[str]] = {
        "education": [],
        "experience": [],
        "projects": [],
        "certifications": [],
        "skills": [],
        "other": [],
    }
    current_section = "other"

    for line in lines:
        clean_line = re.sub(r"^[\-\*\u2022\s]+", "", line).strip()
        if len(clean_line) <= 45:
            matched_header = None
            for sec_name, pattern in SECTION_HEADERS.items():
                if pattern.match(clean_line):
                    matched_header = sec_name
                    break
            if matched_header:
                current_section = matched_header
                continue
        if clean_line:
            sections[current_section].append(clean_line)

    # Supplement education and certifications using pattern detection across lines
    education_items = list(sections["education"])
    for line in lines:
        if DEGREE_PATTERN.search(line) and line not in education_items:
            education_items.append(line)

    cert_items = list(sections["certifications"])
    for line in lines:
        if CERT_PATTERN.search(line) and line not in cert_items:
            cert_items.append(line)

    years_found = [float(m.group(1)) for m in YEARS_PATTERN.finditer(raw_text)]
    estimated_years = max(years_found) if years_found else (1.0 if sections["experience"] else 0.0)

    return {
        "education": education_items[:10],
        "certifications": cert_items[:12],
        "experience": sections["experience"][:15],
        "projects": sections["projects"][:12],
        "estimated_experience_years": min(estimated_years, 35.0),
        "section_counts": {k: len(v) for k, v in sections.items()},
    }
