"""
JD Parser: Extracts required skills, experience, responsibilities from Job Description.
"""

import re
from typing import List
from .models import JobDescription
from .resume_parser import TECH_SKILLS, extract_skills


def extract_job_title(text: str) -> str:
    """Extract job title from JD text."""
    patterns = [
        r'(?:job\s*title|position|role)\s*:?\s*(.+)',
        r'^(.+?(?:engineer|developer|analyst|scientist|manager|architect|designer|lead|intern))',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1).strip()[:100]
    # Fallback: first meaningful line
    for line in text.split('\n'):
        stripped = line.strip()
        if stripped and len(stripped) < 80:
            return stripped
    return "Software Engineer"


def extract_experience_required(text: str) -> float:
    """Extract required experience from JD."""
    patterns = [
        r'(\d+\.?\d*)\s*\+?\s*years?\s*(?:of)?\s*experience',
        r'experience\s*:?\s*(\d+\.?\d*)\s*\+?\s*years?',
        r'(\d+\.?\d*)\s*-\s*\d+\s*years?',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return float(match.group(1))
    return 0.0


def extract_responsibilities(text: str) -> List[str]:
    """Extract key responsibilities from JD."""
    responsibilities = []
    lines = text.split('\n')
    in_section = False
    for line in lines:
        stripped = line.strip()
        if re.search(r'responsibilit|duties|what you.*(do|will)|key.*task', stripped, re.IGNORECASE):
            in_section = True
            continue
        if in_section and stripped:
            if re.match(r'^[A-Z][A-Za-z\s]+:?\s*$', stripped):
                in_section = False
                continue
            clean = re.sub(r'^[\-\•\*\d.]+\s*', '', stripped)
            if len(clean) > 10:
                responsibilities.append(clean[:200])
            if len(responsibilities) >= 8:
                break

    # Fallback: extract bullet points
    if not responsibilities:
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(('-', '•', '*', '●')):
                clean = stripped.lstrip('-•*● ').strip()
                if len(clean) > 10:
                    responsibilities.append(clean[:200])
                if len(responsibilities) >= 8:
                    break
    return responsibilities


def parse_jd(text: str) -> JobDescription:
    """Parse job description text and extract structured data."""
    if not text or not text.strip():
        return JobDescription(raw_text=text or "")

    return JobDescription(
        title=extract_job_title(text),
        required_skills=extract_skills(text),
        experience_required=extract_experience_required(text),
        responsibilities=extract_responsibilities(text),
        raw_text=text,
    )
