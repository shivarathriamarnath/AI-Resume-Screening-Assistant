import os
import io
import json
import re

from dotenv import load_dotenv

load_dotenv()

from typing import List

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import pdfplumber
import docx  # python-docx
from google import genai

app = FastAPI(title="AI Resume Screening Assistant")

# Allows the frontend to communicate with the backend API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

''' ---------- AI Client ----------
Reads the Gemini API key from the .env file for security.
Uses the Google GenAI SDK to connect with the Gemini AI model.'''


client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
MODEL_NAME = "models/gemini-3.5-flash"  # simple, single place to change models


# Helpers: extract text from uploaded resumes 
def extract_text_from_pdf(file_bytes: bytes) -> str:
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in document.paragraphs).strip()


def extract_resume_text(upload: UploadFile, raw_bytes: bytes) -> str:
    filename = (upload.filename or "").lower()
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(raw_bytes)
    elif filename.endswith(".docx"):
        return extract_text_from_docx(raw_bytes)
    else:
        # fall back: try decoding as plain text
        try:
            return raw_bytes.decode("utf-8", errors="ignore")
        except Exception:
            raise HTTPException(400, f"Unsupported file type: {upload.filename}")


# AI prompt & call 
PROMPT_TEMPLATE = """You are an expert technical recruiter and hiring manager.
Compare the RESUME below against the JOB DESCRIPTION and return your analysis
as STRICT JSON only - no markdown, no commentary, no code fences.

JSON shape you must return:
{{
  "candidate_name": "string (best guess from resume, or 'Candidate')",
  "match_score": integer 0-100,
  "strengths": ["string", ...],
  "missing_skills": ["string", ...],
  "matched_skills": ["string", ...],
  "interview_questions": ["string", ...]  (exactly 5),
  "hiring_recommendation": "string (2-3 sentences)",
  "role_recommendations": ["string", ...],
  "training_recommendations": ["string", ...]
}}

JOB DESCRIPTION:
{jd}

RESUME:
{resume}
"""


def call_ai(resume_text: str, jd_text: str) -> dict:
    if not os.environ.get("GEMINI_API_KEY"):
        raise HTTPException(
            500,
            "Server is missing GEMINI_API_KEY. Set it as an environment variable."
        )

    prompt = PROMPT_TEMPLATE.format(jd=jd_text, resume=resume_text)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
    except Exception as e:
        raise HTTPException(502, f"AI provider error: {str(e)}")

    raw_text = response.text or ""

    # Remove markdown code fences if Gemini returns them
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip())

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        raise HTTPException(
            502,
            "AI returned an unexpected format. Please try again."
        )

    return data


# API models 
class ScreenResult(BaseModel):
    filename: str
    result: dict


#  Routes 
@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/screen")
async def screen_resumes(
    job_description: str = Form(...),
    resume_text: str = Form(default=""),
    files: List[UploadFile] = File(default=[]),
):
    print(">>> screen_resumes() called")
    """
    Accepts:
      - job_description (required, text)
      - EITHER resume_text (pasted text) OR one/more resume files (PDF/DOCX)
    Returns a list of results, one per resume, so multiple resumes can be compared.
    """
    if not job_description.strip():
        raise HTTPException(400, "Job description is required.")

    resumes_to_process = []  # list of (label, text)

    if resume_text.strip():
        resumes_to_process.append(("Pasted Resume", resume_text.strip()))

    for f in files:
        raw = await f.read()
        text = extract_resume_text(f, raw)
        if not text.strip():
            raise HTTPException(400, f"Could not extract text from {f.filename}.")
        resumes_to_process.append((f.filename, text))

    if not resumes_to_process:
        raise HTTPException(400, "Provide a resume file or pasted resume text.")

    results = []
    for label, text in resumes_to_process:
        analysis = call_ai(text, job_description)
        results.append({"filename": label, "result": analysis})

    # Sort best match first, useful for the multi-resume comparison view
    results.sort(key=lambda r: r["result"].get("match_score", 0), reverse=True)
    return {"results": results}
