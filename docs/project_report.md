# HireWise AI — Technical Competition Project Report

**Title:** HireWise AI — Intelligent Candidate Screening and Recruitment Automation System  
**Tagline:** Smarter Recruitment. Better Decisions.

## 1. Problem Statement
Recruitment teams spend hours manually screening inconsistent PDF and DOCX resumes across every job opening. Keyword-only filters routinely miss qualified candidates who write equivalent terminology (such as `JS` vs `JavaScript`, `ML` vs `Machine Learning`, `NLP` vs `Natural Language Processing`, or `React.js` vs `React`).

## 2. Solution & Key Innovations
HireWise AI combines document extraction, Google Gemini structured JSON analysis, semantic skill matching, a LangGraph 6-agent workflow with human-in-the-loop pause/approval, explainable scoring, fairness checks, and downloadable PDF/CSV reporting.

## 3. Scoring Methodology (Illustrative & Configurable)
- Required skills: **40%**
- Relevant experience: **25%**
- Education: **15%**
- Preferred skills: **10%**
- Projects & certifications: **10%**

Missing or unstated fields are flagged for human verification rather than treated as automatic failures.

## 4. Responsible AI Safeguards
- Sensitive attributes (`gender`, `caste`, `religion`, `race`, `age`, `disability`, `marital_status`) are never used in scoring and never inferred.
- Extracted technical skills are checked against raw resume text to flag potentially unsupported AI claims.
- Every manual recruiter correction, shortlist action, and workflow approval is logged in `audit_logs`.
- Automated checks **do not guarantee completely unbiased decisions**; final hiring authority always stays with human recruiters.

## 5. Testing & Verification
Automated backend tests (`backend/tests/test_api.py`) cover authentication, job CRUD, JD analysis, real PDF/DOCX extraction via PyMuPDF and python-docx, empty/invalid file rejection, semantic matching, LangGraph HITL pause & resume approval, fairness auditing, recruiter overrides, interview pack generation/approval, and PDF/CSV exports.
