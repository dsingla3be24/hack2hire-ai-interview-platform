"""
Report Generator: Produces the final Interview Report with:
  - Readiness Score (0-100)
  - Skill-wise breakdown
  - Strengths & weaknesses
  - Actionable feedback
  - Hiring readiness indicator
"""

from typing import List, Dict
from collections import defaultdict
from .models import (
    InterviewReport, InterviewState, TurnScore,
    SkillPerformance, ReadinessCategory, JobDescription,
    ResumeData
)


def _categorize_score(score: float) -> ReadinessCategory:
    """Map a 0-1 score to a readiness category."""
    if score >= 0.75:
        return ReadinessCategory.STRONG
    elif score >= 0.45:
        return ReadinessCategory.AVERAGE
    else:
        return ReadinessCategory.NEEDS_IMPROVEMENT


def _generate_pdf_report_pymupdf(report: InterviewReport) -> bytes:
    """Generate a dependency-light PDF report using PyMuPDF."""
    from datetime import datetime
    import textwrap
    import fitz

    doc = fitz.open()
    width, height = 595, 842
    margin = 46
    y = margin
    line_height = 14
    body_width = 92

    def clean(value) -> str:
        return str(value).replace("\u2014", "-").replace("\u2013", "-").encode("latin-1", "replace").decode("latin-1")

    def add_page():
        nonlocal y
        page = doc.new_page(width=width, height=height)
        y = margin
        return page

    page = add_page()

    def ensure_space(lines_needed=1):
        nonlocal page
        if y + lines_needed * line_height > height - margin:
            page = add_page()

    def write(text, size=10.5, color=(0.18, 0.22, 0.28), bold=False, gap=3, width_chars=body_width):
        nonlocal y
        font = "helv"
        wrapped = textwrap.wrap(clean(text), width=width_chars) or [""]
        ensure_space(len(wrapped) + 1)
        for line in wrapped:
            page.insert_text((margin, y), line, fontsize=size, fontname=font, color=color)
            y += line_height if size <= 11 else size + 5
        y += gap

    def heading(text):
        nonlocal y
        ensure_space(3)
        y += 7
        page.draw_line((margin, y), (width - margin, y), color=(0.84, 0.87, 0.91), width=0.8)
        y += 19
        write(text, size=13.5, color=(0.08, 0.11, 0.18), bold=True, gap=4, width_chars=70)

    page.draw_rect((0, 0, width, 88), color=(0.10, 0.26, 0.56), fill=(0.10, 0.26, 0.56))
    page.insert_text((margin, 42), "Hack2Hire Interview Readiness Report", fontsize=20, fontname="helv", color=(1, 1, 1))
    page.insert_text((margin, 68), f"Candidate: {clean(report.candidate_id)} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", fontsize=9.5, fontname="helv", color=(0.88, 0.93, 1))
    y = 118

    write(f"Readiness Score: {report.readiness_score:.0f}/100", size=18, color=(0.10, 0.26, 0.56), gap=2)
    write(f"Category: {report.readiness_category.value}", size=12, color=(0.04, 0.47, 0.43), gap=2)
    write(f"Questions evaluated: {report.total_questions}", size=11, gap=7)
    write(f"Hiring readiness: {report.hiring_readiness}", size=10.5, gap=8)

    if report.terminated_early:
        write(f"Early termination: {report.termination_reason}", size=10.5, color=(0.72, 0.25, 0.05), gap=8)

    heading("Performance by Skill Area")
    if report.skill_breakdown:
        for skill in report.skill_breakdown:
            write(
                f"{skill.skill}: {skill.score:.0f}% | {skill.category.value} | {skill.questions_asked} question(s)",
                size=10.2,
                gap=2,
            )
    else:
        write("No skill breakdown was generated.", size=10.2)

    heading("Strengths")
    for item in report.strengths or ["No major strengths were detected."]:
        write(f"- {item}", size=10.2, gap=2)

    heading("Weaknesses")
    for item in report.weaknesses or ["No major weaknesses were detected."]:
        write(f"- {item}", size=10.2, gap=2)

    heading("Actionable Feedback")
    for item in report.actionable_feedback or ["Complete more interview turns to unlock detailed feedback."]:
        write(f"- {item}", size=10.2, gap=2)

    heading("Question-Level Evaluation")
    for turn in report.turn_details:
        write(
            f"Question {turn.question_id} - {turn.skill_area.title()} ({turn.difficulty.value.title()}) - Composite {turn.composite_score * 100:.0f}%",
            size=11,
            color=(0.10, 0.26, 0.56),
            gap=2,
        )
        write(
            "Accuracy {0:.0f}% | Clarity {1:.0f}% | Depth {2:.0f}% | Relevance {3:.0f}% | Time Efficiency {4:.0f}%".format(
                turn.accuracy * 100,
                turn.clarity * 100,
                turn.depth * 100,
                turn.relevance * 100,
                turn.time_efficiency * 100,
            ),
            size=9.8,
            gap=1,
        )
        write(f"Feedback: {turn.feedback}", size=9.8, gap=6)

    for page_index, pdf_page in enumerate(doc, start=1):
        pdf_page.insert_text(
            (margin, height - 24),
            f"Hack2Hire AI Mock Interview Platform | Page {page_index} of {doc.page_count}",
            fontsize=8,
            fontname="helv",
            color=(0.45, 0.50, 0.58),
        )

    return doc.tobytes()


def compute_skill_breakdown(turn_scores: List[TurnScore]) -> List[SkillPerformance]:
    """Aggregate scores by skill area."""
    skill_scores: Dict[str, List[float]] = defaultdict(list)
    for ts in turn_scores:
        skill_scores[ts.skill_area].append(ts.composite_score)

    breakdown = []
    for skill, scores in sorted(skill_scores.items()):
        avg = sum(scores) / len(scores)
        breakdown.append(SkillPerformance(
            skill=skill.title(),
            score=round(avg * 100, 1),
            category=_categorize_score(avg),
            questions_asked=len(scores),
        ))
    return breakdown


def identify_strengths(
    skill_breakdown: List[SkillPerformance],
    turn_scores: List[TurnScore],
) -> List[str]:
    """Identify candidate's strengths."""
    strengths = []

    # Top-performing skills
    strong_skills = [
        sp for sp in skill_breakdown
        if sp.category == ReadinessCategory.STRONG
    ]
    for sp in strong_skills:
        strengths.append(f"Strong performance in {sp.skill} ({sp.score:.0f}/100)")

    # Consistency
    if turn_scores:
        scores = [t.composite_score for t in turn_scores]
        variance = sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores)
        if variance < 0.02 and sum(scores)/len(scores) > 0.6:
            strengths.append("Consistent performance across questions")

    # Good time management
    time_scores = [t.time_efficiency for t in turn_scores if t.time_efficiency > 0]
    if time_scores:
        avg_time = sum(time_scores) / len(time_scores)
        if avg_time > 0.8:
            strengths.append("Excellent time management during responses")

    # Depth of answers
    depth_scores = [t.depth for t in turn_scores]
    if depth_scores:
        avg_depth = sum(depth_scores) / len(depth_scores)
        if avg_depth > 0.7:
            strengths.append("Demonstrates strong depth of knowledge in responses")

    if not strengths:
        strengths.append("Shows effort and willingness to attempt all questions")

    return strengths


def identify_weaknesses(
    skill_breakdown: List[SkillPerformance],
    turn_scores: List[TurnScore],
) -> List[str]:
    """Identify areas for improvement."""
    weaknesses = []

    # Weak skills
    weak_skills = [
        sp for sp in skill_breakdown
        if sp.category == ReadinessCategory.NEEDS_IMPROVEMENT
    ]
    for sp in weak_skills:
        weaknesses.append(f"Needs improvement in {sp.skill} ({sp.score:.0f}/100)")

    # Time management issues
    overtime_count = sum(1 for t in turn_scores if t.time_efficiency < 0.5)
    if overtime_count > len(turn_scores) * 0.3:
        weaknesses.append("Frequently exceeded allocated response time")

    # Clarity issues
    clarity_scores = [t.clarity for t in turn_scores]
    if clarity_scores:
        avg_clarity = sum(clarity_scores) / len(clarity_scores)
        if avg_clarity < 0.5:
            weaknesses.append("Response clarity needs improvement - structure answers better")

    # Accuracy issues
    accuracy_scores = [t.accuracy for t in turn_scores]
    if accuracy_scores:
        avg_accuracy = sum(accuracy_scores) / len(accuracy_scores)
        if avg_accuracy < 0.5:
            weaknesses.append("Answers often miss key concepts - review fundamentals")

    return weaknesses


def generate_actionable_feedback(
    skill_breakdown: List[SkillPerformance],
    turn_scores: List[TurnScore],
    jd: JobDescription,
) -> List[str]:
    """Generate specific, actionable feedback for improvement."""
    feedback = []

    # Skill-specific feedback
    for sp in skill_breakdown:
        if sp.category == ReadinessCategory.NEEDS_IMPROVEMENT:
            feedback.append(
                f"📚 Study {sp.skill}: Focus on core concepts and practice "
                f"explaining them clearly. Consider building small projects "
                f"to strengthen practical understanding."
            )
        elif sp.category == ReadinessCategory.AVERAGE:
            feedback.append(
                f"📈 Level up {sp.skill}: Good foundation — now deepen your "
                f"knowledge by studying advanced patterns and real-world "
                f"use cases."
            )

    # Time management advice
    time_scores = [t.time_efficiency for t in turn_scores]
    if time_scores:
        avg_time = sum(time_scores) / len(time_scores)
        if avg_time < 0.6:
            feedback.append(
                "⏱️ Practice timed responses: Set a timer during mock interviews "
                "to build concise communication habits."
            )

    # Depth advice
    depth_scores = [t.depth for t in turn_scores]
    if depth_scores:
        avg_depth = sum(depth_scores) / len(depth_scores)
        if avg_depth < 0.5:
            feedback.append(
                "🔍 Add depth to answers: Use the STAR method for behavioral "
                "questions and include examples, trade-offs, and real-world "
                "scenarios in technical answers."
            )

    # JD alignment
    if jd.required_skills:
        weak_jd_skills = [
            sp.skill.lower() for sp in skill_breakdown
            if sp.category == ReadinessCategory.NEEDS_IMPROVEMENT
        ]
        overlapping_weak = [
            s for s in jd.required_skills
            if s.lower() in weak_jd_skills
        ]
        if overlapping_weak:
            feedback.append(
                f"🎯 Priority focus: The role requires strong {', '.join(overlapping_weak[:3])} "
                f"skills. Dedicate extra preparation time to these areas."
            )

    if not feedback:
        feedback.append(
            "✅ Great performance! Continue practicing to maintain your edge. "
            "Consider mock interviews with peers for additional perspectives."
        )

    return feedback


def determine_hiring_readiness(
    readiness_score: float,
    skill_breakdown: List[SkillPerformance],
    terminated_early: bool,
) -> str:
    """Determine hiring readiness based on overall performance."""
    if terminated_early:
        return "Not Ready - Interview was terminated early due to insufficient performance."

    critical_weak = sum(
        1 for sp in skill_breakdown
        if sp.category == ReadinessCategory.NEEDS_IMPROVEMENT
    )

    if readiness_score >= 80 and critical_weak == 0:
        return "Highly Ready - Strong candidate for the role. Recommend advancing to next round."
    elif readiness_score >= 65:
        return "Moderately Ready - Shows potential but has areas to improve. Consider with reservations."
    elif readiness_score >= 50:
        return "Partially Ready - Significant gaps exist. Recommend additional preparation before reapplying."
    else:
        return "Not Ready - Fundamental skills need strengthening. Recommend focused study plan."


def generate_report(
    state: InterviewState,
    resume: ResumeData,
    jd: JobDescription,
    candidate_id: str = "candidate",
) -> InterviewReport:
    """Generate the complete interview report."""
    turn_scores = state.turn_scores

    # Calculate readiness score (0-100)
    if turn_scores:
        raw_avg = sum(t.composite_score for t in turn_scores) / len(turn_scores)
        readiness_score = round(raw_avg * 100, 1)
    else:
        readiness_score = 0.0

    readiness_category = _categorize_score(readiness_score / 100)
    skill_breakdown = compute_skill_breakdown(turn_scores)
    strengths = identify_strengths(skill_breakdown, turn_scores)
    weaknesses = identify_weaknesses(skill_breakdown, turn_scores)
    actionable_feedback = generate_actionable_feedback(skill_breakdown, turn_scores, jd)
    hiring_readiness = determine_hiring_readiness(
        readiness_score, skill_breakdown, state.terminated_early
    )
    difficulty_progression = [t.difficulty.value for t in turn_scores]

    return InterviewReport(
        candidate_id=candidate_id,
        readiness_score=readiness_score,
        readiness_category=readiness_category,
        skill_breakdown=skill_breakdown,
        strengths=strengths,
        weaknesses=weaknesses,
        actionable_feedback=actionable_feedback,
        hiring_readiness=hiring_readiness,
        total_questions=len(turn_scores),
        terminated_early=state.terminated_early,
        termination_reason=state.termination_reason,
        turn_details=turn_scores,
        difficulty_progression=difficulty_progression,
    )


def generate_pdf_report(report: InterviewReport) -> bytes:
    """
    Generate a premium PDF report.

    Uses WeasyPrint when native system libraries are available and falls back
    to PyMuPDF when the host cannot load GTK/Pango dependencies.
    """
    import os
    import sys
    from datetime import datetime
    from jinja2 import Template

    # Ensure Homebrew library search path for cffi / macOS dynamic loader
    if sys.platform == "darwin":
        os.environ["DYLD_LIBRARY_PATH"] = "/opt/homebrew/lib" + (
            ":" + os.environ.get("DYLD_LIBRARY_PATH", "")
            if os.environ.get("DYLD_LIBRARY_PATH")
            else ""
        )

    try:
        from weasyprint import HTML
    except Exception:
        return _generate_pdf_report_pymupdf(report)

    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Interview Report - {{ report.candidate_id }}</title>
        <style>
            @page {
                size: A4;
                margin: 20mm;
                @bottom-right {
                    content: "Page " counter(page) " of " counter(pages);
                    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                    font-size: 8pt;
                    color: #718096;
                }
                @bottom-left {
                    content: "Hack2Hire AI Mock Interview Engine";
                    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                    font-size: 8pt;
                    color: #718096;
                }
            }
            body {
                font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                color: #2d3748;
                line-height: 1.6;
                font-size: 10pt;
            }
            .header {
                border-bottom: 2px solid #4f46e5;
                padding-bottom: 15px;
                margin-bottom: 25px;
            }
            .header h1 {
                margin: 0;
                font-size: 22pt;
                color: #1a202c;
                font-weight: 800;
            }
            .header p {
                margin: 5px 0 0 0;
                color: #718096;
                font-size: 10pt;
            }
            .grid {
                display: block;
                margin-bottom: 20px;
                clear: both;
            }
            .card {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 12px;
                width: 21%;
                float: left;
                margin-right: 2%;
                text-align: center;
            }
            .card-last {
                margin-right: 0;
            }
            .card-title {
                font-size: 7.5pt;
                text-transform: uppercase;
                letter-spacing: 1px;
                color: #718096;
                margin-bottom: 5px;
            }
            .card-value {
                font-size: 18pt;
                font-weight: 700;
                color: #1a202c;
            }
            .score-highlight {
                color: #4f46e5;
            }
            .section-title {
                font-size: 13pt;
                color: #1a202c;
                border-bottom: 1px solid #e2e8f0;
                padding-bottom: 5px;
                margin-top: 25px;
                margin-bottom: 12px;
                font-weight: 700;
                clear: both;
            }
            .badge {
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 8pt;
                font-weight: 600;
                display: inline-block;
            }
            .badge-strong { background: #d1fae5; color: #065f46; }
            .badge-average { background: #fef3c7; color: #92400e; }
            .badge-needs_improvement { background: #fee2e2; color: #991b1b; }
            
            .pill {
                padding: 8px 12px;
                border-radius: 6px;
                margin-bottom: 8px;
                font-size: 9pt;
            }
            .pill-strength {
                background: #f0fdf4;
                border-left: 4px solid #10b981;
                color: #166534;
            }
            .pill-weakness {
                background: #fef2f2;
                border-left: 4px solid #ef4444;
                color: #991b1b;
            }
            .table {
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 20px;
            }
            .table th, .table td {
                padding: 10px;
                border: 1px solid #e2e8f0;
                text-align: left;
            }
            .table th {
                background: #f1f5f9;
                font-weight: 600;
            }
            .turn-detail {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 12px;
                margin-bottom: 12px;
                page-break-inside: avoid;
            }
            .turn-header {
                font-weight: 700;
                margin-bottom: 5px;
                color: #4f46e5;
            }
            .turn-metrics {
                font-size: 8.5pt;
                color: #718096;
                margin-bottom: 5px;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Interview Performance & Readiness Report</h1>
            <p>Candidate: <strong>{{ report.candidate_id }}</strong> | Evaluation Date: {{ date_str }}</p>
        </div>

        <div class="grid">
            <div class="card">
                <div class="card-title">Readiness Score</div>
                <div class="card-value score-highlight">{{ report.readiness_score|round|int }}/100</div>
            </div>
            <div class="card">
                <div class="card-title">Category</div>
                <div class="card-value" style="font-size: 13pt; padding-top: 4px;">{{ report.readiness_category.value }}</div>
            </div>
            <div class="card">
                <div class="card-title">Questions</div>
                <div class="card-value">{{ report.total_questions }}</div>
            </div>
            <div class="card card-last">
                <div class="card-title">Early Terminated</div>
                <div class="card-value" style="font-size: 13pt; padding-top: 4px;">
                    {% if report.terminated_early %}Yes{% else %}No{% endif %}
                </div>
            </div>
        </div>

        <div class="section-title">Hiring Decision & Summary</div>
        <p style="font-size: 10.5pt; font-style: italic; color: #1e293b; background: #f8fafc; padding: 12px; border-radius: 6px; border-left: 4px solid #4f46e5; margin-top: 5px;">
            {{ report.hiring_readiness }}
        </p>

        {% if report.terminated_early %}
        <div style="background: #fffbeb; border: 1px solid #fef3c7; border-radius: 6px; padding: 12px; color: #92400e; margin-bottom: 20px;">
            <strong>Termination details:</strong> {{ report.termination_reason }}
        </div>
        {% endif %}

        <div class="section-title">Performance by Skill Area</div>
        <table class="table">
            <thead>
                <tr>
                    <th>Skill</th>
                    <th>Score</th>
                    <th>Category</th>
                    <th>Questions Asked</th>
                </tr>
            </thead>
            <tbody>
                {% for sp in report.skill_breakdown %}
                <tr>
                    <td><strong>{{ sp.skill }}</strong></td>
                    <td>{{ sp.score|round|int }}%</td>
                    <td>
                        <span class="badge {% if sp.category.value == 'Strong' %}badge-strong{% elif sp.category.value == 'Average' %}badge-average{% else %}badge-needs_improvement{% endif %}">
                            {{ sp.category.value }}
                        </span>
                    </td>
                    <td>{{ sp.questions_asked }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <div class="section-title">Strengths & Weaknesses</div>
        <div style="display: block; width: 100%; clear: both;">
            <div style="width: 48%; float: left; margin-right: 4%;">
                <h4 style="margin-top: 0; color: #166534;">💪 Core Strengths</h4>
                {% for s in report.strengths %}
                <div class="pill pill-strength">✓ {{ s }}</div>
                {% endfor %}
            </div>
            <div style="width: 48%; float: left;">
                <h4 style="margin-top: 0; color: #991b1b;">🔧 Areas for Development</h4>
                {% for w in report.weaknesses %}
                <div class="pill pill-weakness">✗ {{ w }}</div>
                {% endfor %}
            </div>
        </div>

        <div class="section-title" style="margin-top: 20px;">Actionable Development Feedback</div>
        <ul>
            {% for fb in report.actionable_feedback %}
            <li style="margin-bottom: 8px;">{{ fb }}</li>
            {% endfor %}
        </ul>

        <div style="page-break-before: always;">
            <div class="section-title">Detailed Question-by-Question Analysis</div>
            {% for turn in report.turn_details %}
            <div class="turn-detail">
                <div class="turn-header">
                    Question {{ turn.question_id }} - {{ turn.skill_area|title }} ({{ turn.difficulty.value|title }})
                </div>
                <div class="turn-metrics">
                    Accuracy: {{ (turn.accuracy * 100)|round|int }}% | 
                    Clarity: {{ (turn.clarity * 100)|round|int }}% | 
                    Depth: {{ (turn.depth * 100)|round|int }}% | 
                    Relevance: {{ (turn.relevance * 100)|round|int }}% | 
                    Time Management: {{ (turn.time_efficiency * 100)|round|int }}%
                </div>
                <div style="font-weight: bold; font-size: 8.5pt; color: #334155; margin-bottom: 5px;">
                    Composite Score: {{ (turn.composite_score * 100)|round|int }}%
                </div>
                <p style="margin: 5px 0 0 0; font-size: 9pt; color: #334155;"><strong>Feedback:</strong> {{ turn.feedback }}</p>
            </div>
            {% endfor %}
        </div>
    </body>
    </html>
    """

    template = Template(html_template)
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    rendered_html = template.render(report=report, date_str=date_str)
    
    try:
        return HTML(string=rendered_html).write_pdf()
    except Exception:
        return _generate_pdf_report_pymupdf(report)
