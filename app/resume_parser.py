"""
Resume Parser: Extracts skills, experience, projects from candidate resume text.
Uses keyword-based extraction with optional OpenAI enhancement.
"""

import re
from typing import List
from .models import ResumeData


# Common tech skills for matching
TECH_SKILLS = {
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
    "react", "angular", "vue", "node.js", "express", "django", "flask", "fastapi",
    "spring", "spring boot", "html", "css", "sql", "nosql", "mongodb", "postgresql",
    "mysql", "redis", "docker", "kubernetes", "aws", "azure", "gcp", "git",
    "linux", "bash", "rest", "graphql", "microservices", "ci/cd", "jenkins",
    "terraform", "ansible", "machine learning", "deep learning", "nlp",
    "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn", "data structures",
    "algorithms", "oop", "design patterns", "agile", "scrum", "jira",
    "elasticsearch", "kafka", "rabbitmq", "celery", "nginx", "apache",
    "swift", "kotlin", "flutter", "react native", "ios", "android",
    "blockchain", "solidity", "web3", "cybersecurity", "networking",
    "system design", "distributed systems", "cloud computing", "devops",
    "data engineering", "data science", "computer vision", "reinforcement learning",
    "natural language processing", "big data", "spark", "hadoop", "airflow",
    "streamlit", "tableau", "power bi", "excel", "r", "matlab",
}


def extract_skills(text: str) -> List[str]:
    """Extract tech skills from text using keyword matching."""
    text_lower = text.lower()
    found_skills = []
    for skill in sorted(TECH_SKILLS, key=len, reverse=True):
        # Use word boundary matching for short skills
        if len(skill) <= 2:
            pattern = rf'\b{re.escape(skill)}\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        elif skill in text_lower:
            found_skills.append(skill)
    return list(dict.fromkeys(found_skills))  # deduplicate preserving order


def extract_experience_years(text: str) -> float:
    """Extract years of experience from resume text."""
    patterns = [
        r'(\d+\.?\d*)\s*\+?\s*years?\s*(?:of)?\s*experience',
        r'experience\s*:?\s*(\d+\.?\d*)\s*\+?\s*years?',
        r'(\d+\.?\d*)\s*yrs?\s*(?:of)?\s*experience',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return float(match.group(1))
    return 0.0


def extract_projects(text: str) -> List[str]:
    """Extract project names/descriptions from resume text."""
    projects = []
    lines = text.split('\n')
    in_project_section = False
    for line in lines:
        stripped = line.strip()
        if re.search(r'project', stripped, re.IGNORECASE):
            in_project_section = True
            # Check if the line itself is a project title (not just "Projects" header)
            if len(stripped) > 10 and not stripped.lower().endswith('projects'):
                projects.append(stripped)
            continue
        if in_project_section and stripped:
            # Stop if we hit another section header
            if re.match(r'^[A-Z][A-Za-z\s]+:?\s*$', stripped) and 'project' not in stripped.lower():
                in_project_section = False
                continue
            if len(stripped) > 5:
                projects.append(stripped[:120])
            if len(projects) >= 5:
                break
    return projects


def extract_name(text: str) -> str:
    """Extract candidate name (heuristic: first non-empty line)."""
    for line in text.split('\n'):
        stripped = line.strip()
        if stripped and len(stripped) < 60:
            # Skip lines that look like headers or contact info
            if not re.search(r'@|resume|curriculum|vitae|phone|email|address', stripped, re.IGNORECASE):
                return stripped
    return "Candidate"


def extract_education(text: str) -> str:
    """Extract education info from resume."""
    patterns = [
        r'(B\.?Tech|B\.?E\.?|M\.?Tech|M\.?S\.?|B\.?Sc|M\.?Sc|MBA|Ph\.?D)[^.\n]*',
        r'(Bachelor|Master|Doctor)[^.\n]*',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()[:150]
    return ""


def extract_email(text: str) -> str:
    """Extract email address from resume text."""
    pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    match = re.search(pattern, text)
    if match:
        return match.group(0).strip()
    return ""


def extract_phone(text: str) -> str:
    """Extract phone number from resume text."""
    pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    match = re.search(pattern, text)
    if match:
        return match.group(0).strip()
    return ""


def parse_resume(text: str) -> ResumeData:
    """Parse resume text and extract structured data."""
    if not text or not text.strip():
        return ResumeData(raw_text=text or "")

    return ResumeData(
        name=extract_name(text),
        email=extract_email(text),
        phone=extract_phone(text),
        skills=extract_skills(text),
        experience_years=extract_experience_years(text),
        projects=extract_projects(text),
        education=extract_education(text),
        raw_text=text,
    )
