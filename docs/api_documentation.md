# HireWise AI — REST API Documentation

Base URL (local dev): `http://localhost:5000/api`  
Response envelope: `{ "success": true|false, "message": "...", "data": ... }`  
Authentication: `Authorization: Bearer <token>` (JWT issued by `/api/auth/login` or Firebase ID token when Firebase Admin SDK is configured).

## Auth
- `POST /api/auth/register` — Register a new recruiter account
- `POST /api/auth/login` — Authenticate and receive bearer token
- `GET /api/auth/me` — Fetch current authenticated recruiter
- `POST /api/auth/logout` — Log audit event and end session

## Jobs
- `GET /api/jobs` — List job openings with applicant & score metrics
- `GET /api/jobs/:id` — Fetch job details and ranked applicants
- `POST /api/jobs` — Create a job opening
- `PUT /api/jobs/:id` — Update a job opening
- `DELETE /api/jobs/:id` — Delete a job opening
- `POST /api/jobs/analyze` — Extract structured requirements from JD text via Gemini

## Candidates & Resumes
- `GET /api/candidates` — Search, filter (`job_id`, `status`), and sort (`score`, `name`, `date`)
- `GET /api/candidates/:id` — Full profile, screening breakdown, fairness audit, feedback, workflows
- `POST /api/candidates/upload` — Multipart upload of multiple PDF/DOCX resumes (`resumes`, `job_id`)
- `POST /api/candidates/:id/analyze` — Re-run AI resume analysis with configurable Gemini model
- `PATCH /api/candidates/:id/status` — Human recruiter decision (`shortlisted`, `interview_scheduled`, `on_hold`, `awaiting_review`)
- `DELETE /api/candidates/:id` — Delete candidate record and stored file

## Screening, Comparison & Fairness
- `POST /api/screening/match` — Run/refresh semantic match for candidate + job
- `GET /api/screening/results` — List ranked screening results with explainability
- `POST /api/screening/compare` — Side-by-side comparison for 2–5 candidates
- `POST /api/screening/:id/correction` — Record audited recruiter override & notes
- `GET /api/screening/fairness` — Fairness audit overview, excluded attributes, unsupported claims, audit logs

## Multi-Agent Workflows (LangGraph)
- `GET /api/workflows` — List workflow runs
- `POST /api/workflows/run` — Execute 6-agent graph up to human approval gate
- `POST /api/workflows/:id/approve` — Human approval resuming Interview Assistant & Report agents

## Interview Assistant
- `GET /api/interviews` — List generated interview packs
- `POST /api/interviews/generate` — Generate tailored technical, HR, project & role-specific guide
- `POST /api/interviews/:id/approve` — Recruiter approval for interview pack

## Analytics, Reports & System
- `GET /api/health` — Public health check and active backend mode
- `GET /api/analytics/overview` — KPIs, skills distribution, skill gaps, score buckets, activities
- `GET /api/reports/export?type=...&format=pdf|csv&job_id=...` — Export PDF or CSV report
- `GET /api/settings` — Backend configuration summary (no secret values exposed)
