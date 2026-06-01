"""
FastAPI Server: Exposes /process endpoint to score and simulate interview logs.
"""

import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import InterviewLogRequest, InterviewReport
from .engine import process_log

# Ensure Homebrew lib directory is in search path for macOS dynamic loader (for Weasyprint PDF)
if sys.platform == "darwin":
    os.environ["DYLD_LIBRARY_PATH"] = "/opt/homebrew/lib" + (
        ":" + os.environ.get("DYLD_LIBRARY_PATH", "")
        if os.environ.get("DYLD_LIBRARY_PATH")
        else ""
    )

app = FastAPI(
    title="AI Interview Simulation Engine API",
    description="Calculates composite metrics, difficulty progression, strengths/weaknesses, and hiring readiness.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Interview Simulation & Scoring Engine API",
        "endpoints": {
            "/process": "POST - Processes and scores a full interview log"
        }
    }

@app.post("/process", response_model=InterviewReport)
def process_interview_log(request: InterviewLogRequest):
    """
    Simulates the interview sequence from a structured log.
    Executes scoring and early termination rules sequentially.
    """
    try:
        report = process_log(request)
        return report
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error simulating/scoring interview log: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
