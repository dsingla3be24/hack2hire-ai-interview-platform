"""
Unit tests for the AI-Powered Mock Interview Platform.
Covers scoring, adaptive difficulty, early termination, and log processing.
"""

import pytest
from app.models import (
    ResumeData, JobDescription, InterviewQuestion, CandidateResponse,
    DifficultyLevel, QuestionType, TurnScore, InterviewState,
    QuestionResponseLog, InterviewLogRequest
)
from app.scorer import score_turn, should_terminate_early
from app.question_engine import adjust_difficulty, get_matching_skills, generate_questions
from app.engine import process_log
from app.report import generate_report

def test_scoring_empty_answer():
    """Verify that empty/short answers receive zero/minimal score."""
    q = InterviewQuestion(
        id=1,
        text="What are lists in Python?",
        question_type=QuestionType.TECHNICAL,
        difficulty=DifficultyLevel.EASY,
        skill_area="python",
        allocated_seconds=90,
        expected_keywords=["list", "mutable"]
    )
    resp = CandidateResponse(
        question_id=1,
        answer_text="   ",
        time_taken_seconds=10,
        allocated_seconds=90
    )
    score = score_turn(q, resp)
    assert score.composite_score == 0.0
    assert "No answer provided" in score.feedback

def test_scoring_keyword_matching():
    """Verify that keyword matching scores correctly."""
    q = InterviewQuestion(
        id=2,
        text="Explain decorators.",
        question_type=QuestionType.TECHNICAL,
        difficulty=DifficultyLevel.MEDIUM,
        skill_area="python",
        allocated_seconds=120,
        expected_keywords=["decorator", "wrapper", "function"]
    )
    # Good response containing keywords
    resp_good = CandidateResponse(
        question_id=2,
        answer_text="A decorator is a wrapper around a function in Python.",
        time_taken_seconds=30,
        allocated_seconds=120
    )
    score_good = score_turn(q, resp_good)
    assert score_good.accuracy > 0.5
    
    # Poor response missing keywords
    resp_bad = CandidateResponse(
        question_id=2,
        answer_text="I don't know much about decorators.",
        time_taken_seconds=10,
        allocated_seconds=120
    )
    score_bad = score_turn(q, resp_bad)
    assert score_bad.accuracy < score_good.accuracy

def test_difficulty_adaptation():
    """Verify that difficulty adjusts based on consecutive performance."""
    # EASY to MEDIUM on 2 consecutive strong scores
    assert adjust_difficulty(DifficultyLevel.EASY, 2, 0) == DifficultyLevel.MEDIUM
    assert adjust_difficulty(DifficultyLevel.EASY, 1, 0) == DifficultyLevel.EASY
    
    # MEDIUM to HARD on 2 consecutive strong scores
    assert adjust_difficulty(DifficultyLevel.MEDIUM, 2, 0) == DifficultyLevel.HARD
    
    # HARD to MEDIUM on 2 consecutive weak scores
    assert adjust_difficulty(DifficultyLevel.HARD, 0, 2) == DifficultyLevel.MEDIUM
    assert adjust_difficulty(DifficultyLevel.HARD, 0, 1) == DifficultyLevel.HARD
    
    # MEDIUM to EASY on 2 consecutive weak scores
    assert adjust_difficulty(DifficultyLevel.MEDIUM, 0, 2) == DifficultyLevel.EASY

def test_early_termination_cumulative_score():
    """Verify early termination on low cumulative average score."""
    turns = [
        TurnScore(question_id=1, accuracy=0.2, clarity=0.2, depth=0.2, relevance=0.2, time_efficiency=0.2, composite_score=0.2, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
        TurnScore(question_id=2, accuracy=0.2, clarity=0.2, depth=0.2, relevance=0.2, time_efficiency=0.2, composite_score=0.2, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
        TurnScore(question_id=3, accuracy=0.2, clarity=0.2, depth=0.2, relevance=0.2, time_efficiency=0.2, composite_score=0.2, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
    ]
    should_stop, reason = should_terminate_early(turns, min_questions=3)
    assert should_stop is True
    assert "cumulative performance" in reason

def test_early_termination_consecutive_weak():
    """Verify early termination on 3 consecutive weak scores (<0.45)."""
    turns = [
        TurnScore(question_id=1, accuracy=0.3, clarity=0.3, depth=0.3, relevance=0.3, time_efficiency=0.3, composite_score=0.3, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
        TurnScore(question_id=2, accuracy=0.3, clarity=0.3, depth=0.3, relevance=0.3, time_efficiency=0.3, composite_score=0.3, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
        TurnScore(question_id=3, accuracy=0.3, clarity=0.3, depth=0.3, relevance=0.3, time_efficiency=0.3, composite_score=0.3, difficulty=DifficultyLevel.EASY, question_type=QuestionType.CONCEPTUAL, skill_area="python"),
    ]
    should_stop, reason = should_terminate_early(turns, min_questions=3)
    assert should_stop is True
    assert "consecutive responses scored below" in reason

def test_process_log_success():
    """Verify that process_log successfully simulates a full interview log."""
    resume = ResumeData(name="John Doe", skills=["python"], experience_years=2.0, projects=[], education="", raw_text="python dev")
    jd = JobDescription(title="Python Developer", required_skills=["python"], experience_required=2.0, responsibilities=[], raw_text="python")
    
    q = InterviewQuestion(
        id=1,
        text="What are lists in Python?",
        question_type=QuestionType.TECHNICAL,
        difficulty=DifficultyLevel.EASY,
        skill_area="python",
        allocated_seconds=90,
        expected_keywords=["list", "mutable"]
    )
    
    responses = [
        QuestionResponseLog(
            question=q,
            answer_text="Lists are mutable sequences in Python. You can append or delete elements.",
            time_taken_seconds=45.0
        )
    ]
    
    request = InterviewLogRequest(
        candidate_id="candidate_test",
        resume=resume,
        jd=jd,
        responses=responses
    )
    
    report = process_log(request)
    assert report.candidate_id == "candidate_test"
    assert report.total_questions == 1
    assert report.readiness_score > 0
    assert report.terminated_early is False
