# HireWise AI — System Architecture

## Overview
HireWise AI separates presentation, business logic, document extraction, AI orchestration, and storage into modular layers so a team of five developers can work on frontend, backend, AI/NLP, database, and UI/UX in parallel.

```text
React + TypeScript + Vite + Tailwind (Frontend)
            │ Axios REST + Bearer Auth
            ▼
Flask Application Factory + Modular Blueprints (Backend)
  ├── /api/auth        (JWT / Firebase ID token verification)
  ├── /api/jobs        (Job CRUD + Gemini JD analyzer)
  ├── /api/candidates  (Multi PDF/DOCX upload + PyMuPDF/python-docx)
  ├── /api/screening   (Semantic matching, ranking, compare, fairness)
  ├── /api/workflows   (LangGraph 6-agent StateGraph + HITL gate)
  ├── /api/interviews  (Interview Assistant + recruiter approval)
  └── /api/analytics   (KPIs, Recharts series, PDF/CSV exports)
            │
            ▼
Services Layer
  ├── document_service.py   (PyMuPDF, python-docx)
  ├── gemini_service.py     (google-genai + Pydantic + fallback)
  ├── matching_service.py   (Synonym index + Sentence Transformers/TF-IDF)
  ├── fairness_service.py   (Sensitive attribute exclusion & claim check)
  ├── interview_service.py  (Structured question & rubric generator)
  └── report_service.py     (ReportLab PDF + CSV export)
            │
            ▼
Dual-Mode Repository (`app/database/repository.py`)
  ├── Firebase Firestore (when FIREBASE_CREDENTIALS_PATH is configured)
  └── Thread-safe Local JSON Store (`backend/data/hirewise_store.json`)
```

## LangGraph Multi-Agent Workflow
```text
START
  → Resume Analysis Agent (reuses cached parse when present)
  → Job Description Analysis Agent (reuses structured JD when present)
  → Candidate Matching Agent (weighted semantic scoring)
  → Candidate Evaluation Agent (explainability + fairness check)
  → Human Recruiter Review Gate (conditional edge: pause vs approve)
  → Interview Assistant Agent
  → Recruitment Report Agent
  → END
```

## Human-in-the-Loop Guarantee
AI outputs never trigger automatic candidate rejections. Workflow completion, shortlist decisions, interview guide approval, and score overrides require explicit human recruiter actions recorded in `audit_logs`.
