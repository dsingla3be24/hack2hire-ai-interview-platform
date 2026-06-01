"""
AI-Powered Mock Interview Platform — Streamlit UI
===================================================
A premium, interactive interview simulation with real-time scoring,
adaptive difficulty, and comprehensive reporting.
"""

import streamlit as st
import time
import json
import io
from datetime import datetime
from html import escape
from app.models import (
    ResumeData, JobDescription, DifficultyLevel, ReadinessCategory,
    InterviewReport
)
from app.resume_parser import parse_resume
from app.jd_parser import parse_jd
from app.engine import InterviewSession

# --------------------------------------------------
# Page configuration and visual system
# --------------------------------------------------
st.set_page_config(
    page_title="Hack2Hire Interview OS",
    page_icon="H2",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Sora:wght@500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --ink: #152032;
    --muted: #647184;
    --panel: #ffffff;
    --panel-soft: #f8fbff;
    --line: #dce6f1;
    --brand: #1b63d9;
    --brand-dark: #0f469d;
    --teal: #00847a;
    --green: #16884f;
    --amber: #bd7415;
    --red: #c33d42;
    --coral: #e85d5a;
    --violet: #6354c9;
}

html, body, [class*='css'] {
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink);
}

.stApp {
    background:
        linear-gradient(135deg, rgba(27, 99, 217, .08) 0%, rgba(0, 132, 122, .07) 34%, rgba(232, 93, 90, .06) 68%, rgba(255,255,255,.95) 100%),
        repeating-linear-gradient(90deg, rgba(21,32,50,.035) 0 1px, transparent 1px 74px),
        repeating-linear-gradient(0deg, rgba(21,32,50,.03) 0 1px, transparent 1px 74px),
        #fbfdff;
}

.stApp:before {
    content: "";
    position: fixed;
    left: -8vw;
    right: -8vw;
    bottom: -34vh;
    height: 76vh;
    pointer-events: none;
    background:
        linear-gradient(90deg, rgba(27,99,217,.16) 0 1px, transparent 1px 92px),
        linear-gradient(0deg, rgba(0,132,122,.12) 0 1px, transparent 1px 92px);
    transform: perspective(920px) rotateX(62deg);
    transform-origin: bottom center;
    opacity: .54;
    z-index: 0;
}

.stApp:after {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background:
        linear-gradient(115deg, rgba(255,255,255,0) 0 38%, rgba(255,255,255,.38) 52%, rgba(255,255,255,0) 64%),
        repeating-linear-gradient(135deg, rgba(21,32,50,.022) 0 1px, transparent 1px 42px);
    mix-blend-mode: normal;
    opacity: .62;
    z-index: 0;
}

.main .block-container {
    max-width: 1220px;
    padding-top: 2rem;
    padding-bottom: 4rem;
    position: relative;
    z-index: 1;
    perspective: 1300px;
}

h1, h2, h3, h4, h5, h6 {
    color: var(--ink) !important;
    font-family: 'Sora', sans-serif !important;
    letter-spacing: 0 !important;
}

h1 { font-size: 2.65rem !important; line-height: 1.05 !important; }
h2 { font-size: 1.75rem !important; }
h3 { font-size: 1.25rem !important; }
h4 { font-size: 1.05rem !important; }

p, span, label, li, div[data-testid="stMarkdownContainer"] p {
    color: var(--ink) !important;
    line-height: 1.55 !important;
}

[data-testid="stWidgetLabel"] p {
    color: #26364b !important;
    font-weight: 700 !important;
}

section[data-testid="stSidebar"] {
    background: #f5f8fc;
    border-right: 1px solid var(--line);
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: var(--ink) !important;
}

.hero-header {
    color: #ffffff;
    padding: 2.65rem 2.75rem;
    border-radius: 8px;
    margin-bottom: 1.7rem;
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.34);
    background:
        linear-gradient(120deg, rgba(11, 40, 86, 0.97), rgba(20, 91, 161, 0.94) 43%, rgba(0, 132, 122, 0.92) 75%, rgba(232, 93, 90, 0.82));
    box-shadow: 0 24px 60px rgba(18, 58, 112, 0.24);
}

.hero-header:after {
    content: "";
    position: absolute;
    inset: auto 0 0 0;
    height: 5px;
    background: linear-gradient(90deg, #f4bf4f, #25a18e, #5b7cfa, #e85d5a);
}

.hero-header:before {
    content: "";
    position: absolute;
    inset: 0;
    background:
        linear-gradient(90deg, rgba(255,255,255,.09) 0 1px, transparent 1px 58px),
        linear-gradient(0deg, rgba(255,255,255,.07) 0 1px, transparent 1px 58px);
    opacity: .45;
}

.hero-header h1 {
    color: #ffffff !important;
    font-size: 2.75rem !important;
    line-height: 1.05 !important;
    margin: 0 !important;
}

.hero-header p {
    color: #eaf2ff !important;
    font-size: 1.03rem !important;
    max-width: 760px;
    margin: .85rem 0 0 0 !important;
}

.glass-card,
.metric-card-glass,
.score-card-large,
div[data-testid="stExpander"] {
    background: var(--panel) !important;
    border: 1px solid var(--line) !important;
    border-radius: 8px !important;
    box-shadow: 0 8px 24px rgba(36, 57, 89, 0.07) !important;
}

.glass-card,
.metric-card-glass,
.score-card-large,
.detected-card,
.preference-band,
.question-card,
.security-alert,
.fullscreen-card,
div[data-testid="stExpander"] {
    transform-style: preserve-3d;
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

.glass-card:hover,
.metric-card-glass:hover,
.detected-card:hover,
.preference-band:hover,
.question-card:hover,
div[data-testid="stExpander"]:hover {
    transform: translateY(-3px) rotateX(1.2deg);
    border-color: rgba(27,99,217,.28) !important;
    box-shadow: 0 18px 42px rgba(26, 67, 120, .13) !important;
}

.glass-card {
    padding: 1.6rem;
    margin-bottom: 1.2rem;
}

.metric-card-glass {
    padding: 1.35rem 1.1rem;
    text-align: left;
    height: 100%;
}

.metric-val-glass {
    font-family: 'Sora', sans-serif;
    font-size: 2.15rem;
    line-height: 1;
    font-weight: 800;
    color: var(--brand);
}

.metric-lbl-glass {
    color: var(--muted);
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .08em;
    margin-top: .55rem;
    text-transform: uppercase;
}

.score-card-large {
    padding: 2.2rem;
    text-align: center;
    border-top: 5px solid var(--brand) !important;
    position: relative;
    overflow: hidden;
    transform: rotateX(.7deg);
}

.score-card-large:before {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    background:
        linear-gradient(120deg, rgba(255,255,255,.58), transparent 36%),
        repeating-linear-gradient(90deg, rgba(27,99,217,.045) 0 1px, transparent 1px 44px);
}

.question-card {
    background: #ffffff;
    border: 1px solid var(--line);
    border-left: 6px solid var(--brand);
    border-radius: 8px;
    padding: 1.65rem;
    margin: 1rem 0;
    box-shadow: 0 10px 28px rgba(36, 57, 89, 0.08);
    position: relative;
    overflow: hidden;
}

.question-card:before {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    background:
        linear-gradient(135deg, rgba(27,99,217,.08), transparent 34%),
        repeating-linear-gradient(90deg, rgba(21,32,50,.03) 0 1px, transparent 1px 52px);
}

.question-card .q-number {
    position: relative;
    font-family: 'JetBrains Mono', monospace;
    color: var(--teal);
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: .04em;
}

.question-card .q-text {
    position: relative;
    color: var(--ink);
    font-family: 'Sora', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    line-height: 1.35;
    margin-top: .85rem;
}

.badge-easy,
.badge-medium,
.badge-hard {
    border-radius: 999px;
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: .72rem;
    font-weight: 800;
    padding: 4px 10px;
}

.badge-easy { background: #e9f8ef; color: var(--green); border: 1px solid #bfe7ce; }
.badge-medium { background: #fff4db; color: var(--amber); border: 1px solid #f2d79a; }
.badge-hard { background: #ffebeb; color: var(--red); border: 1px solid #f1bbbb; }

.turn-card {
    padding: .85rem;
    margin-bottom: .65rem;
    border-radius: 8px;
    border: 1px solid var(--line);
    border-left: 5px solid #9aa8bb;
    background: white;
    font-size: .84rem;
}

.turn-good { background: #effaf3; border-left-color: var(--green); color: #115c34; }
.turn-avg { background: #fff8e8; border-left-color: var(--amber); color: #784800; }
.turn-weak { background: #fff0f0; border-left-color: var(--red); color: #8d2020; }

.strength-pill-premium,
.weakness-pill-premium {
    border-radius: 8px;
    padding: .9rem 1rem;
    margin-bottom: .7rem;
    font-weight: 700;
}

.strength-pill-premium {
    background: #effaf3;
    color: #115c34;
    border: 1px solid #c5ead2;
    border-left: 5px solid var(--green);
}

.weakness-pill-premium {
    background: #fff0f0;
    color: #8d2020;
    border: 1px solid #f2c6c6;
    border-left: 5px solid var(--red);
}

div.stButton > button,
div[data-testid="stDownloadButton"] > button {
    border-radius: 8px !important;
    border: 1px solid #17449c !important;
    background: var(--brand) !important;
    color: #ffffff !important;
    font-weight: 800 !important;
    padding: .72rem 1rem !important;
    box-shadow: 0 8px 18px rgba(36, 87, 214, 0.18) !important;
}

div.stButton > button p,
div.stButton > button span,
div[data-testid="stDownloadButton"] > button p,
div[data-testid="stDownloadButton"] > button span {
    color: #ffffff !important;
}

div.stButton > button:hover,
div[data-testid="stDownloadButton"] > button:hover {
    background: var(--brand-dark) !important;
    border-color: var(--brand-dark) !important;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--teal), var(--brand), var(--violet)) !important;
}

.stTextArea textarea,
.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1px solid #bdc9d8 !important;
    border-radius: 8px !important;
    color: var(--ink) !important;
}

.security-alert {
    background: linear-gradient(135deg, #fff8e8, #fff3f1);
    border: 1px solid #f1d495;
    border-left: 6px solid #f2b84b;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1.2rem;
}

.security-alert h4 {
    color: #784800 !important;
    margin: 0 0 .6rem 0 !important;
}

.security-alert ul {
    margin: 0;
    padding-left: 1.25rem;
}

.security-alert li {
    color: #553200 !important;
    margin-bottom: 5px;
}

@keyframes fadeInScale {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in {
    animation: fadeInScale .28s ease-out both;
}

.capability-grid {
    display: grid;
    gap: .8rem;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    margin: -.35rem 0 1.35rem 0;
}

.capability-chip {
    background: linear-gradient(180deg, #ffffff, #f8fbff);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: .95rem 1rem;
    min-height: 98px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 28px rgba(26, 67, 120, .07);
}

.capability-chip:before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(90deg, var(--brand), var(--teal), var(--coral));
}

.capability-chip strong {
    color: var(--ink);
    display: block;
    font-family: 'Sora', sans-serif;
    font-size: .94rem;
    margin-bottom: .35rem;
}

.capability-chip span {
    color: var(--muted) !important;
    font-size: .82rem !important;
    line-height: 1.35 !important;
}

.detected-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: .85rem;
    margin: .8rem 0 1.2rem;
}

.detected-card {
    min-height: 104px;
    border-radius: 8px;
    border: 1px solid var(--line);
    background: rgba(255,255,255,.86);
    box-shadow: 0 12px 26px rgba(26, 67, 120, .07);
    padding: 1rem;
}

.detected-card span {
    color: var(--muted) !important;
    display: block;
    font-size: .74rem !important;
    font-weight: 800;
    letter-spacing: .06em;
    text-transform: uppercase;
}

.detected-card strong {
    color: var(--ink);
    display: block;
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    margin-top: .45rem;
    word-break: break-word;
}

.preference-band {
    border: 1px solid rgba(27, 99, 217, .16);
    border-left: 6px solid var(--teal);
    background: linear-gradient(135deg, rgba(255,255,255,.88), rgba(236, 248, 246, .72));
    border-radius: 8px;
    padding: 1rem 1.15rem;
    margin: .3rem 0 1.1rem;
    box-shadow: 0 14px 32px rgba(26, 67, 120, .08);
}

.preference-band strong {
    color: var(--ink);
    display: block;
    font-family: 'Sora', sans-serif;
    margin-bottom: .25rem;
}

.preference-band span {
    color: var(--muted) !important;
    font-size: .88rem !important;
}

.candidate-panel {
    border: 1px solid rgba(27, 99, 217, .16);
    border-left: 6px solid var(--brand);
    border-radius: 8px;
    background: linear-gradient(135deg, rgba(255,255,255,.94), rgba(240,248,255,.86));
    box-shadow: 0 16px 34px rgba(26, 67, 120, .08);
    padding: 1rem 1.15rem;
    margin: .8rem 0 1rem;
}

.h2h-depth-strip {
    display: grid;
    grid-template-columns: 1.2fr repeat(3, minmax(0, .75fr));
    gap: .85rem;
    margin: 1rem 0 1.35rem;
    transform-style: preserve-3d;
}

.h2h-depth-tile {
    position: relative;
    min-height: 128px;
    border: 1px solid rgba(27,99,217,.18);
    background: linear-gradient(150deg, rgba(255,255,255,.94), rgba(239,248,255,.82));
    box-shadow: 0 18px 38px rgba(26, 67, 120, .10);
    padding: 1rem;
    overflow: hidden;
    transform: rotateX(2deg);
}

.h2h-depth-tile:before {
    content: "";
    position: absolute;
    inset: 0;
    background:
        linear-gradient(120deg, rgba(255,255,255,.62), transparent 34%),
        repeating-linear-gradient(90deg, rgba(27,99,217,.06) 0 1px, transparent 1px 38px);
}

.h2h-depth-tile strong,
.h2h-depth-tile span,
.h2h-depth-tile small {
    position: relative;
}

.h2h-depth-tile span {
    display: block;
    color: var(--muted) !important;
    font-size: .72rem !important;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.h2h-depth-tile strong {
    display: block;
    font-family: 'Sora', sans-serif;
    color: var(--ink);
    font-size: 1.55rem;
    margin-top: .4rem;
}

.h2h-depth-tile small {
    display: block;
    color: var(--muted);
    font-size: .82rem;
    margin-top: .55rem;
}

.h2h-depth-tile.primary {
    background: linear-gradient(135deg, #102c5e, #1b63d9 58%, #00847a);
    color: #ffffff;
    transform: rotateY(-4deg) rotateX(2deg);
}

.h2h-depth-tile.primary span,
.h2h-depth-tile.primary strong,
.h2h-depth-tile.primary small {
    color: #ffffff !important;
}

.h2h-depth-cube {
    position: absolute;
    right: 22px;
    bottom: 22px;
    width: 58px;
    height: 58px;
    transform-style: preserve-3d;
    transform: rotateX(-25deg) rotateY(35deg);
    animation: cubeFloat 4.5s ease-in-out infinite;
}

.h2h-depth-cube div {
    position: absolute;
    inset: 0;
    border: 1px solid rgba(255,255,255,.46);
    background: rgba(255,255,255,.16);
}

.h2h-depth-cube div:nth-child(1) { transform: translateZ(29px); }
.h2h-depth-cube div:nth-child(2) { transform: rotateY(90deg) translateZ(29px); }
.h2h-depth-cube div:nth-child(3) { transform: rotateX(90deg) translateZ(29px); }

@keyframes cubeFloat {
    0%, 100% { transform: rotateX(-25deg) rotateY(35deg) translateY(0); }
    50% { transform: rotateX(-15deg) rotateY(55deg) translateY(-8px); }
}

.interview-shell {
    border: 1px solid rgba(27, 99, 217, .18);
    border-radius: 8px;
    background:
        linear-gradient(135deg, rgba(255,255,255,.94), rgba(236,248,246,.88)),
        radial-gradient(circle at 95% 10%, rgba(232,93,90,.16), transparent 30%);
    box-shadow: 0 22px 50px rgba(26, 67, 120, .12);
    padding: 1.25rem;
    margin-bottom: 1rem;
}

.interview-console-3d {
    position: relative;
    min-height: 230px;
    margin: .35rem 0 1.2rem;
    border: 1px solid rgba(255,255,255,.34);
    background:
        linear-gradient(120deg, #0c2857, #155fa4 48%, #00847a 100%);
    box-shadow: 0 26px 64px rgba(18, 58, 112, .24);
    color: #ffffff;
    overflow: hidden;
    transform-style: preserve-3d;
}

.interview-console-3d:before {
    content: "";
    position: absolute;
    inset: 0;
    background:
        repeating-linear-gradient(90deg, rgba(255,255,255,.08) 0 1px, transparent 1px 58px),
        repeating-linear-gradient(0deg, rgba(255,255,255,.06) 0 1px, transparent 1px 58px);
    transform: perspective(820px) rotateX(54deg) translateY(30%);
    transform-origin: bottom center;
}

.interview-console-copy {
    position: relative;
    z-index: 2;
    padding: 1.45rem 1.65rem;
    max-width: 670px;
}

.interview-console-copy span {
    display: inline-flex;
    color: #eaf6ff !important;
    border: 1px solid rgba(255,255,255,.30);
    background: rgba(255,255,255,.10);
    padding: 7px 10px;
    font-size: .72rem !important;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.interview-console-copy h3 {
    color: #ffffff !important;
    font-size: 1.75rem !important;
    margin: .85rem 0 .45rem !important;
}

.interview-console-copy p {
    color: #e8f3ff !important;
    margin: 0 !important;
    max-width: 610px;
}

.interview-console-metrics {
    position: absolute;
    z-index: 2;
    right: 1.3rem;
    top: 1.3rem;
    width: min(360px, 34%);
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: .65rem;
    transform: rotateY(-8deg) rotateX(4deg);
    transform-origin: right center;
}

.interview-console-metrics div {
    border: 1px solid rgba(255,255,255,.23);
    background: rgba(8,28,64,.38);
    padding: .85rem;
    min-height: 76px;
    backdrop-filter: blur(12px);
}

.interview-console-metrics span {
    display: block;
    color: #bfe7ff !important;
    font-size: .68rem !important;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.interview-console-metrics strong {
    display: block;
    color: #ffffff;
    font-family: 'Sora', sans-serif;
    font-size: 1.35rem;
    margin-top: .3rem;
}

.interview-status {
    display: flex;
    flex-wrap: wrap;
    gap: .55rem;
    margin-top: .75rem;
}

.interview-status span {
    border: 1px solid rgba(27, 99, 217, .18);
    background: rgba(255,255,255,.76);
    border-radius: 999px;
    color: var(--ink) !important;
    font-size: .78rem !important;
    font-weight: 800;
    padding: .42rem .66rem;
}

.fullscreen-gate {
    min-height: 470px;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,.24);
    background:
        radial-gradient(circle at 75% 18%, rgba(255,255,255,.24), transparent 24%),
        linear-gradient(118deg, #092454, #145ba1 46%, #00847a 82%);
    color: #ffffff;
    display: grid;
    place-items: center;
    padding: 2rem;
    box-shadow: 0 24px 60px rgba(18, 58, 112, .24);
    position: relative;
    overflow: hidden;
    transform-style: preserve-3d;
}

.fullscreen-gate:before {
    content: "";
    position: absolute;
    left: -10%;
    right: -10%;
    bottom: -22%;
    height: 65%;
    background:
        linear-gradient(90deg, rgba(255,255,255,.16) 0 1px, transparent 1px 64px),
        linear-gradient(0deg, rgba(255,255,255,.11) 0 1px, transparent 1px 64px);
    transform: perspective(760px) rotateX(62deg);
    transform-origin: bottom center;
}

.fullscreen-card {
    position: relative;
    z-index: 2;
    max-width: 720px;
    text-align: center;
    border: 1px solid rgba(255,255,255,.24);
    background: rgba(8,28,64,.38);
    backdrop-filter: blur(14px);
    padding: 2rem;
    transform: rotateX(4deg) translateZ(24px);
    box-shadow: 0 28px 70px rgba(0,0,0,.24);
}

.fullscreen-card h2,
.fullscreen-card p {
    color: #ffffff !important;
}

.compliance-grid {
    display: grid;
    gap: .75rem;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    margin: 1rem 0 1.3rem;
}

.compliance-card {
    border: 1px solid rgba(27, 99, 217, .17);
    border-radius: 8px;
    background: rgba(255,255,255,.88);
    box-shadow: 0 12px 24px rgba(26, 67, 120, .06);
    padding: .9rem;
    min-height: 102px;
}

.compliance-card strong {
    color: var(--ink);
    display: block;
    font-family: 'Sora', sans-serif;
    font-size: .9rem;
    margin-bottom: .35rem;
}

.compliance-card span {
    color: var(--muted) !important;
    font-size: .8rem !important;
    line-height: 1.35 !important;
}

.report-orbit {
    position: relative;
    display: grid;
    grid-template-columns: 1fr 1.2fr;
    gap: 1rem;
    margin: 1rem 0 1.25rem;
    transform-style: preserve-3d;
}

.report-orbit-panel {
    border: 1px solid rgba(27,99,217,.18);
    background: rgba(255,255,255,.9);
    box-shadow: 0 22px 46px rgba(26, 67, 120, .11);
    padding: 1.25rem;
    min-height: 210px;
    overflow: hidden;
    position: relative;
    transform: rotateY(-3deg) rotateX(1.5deg);
}

.report-orbit-panel:before {
    content: "";
    position: absolute;
    inset: 0;
    background:
        linear-gradient(120deg, rgba(255,255,255,.7), transparent 38%),
        repeating-linear-gradient(90deg, rgba(27,99,217,.055) 0 1px, transparent 1px 42px);
}

.report-orbit-panel h3,
.report-orbit-panel p,
.report-orbit-panel span,
.report-orbit-panel strong {
    position: relative;
}

.report-orbit-panel h3 {
    margin: 0 !important;
    font-size: 1.45rem !important;
}

.report-orbit-panel p {
    color: var(--muted) !important;
    margin: .7rem 0 0 !important;
}

.report-ring {
    position: relative;
    min-height: 210px;
    display: grid;
    place-items: center;
    border: 1px solid rgba(255,255,255,.34);
    background: linear-gradient(135deg, #102c5e, #1b63d9 58%, #00847a);
    color: #ffffff;
    box-shadow: 0 24px 56px rgba(18, 58, 112, .22);
    overflow: hidden;
    transform: rotateY(5deg) rotateX(2deg);
}

.report-ring:before,
.report-ring:after {
    content: "";
    position: absolute;
    width: 220px;
    height: 220px;
    border: 1px solid rgba(255,255,255,.34);
    transform: rotateX(64deg) rotateZ(18deg);
}

.report-ring:after {
    width: 280px;
    height: 280px;
    opacity: .48;
    transform: rotateX(72deg) rotateZ(-24deg);
}

.report-ring strong {
    position: relative;
    z-index: 2;
    color: #ffffff;
    font-family: 'Sora', sans-serif;
    font-size: 4.6rem;
    line-height: .92;
}

.report-ring span {
    position: relative;
    z-index: 2;
    color: #e8f3ff !important;
    display: block;
    font-weight: 800;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: .08em;
}

@media (max-width: 900px) {
    .capability-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .detected-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .compliance-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .h2h-depth-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .interview-console-metrics {
        position: relative;
        right: auto;
        top: auto;
        width: auto;
        margin: 0 1.2rem 1.2rem;
        transform: none;
    }
    .interview-console-3d { min-height: auto; }
    .report-orbit { grid-template-columns: 1fr; }
    .hero-header { padding: 1.7rem; }
    .hero-header h1 { font-size: 2rem !important; }
}

@media (max-width: 560px) {
    .capability-grid { grid-template-columns: 1fr; }
    .detected-grid { grid-template-columns: 1fr; }
    .compliance-grid { grid-template-columns: 1fr; }
    .h2h-depth-strip { grid-template-columns: 1fr; }
    .interview-console-metrics { grid-template-columns: 1fr; }
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────
# Session state initialization
# ──────────────────────────────────────────────────
def init_session_state():
    defaults = {
        "stage": "setup",
        "setup_step": 1,  # Step 1: Details & Documents, Step 2: Match Score & Customization
        "session": None,
        "resume_data": None,
        "jd_data": None,
        "current_question": None,
        "question_start_time": None,
        "answer_submitted": False,
        "turn_history": [],
        "report": None,
        "resume_text": "",
        "jd_text": "",
        "candidate_name": "",
        "candidate_email": "",
        "candidate_phone": "",
        "target_role": "",
        "selected_role_option": "Auto-detect from JD",
        "candidate_interests": [],
        "focus_skills": [],
        "experience_level": "Mid-Level",
        "fullscreen_ready": False,
        "profile_analyzed": False,
        # AI Match Score details
        "match_score": 0.0,
        "matched_skills": [],
        "missing_skills": [],
        "experience_score": 100.0,
        # Sound effects trigger queue
        "sound_trigger": None
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()

ROLE_AUTO_OPTION = "Auto-detect from JD"
ROLE_OPTIONS = [
    ROLE_AUTO_OPTION,
    "Backend Engineer",
    "Frontend Engineer",
    "Full Stack Engineer",
    "Data Scientist / ML Engineer",
    "DevOps / Cloud Engineer",
    "QA Automation Engineer",
]

INTEREST_OPTIONS = [
    "System Design",
    "DSA & Problem Solving",
    "AI / Machine Learning",
    "Cloud & DevOps",
    "Frontend Product UI",
]

ROLE_SKILL_HINTS = {
    "Backend Engineer": ["python", "fastapi", "sql", "postgresql", "redis", "system design", "rest"],
    "Frontend Engineer": ["javascript", "typescript", "react", "html", "css"],
    "Full Stack Engineer": ["javascript", "react", "node.js", "python", "sql", "rest"],
    "Data Scientist / ML Engineer": ["python", "machine learning", "pandas", "numpy", "scikit-learn"],
    "DevOps / Cloud Engineer": ["docker", "kubernetes", "aws", "linux", "ci/cd"],
    "QA Automation Engineer": ["python", "javascript", "testing", "selenium", "ci/cd"],
}

INTEREST_SKILL_HINTS = {
    "System Design": ["system design", "distributed systems", "microservices"],
    "DSA & Problem Solving": ["data structures", "algorithms"],
    "AI / Machine Learning": ["machine learning", "python", "pandas", "numpy"],
    "Cloud & DevOps": ["aws", "docker", "kubernetes", "ci/cd"],
    "Frontend Product UI": ["react", "javascript", "typescript", "css"],
}


def unique_list(values):
    """Return cleaned unique strings while preserving order."""
    seen = set()
    cleaned = []
    for value in values:
        item = str(value).strip()
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            cleaned.append(item)
    return cleaned


def get_role_skill_hints(role: str):
    if role in ROLE_SKILL_HINTS:
        return ROLE_SKILL_HINTS[role]

    role_lower = role.lower()
    for known_role, skills in ROLE_SKILL_HINTS.items():
        tokens = [t for t in known_role.lower().replace("/", " ").split() if len(t) > 2]
        if any(token in role_lower for token in tokens):
            return skills
    return []


def get_focus_skill_hints(role: str, interests):
    hints = []
    hints.extend(get_role_skill_hints(role))
    for interest in interests:
        hints.extend(INTEREST_SKILL_HINTS.get(interest, []))
    return unique_list(hints)

# ──────────────────────────────────────────────────
# Audio Sound Effects Manager
# ──────────────────────────────────────────────────
def check_and_play_sounds():
    if "sound_trigger" in st.session_state and st.session_state.sound_trigger:
        sound_url = st.session_state.sound_trigger
        st.session_state.sound_trigger = None  # clear immediately to prevent replay loop
        html_code = """
            <script>
            (function() {
                var audio = new Audio("{sound_url}");
                audio.volume = 0.45;
                audio.play().catch(function(e) {
                    console.log("Audio autoplay was prevented or failed:", e);
                });
            })();
            </script>
        """.replace("{sound_url}", sound_url)
        st.html(html_code, unsafe_allow_javascript=True)


def trigger_sound(sound_name: str):
    urls = {
        "welcome": "https://assets.mixkit.co/active_storage/sfx/2568/2568-84.wav",
        "question": "https://assets.mixkit.co/active_storage/sfx/911/911-84.wav",
        "submit": "https://assets.mixkit.co/active_storage/sfx/2019/2019-84.wav",
        "completion": "https://assets.mixkit.co/active_storage/sfx/1435/1435-84.wav"
    }
    if sound_name in urls:
        st.session_state.sound_trigger = urls[sound_name]


# ──────────────────────────────────────────────────
# AI Match Score Calculation Helper
# ──────────────────────────────────────────────────
def compute_match_score(resume: ResumeData, jd: JobDescription):
    if not resume or not jd:
        return 0.0, [], [], 100.0
    
    r_skills = {s.lower().strip() for s in resume.skills}
    jd_skills = {s.lower().strip() for s in jd.required_skills}
    
    matched_skills = [s for s in jd.required_skills if s.lower().strip() in r_skills]
    missing_skills = [s for s in jd.required_skills if s.lower().strip() not in r_skills]
    
    # Skills alignment percentage
    if jd_skills:
        skills_score = (len(matched_skills) / len(jd_skills)) * 100
    else:
        # Fallback: check general overlap based on resume skill count
        skills_score = min(len(resume.skills) * 4, 85.0)
        
    # Experience alignment percentage
    exp_req = jd.experience_required
    exp_act = resume.experience_years
    if exp_req > 0:
        exp_score = min((exp_act / exp_req) * 100, 100.0)
    else:
        exp_score = 100.0
        
    # Composite Score: 70% Skills, 30% Experience
    composite = (skills_score * 0.7) + (exp_score * 0.3)
    return composite, matched_skills, missing_skills, exp_score


# ──────────────────────────────────────────────────
# Helper UI functions
# ──────────────────────────────────────────────────
def get_difficulty_badge(difficulty: str) -> str:
    badges = {
        "easy": '<span class="badge-easy">Easy</span>',
        "medium": '<span class="badge-medium">Medium</span>',
        "hard": '<span class="badge-hard">Hard</span>',
    }
    return badges.get(difficulty, difficulty)


def score_color(score: float) -> str:
    if score >= 75:
        return "#10b981"
    elif score >= 45:
        return "#f59e0b"
    else:
        return "#ef4444"


# ──────────────────────────────────────────────────
# Spline / Particle Animation Component
# ──────────────────────────────────────────────────
def get_hero_header_html(title: str, subtitle: str):
    html = """
    <div class="hero-header">
        <div style="position: relative; z-index: 2;">
            <div style="font-family: 'Sora', sans-serif; font-size: clamp(2rem, 5vw, 2.75rem); line-height: 1.05; font-weight: 800; color: #ffffff; margin: 0;">
                {title}
            </div>
            <div style="max-width: 760px; color: #eaf2ff; font-size: 1.03rem; line-height: 1.55; margin-top: .85rem;">
                {subtitle}
            </div>
        </div>
    </div>
    """
    return html.replace("{title}", title).replace("{subtitle}", subtitle)


def render_3d_hero(title: str, subtitle: str, eyebrow: str = "Hack2Hire Interview OS"):
    title_safe = escape(title)
    subtitle_safe = escape(subtitle)
    eyebrow_safe = escape(eyebrow)
    html = """
    <div id="h2h-stage">
        <canvas id="h2h-canvas"></canvas>
        <div class="h2h-copy">
            <div class="h2h-eyebrow">__EYEBROW__</div>
            <h1>__TITLE__</h1>
            <p>__SUBTITLE__</p>
            <div class="h2h-pills">
                <span>Resume parsed</span>
                <span>JD aligned</span>
                <span>Adaptive state machine</span>
                <span>0-100 readiness</span>
            </div>
        </div>
        <div class="h2h-panel">
            <div class="h2h-panel-title">Live decision loop</div>
            <div class="h2h-row"><span>Answer signal</span><strong>Accuracy + clarity + depth</strong></div>
            <div class="h2h-row"><span>Time pressure</span><strong>Strict timer penalty</strong></div>
            <div class="h2h-row"><span>Next move</span><strong>Raise, hold, or reduce difficulty</strong></div>
        </div>
    </div>

    <style>
    html, body {
        margin: 0;
        overflow: hidden;
        background: transparent;
        font-family: Manrope, -apple-system, BlinkMacSystemFont, sans-serif;
    }
    #h2h-stage {
        position: relative;
        height: 420px;
        width: 100%;
        overflow: hidden;
        border-radius: 0;
        color: #ffffff;
        background:
            radial-gradient(circle at 70% 20%, rgba(255,255,255,.25), transparent 25%),
            linear-gradient(118deg, #092454, #145ba1 46%, #00847a 78%, #e85d5a);
    }
    #h2h-stage:after {
        content: "";
        position: absolute;
        inset: auto 0 0 0;
        height: 6px;
        background: linear-gradient(90deg, #f4bf4f, #25a18e, #5b7cfa, #e85d5a);
    }
    #h2h-canvas {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        display: block;
    }
    .h2h-copy {
        position: absolute;
        z-index: 2;
        left: clamp(24px, 5vw, 72px);
        top: 50%;
        transform: translateY(-50%);
        max-width: min(720px, 64vw);
    }
    .h2h-eyebrow {
        display: inline-flex;
        padding: 8px 12px;
        border: 1px solid rgba(255,255,255,.34);
        background: rgba(255,255,255,.12);
        backdrop-filter: blur(12px);
        color: #eaf6ff !important;
        font-weight: 800;
        letter-spacing: .08em;
        text-transform: uppercase;
        font-size: 12px;
        margin-bottom: 18px;
    }
    .h2h-copy h1 {
        margin: 0;
        color: #ffffff !important;
        font-family: Sora, Manrope, sans-serif;
        font-size: clamp(36px, 6vw, 72px);
        line-height: .98;
        letter-spacing: 0;
        max-width: 760px;
    }
    .h2h-copy p {
        color: #eaf2ff !important;
        font-size: clamp(15px, 1.8vw, 19px);
        line-height: 1.55;
        max-width: 680px;
        margin: 18px 0 0;
    }
    .h2h-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 22px;
    }
    .h2h-pills span {
        color: #ffffff !important;
        background: rgba(255,255,255,.13);
        border: 1px solid rgba(255,255,255,.26);
        border-radius: 999px;
        padding: 8px 11px;
        font-size: 12px;
        font-weight: 800;
    }
    .h2h-panel {
        position: absolute;
        z-index: 3;
        right: clamp(24px, 5vw, 64px);
        top: 50%;
        transform: translateY(-50%) rotateY(-8deg) rotateX(4deg);
        width: min(330px, 30vw);
        padding: 18px;
        border: 1px solid rgba(255,255,255,.28);
        background: rgba(8, 28, 64, .42);
        backdrop-filter: blur(14px);
        box-shadow: 0 28px 64px rgba(0,0,0,.24);
    }
    .h2h-panel-title {
        color: #ffffff !important;
        font-family: Sora, Manrope, sans-serif;
        font-size: 17px;
        font-weight: 800;
        margin-bottom: 12px;
    }
    .h2h-row {
        border-top: 1px solid rgba(255,255,255,.16);
        padding: 12px 0;
    }
    .h2h-row span {
        display: block;
        color: #bfe7ff !important;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .h2h-row strong {
        color: #ffffff !important;
        font-size: 13px;
        line-height: 1.35;
    }
    @media (max-width: 760px) {
        #h2h-stage { height: 680px; }
        .h2h-copy {
            left: 22px;
            right: 22px;
            top: 34px;
            transform: none;
            max-width: none;
        }
        .h2h-copy h1 {
            font-size: clamp(30px, 9.5vw, 42px);
            line-height: 1.02;
        }
        .h2h-copy p {
            font-size: 14px;
            max-width: 320px;
            margin-top: 12px;
        }
        .h2h-pills {
            margin-top: 14px;
            gap: 6px;
        }
        .h2h-pills span {
            padding: 6px 8px;
            font-size: 11px;
        }
        .h2h-panel {
            left: 22px;
            right: 22px;
            top: auto;
            bottom: 28px;
            width: auto;
            transform: none;
            padding: 16px;
        }
    }
    </style>

    <script type="module">
    const canvas = document.getElementById("h2h-canvas");
    const stage = document.getElementById("h2h-stage");
    let mouseX = 0;
    let mouseY = 0;
    stage.addEventListener("pointermove", (event) => {
        const rect = stage.getBoundingClientRect();
        mouseX = ((event.clientX - rect.left) / rect.width - .5) * 2;
        mouseY = ((event.clientY - rect.top) / rect.height - .5) * 2;
    });

    function fallbackCanvas() {
        const ctx = canvas.getContext("2d");
        const particles = Array.from({ length: 90 }, () => ({
            x: Math.random(),
            y: Math.random(),
            z: Math.random() * 1.4 + .3,
            vx: (Math.random() - .5) * .0008,
            vy: (Math.random() - .5) * .0008
        }));
        function size() {
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            canvas.width = stage.clientWidth * dpr;
            canvas.height = stage.clientHeight * dpr;
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }
        window.addEventListener("resize", size);
        size();
        function draw() {
            const w = stage.clientWidth;
            const h = stage.clientHeight;
            ctx.clearRect(0, 0, w, h);
            ctx.strokeStyle = "rgba(255,255,255,.10)";
            ctx.lineWidth = 1;
            for (let i = 0; i < particles.length; i++) {
                const p = particles[i];
                p.x += p.vx;
                p.y += p.vy;
                if (p.x < 0 || p.x > 1) p.vx *= -1;
                if (p.y < 0 || p.y > 1) p.vy *= -1;
                const px = p.x * w + mouseX * 16 * p.z;
                const py = p.y * h + mouseY * 16 * p.z;
                ctx.fillStyle = `rgba(255,255,255,${.25 + .35 / p.z})`;
                ctx.beginPath();
                ctx.arc(px, py, 1.6 / p.z, 0, Math.PI * 2);
                ctx.fill();
                for (let j = i + 1; j < particles.length; j++) {
                    const q = particles[j];
                    const qx = q.x * w + mouseX * 16 * q.z;
                    const qy = q.y * h + mouseY * 16 * q.z;
                    const dist = Math.hypot(px - qx, py - qy);
                    if (dist < 90) {
                        ctx.globalAlpha = (1 - dist / 90) * .28;
                        ctx.beginPath();
                        ctx.moveTo(px, py);
                        ctx.lineTo(qx, qy);
                        ctx.stroke();
                    }
                }
                ctx.globalAlpha = 1;
            }
            requestAnimationFrame(draw);
        }
        draw();
    }

    try {
        const THREE = await import("https://unpkg.com/three@0.160.0/build/three.module.js");
        const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(45, 1, .1, 100);
        camera.position.set(0, 0, 8.5);
        const group = new THREE.Group();
        scene.add(group);
        const key = new THREE.DirectionalLight(0xffffff, 2.1);
        key.position.set(3, 4, 5);
        scene.add(key);
        scene.add(new THREE.AmbientLight(0x8bd7ff, 1.4));
        const core = new THREE.Mesh(
            new THREE.IcosahedronGeometry(1.45, 2),
            new THREE.MeshStandardMaterial({ color: 0x5bd6cc, roughness: .25, metalness: .55, emissive: 0x0c514c, emissiveIntensity: .35 })
        );
        core.position.set(2.65, .2, 0);
        group.add(core);
        const torus = new THREE.Mesh(
            new THREE.TorusGeometry(2.2, .035, 12, 132),
            new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .65 })
        );
        torus.position.copy(core.position);
        torus.rotation.x = 1.2;
        group.add(torus);
        const torus2 = torus.clone();
        torus2.rotation.y = 1.3;
        torus2.material = torus.material.clone();
        torus2.material.opacity = .38;
        group.add(torus2);
        const points = [];
        const geom = new THREE.BufferGeometry();
        for (let i = 0; i < 480; i++) {
            const r = 2.2 + Math.random() * 2.8;
            const a = Math.random() * Math.PI * 2;
            const b = Math.acos(Math.random() * 2 - 1);
            points.push(
                Math.sin(b) * Math.cos(a) * r + 2.65,
                Math.sin(b) * Math.sin(a) * r + .2,
                Math.cos(b) * r
            );
        }
        geom.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
        group.add(new THREE.Points(
            geom,
            new THREE.PointsMaterial({ color: 0xd8fbff, size: .025, transparent: true, opacity: .8 })
        ));
        function resize() {
            const width = stage.clientWidth;
            const height = stage.clientHeight;
            renderer.setSize(width, height, false);
            camera.aspect = width / height;
            camera.updateProjectionMatrix();
        }
        window.addEventListener("resize", resize);
        resize();
        function animate(time) {
            const t = time * .001;
            group.rotation.y = t * .18 + mouseX * .16;
            group.rotation.x = mouseY * .08;
            core.rotation.x = t * .45;
            core.rotation.y = t * .62;
            torus.rotation.z = t * .32;
            torus2.rotation.z = -t * .24;
            renderer.render(scene, camera);
            requestAnimationFrame(animate);
        }
        requestAnimationFrame(animate);
    } catch (error) {
        fallbackCanvas();
    }
    </script>
    """
    html = (
        html.replace("__TITLE__", title_safe)
            .replace("__SUBTITLE__", subtitle_safe)
            .replace("__EYEBROW__", eyebrow_safe)
    )
    st.html(html, unsafe_allow_javascript=True)


def render_capability_strip():
    st.markdown("""
    <div class="capability-grid animate-fade-in">
        <div class="capability-chip"><strong>Resume intelligence</strong><span>Extracts skills, projects, experience, and role relevance before the panel starts.</span></div>
        <div class="capability-chip"><strong>JD aligned questions</strong><span>Builds technical, conceptual, behavioral, and scenario prompts against the target role.</span></div>
        <div class="capability-chip"><strong>Adaptive difficulty</strong><span>Moves Easy to Medium to Hard based on strong, average, or weak response patterns.</span></div>
        <div class="capability-chip"><strong>Objective readiness</strong><span>Scores accuracy, clarity, depth, relevance, and time efficiency into a 0-100 verdict.</span></div>
    </div>
    """, unsafe_allow_html=True)


def render_hackathon_alignment():
    st.markdown("""
    <div class="compliance-grid animate-fade-in">
        <div class="compliance-card"><strong>State simulation</strong><span>Tracks question index, cumulative score, difficulty, weak/strong streaks, and termination state.</span></div>
        <div class="compliance-card"><strong>Adaptive interviewer</strong><span>Raises difficulty after strong turns and lowers or stabilizes it after weak performance.</span></div>
        <div class="compliance-card"><strong>Timed pressure</strong><span>Each answer has fixed seconds; overtime and very fast incomplete answers are penalized.</span></div>
        <div class="compliance-card"><strong>Objective report</strong><span>Readiness, skill breakdown, strengths, weaknesses, feedback, and hiring indicator are generated.</span></div>
    </div>
    """, unsafe_allow_html=True)


def extract_pdf_text(file_bytes: bytes) -> tuple[str, str]:
    """Extract text from a PDF using PyMuPDF first, then pypdf as fallback."""
    errors = []

    try:
        import fitz
        pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
        try:
            text = "\n".join(page.get_text() for page in pdf_doc)
        finally:
            pdf_doc.close()
        if text.strip():
            return text, "PyMuPDF"
    except Exception as exc:
        errors.append(f"PyMuPDF: {exc}")

    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(file_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if text.strip():
            return text, "pypdf"
    except Exception as exc:
        errors.append(f"pypdf: {exc}")

    return "", "; ".join(errors)


def render_detected_preview(resume: ResumeData | None, jd: JobDescription | None, selected_role: str, interests):
    if not resume and not jd:
        return

    role_label = selected_role
    if selected_role == ROLE_AUTO_OPTION:
        role_label = jd.title if jd and jd.title else "Waiting for JD"

    focus_label = ", ".join(interests) if interests else "Balanced interview"
    candidate_label = resume.name if resume and resume.name else "Waiting for resume"
    email_label = resume.email if resume and resume.email else "Not detected yet"
    exp_label = f"{resume.experience_years:.1f} years" if resume and resume.experience_years else "Not detected yet"

    st.markdown(f"""
    <div class="detected-grid animate-fade-in">
        <div class="detected-card"><span>Candidate</span><strong>{escape(candidate_label)}</strong></div>
        <div class="detected-card"><span>Email</span><strong>{escape(email_label)}</strong></div>
        <div class="detected-card"><span>Experience</span><strong>{escape(exp_label)}</strong></div>
        <div class="detected-card"><span>Role focus</span><strong>{escape(role_label)}</strong></div>
    </div>
    <div class="preference-band animate-fade-in">
        <strong>Interview focus</strong>
        <span>{escape(focus_label)}</span>
    </div>
    """, unsafe_allow_html=True)


def render_3d_match_deck(score: float, matched_count: int, missing_count: int, role: str, focus: str):
    score_label = f"{score:.0f}%"
    st.markdown(f"""
    <div class="h2h-depth-strip animate-fade-in">
        <div class="h2h-depth-tile primary">
            <span>3D fit engine</span>
            <strong>{escape(score_label)}</strong>
            <small>{escape(role)} readiness projection</small>
            <div class="h2h-depth-cube"><div></div><div></div><div></div></div>
        </div>
        <div class="h2h-depth-tile">
            <span>Matched signals</span>
            <strong>{matched_count}</strong>
            <small>Resume skills aligned to JD requirements</small>
        </div>
        <div class="h2h-depth-tile">
            <span>Gap vector</span>
            <strong>{missing_count}</strong>
            <small>Skills to probe during the panel</small>
        </div>
        <div class="h2h-depth-tile">
            <span>Question bias</span>
            <strong>{escape(focus[:22])}{'...' if len(focus) > 22 else ''}</strong>
            <small>Role and interest weighted interview path</small>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_interview_3d_console(progress: dict, question):
    running_score = progress.get("cumulative_score", 0)
    difficulty = progress.get("current_difficulty", "easy").title()
    question_no = progress.get("questions_asked", 0) + 1
    candidate = escape(st.session_state.get("candidate_name") or "Candidate")
    role = escape(st.session_state.get("target_role") or "Target role")

    st.markdown(f"""
    <div class="interview-console-3d animate-fade-in">
        <div class="interview-console-copy">
            <span>AI interviewer live room</span>
            <h3>{candidate}</h3>
            <p>{role} panel running with adaptive state, timed response scoring, and question-level decision logic.</p>
        </div>
        <div class="interview-console-metrics">
            <div><span>Question</span><strong>{question_no}/{st.session_state.session.max_questions}</strong></div>
            <div><span>Difficulty</span><strong>{escape(difficulty)}</strong></div>
            <div><span>Readiness</span><strong>{running_score:.0f}%</strong></div>
            <div><span>Skill probe</span><strong>{escape(question.skill_area.title())}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_report_orbit(report: InterviewReport):
    top_skill = report.skill_breakdown[0].skill if report.skill_breakdown else "Overall"
    top_score = report.skill_breakdown[0].score if report.skill_breakdown else report.readiness_score
    st.markdown(f"""
    <div class="report-orbit animate-fade-in">
        <div class="report-ring">
            <div>
                <strong>{report.readiness_score:.0f}</strong>
                <span>readiness score</span>
            </div>
        </div>
        <div class="report-orbit-panel">
            <h3>{escape(report.readiness_category.value)} hiring readiness</h3>
            <p>{escape(report.hiring_readiness)}</p>
            <div class="h2h-depth-strip" style="grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 1rem;">
                <div class="h2h-depth-tile" style="min-height: 92px;"><span>Questions</span><strong>{report.total_questions}</strong><small>evaluated</small></div>
                <div class="h2h-depth-tile" style="min-height: 92px;"><span>Top area</span><strong>{escape(top_skill[:18])}</strong><small>{top_score:.0f}% score</small></div>
                <div class="h2h-depth-tile" style="min-height: 92px;"><span>Status</span><strong>{'Early stop' if report.terminated_early else 'Complete'}</strong><small>simulation state</small></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_pre_interview_graphs(resume: ResumeData, jd: JobDescription, match_score: float, exp_score: float):
    import pandas as pd

    jd_skill_count = len(jd.required_skills)
    resume_skill_count = len(resume.skills)
    matched_count = len(st.session_state.matched_skills)
    missing_count = len(st.session_state.missing_skills)
    coverage = (matched_count / jd_skill_count * 100) if jd_skill_count else 0

    st.markdown("### Profile Analytics")
    g1, g2 = st.columns([1.1, .9])
    with g1:
        fit_df = pd.DataFrame(
            {"Score": [round(match_score, 1), round(exp_score, 1), round(coverage, 1)]},
            index=["JD match", "Experience fit", "Skill coverage"],
        )
        st.bar_chart(fit_df, use_container_width=True)
    with g2:
        count_df = pd.DataFrame(
            {"Count": [resume_skill_count, jd_skill_count, matched_count, missing_count, len(resume.projects)]},
            index=["Resume skills", "JD skills", "Matched", "Missing", "Projects"],
        )
        st.bar_chart(count_df, use_container_width=True)

    if jd.required_skills:
        resume_skill_set = {skill.lower() for skill in resume.skills}
        skill_rows = [
            {
                "Skill": skill,
                "Status": "Matched" if skill.lower() in resume_skill_set else "Gap",
            }
            for skill in jd.required_skills[:12]
        ]
        st.dataframe(pd.DataFrame(skill_rows), use_container_width=True, hide_index=True)


def render_report_graphs(report: InterviewReport):
    import pandas as pd

    st.markdown("### Interview Analysis Graphs")

    if not report.turn_details:
        st.info("No answered turns were available to graph. Complete at least one interview question to generate analytics.")
        return

    def avg_score(attr: str) -> float:
        return sum(getattr(turn, attr) for turn in report.turn_details) / len(report.turn_details) * 100

    dimension_df = pd.DataFrame(
        {
            "Average Score": [
                round(avg_score("accuracy"), 1),
                round(avg_score("clarity"), 1),
                round(avg_score("depth"), 1),
                round(avg_score("relevance"), 1),
                round(avg_score("time_efficiency"), 1),
            ]
        },
        index=["Accuracy", "Clarity", "Depth", "Relevance", "Time efficiency"],
    )

    turn_df = pd.DataFrame(
        [
            {
                "Question": turn.question_id,
                "Composite Score": round(turn.composite_score * 100, 1),
                "Time Efficiency": round(turn.time_efficiency * 100, 1),
            }
            for turn in report.turn_details
        ]
    ).set_index("Question")

    graph_col1, graph_col2 = st.columns(2)
    with graph_col1:
        st.bar_chart(dimension_df, use_container_width=True)
    with graph_col2:
        st.line_chart(turn_df, use_container_width=True)

    if report.skill_breakdown:
        skill_df = pd.DataFrame(
            [
                {
                    "Skill": skill_perf.skill,
                    "Score": round(skill_perf.score, 1),
                    "Questions": skill_perf.questions_asked,
                }
                for skill_perf in report.skill_breakdown
            ]
        ).set_index("Skill")
        st.bar_chart(skill_df[["Score"]], use_container_width=True)
        st.dataframe(skill_df.reset_index(), use_container_width=True, hide_index=True)


# ──────────────────────────────────────────────────
# Circular Countdown SVG Timer component
# ──────────────────────────────────────────────────
def render_circular_timer(remaining: int, total: int):
    pct = (remaining / total) if total > 0 else 0.0
    dash_array = 263.89  # 2 * pi * r (r=42)
    dash_offset = dash_array * (1 - pct)
    
    if pct >= 0.5:
        color = "#4f46e5"
    elif pct >= 0.2:
        color = "#d97706"
    else:
        color = "#dc2626"
        
    minutes = remaining // 60
    seconds = remaining % 60
    time_str = f"{minutes:02d}:{seconds:02d}"
    
    pulse_class = "timer-pulse" if pct < 0.2 else ""
    
    html = """
    <div style="position: relative; width: 140px; height: 140px; margin: 0 auto; display: flex; flex-direction: column; align-items: center; justify-content: center;">
        <svg width="115" height="115" viewBox="0 0 100 100" style="transform: rotate(-90deg); filter: drop-shadow(0px 4px 10px rgba(0,0,0,0.04));">
            <!-- Background circle -->
            <circle cx="50" cy="50" r="42" fill="none" stroke="rgba(226, 232, 240, 0.8)" stroke-width="6" />
            <!-- Active progress circle -->
            <circle id="timer-progress-ring" cx="50" cy="50" r="42" fill="none" stroke="{color}" stroke-width="6"
                    stroke-dasharray="{dash_array}" 
                    stroke-dashoffset="{dash_offset}" 
                    stroke-linecap="round"
                    style="transition: stroke-dashoffset 1s linear, stroke 0.5s ease;" />
        </svg>
        <div id="timer-text-display" class="{pulse_class}" style="position: absolute; top: 38%; left: 50%; transform: translate(-50%, -50%); font-family: 'Share Tech Mono', monospace; font-size: 1.45rem; font-weight: 700; color: {color};">
            {time_str}
        </div>
        <div style="position: absolute; bottom: 12px; font-size: 0.68rem; text-transform: uppercase; letter-spacing: 1px; color: #94a3b8; font-weight: 700;">
            Remaining
        </div>
    </div>
    
    <style>
    @keyframes pulse-red {
        0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 1; }
        50% { transform: translate(-50%, -50%) scale(1.08); opacity: 0.75; }
    }
    .timer-pulse {
        animation: pulse-red 1s infinite;
    }
    </style>
    
    <script>
    (function() {
        var totalSeconds = {total};
        var remaining = {remaining};
        var ring = document.getElementById('timer-progress-ring');
        var display = document.getElementById('timer-text-display');
        
        if (!ring || !display) return;
        var dashArray = 263.89;
        
        var timerInterval = setInterval(function() {
            remaining--;
            if (remaining < 0) remaining = 0;
            
            var pct = remaining / totalSeconds;
            var offset = dashArray * (1 - pct);
            ring.style.strokeDashoffset = offset;
            
            var color = "#4f46e5";
            if (pct < 0.2) {
                color = "#dc2626";
                display.classList.add('timer-pulse');
            } else if (pct < 0.5) {
                color = "#d97706";
                display.classList.remove('timer-pulse');
            } else {
                display.classList.remove('timer-pulse');
            }
            
            ring.style.stroke = color;
            display.style.color = color;
            
            var m = Math.floor(remaining / 60);
            var s = remaining % 60;
            display.innerText = (m < 10 ? '0' + m : m) + ':' + (s < 10 ? '0' + s : s);
            
            // Play a warning click sound client-side when 10 seconds remain
            if (remaining === 10) {
                var alertSfx = new Audio("https://assets.mixkit.co/active_storage/sfx/1003/1003-84.wav");
                alertSfx.volume = 0.35;
                alertSfx.play().catch(function(err) { console.log(err); });
            }
            
            if (remaining <= 0) {
                clearInterval(timerInterval);
                var parentWindow = window.parent || window;
                var url = new URL(parentWindow.location.href);
                url.searchParams.set('time_up', '1');
                parentWindow.location.href = url.toString();
            }
        }, 1000);
    })();
    </script>
    """
    return (
        html.replace("{color}", color)
            .replace("{dash_array}", str(dash_array))
            .replace("{dash_offset}", str(dash_offset))
            .replace("{pulse_class}", pulse_class)
            .replace("{time_str}", time_str)
            .replace("{total}", str(total))
            .replace("{remaining}", str(remaining))
    )


# ──────────────────────────────────────────────────
# STAGE 1: Setup — Onboarding Details & Core Inputs
# ──────────────────────────────────────────────────
def render_setup():
    # Render hero banner with custom 2D spline animation background
    if st.session_state.setup_step == 1:
        render_3d_hero(
            "AI Interviewer That Thinks, Adapts, Evaluates",
            "Upload a resume and JD, then run a timed mock interview that adjusts difficulty and produces a hiring-readiness verdict.",
            "Hack2Hire 3D Interview OS"
        )
    else:
        render_3d_hero(
            f"Interview Panel Ready: {st.session_state.candidate_name}",
            f"Targeting {st.session_state.target_role}. Review role fit, tune the simulation, then launch the timed adaptive panel.",
            "Adaptive panel prepared"
        )

    # ──────────────────────────────────────────────────
    # STEP 1: Onboarding Details & Career Documents
    # ──────────────────────────────────────────────────
    if st.session_state.setup_step == 1:
        st.markdown("### Resume and JD Intake")
        
        col_resume, col_jd = st.columns(2)
        
        with col_resume:
            st.markdown("#### Candidate resume")
            resume_method = st.radio(
                "Resume input type",
                ["Paste Text", "Upload PDF/TXT"],
                key="r_method",
                horizontal=True
            )
            r_text = ""
            if resume_method == "Paste Text":
                r_text = st.text_area(
                    "Paste resume details",
                    height=200,
                    placeholder="Paste skills, experience, projects, credentials, achievements...",
                    key="r_paste",
                    value=st.session_state.resume_text
                )
            else:
                r_file = st.file_uploader(
                    "Upload resume file (PDF or TXT)",
                    type=["txt", "pdf"],
                    key="r_upload"
                )
                if r_file is not None:
                    if r_file.type == "text/plain":
                        r_text = r_file.read().decode("utf-8")
                    elif r_file.type == "application/pdf":
                        r_text, parser_name = extract_pdf_text(r_file.read())
                        if r_text:
                            st.caption(f"Resume PDF parsed with {parser_name}.")
                        else:
                            st.warning("Could not extract text from this resume PDF. Try another PDF or paste text.")

        with col_jd:
            st.markdown("#### Target job description")
            jd_method = st.radio(
                "JD input type",
                ["Paste Text", "Upload PDF/TXT"],
                key="j_method",
                horizontal=True
            )
            j_text = ""
            if jd_method == "Paste Text":
                j_text = st.text_area(
                    "Paste target job description",
                    height=200,
                    placeholder="Paste role requirements, responsibilities, needed skills, experience expectations...",
                    key="j_paste",
                    value=st.session_state.jd_text
                )
            else:
                j_file = st.file_uploader(
                    "Upload JD file (PDF or TXT)",
                    type=["txt", "pdf"],
                    key="j_upload"
                )
                if j_file is not None:
                    if j_file.type == "text/plain":
                        j_text = j_file.read().decode("utf-8")
                    elif j_file.type == "application/pdf":
                        j_text, parser_name = extract_pdf_text(j_file.read())
                        if j_text:
                            st.caption(f"JD PDF parsed with {parser_name}.")
                        else:
                            st.warning("Could not extract text from this JD PDF. Try another PDF or paste text.")

        # Update cache values before deriving previews and preferences.
        if r_text:
            st.session_state.resume_text = r_text
        if j_text:
            st.session_state.jd_text = j_text

        st.markdown("### Role and Interests")
        pref_col1, pref_col2, pref_col3 = st.columns([1.1, 1.3, .8])
        with pref_col1:
            role_index = (
                ROLE_OPTIONS.index(st.session_state.selected_role_option)
                if st.session_state.selected_role_option in ROLE_OPTIONS
                else 0
            )
            selected_role_option = st.selectbox(
                "Job role",
                ROLE_OPTIONS,
                index=role_index,
                help="Choose a role or let the JD title drive the interview."
            )
        with pref_col2:
            default_interests = [
                interest for interest in st.session_state.candidate_interests
                if interest in INTEREST_OPTIONS
            ]
            candidate_interests = st.multiselect(
                "Interest areas",
                INTEREST_OPTIONS,
                default=default_interests,
                placeholder="Choose focus areas",
                help="These focus areas bias the mock panel toward relevant question types."
            )
        with pref_col3:
            exp_level = st.selectbox(
                "Seniority",
                ["Entry-Level", "Mid-Level", "Senior-Level"],
                index=["Entry-Level", "Mid-Level", "Senior-Level"].index(st.session_state.experience_level),
            )

        st.session_state.selected_role_option = selected_role_option
        st.session_state.candidate_interests = candidate_interests
        st.session_state.experience_level = exp_level

        preview_resume = parse_resume(st.session_state.resume_text.strip()) if st.session_state.resume_text.strip() else None
        preview_jd = parse_jd(st.session_state.jd_text.strip()) if st.session_state.jd_text.strip() else None

        if preview_resume:
            parsed_name = "" if preview_resume.name.strip().lower() == "candidate" else preview_resume.name.strip()
            if parsed_name and not st.session_state.candidate_name.strip():
                st.session_state.candidate_name = parsed_name
            if preview_resume.email and not st.session_state.candidate_email.strip():
                st.session_state.candidate_email = preview_resume.email
            if preview_resume.phone and not st.session_state.candidate_phone.strip():
                st.session_state.candidate_phone = preview_resume.phone
        if preview_jd and selected_role_option == ROLE_AUTO_OPTION:
            st.session_state.target_role = preview_jd.title or st.session_state.target_role

        render_detected_preview(preview_resume, preview_jd, selected_role_option, candidate_interests)

        st.markdown("### Candidate Area")
        col_d1, col_d2, col_d3 = st.columns(3)
        with col_d1:
            c_name = st.text_input(
                "Candidate full name",
                value=st.session_state.candidate_name,
                placeholder="Auto-fetched from resume",
                help="Leave blank to use the resume parser."
            )
        with col_d2:
            c_email = st.text_input(
                "Email address",
                value=st.session_state.candidate_email,
                placeholder="Auto-fetched from resume"
            )
        with col_d3:
            c_phone = st.text_input(
                "Contact phone number",
                value=st.session_state.candidate_phone,
                placeholder="Auto-fetched from resume"
            )

        st.session_state.candidate_name = c_name
        st.session_state.candidate_email = c_email
        st.session_state.candidate_phone = c_phone

        # Centered CTA button to trigger parsing and match analytics
        st.markdown("<br>", unsafe_allow_html=True)
        _, next_col, _ = st.columns([1, 2, 1])
        with next_col:
            next_btn = st.button("Analyze resume and JD", use_container_width=True)
            
        if next_btn:
            if not st.session_state.resume_text.strip():
                st.error("Please input resume contents.")
                return
            if not st.session_state.jd_text.strip():
                st.error("Please input the job description.")
                return
            
            # Parse & analyze resume data
            res_data = parse_resume(st.session_state.resume_text.strip())
            job_data = parse_jd(st.session_state.jd_text.strip())

            parsed_name = "" if res_data.name.strip().lower() == "candidate" else res_data.name.strip()
            final_name = st.session_state.candidate_name.strip() or parsed_name or "Candidate"
            final_email = st.session_state.candidate_email.strip() or res_data.email.strip()
            final_phone = st.session_state.candidate_phone.strip() or res_data.phone.strip()

            if st.session_state.selected_role_option == ROLE_AUTO_OPTION:
                final_role = job_data.title.strip() or "Software Engineer"
            else:
                final_role = st.session_state.selected_role_option

            focus_skills = get_focus_skill_hints(final_role, st.session_state.candidate_interests)
            job_data.required_skills = unique_list(job_data.required_skills + focus_skills)
            
            # Manual corrections win, otherwise use auto-detected resume/JD details.
            res_data.name = final_name
            res_data.email = final_email
            res_data.phone = final_phone
            job_data.title = final_role

            st.session_state.candidate_name = final_name
            st.session_state.candidate_email = final_email
            st.session_state.candidate_phone = final_phone
            st.session_state.target_role = final_role
            st.session_state.focus_skills = focus_skills
            
            st.session_state.resume_data = res_data
            st.session_state.jd_data = job_data
            
            # Calculate Match dashboard metrics
            score, matched, missing, exp_score = compute_match_score(res_data, job_data)
            st.session_state.match_score = score
            st.session_state.matched_skills = matched
            st.session_state.missing_skills = missing
            st.session_state.experience_score = exp_score
            st.session_state.profile_analyzed = True
            
            # Transition to Step 2
            st.session_state.setup_step = 2
            trigger_sound("welcome")
            st.rerun()

    # ──────────────────────────────────────────────────
    # STEP 2: AI Match Score Dashboard & Settings
    # ──────────────────────────────────────────────────
    else:
        # Match Score dashboard card
        score = st.session_state.match_score
        matched = st.session_state.matched_skills
        missing = st.session_state.missing_skills
        
        m_color = score_color(score)
        role_display = escape(st.session_state.target_role)
        interests_display = escape(
            ", ".join(st.session_state.candidate_interests)
            if st.session_state.candidate_interests
            else "Balanced interview"
        )
        focus_display = escape(
            ", ".join(st.session_state.focus_skills[:8])
            if st.session_state.focus_skills
            else "JD-driven question mix"
        )
        
        st.markdown("### JD Fit Analysis")
        render_3d_match_deck(
            score,
            len(matched),
            len(missing),
            st.session_state.target_role,
            ", ".join(st.session_state.focus_skills[:4]) if st.session_state.focus_skills else "JD-driven",
        )
        st.markdown(f"""
        <div class="glass-card animate-fade-in" style="background: linear-gradient(135deg, rgba(255, 255, 255, 0.8), rgba(240, 253, 250, 0.45)); border-color: rgba(16, 185, 129, 0.25);">
            <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-around; gap: 2rem; padding: 1rem 0;">
                <!-- Round Gauge representation -->
                <div style="text-align: center; min-width: 150px;">
                    <div style="font-family: 'Outfit', sans-serif; font-size: 5rem; font-weight: 900; color: {m_color}; line-height: 1.0;">
                        {score:.0f}%
                    </div>
                    <div style="font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 2px; color: #64748b; margin-top: 10px;">
                        JD MATCH RATIO
                    </div>
                </div>
                <!-- Details list values -->
                <div style="flex: 1; min-width: 280px;">
                    <h4 style="margin: 0 0 10px 0;">Role alignment assessment</h4>
                    <div style="margin-bottom: 6px; color: #475569;">
                        <strong>Position Match:</strong> {role_display} ({st.session_state.experience_level})
                    </div>
                    <div style="margin-bottom: 6px; color: #475569;">
                        <strong>Experience Match:</strong> {st.session_state.resume_data.experience_years:.1f} yrs actual vs {st.session_state.jd_data.experience_required:.1f} yrs required.
                    </div>
                    <div style="margin-bottom: 6px; color: #475569;">
                        <strong>Interest Focus:</strong> {interests_display}
                    </div>
                    <div style="margin-bottom: 6px; color: #475569;">
                        <strong>Question Bias:</strong> {focus_display}
                    </div>
                    <div style="color: #475569;">
                        <strong>Verdict:</strong> <span style="font-weight: 700; color: {m_color}; text-transform: none;">
                        {"Excellent Skill Overlap" if score >= 75 else ("Satisfactory Alignment" if score >= 50 else "Potential Development Areas")}
                        </span>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_skills1, col_skills2 = st.columns(2)
        with col_skills1:
            with st.expander("Matched core skills", expanded=True):
                if matched:
                    st.markdown(" ".join(f'<span style="display: inline-block; background: #e8f5e9; color: #1b5e20; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; margin: 4px; font-weight: 600; border: 1px solid #c8e6c9;">{s}</span>' for s in matched), unsafe_allow_html=True)
                else:
                    st.caption("No overlapping skills directly identified in JD criteria.")
        with col_skills2:
            with st.expander("Unmatched / skill gaps", expanded=True):
                if missing:
                    st.markdown(" ".join(f'<span style="display: inline-block; background: #ffebee; color: #b71c1c; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; margin: 4px; font-weight: 600; border: 1px solid #ffcdd2;">{s}</span>' for s in missing), unsafe_allow_html=True)
                else:
                    st.caption("No critical skill gaps found. Ideal match!")

        render_pre_interview_graphs(
            st.session_state.resume_data,
            st.session_state.jd_data,
            st.session_state.match_score,
            st.session_state.experience_score,
        )

        st.markdown("### Simulation Controls")
        
        col_opt1, col_opt2 = st.columns(2)
        with col_opt1:
            num_q = st.slider(
                "Total interview questions",
                min_value=3, max_value=15, value=6,
                help="Determines length of simulated mock panel"
            )
        with col_opt2:
            st.markdown(f"**Candidate:** `{st.session_state.candidate_name}`")
            st.markdown(f"**Resume skills detected:** `{len(st.session_state.resume_data.skills)}`")
            st.markdown(f"**JD requirements detected:** `{len(st.session_state.jd_data.required_skills)}`")
            st.markdown(f"**Interest areas:** `{', '.join(st.session_state.candidate_interests) if st.session_state.candidate_interests else 'Balanced'}`")

        # Integrity acknowledgement warning box
        st.markdown("""
        <div class="security-alert animate-fade-in">
            <h4>Interview rules enforced by the simulator</h4>
            <ul>
                <li><strong>Time pressure:</strong> Every answer is scored against the allocated response window.</li>
                <li><strong>Adaptive scaling:</strong> Strong answers increase difficulty; weak answers stabilize or reduce it.</li>
                <li><strong>Early termination:</strong> Very weak performance or integrity violations can end the interview.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        check_confirm = st.checkbox("I am ready to start the timed AI interviewer simulation.")

        st.markdown("---")
        
        col_back, col_launch = st.columns([1, 2])
        with col_back:
            back_btn = st.button("Back to profile")
        with col_launch:
            launch_btn = st.button("Begin adaptive interview", disabled=not check_confirm)

        if back_btn:
            st.session_state.setup_step = 1
            st.rerun()

        if launch_btn:
            # Init engine session
            session = InterviewSession(
                resume=st.session_state.resume_data,
                jd=st.session_state.jd_data,
                max_questions=num_q,
                candidate_id=st.session_state.candidate_name
            )
            st.session_state.session = session
            st.session_state.stage = "fullscreen_gate"
            st.session_state.fullscreen_ready = False
            st.session_state.turn_history = []
            st.session_state.current_question = session.get_current_question()
            st.session_state.question_start_time = None
            st.rerun()


# ──────────────────────────────────────────────────
# STAGE 2: Interview Loop & Active Panels
# ──────────────────────────────────────────────────
def render_fullscreen_gate():
    st.markdown("""
    <div class="fullscreen-gate animate-fade-in">
        <div class="fullscreen-card">
            <h2>Enter fullscreen to begin the interview</h2>
            <p>The timed panel starts only after fullscreen mode is requested. Once the panel opens, tab switching or leaving the active window can terminate the session.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.html("""
    <div style="display:flex;justify-content:center;margin-top:16px;">
        <button id="startFullscreen" style="
            width:min(520px, 94vw);
            border:0;
            background:#1b63d9;
            color:#ffffff;
            font:800 16px Manrope, sans-serif;
            padding:16px 20px;
            cursor:pointer;
            box-shadow:0 14px 30px rgba(27,99,217,.24);
        ">Enter fullscreen and start test</button>
    </div>
    <script>
    const button = document.getElementById("startFullscreen");
    function continueToInterview() {
            const url = new URL(window.location.href);
            url.searchParams.set("fullscreen_ready", "1");
            window.location.href = url.toString();
    }
    button.addEventListener("click", async () => {
        button.textContent = "Opening interview panel...";
        button.disabled = true;
        try {
            const root = document.documentElement;
            if (!document.fullscreenElement && root.requestFullscreen) {
                await root.requestFullscreen();
            }
            continueToInterview();
        } catch (error) {
            try {
                if (!document.fullscreenElement && document.documentElement.requestFullscreen) {
                    await document.documentElement.requestFullscreen();
                }
            } catch (innerError) {
                // Embedded browsers can block fullscreen requests; proceed in focused mode.
            }
            button.textContent = "Starting focused interview mode...";
            setTimeout(continueToInterview, 350);
        }
    });
    </script>
    """, unsafe_allow_javascript=True)

    if st.button("Start interview in focused mode", type="primary", use_container_width=True):
        session = st.session_state.get("session")
        if session:
            st.session_state.fullscreen_ready = True
            st.session_state.stage = "interview"
            st.session_state.current_question = st.session_state.current_question or session.get_current_question()
            st.session_state.question_start_time = time.time()
            trigger_sound("question")
            st.rerun()


def submit_active_turn(answer_text: str, time_elapsed: float):
    session: InterviewSession = st.session_state.session
    if session is None:
        st.session_state.stage = "setup"
        return

    question = st.session_state.current_question or session.get_current_question()
    if question is None:
        st.session_state.report = session.get_report()
        st.session_state.stage = "report"
        trigger_sound("completion")
        return

    score_turn = session.submit_answer(answer_text, time_elapsed)

    if score_turn:
        st.session_state.turn_history.append({
            "q_num": question.id,
            "score": score_turn.composite_score,
            "difficulty": question.difficulty.value,
            "skill": question.skill_area,
            "feedback": score_turn.feedback
        })

    if session.is_finished():
        st.session_state.report = session.get_report()
        st.session_state.stage = "report"
        trigger_sound("completion")
    else:
        st.session_state.current_question = session.get_current_question()
        st.session_state.question_start_time = time.time()
        trigger_sound("question")


def render_interview():
    session: InterviewSession = st.session_state.session
    question = st.session_state.current_question

    if question is None or session.is_finished():
        st.session_state.report = session.get_report()
        st.session_state.stage = "report"
        trigger_sound("completion")
        st.rerun()
        return

    if st.session_state.question_start_time is None:
        st.session_state.question_start_time = time.time()

    progress = session.get_progress()

    # Browser tab-switch listener injection
    st.markdown("""
    <img src="x" onerror="
        (function() {
            if (!window.tabSwitchListenerAdded) {
                window.tabSwitchListenerAdded = true;
                document.addEventListener('visibilitychange', function() {
                    if (document.hidden) {
                        window.location.href = window.location.origin + window.location.pathname + '?terminated_reason=tab_switch';
                    }
                });
            }
        })()
    " style="display:none;">
    """, unsafe_allow_html=True)

    # Upper panel details
    col_banner, col_screen = st.columns([3, 1])
    with col_banner:
        st.markdown(f"""
        <div class="glass-card animate-fade-in" style="padding: 1.25rem 1.75rem; margin-bottom: 0px;">
            <h4 style="margin: 0; color: #2457d6; font-size: 1.15rem;">Live AI interviewer: {st.session_state.candidate_name}</h4>
            <p style="margin: 4px 0 0 0; color: #637083; font-size: 0.88rem;">Role spec: <strong>{st.session_state.target_role}</strong> | Seniority baseline: <strong>{st.session_state.experience_level}</strong></p>
        </div>
        """, unsafe_allow_html=True)
    with col_screen:
        st.markdown("""
        <button onclick="
            var el = document.documentElement;
            if (el.requestFullscreen) el.requestFullscreen();
            else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
        " style="
            background: #4f46e5;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.8rem 1rem;
            width: 100%;
            height: 56px;
            font-weight: 600;
            font-family: 'Inter', sans-serif;
            font-size: 0.88rem;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.2);
            cursor: pointer;
            transition: all 0.2s ease;
        ">Fullscreen mode</button>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Session Progress indicator
    pct_progress = progress["questions_asked"] / session.max_questions
    st.progress(pct_progress, text=f"Question {progress['questions_asked'] + 1} of {session.max_questions}")
    render_interview_3d_console(progress, question)

    # Left sidebar timeline stats
    with st.sidebar:
        st.markdown("## Interview State")
        st.markdown(f"""
        <div class="metric-card-glass" style="margin-bottom: 1.5rem; padding: 1.5rem 1rem;">
            <div class="metric-val-glass">{progress['cumulative_score']:.0f}%</div>
            <div class="metric-lbl-glass">Running readiness</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"**Difficulty Level:** {get_difficulty_badge(progress['current_difficulty'])}", unsafe_allow_html=True)
        st.markdown(f"**Sequence Completed:** {progress['questions_asked']}/{session.max_questions} questions")

        if st.session_state.turn_history:
            st.markdown("---")
            st.markdown("### Turn Log")
            for turn in st.session_state.turn_history[-4:]:
                sc_pct = turn["score"] * 100
                if sc_pct >= 75:
                    cls = "turn-good"
                elif sc_pct >= 45:
                    cls = "turn-avg"
                else:
                    cls = "turn-weak"
                st.markdown(f"""
                <div class="turn-card {cls}">
                    <strong>Q{turn['q_num']}</strong> ({turn['difficulty']}) — <strong>{sc_pct:.0f}%</strong>
                    <br><small>{turn['skill']}</small>
                </div>
                """, unsafe_allow_html=True)

    # Main Question & Circular Timer display
    col_q, col_timer = st.columns([3, 1])
    
    with col_q:
        diff_str = get_difficulty_badge(question.difficulty.value)
        st.markdown(f"""
        <div class="question-card animate-fade-in">
            <div class="q-number">
                QUESTION {progress['questions_asked'] + 1} · {question.question_type.value.upper()} · {diff_str} · {question.skill_area.upper()}
            </div>
            <div class="q-text">{question.text}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_timer:
        elapsed = time.time() - st.session_state.question_start_time
        remaining = max(0, question.allocated_seconds - int(elapsed))
        
        # Render the interactive browser SVG timer
        st.html(render_circular_timer(remaining, question.allocated_seconds), unsafe_allow_javascript=True)

    # Text Input for Candidate Response
    ans_text = st.text_area(
        "Candidate response",
        height=180,
        placeholder="Answer like you would in a real interview: concise structure, relevant concepts, trade-offs, examples, and timing discipline...",
        key=f"ans_{question.id}"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    
    col_sub, col_skip, col_exit = st.columns([2, 1, 1])
    with col_sub:
        btn_submit = st.button("Submit answer", use_container_width=True)
    with col_skip:
        btn_skip = st.button("Skip", use_container_width=True)
    with col_exit:
        btn_exit = st.button("End early", use_container_width=True)

    if btn_submit or btn_skip:
        # Calculate time metrics
        time_elapsed = time.time() - st.session_state.question_start_time
        sub_text = ans_text.strip() if btn_submit else "(Skipped)"
        submit_active_turn(sub_text, time_elapsed)
        st.rerun()

    if btn_exit:
        session.state.terminated_early = True
        session.state.termination_reason = "Mock panel terminated early by the candidate."
        st.session_state.report = session.get_report()
        st.session_state.stage = "report"
        trigger_sound("completion")
        st.rerun()


# ──────────────────────────────────────────────────
# STAGE 3: Final Report & Scoring Summary
# ──────────────────────────────────────────────────
def render_report():
    report: InterviewReport = st.session_state.report

    render_3d_hero(
        "Final Interview Readiness Report",
        "Objective readiness score, skill-area breakdown, strengths, weaknesses, adaptive difficulty timeline, and hiring-fit guidance for the selected JD.",
        "Hack2Hire decision output"
    )
    render_report_orbit(report)

    # Large overall score gauge card (Upgraded Report Page)
    st.markdown(f"""
    <div class="score-card-large animate-fade-in" style="background: linear-gradient(135deg, rgba(255, 255, 255, 0.8), rgba(239, 246, 255, 0.7)); border-color: rgba(99, 102, 241, 0.25);">
        <div style="font-family: 'Outfit', sans-serif; font-size: 1.1rem; font-weight: 700; text-transform: uppercase; letter-spacing: 4px; color: #6366f1; margin-bottom: 0.5rem;">
            Readiness Score
        </div>
        <div style="font-family: 'Outfit', sans-serif; font-size: 6.5rem; font-weight: 900; color: #4f46e5; line-height: 1.0; margin: 1rem 0;">
            {report.readiness_score:.0f}<span style="font-size: 2.5rem; font-weight: 600; color: #818cf8;">/100</span>
        </div>
        <div style="display: inline-block; padding: 6px 18px; border-radius: 20px; font-weight: 700; font-size: 0.95rem; background: rgba(99, 102, 241, 0.1); color: #4f46e5; margin-bottom: 1rem;">
            {report.readiness_category.value} readiness category
        </div>
        <div style="max-width: 650px; margin: 0 auto; color: #475569; font-size: 1.05rem; line-height: 1.75;">
            {report.hiring_readiness}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Grid details
    col_tot, col_stat = st.columns(2)
    with col_tot:
        st.markdown(f"""
        <div class="metric-card-glass animate-fade-in" style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 2.25rem 2rem;">
            <div style="font-size: 2.4rem; color: #2457d6;">Q</div>
            <div class="metric-val-glass" style="margin-top: 0.5rem;">{report.total_questions}</div>
            <div class="metric-lbl-glass">Questions evaluated</div>
        </div>
        """, unsafe_allow_html=True)
    with col_stat:
        term_tag = "Terminated early" if report.terminated_early else "Session completed"
        term_desc = report.termination_reason if report.terminated_early else "Full interview timeline reached completion without security flags."
        st.markdown(f"""
        <div class="metric-card-glass animate-fade-in" style="display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 2.25rem 2rem;">
            <div style="font-size: 2.4rem; color: {"#c73535" if report.terminated_early else "#07847f"};">{"!" if report.terminated_early else "OK"}</div>
            <div class="metric-val-glass" style="font-size: 1.6rem; margin-top: 0.8rem; font-weight: 700;">{term_tag}</div>
            <div style="font-size: 0.85rem; color: #64748b; text-align: center; margin-top: 0.5rem; line-height: 1.5;">
                {term_desc}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    render_report_graphs(report)

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # Performance Breakdown per Skill Areas
    st.markdown("### Performance by Skill Area")
    if report.skill_breakdown:
        cols_skills = st.columns(min(len(report.skill_breakdown), 4))
        for idx, skill_perf in enumerate(report.skill_breakdown):
            col_idx = cols_skills[idx % len(cols_skills)]
            cl_color = score_color(skill_perf.score)
            
            badge_map = {
                "Strong": "badge-easy",
                "Average": "badge-medium",
                "Needs Improvement": "badge-hard"
            }
            badge_class = badge_map.get(skill_perf.category.value, "badge-medium")
            
            with col_idx:
                st.markdown(f"""
                <div class="metric-card-glass animate-fade-in" style="margin-bottom: 1.25rem; text-align: left; padding: 1.75rem;">
                    <div class="metric-val-glass" style="color: {cl_color}; text-align: right;">{skill_perf.score:.0f}%</div>
                    <h4 style="margin: 0 0 8px 0; font-size: 1.05rem;">{skill_perf.skill}</h4>
                    <div style="margin-bottom: 8px;">
                        <span class="{badge_class}">{skill_perf.category.value}</span>
                    </div>
                    <div style="font-size: 0.78rem; color: #94a3b8; font-weight: 600;">
                        {skill_perf.questions_asked} question(s) asked
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # Strengths / Weaknesses Split Columns
    col_str, col_wk = st.columns(2)
    with col_str:
        st.markdown("### Strengths")
        for s in report.strengths:
            st.markdown(f'<div class="strength-pill-premium">{s}</div>', unsafe_allow_html=True)
            
    with col_wk:
        st.markdown("### Weaknesses")
        for w in report.weaknesses:
            st.markdown(f'<div class="weakness-pill-premium">{w}</div>', unsafe_allow_html=True)

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # Actionable feedback
    st.markdown("### Actionable Feedback")
    for fb in report.actionable_feedback:
        st.info(fb)

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # Line Chart of Difficulty progressions
    st.markdown("### Adaptive Difficulty Timeline")
    if report.difficulty_progression:
        diff_dict = {"easy": 1, "medium": 2, "hard": 3}
        val_list = [diff_dict.get(df_lvl.lower(), 1) for df_lvl in report.difficulty_progression]
        import pandas as pd
        chart_data = pd.DataFrame({
            "Question Index": list(range(1, len(val_list) + 1)),
            "Difficulty Factor": val_list
        })
        st.line_chart(chart_data.set_index("Question Index"), use_container_width=True)
        st.caption("Value factor mappings: 1 = Easy, 2 = Medium, 3 = Hard scaling factors")

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # Detailed Question Log Expanders
    st.markdown("### Question-Level Evaluation")
    for detail in report.turn_details:
        score_val = detail.composite_score * 100
        with st.expander(f"Question {detail.question_id} — {detail.skill_area.title()} ({detail.difficulty.value.title()}) — {score_val:.0f}%"):
            meta_cols = st.columns(5)
            meta_cols[0].metric("Accuracy", f"{detail.accuracy*100:.0f}%")
            meta_cols[1].metric("Clarity", f"{detail.clarity*100:.0f}%")
            meta_cols[2].metric("Depth", f"{detail.depth*100:.0f}%")
            meta_cols[3].metric("Relevance", f"{detail.relevance*100:.0f}%")
            meta_cols[4].metric("Time Efficiency", f"{detail.time_efficiency*100:.0f}%")
            st.markdown(f"**AI feedback evaluation:** {detail.feedback}")

    st.markdown("<br>---<br>", unsafe_allow_html=True)

    # PDF export only
    st.markdown("### Export Report")
    try:
        from app.report import generate_pdf_report
        pdf_bytes = generate_pdf_report(report)
        st.download_button(
            "Download PDF Report",
            data=pdf_bytes,
            file_name=f"report_{report.candidate_id}.pdf",
            mime="application/pdf",
            use_container_width=True,
            type="primary",
        )
    except Exception as e:
        st.button("PDF export unavailable", disabled=True, use_container_width=True, help=str(e))

    st.markdown("### Session")
    if st.button("Start new simulation", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


# ──────────────────────────────────────────────────
# Main Page Router
# ──────────────────────────────────────────────────
def main():
    # Sound trigger engine checker
    check_and_play_sounds()

    fullscreen_ready = st.query_params.get("fullscreen_ready")
    if fullscreen_ready == "1":
        session = st.session_state.get("session")
        if session and st.session_state.get("stage") == "fullscreen_gate":
            st.session_state.fullscreen_ready = True
            st.session_state.stage = "interview"
            st.session_state.current_question = st.session_state.current_question or session.get_current_question()
            st.session_state.question_start_time = time.time()
            st.query_params.clear()
            trigger_sound("question")
            st.rerun()
        st.query_params.clear()

    time_up = st.query_params.get("time_up")
    if time_up == "1":
        session = st.session_state.get("session")
        question = st.session_state.get("current_question")
        if session and question and st.session_state.get("stage") == "interview":
            start_time = st.session_state.get("question_start_time")
            elapsed = time.time() - start_time if start_time else question.allocated_seconds + 1
            submit_active_turn("(Time expired)", max(elapsed, question.allocated_seconds + 1))
            st.query_params.clear()
            st.rerun()
        st.query_params.clear()

    # Check cheat flag params
    tab_cheat = st.query_params.get("terminated_reason")
    if tab_cheat == "tab_switch":
        session = st.session_state.get("session")
        if session and not st.session_state.get("report"):
            session.state.terminated_early = True
            session.state.termination_reason = "Security Violation: Candidate left active window or switched browser tabs."
            st.session_state.report = session.get_report()
            st.session_state.stage = "report"
            st.query_params.clear()
            trigger_sound("completion")
            st.rerun()

    stage = st.session_state.get("stage", "setup")
    if stage == "setup":
        render_setup()
    elif stage == "fullscreen_gate":
        render_fullscreen_gate()
    elif stage == "interview":
        render_interview()
    elif stage == "report":
        render_report()
    else:
        st.session_state.stage = "setup"
        render_setup()


if __name__ == "__main__":
    main()
