"""
Interview Engine: Core state machine that orchestrates the entire interview flow.

Manages:
  - Interview state transitions
  - Question generation → response scoring → difficulty adaptation loop
  - Early termination checks
  - Final report generation
"""

from typing import List, Optional, Tuple
from .models import (
    InterviewState, InterviewQuestion, CandidateResponse,
    TurnScore, DifficultyLevel, ResumeData, JobDescription,
    InterviewReport, InterviewLogRequest
)
from .question_engine import generate_questions, adjust_difficulty, get_matching_skills
from .scorer import score_turn, should_terminate_early, STRONG_THRESHOLD, WEAK_THRESHOLD
from .report import generate_report


class InterviewSession:
    """
    Stateful interview session that manages the full interview lifecycle.

    Usage:
        session = InterviewSession(resume, jd, max_questions=10)
        while not session.is_finished():
            question = session.get_current_question()
            # ... present question to candidate, collect response ...
            result = session.submit_answer(answer_text, time_taken)
            if result is None:
                break  # interview terminated
        report = session.get_report()
    """

    def __init__(
        self,
        resume: ResumeData,
        jd: JobDescription,
        max_questions: int = 10,
        candidate_id: str = "candidate",
    ):
        self.resume = resume
        self.jd = jd
        self.max_questions = max(3, min(max_questions, 20))
        self.candidate_id = candidate_id

        self.state = InterviewState()
        self.questions: List[InterviewQuestion] = []
        self.asked_ids: set = set()
        self._finished = False

        # Generate initial batch of questions at EASY difficulty
        self._generate_next_question()

    def _generate_next_question(self) -> Optional[InterviewQuestion]:
        """Generate the next question based on current state."""
        if self.state.total_questions_asked >= self.max_questions:
            self._finished = True
            return None

        batch = generate_questions(
            self.resume,
            self.jd,
            self.state.current_difficulty,
            num_questions=1,
            asked_ids=self.asked_ids,
        )
        if not batch:
            self._finished = True
            return None

        q = batch[0]
        # Re-assign ID to avoid gaps
        q.id = self.state.total_questions_asked + 1
        self.questions.append(q)
        self.asked_ids.add(q.id)
        return q

    def get_current_question(self) -> Optional[InterviewQuestion]:
        """Get the current question to present to the candidate."""
        if self._finished or self.state.terminated_early:
            return None

        idx = self.state.current_question_index
        if idx < len(self.questions):
            return self.questions[idx]

        # Generate a new question if needed
        return self._generate_next_question()

    def submit_answer(
        self,
        answer_text: str,
        time_taken_seconds: float,
    ) -> Optional[TurnScore]:
        """
        Submit the candidate's answer for the current question.
        Returns the TurnScore, or None if interview is over.
        """
        if self._finished or self.state.terminated_early:
            return None

        question = self.get_current_question()
        if question is None:
            return None

        # Create response object
        response = CandidateResponse(
            question_id=question.id,
            answer_text=answer_text,
            time_taken_seconds=time_taken_seconds,
            allocated_seconds=question.allocated_seconds,
        )

        # Score the turn
        turn_score = score_turn(question, response)
        self.state.turn_scores.append(turn_score)
        self.state.total_questions_asked += 1

        # Update cumulative score
        total = sum(t.composite_score for t in self.state.turn_scores)
        self.state.cumulative_score = total / len(self.state.turn_scores)

        # Update consecutive counters for adaptive logic
        if turn_score.composite_score >= STRONG_THRESHOLD:
            self.state.consecutive_strong += 1
            self.state.consecutive_weak = 0
        elif turn_score.composite_score < WEAK_THRESHOLD:
            self.state.consecutive_weak += 1
            self.state.consecutive_strong = 0
        else:
            self.state.consecutive_strong = 0
            self.state.consecutive_weak = 0

        # Adapt difficulty
        new_difficulty = adjust_difficulty(
            self.state.current_difficulty,
            self.state.consecutive_strong,
            self.state.consecutive_weak,
        )
        if new_difficulty != self.state.current_difficulty:
            self.state.current_difficulty = new_difficulty
            # Reset consecutive counters after difficulty change
            self.state.consecutive_strong = 0
            self.state.consecutive_weak = 0

        # Check early termination
        should_stop, reason = should_terminate_early(self.state.turn_scores)
        if should_stop:
            self.state.terminated_early = True
            self.state.termination_reason = reason
            self._finished = True
            return turn_score

        # Advance to next question
        self.state.current_question_index += 1

        # Check if we've reached max questions
        if self.state.total_questions_asked >= self.max_questions:
            self._finished = True

        # Pre-generate next question
        if not self._finished:
            self._generate_next_question()

        return turn_score

    def is_finished(self) -> bool:
        """Check if the interview is complete."""
        return self._finished or self.state.terminated_early

    def get_report(self) -> InterviewReport:
        """Generate the final interview report."""
        return generate_report(
            self.state, self.resume, self.jd, self.candidate_id
        )

    def get_progress(self) -> dict:
        """Get current interview progress."""
        return {
            "questions_asked": self.state.total_questions_asked,
            "max_questions": self.max_questions,
            "current_difficulty": self.state.current_difficulty.value,
            "cumulative_score": round(self.state.cumulative_score * 100, 1),
            "terminated_early": self.state.terminated_early,
        }


def process_log(request: InterviewLogRequest) -> InterviewReport:
    """
    Process and score a complete, structured interview log.
    Saves intermediate states and applies early termination rules.
    """
    from .resume_parser import parse_resume
    from .jd_parser import parse_jd

    if isinstance(request.resume, str):
        resume = parse_resume(request.resume)
    else:
        resume = request.resume

    if isinstance(request.jd, str):
        jd = parse_jd(request.jd)
    else:
        jd = request.jd

    state = InterviewState()

    for item in request.responses:
        # If early termination is already triggered, do not process further turns
        if state.terminated_early:
            break

        question = item.question
        response = CandidateResponse(
            question_id=question.id,
            answer_text=item.answer_text,
            time_taken_seconds=item.time_taken_seconds,
            allocated_seconds=question.allocated_seconds,
        )

        # Score this specific turn
        turn_score = score_turn(question, response)
        state.turn_scores.append(turn_score)
        state.total_questions_asked += 1

        # Update cumulative score (average of turn composite scores)
        total = sum(t.composite_score for t in state.turn_scores)
        state.cumulative_score = total / len(state.turn_scores)

        # Update consecutive performance counters
        if turn_score.composite_score >= STRONG_THRESHOLD:
            state.consecutive_strong += 1
            state.consecutive_weak = 0
        elif turn_score.composite_score < WEAK_THRESHOLD:
            state.consecutive_weak += 1
            state.consecutive_strong = 0
        else:
            state.consecutive_strong = 0
            state.consecutive_weak = 0

        # Adjust difficulty based on counters
        new_diff = adjust_difficulty(
            state.current_difficulty,
            state.consecutive_strong,
            state.consecutive_weak,
        )
        if new_diff != state.current_difficulty:
            state.current_difficulty = new_diff
            state.consecutive_strong = 0
            state.consecutive_weak = 0

        # Check early termination conditions
        should_stop, reason = should_terminate_early(state.turn_scores)
        if should_stop:
            state.terminated_early = True
            state.termination_reason = reason
            break

    return generate_report(state, resume, jd, request.candidate_id)

