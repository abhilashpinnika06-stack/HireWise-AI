# HIREWISE AI
**Intelligent Candidate Screening and Recruitment Automation System**  
*Smarter Recruitment. Better Decisions.*

HireWise AI is a full-stack recruitment intelligence platform powered by React, TypeScript, Tailwind CSS, Flask, Google Gemini, LangGraph, PyMuPDF, python-docx, Scikit-learn (with optional Sentence Transformers), ReportLab, and Firebase Firestore.

> **Responsible AI Principle:** AI assists recruiters with structured, explainable evidence. It never automatically rejects candidates, and the final hiring decision always remains with the human recruiter.

---

## Quick Start (Local Development)

### 1. Backend Setup (Python 3.10+)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Backend runs at `http://localhost:5000`.  
- Health check: `GET http://localhost:5000/api/health`
- Optional dense semantic embeddings (`all-MiniLM-L6-v2`): `pip install -r requirements-ml.txt`

### 2. Frontend Setup (Node.js 18+)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Frontend runs at `http://localhost:5173`.

### 3. Demo Recruiter Login
- **Email:** `recruiter@hirewise.ai`
- **Password:** `Demo@12345`

*(Or register a brand-new recruiter account directly from `/register`.)*

---

## Connecting Live Cloud Services (Optional)
Edit `backend/.env` (never commit `.env` or credential files!):
- **Google Gemini API:** Set `GEMINI_API_KEY=<your-key>` and `GEMINI_MODEL=gemini-2.0-flash`.
- **Firebase Firestore & Auth:** Set `FIREBASE_CREDENTIALS_PATH=/path/to/serviceAccountKey.json` and `FIREBASE_PROJECT_ID=<your-project-id>`.

When omitted, HireWise AI runs transparently using:
- Deterministic NLP resume/JD extraction (`ai_provider: "local_parser"`)
- TF-IDF + synonym cosine semantic similarity (`tfidf-synonym-cosine`)
- Persistent local JSON store (`backend/data/hirewise_store.json`) implementing the exact same 8 collections as Firestore.

---

## Automated Testing
```bash
cd backend
.venv/bin/pytest -v
```

Frontend production build check:
```bash
cd frontend
npm run build
```

---

## Project Structure
- `frontend/` — React + TypeScript + Vite + Tailwind CSS + Recharts (17 pages)
- `backend/` — Flask REST API, LangGraph 6-agent workflow, PyMuPDF/python-docx extraction, Gemini & matching services
- `firebase/firestore.rules` — Authentication & append-only audit security rules
- `docs/` — Architecture, database design, API documentation, and competition project report

---

## Cloud Deployment Notes
- **Backend:** Deploy `backend/Dockerfile` to **Google Cloud Run** with `GEMINI_API_KEY` and `SECRET_KEY` injected via Secret Manager.
- **Frontend:** Run `npm run build` inside `frontend/` and deploy `dist/` to **Firebase Hosting** or Cloud Storage/CDN with `VITE_API_BASE_URL` pointing to your Cloud Run URL.
