# AI Resume Screening Assistant

An AI-powered web application that analyzes candidate resumes against a given Job Description (JD) and provides intelligent hiring insights using **Google Gemini 2.5 Flash**.

---

# 📌 Project Overview

The AI Resume Screening Assistant helps recruiters and hiring managers efficiently evaluate resumes by comparing them with a given Job Description.

The application accepts resumes in **PDF**, **DOCX**, or **manual text input**, processes them using **Google Gemini AI**, and generates intelligent hiring recommendations, resume match scores, and detailed candidate insights.

---

# ✨ Features

- Secure Login (Demo Authentication)
- Welcome Screen
- Upload Resume (PDF/DOCX)
- Manual Resume Text Input
- Job Description Input
- AI-Powered Resume Analysis
- Resume Match Score (0–100)
- Candidate Strengths
- Missing Skills
- Recommended Interview Questions
- Hiring Recommendation
- Role Recommendations
- Training Recommendations
- Compare Multiple Resumes
- Download Report as PDF
- Loading Animation During Analysis
- Responsive User Interface
- Graceful API Error Handling

---

# 🛠 Technologies Used

## Frontend

- React.js
- JavaScript (ES6)
- HTML5
- CSS3

## Backend

- Python
- FastAPI
- REST APIs

## AI Model

- Google Gemini 2.5 Flash
- Google GenAI SDK

## Libraries

### Frontend

- React
- jsPDF

### Backend

- FastAPI
- Uvicorn
- Google GenAI
- pdfplumber
- python-docx
- python-multipart
- python-dotenv

---

# ⚙️ Setup Steps

## 1. Clone the Repository

```bash
git clone <your-github-repository-link>
```

## 2. Navigate to the Project

```bash
cd resume-screener
```

---

# Backend Setup

Navigate to the backend folder.

```bash
cd backend
```

Create a virtual environment.

```bash
python -m venv .venv
```

Activate the virtual environment.

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the backend folder.

```env
GEMINI_API_KEY=YOUR_API_KEY
```

Run the backend server.

```bash
python -m uvicorn main:app --reload
```

Backend runs at:

```
http://localhost:8000
```

---

# Frontend Setup

Navigate to the frontend folder.

```bash
cd frontend
```

Install dependencies.

```bash
npm install
```

Run the application.

```bash
npm run dev
```

Frontend runs at:

```
http://localhost:5173
```

---

# 🔐 Demo Login Credentials

**Username**

```
demo
```

**Password**

```
demo123
```

---

# 🤖 AI Model / API Used

The application uses **Google Gemini 2.5 Flash** through the **Google GenAI SDK**.

The AI model performs:

- Resume Parsing
- Resume Matching
- Skill Analysis
- Strength Identification
- Missing Skill Detection
- Interview Question Generation
- Hiring Recommendation
- Role Recommendation
- Training Recommendation

---

# 🌐 REST API

### POST

```
/api/screen
```

Uploads one or more resumes along with a Job Description and returns:

- Resume Match Score
- Candidate Strengths
- Missing Skills
- Interview Questions
- Hiring Recommendation
- Role Recommendations
- Training Recommendations

---

# 📂 Project Structure

```text
resume-screener/
│
├── backend/
│   ├── .env
│   ├── .env.example
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx
│   │   │   └── ResultCard.jsx
│   │   ├── utils/
│   │   │   └── pdfReport.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── sample_resumes/
│
├── screenshots/
│   ├── Login.png
│   ├── intro.png
│   ├── body.png
│   ├── input-analysing.png
│   └── report.png
│
├── .gitignore
└── README.md
```

---

# 📸 Screenshots

## Login Page

![Login](screenshots/Login.png)

---

## Welcome Screen

![Welcome](screenshots/intro.png)

---

## Resume Upload

![Upload](screenshots/Body.png)

---

## Resume Analysis

![Analysis](screenshots/input-analysing.png)

---

## Analysis Report

![Report](screenshots/report.png)

---

# 📌 Assumptions

- Demo authentication uses hardcoded credentials (no database).
- Internet connection is required to access the Gemini AI API.
- Users can upload one or multiple resumes.
- Supported resume formats are PDF and DOCX.
- Manual resume text input is also supported.
- AI-generated recommendations depend on the quality of the provided Job Description and Resume.

---

# 🚀 Future Enhancements

- User Authentication with Database
- Role-Based Access Control
- Resume History Management
- Dashboard Analytics
- Email Notifications
- Candidate Ranking Dashboard
- Cloud Deployment
- Admin Panel

---

# 👨‍💻 Author

**Akhil Kadunuri**

AI Resume Screening Assistant

Built as part of the AI Full Stack Assessment.
