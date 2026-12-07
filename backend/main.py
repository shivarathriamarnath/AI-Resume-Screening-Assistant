
import os
import io
import json
import re

from pathlib import Path
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import pdfplumber
import docx

from google import genai


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Add it to backend/.env"
    )


# ==========================================
# 2. GEMINI AI CONFIGURATION
# ==========================================

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# 3. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="AI Resume Screening Assistant",
    description="AI-powered resume screening using Google Gemini",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 4. RESUME TEXT EXTRACTION
# ==========================================

def extract_text_from_pdf(file_bytes: bytes) -> str:

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:

            text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )

        return text.strip()

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"PDF extraction failed: {str(e)}"
        )


def extract_text_from_docx(file_bytes: bytes) -> str:

    try:
        document = docx.Document(io.BytesIO(file_bytes))

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        ).strip()

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"DOCX extraction failed: {str(e)}"
        )


def extract_resume_text(
    filename: str,
    raw_bytes: bytes
) -> str:

    filename = filename.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(raw_bytes)

    elif filename.endswith(".docx"):
        return extract_text_from_docx(raw_bytes)

    raise HTTPException(
        status_code=400,
        detail="Only PDF and DOCX resume files are supported."
    )


# ==========================================
# 5. GEMINI AI PROMPT
# ==========================================

PROMPT_TEMPLATE = """
You are an expert technical recruiter.

Analyze the candidate resume against the job description.

Return STRICT JSON only.
Do not include Markdown or code fences.

Required JSON structure:

{{
    "candidate_name": "Candidate name",
    "match_score": 75,
    "strengths": [],
    "missing_skills": [],
    "matched_skills": [],
    "interview_questions": [
        "Question 1",
        "Question 2",
        "Question 3",
        "Question 4",
        "Question 5"
    ],
    "hiring_recommendation": "Recommendation",
    "role_recommendations": [],
    "training_recommendations": []
}}

Rules:
- Match score must be an integer between 0 and 100.
- Provide exactly five interview questions.
- Use only information supported by the resume and job description.
- Do not invent candidate qualifications.
- Return valid JSON without additional text.

JOB DESCRIPTION:

{jd}

RESUME:

{resume}
"""


# ==========================================
# 6. GEMINI AI ANALYSIS
# ==========================================

def call_ai(resume_text: str, jd_text: str) -> dict:

    prompt = PROMPT_TEMPLATE.format(
        jd=jd_text,
        resume=resume_text
    )

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        raw_text = response.text or ""

        if not raw_text.strip():
            raise ValueError("Gemini returned an empty response.")

        # Remove Markdown code fences if present
        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            raw_text.strip(),
            flags=re.IGNORECASE
        ).strip()

        # Parse JSON
        data = json.loads(cleaned)

        if not isinstance(data, dict):
            raise ValueError("AI response must be a JSON object.")

        # Validate match score
        score = data.get("match_score")

        if (
            not isinstance(score, int)
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError("Invalid match score.")

        # Validate interview questions
        questions = data.get("interview_questions")

        if not isinstance(questions, list) or len(questions) != 5:
            raise ValueError(
                "AI must return exactly five interview questions."
            )

        return data

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=502,
            detail="Gemini returned invalid JSON. Please try again."
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini AI error: {str(e)}"
        )


# ==========================================
# 7. HEALTH CHECK API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "AI Resume Screening Assistant is running!"
    }


@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "message": "Backend is working successfully"
    }


# ==========================================
# 8. RESUME SCREENING API
# ==========================================

@app.post("/api/screen")
async def screen_resumes(

    job_description: str = Form(...),

    resume_text: str = Form(default=""),

    files: List[UploadFile] = File(default=[])

):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    resumes_to_process = []

    # Process pasted resume text
    if resume_text.strip():

        resumes_to_process.append(
            ("Pasted Resume", resume_text.strip())
        )

    # Process uploaded resume files
    for file in files:

        if not file.filename:
            continue

        raw_bytes = await file.read()

        if not raw_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"The uploaded file {file.filename} is empty."
            )

        extracted_text = extract_resume_text(
            file.filename,
            raw_bytes
        )

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail=f"Could not extract text from {file.filename}. "
                       "The PDF may be scanned or image-based."
            )

        resumes_to_process.append(
            (file.filename, extracted_text)
        )

    if not resumes_to_process:
        raise HTTPException(
            status_code=400,
            detail="Please upload a resume or paste resume text."
        )

    results = []

    # Analyze each resume
    for filename, resume in resumes_to_process:

        analysis = call_ai(
            resume_text=resume,
            jd_text=job_description
        )

        results.append({
            "filename": filename,
            "result": analysis
        })

    # Sort candidates by match score
    results.sort(
        key=lambda item: item["result"]["match_score"],
        reverse=True
    )

    return {
        "success": True,
        "total_resumes": len(results),
        "results": results
    }
