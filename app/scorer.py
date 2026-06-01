"""
Scorer: Evaluates candidate responses across five dimensions:
  - Accuracy (keyword matching + relevance)
  - Clarity (readability, structure)
  - Depth (detail level, concept coverage)
  - Relevance (on-topic assessment)
  - Time Efficiency (response time vs allocated time)

Produces a composite score for each turn.
"""

import re
import math
from typing import List
from .models import (
    InterviewQuestion, CandidateResponse, TurnScore,
    DifficultyLevel, QuestionType
)


# ──────────────────────────────────────────────
# Scoring weights (sum to 1.0)
# ──────────────────────────────────────────────
WEIGHTS = {
    "accuracy": 0.30,
    "clarity": 0.15,
    "depth": 0.20,
    "relevance": 0.20,
    "time_efficiency": 0.15,
}

# Thresholds
STRONG_THRESHOLD = 0.75
WEAK_THRESHOLD = 0.45
EARLY_TERMINATION_THRESHOLD = 0.30  # cumulative avg below this → terminate


def _normalize(value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Clamp value between min and max."""
    return max(min_val, min(max_val, value))


def score_accuracy(answer: str, expected_keywords: List[str]) -> float:
    """
    Score accuracy based on how many expected keywords appear in the answer.
    Uses fuzzy substring matching for partial credit.
    """
    if not expected_keywords:
        # No keywords defined → score based on answer length (basic heuristic)
        word_count = len(answer.split())
        if word_count < 5:
            return 0.2
        elif word_count < 20:
            return 0.5
        else:
            return 0.7

    answer_lower = answer.lower()
    matched = 0
    for keyword in expected_keywords:
        kw_lower = keyword.lower()
        if kw_lower in answer_lower:
            matched += 1
        else:
            # Partial match: check if any significant portion appears
            parts = kw_lower.split()
            if any(part in answer_lower for part in parts if len(part) > 3):
                matched += 0.5

    return _normalize(matched / max(len(expected_keywords), 1))


def score_clarity(answer: str) -> float:
    """
    Score clarity based on:
    - Sentence structure (has proper sentences)
    - Word count (not too short, not rambling)
    - Absence of filler patterns
    """
    word_count = len(answer.split())
    sentence_count = len(re.findall(r'[.!?]+', answer)) or 1

    # Penalize very short answers
    if word_count < 10:
        length_score = 0.2
    elif word_count < 30:
        length_score = 0.5
    elif word_count <= 200:
        length_score = 1.0
    else:
        # Slightly penalize very verbose answers
        length_score = max(0.6, 1.0 - (word_count - 200) / 500)

    # Average words per sentence (ideal: 10-25)
    avg_sentence_length = word_count / sentence_count
    if 10 <= avg_sentence_length <= 25:
        structure_score = 1.0
    elif avg_sentence_length < 5:
        structure_score = 0.4
    else:
        structure_score = 0.7

    # Filler penalty
    fillers = re.findall(
        r'\b(um|uh|like|basically|actually|you know|i mean|kind of|sort of)\b',
        answer.lower()
    )
    filler_ratio = len(fillers) / max(word_count, 1)
    filler_score = max(0.3, 1.0 - filler_ratio * 10)

    return _normalize(0.4 * length_score + 0.3 * structure_score + 0.3 * filler_score)


def score_depth(answer: str, difficulty: DifficultyLevel) -> float:
    """
    Score depth based on:
    - Answer length relative to difficulty
    - Presence of examples, explanations, trade-offs
    """
    word_count = len(answer.split())

    # Expected minimum word count by difficulty
    min_words = {"easy": 20, "medium": 40, "hard": 60}
    expected_min = min_words.get(difficulty.value, 30)

    length_ratio = min(word_count / expected_min, 1.5)
    length_score = _normalize(length_ratio / 1.5)

    # Depth indicators
    depth_patterns = [
        r'\bfor example\b', r'\bsuch as\b', r'\bbecause\b', r'\btherefore\b',
        r'\bhowever\b', r'\btrade.?off\b', r'\badvantage\b', r'\bdisadvantage\b',
        r'\bin practice\b', r'\breal.?world\b', r'\bcomplex\b', r'\bscenario\b',
        r'\bfirst\b.*\bsecond\b', r'\bstep\b', r'\bprocess\b',
        r'\bperformance\b', r'\bscalability\b', r'\btime complexity\b',
    ]
    depth_count = sum(1 for p in depth_patterns if re.search(p, answer, re.IGNORECASE))
    depth_indicator_score = _normalize(depth_count / 5)

    return _normalize(0.5 * length_score + 0.5 * depth_indicator_score)


def score_relevance(answer: str, question: InterviewQuestion) -> float:
    """
    Score relevance by checking if the answer addresses the question topic.
    """
    answer_lower = answer.lower()
    question_lower = question.text.lower()

    # Extract key terms from the question
    question_words = set(re.findall(r'\b[a-z]{4,}\b', question_lower))
    # Remove common stop words
    stop_words = {
        'what', 'when', 'where', 'which', 'about', 'would', 'could', 'should',
        'have', 'does', 'explain', 'describe', 'discuss', 'with', 'your',
        'this', 'that', 'these', 'those', 'from', 'into', 'between', 'through',
        'give', 'using', 'each', 'tell',
    }
    key_terms = question_words - stop_words

    if not key_terms:
        return 0.6  # neutral score

    # Check how many question key terms appear in the answer
    matches = sum(1 for term in key_terms if term in answer_lower)
    ratio = matches / max(len(key_terms), 1)

    # Also check skill-area keywords
    skill_in_answer = question.skill_area.lower() in answer_lower
    keyword_bonus = 0.15 if skill_in_answer else 0.0

    return _normalize(ratio + keyword_bonus)


def score_time_efficiency(
    time_taken: float,
    allocated_seconds: int,
) -> float:
    """
    Score time efficiency:
    - Under 80% of allocated time: full score (1.0)
    - 80-100%: slight decrease
    - Over 100%: significant penalty
    - Very fast (<20%): might indicate low effort → slight penalty
    """
    if allocated_seconds <= 0:
        return 0.5

    ratio = time_taken / allocated_seconds

    if ratio <= 0.1:
        # Suspiciously fast → probably low effort
        return 0.3
    elif ratio <= 0.2:
        return 0.6
    elif ratio <= 0.8:
        return 1.0
    elif ratio <= 1.0:
        # Gradual decrease
        return 1.0 - (ratio - 0.8) * 1.0  # 1.0 → 0.8
    elif ratio <= 1.5:
        # Over time
        return max(0.2, 0.8 - (ratio - 1.0) * 1.2)
    else:
        # Way over time
        return 0.1


def score_turn(
    question: InterviewQuestion,
    response: CandidateResponse,
) -> TurnScore:
    """
    Score a single interview turn across all dimensions.
    Returns a TurnScore with composite score and per-dimension breakdown.
    """
    answer = response.answer_text.strip()

    # Handle empty/blank answers
    if not answer or len(answer.strip()) < 3:
        return TurnScore(
            question_id=question.id,
            accuracy=0.0,
            clarity=0.0,
            depth=0.0,
            relevance=0.0,
            time_efficiency=0.0,
            composite_score=0.0,
            difficulty=question.difficulty,
            question_type=question.question_type,
            skill_area=question.skill_area,
            feedback="No answer provided. Please attempt all questions.",
        )

    accuracy = score_accuracy(answer, question.expected_keywords)
    clarity = score_clarity(answer)
    depth = score_depth(answer, question.difficulty)
    relevance = score_relevance(answer, question)
    time_eff = score_time_efficiency(
        response.time_taken_seconds, response.allocated_seconds
    )

    composite = (
        WEIGHTS["accuracy"] * accuracy +
        WEIGHTS["clarity"] * clarity +
        WEIGHTS["depth"] * depth +
        WEIGHTS["relevance"] * relevance +
        WEIGHTS["time_efficiency"] * time_eff
    )

    # Difficulty multiplier: harder questions weigh more
    diff_multiplier = {"easy": 1.0, "medium": 1.1, "hard": 1.2}
    weighted_composite = _normalize(
        composite * diff_multiplier.get(question.difficulty.value, 1.0)
    )

    # Generate per-turn feedback
    feedback_parts = []
    if accuracy < 0.5:
        feedback_parts.append("Consider covering more key concepts in your answer.")
    if clarity < 0.5:
        feedback_parts.append("Work on structuring your response more clearly.")
    if depth < 0.5:
        feedback_parts.append("Try to provide more detailed explanations with examples.")
    if relevance < 0.5:
        feedback_parts.append("Stay focused on the specific question asked.")
    if time_eff < 0.5:
        feedback_parts.append("Manage your response time more effectively.")
    if not feedback_parts:
        feedback_parts.append("Good response! Keep up this level of quality.")

    return TurnScore(
        question_id=question.id,
        accuracy=round(accuracy, 3),
        clarity=round(clarity, 3),
        depth=round(depth, 3),
        relevance=round(relevance, 3),
        time_efficiency=round(time_eff, 3),
        composite_score=round(weighted_composite, 3),
        difficulty=question.difficulty,
        question_type=question.question_type,
        skill_area=question.skill_area,
        feedback=" ".join(feedback_parts),
    )


def should_terminate_early(
    turn_scores: List[TurnScore],
    min_questions: int = 3,
) -> tuple[bool, str]:
    """
    Determine if the interview should be terminated early.

    Rules:
    - At least `min_questions` must be answered before early termination.
    - Cumulative average score below EARLY_TERMINATION_THRESHOLD → terminate.
    - 3+ consecutive scores below WEAK_THRESHOLD → terminate.
    """
    if len(turn_scores) < min_questions:
        return False, ""

    # Check cumulative average
    avg_score = sum(t.composite_score for t in turn_scores) / len(turn_scores)
    if avg_score < EARLY_TERMINATION_THRESHOLD:
        return True, (
            f"Interview terminated early: cumulative performance "
            f"({avg_score:.0%}) fell below the minimum threshold "
            f"({EARLY_TERMINATION_THRESHOLD:.0%})."
        )

    # Check consecutive weak scores
    consecutive_weak = 0
    for t in reversed(turn_scores):
        if t.composite_score < WEAK_THRESHOLD:
            consecutive_weak += 1
        else:
            break
    if consecutive_weak >= 3:
        return True, (
            f"Interview terminated early: {consecutive_weak} consecutive "
            f"responses scored below {WEAK_THRESHOLD:.0%}."
        )

    return False, ""
