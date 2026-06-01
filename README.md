# Aether: Hack2Hire AI-Powered Mock Interview Platform

Aether is an AI-powered mock interview platform built for the Hack2Hire Interview Hackathon. It simulates a real interview loop: resume and JD analysis, role-aligned question generation, timed answers, adaptive difficulty, early termination rules, objective scoring, and final hiring-readiness reporting.

The Streamlit experience includes a 3D interview cockpit hero built with Three.js, with a canvas fallback when WebGL/CDN loading is unavailable.

---

## Hack2Hire Capability Map

| Requirement | Implementation |
| --- | --- |
| Analyze candidate resume | `app/resume_parser.py` extracts name, email, phone, skills, experience, projects, and education. The UI auto-fills detected candidate details. |
| Accept job description | `app/jd_parser.py` extracts job title, required skills, experience requirement, and responsibilities. |
| Ask relevant questions | `app/question_engine.py` selects technical, conceptual, behavioral, and scenario questions from resume/JD overlap and selected interest areas. |
| Easy to Medium to Hard difficulty | `DifficultyLevel` controls question bank selection and per-question time allocation. |
| Dynamic adaptation | `app/engine.py` tracks strong/weak answer streaks and raises, lowers, or stabilizes difficulty. |
| Strict time constraints | `app/scorer.py` scores `time_efficiency` and penalizes overtime, empty, skipped, or suspiciously fast answers. |
| Early termination | `should_terminate_early` ends the interview when cumulative score or consecutive weak answers fall below thresholds. |
| Objective scoring | Each answer is scored for accuracy, clarity, depth, relevance, and time efficiency using predefined rules. |
| Final readiness score | `app/report.py` generates 0-100 readiness score, Strong/Average/Needs Improvement category, and hiring-readiness indicator. |
| Required outputs | Final report includes skill breakdown, strengths, weaknesses, actionable feedback, difficulty progression, and export options. |

---

## System Architecture

Aether separates the interview flow, scoring engine, and visualization layers into modular components:

```mermaid
graph TD
    A[Streamlit UI / REST Client] -->|Submit Answer| B[Interview Session Engine]
    B -->|Check State| C[Scoring Engine]
    C -->|Accuracy, Clarity, Depth, Relevance, Time| C
    B -->|Adapt Difficulty| D[Question Engine]
    B -->|Check Rules| E[Early Termination Handler]
    B -->|Generate| F[Report Generator]
    F -->|Jinja2 + WeasyPrint| G[Premium PDF Report]
    F -->|JSON / MD| H[Structured Formats]
```

- **`app/models.py`**: Centralized Pydantic schemas validating input logs, questions, scoring results, and reports.
- **`app/scorer.py`**: Multi-dimensional evaluator analyzing response accuracy (keyword matching), clarity (filler ratio, structure), depth (concept depth by difficulty), relevance (question topic match), and time management.
- **`app/question_engine.py`**: Dynamic question bank that retrieves relevant questions based on resume-job description overlap and adapts difficulty.
- **`app/engine.py`**: The state machine maintaining interview session progress, turn counters, cumulative scores, and early termination.
- **`app/report.py`**: Renders comprehensive analytics, highlights candidate strengths and weaknesses, generates development feedback, and compiles premium PDF documents using Jinja2 and WeasyPrint.
- **`app/main.py`**: High-performance FastAPI server exposing the `/process` API endpoint for batch log ingestion and simulation.
- **`streamlit_app.py`**: 3D Streamlit interview cockpit with resume/JD intake, auto-detected profile details, role and interest controls, live timed interview, and final analytics.

---

## Screen Recording (Mandatory for Hackathon)

Below is the placeholder for the screen-recording demonstrating the live, working mock interview platform (including candidate details onboarding, resume/JD analysis, AI Match Score dashboard, circular countdown timer simulation, anti-cheat termination, and final evaluation reports):

<!-- Replace the link below with your actual screen recording upload URL (e.g. Loom, YouTube, or GitHub asset embed) -->
[Click here to watch the Live Walkthrough Video](YOUR_VIDEO_URL_HERE)

---

## Setup & Installation

### 1. System Prerequisites (macOS)
The PDF report generator utilizes `weasyprint` which depends on system libraries for font configuration, rendering, and dynamic binding. Install them via Homebrew:
```bash
brew install pango cairo gobject-introspection libffi
```

### 2. Python Environment Setup
Create a virtual environment and install the required dependencies:
```bash
# Create and activate environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Running the Platform

### Option A: Streamlit Interactive UI
Launch the interactive portal for setup, live interview playback, and download dashboards:
```bash
streamlit run streamlit_app.py
```
By default, the dashboard will open at `http://localhost:8501`.

### Option B: FastAPI Server
Expose the simulation engine as a REST API:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
View the interactive API documentation at `http://localhost:8000/docs`.

---

## API Reference

### `POST /process`
Simulate and score a complete interview log.

#### Request Schema
```json
{
  "candidate_id": "John Doe",
  "resume": "Software engineer with 3 years of experience in python, django, rest, sql.",
  "jd": "Senior Python Developer. Requirements: python, fastapi, docker, postgresql.",
  "responses": [
    {
      "question": {
        "id": 1,
        "text": "What are the key differences between a list and a tuple in Python?",
        "question_type": "technical",
        "difficulty": "easy",
        "skill_area": "python",
        "allocated_seconds": 90,
        "expected_keywords": ["mutable", "immutable", "performance"]
      },
      "answer_text": "Lists are mutable and tuples are immutable sequences in Python.",
      "time_taken_seconds": 35.0
    }
  ]
}
```

#### Response Schema
Returns a comprehensive `InterviewReport` containing:
- **`readiness_score`**: Cumulative readiness score (0-100).
- **`readiness_category`**: Performance rating (`Strong`, `Average`, or `Needs Improvement`).
- **`skill_breakdown`**: Individual skill scoring and category groupings.
- **`strengths` & `weaknesses`**: Formulated list of strong and weak indicators.
- **`actionable_feedback`**: Targeted study and development advice.
- **`hiring_readiness`**: Clear suggestion on advancing the candidate.
- **`terminated_early`**: Boolean flag indicating if early termination rules were met.
- **`turn_details`**: In-depth score breakdowns for each question.

---

## Running Unit Tests

Verify that scoring rules, adaptive adjustments, and early termination logic work correctly:
```bash
python3 -m pytest tests/
```
