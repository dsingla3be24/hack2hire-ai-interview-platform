"""
Pydantic models for the AI-Powered Mock Interview Platform.
Defines data structures for resume, JD, questions, scoring, and reports.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union
from enum import Enum


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionType(str, Enum):
    TECHNICAL = "technical"
    CONCEPTUAL = "conceptual"
    BEHAVIORAL = "behavioral"
    SCENARIO = "scenario"


class ReadinessCategory(str, Enum):
    STRONG = "Strong"
    AVERAGE = "Average"
    NEEDS_IMPROVEMENT = "Needs Improvement"


class ResumeData(BaseModel):
    """Parsed resume data."""
    name: str = ""
    email: str = ""
    phone: str = ""
    skills: List[str] = Field(default_factory=list)
    experience_years: float = 0.0
    projects: List[str] = Field(default_factory=list)
    education: str = ""
    raw_text: str = ""


class JobDescription(BaseModel):
    """Parsed JD data."""
    title: str = ""
    required_skills: List[str] = Field(default_factory=list)
    experience_required: float = 0.0
    responsibilities: List[str] = Field(default_factory=list)
    raw_text: str = ""


class InterviewQuestion(BaseModel):
    """A single interview question."""
    id: int
    text: str
    question_type: QuestionType
    difficulty: DifficultyLevel
    skill_area: str
    allocated_seconds: int = 120  # default 2 min per question
    expected_keywords: List[str] = Field(default_factory=list)


class CandidateResponse(BaseModel):
    """A candidate's response to a question."""
    question_id: int
    answer_text: str
    time_taken_seconds: float
    allocated_seconds: int


class TurnScore(BaseModel):
    """Score breakdown for a single turn."""
    question_id: int
    accuracy: float = Field(ge=0.0, le=1.0)
    clarity: float = Field(ge=0.0, le=1.0)
    depth: float = Field(ge=0.0, le=1.0)
    relevance: float = Field(ge=0.0, le=1.0)
    time_efficiency: float = Field(ge=0.0, le=1.0)
    composite_score: float = Field(ge=0.0, le=1.0)
    difficulty: DifficultyLevel
    question_type: QuestionType
    skill_area: str
    feedback: str = ""


class InterviewState(BaseModel):
    """Current state of the interview simulation."""
    current_question_index: int = 0
    current_difficulty: DifficultyLevel = DifficultyLevel.EASY
    consecutive_strong: int = 0
    consecutive_weak: int = 0
    cumulative_score: float = 0.0
    turn_scores: List[TurnScore] = Field(default_factory=list)
    terminated_early: bool = False
    termination_reason: str = ""
    total_questions_asked: int = 0


class SkillPerformance(BaseModel):
    """Performance breakdown per skill area."""
    skill: str
    score: float
    category: ReadinessCategory
    questions_asked: int


class InterviewReport(BaseModel):
    """Final interview report."""
    candidate_id: str
    readiness_score: float = Field(ge=0.0, le=100.0)
    readiness_category: ReadinessCategory
    skill_breakdown: List[SkillPerformance]
    strengths: List[str]
    weaknesses: List[str]
    actionable_feedback: List[str]
    hiring_readiness: str
    total_questions: int
    terminated_early: bool
    termination_reason: str
    turn_details: List[TurnScore]
    difficulty_progression: List[str]


class QuestionResponseLog(BaseModel):
    """Log of a single question and its response."""
    question: InterviewQuestion
    answer_text: str
    time_taken_seconds: float


class InterviewLogRequest(BaseModel):
    """Request model for batch scoring/simulation of an interview log."""
    candidate_id: str = "candidate"
    resume: Union[str, ResumeData] = Field(
        description="Candidate resume as raw text or structured ResumeData object"
    )
    jd: Union[str, JobDescription] = Field(
        description="Job description as raw text or structured JobDescription object"
    )
    responses: List[QuestionResponseLog]

