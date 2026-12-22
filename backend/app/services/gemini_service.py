from __future__ import annotations

import json
import re
from typing import Any, Optional

from pydantic import ValidationError

from config import Config
from app.schemas.models import (
    EducationItem,
    ExperienceItem,
    JobAnalysisSchema,
    ProjectItem,
    ResumeAnalysisSchema,
)

# Comprehensive curated taxonomy for deterministic fallback extraction (never invents missing facts)
KNOWN_TECH_SKILLS = [
    "Python", "JavaScript", "JS", "TypeScript", "TS", "Java", "C++", "C#", "Go", "Rust", "SQL",
    "PostgreSQL", "MySQL", "MongoDB", "Firestore", "Firebase", "Redis", "BigQuery",
    "React", "React.js", "Next.js", "Vue", "Angular", "Tailwind CSS", "HTML", "CSS", "Node.js",
    "Express", "Flask", "Django", "FastAPI", "Spring Boot", "REST APIs", "GraphQL",
    "Machine Learning", "ML", "Deep Learning", "Natural Language Processing", "NLP",
    "Computer Vision", "PyTorch", "TensorFlow", "Scikit-learn", "Pandas", "NumPy",
    "Transformers", "Hugging Face", "LangChain", "LangGraph", "Gemini", "OpenAI", "LLM", "RAG",
    "Docker", "Kubernetes", "K8s", "AWS", "Azure", "Google Cloud", "GCP", "CI/CD", "Git", "Linux",
    "Data Visualization", "Power BI", "Tableau", "Excel", "Statistics", "Pytest", "Jest",
    "Sentence Transformers", "PyMuPDF", "Pydantic", "Microservices",
]

DEGREE_PATTERNS = [
    r"(B\.?Tech\.?|B\.?E\.?|B\.?Sc\.?|M\.?Tech\.?|M\.?E\.?|M\.?Sc\.?|MBA|Ph\.?D\.?|Bachelor(?:'s)?|Master(?:'s)?)\s*(?:in|of)?\s*[A-Za-z &/]{2,50}",
]


def is_gemini_configured() -> bool:
    return bool(Config.GEMINI_API_KEY)


def _extract_json_block(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    return json.loads(cleaned)


def call_gemini_json(prompt: str, model: Optional[str] = None, max_retries: int = 2) -> tuple[dict[str, Any] | None, str]:
    """Call Google Gemini via the official google-genai SDK with safe retry & error handling."""
    if not Config.GEMINI_API_KEY:
        return None, "GEMINI_API_KEY not configured"

    selected_model = model or Config.GEMINI_MODEL
    last_error = "Unknown error"

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        return None, f"google-genai SDK unavailable: {exc}"

    client = genai.Client(api_key=Config.GEMINI_API_KEY)
    for attempt in range(max_retries + 1):
        try:
            response = client.models.generate_content(
                model=selected_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json",
                ),
            )
            raw_text = getattr(response, "text", "") or ""
            return _extract_json_block(raw_text), ""
        except Exception as exc:
            last_error = f"Attempt {attempt + 1} failed: {exc}"
    return None, last_error


def _extract_skills_from_text(text: str) -> list[str]:
    found: list[str] = []
    seen_lower: set[str] = set()
    for skill in KNOWN_TECH_SKILLS:
        pattern = r"(?<![A-Za-z0-9+#])" + re.escape(skill) + r"(?![A-Za-z0-9+#])"
        if re.search(pattern, text, flags=re.IGNORECASE):
            if skill.lower() not in seen_lower:
                found.append(skill)
                seen_lower.add(skill.lower())
    return found


def _extract_years_of_experience(text: str) -> float | None:
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)?", text, flags=re.IGNORECASE)
    vals = []
    for m in matches:
        try:
            v = float(m)
            if 0.0 <= v <= 45.0:
                vals.append(v)
        except ValueError:
            continue
    return max(vals) if vals else None


def _guess_name(text: str, filename_hint: str = "") -> str | None:
    for line in text.splitlines()[:6]:
        line = line.strip()
        if not line or len(line) > 55:
            continue
        if any(tok in line.lower() for tok in ["@", "http", "resume", "curriculum", "phone", "email", "summary"]):
            continue
        if re.match(r"^[A-Z][a-zA-Z.'-]+(?:\s+[A-Z][a-zA-Z.'-]+){1,3}$", line):
            return line
    if filename_hint:
        stem = re.sub(r"[_\-]+", " ", re.sub(r"\.[^.]+$", "", filename_hint))
        stem = re.sub(r"\b(resume|cv|final|updated|pdf|docx)\b", "", stem, flags=re.IGNORECASE).strip()
        if stem:
            return stem.title()
    return None


def deterministic_parse_resume(raw_text: str, filename_hint: str = "") -> ResumeAnalysisSchema:
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", raw_text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,5}\)?[\s\-]?)?\d{3,5}[\s\-]?\d{4,5}", raw_text)
    name = _guess_name(raw_text, filename_hint)
    skills = _extract_skills_from_text(raw_text)
    years = _extract_years_of_experience(raw_text)

    education: list[EducationItem] = []
    for pat in DEGREE_PATTERNS:
        for match in re.finditer(pat, raw_text, flags=re.IGNORECASE):
            snippet = match.group(0).strip(" ,.;|")
            if snippet and not any(e.degree.lower() == snippet.lower() for e in education):
                year_m = re.search(r"\b(19|20)\d{2}\b", raw_text[match.start():match.end() + 40])
                education.append(
                    EducationItem(degree=snippet, institution="Verify from resume", year=year_m.group(0) if year_m else None)
                )
            if len(education) >= 3:
                break

    # Extract concise line-based highlights for sections when present
    certifications: list[str] = []
    achievements: list[str] = []
    projects: list[ProjectItem] = []
    experience: list[ExperienceItem] = []

    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    current_section = ""
    for ln in lines:
        low = ln.lower().rstrip(":")
        if low in {"certifications", "certificates", "licenses"}:
            current_section = "cert"
            continue
        if low in {"achievements", "awards", "honors"}:
            current_section = "ach"
            continue
        if low in {"projects", "key projects", "academic projects"}:
            current_section = "proj"
            continue
        if low in {"experience", "work experience", "employment"}:
            current_section = "exp"
            continue
        if low in {"education", "skills", "technical skills", "summary"}:
            current_section = low
            continue

        if current_section == "cert" and len(ln) < 120:
            certifications.append(ln.lstrip("•-* "))
        elif current_section == "ach" and len(ln) < 150:
            achievements.append(ln.lstrip("•-* "))
        elif current_section == "proj" and len(projects) < 4:
            clean = ln.lstrip("•-* ")
            if len(clean) > 6:
                title, desc = (clean.split(":", 1) + [""])[:2]
                projects.append(ProjectItem(name=title.strip()[:80], description=desc.strip()[:240], technologies=_extract_skills_from_text(clean)))
        elif current_section == "exp" and len(experience) < 4:
            clean = ln.lstrip("•-* ")
            if len(clean) > 8:
                experience.append(ExperienceItem(title=clean[:90], company="Verify from resume", highlights=[clean[:200]]))

    if not experience and years is not None:
        experience.append(ExperienceItem(title="Experience noted in resume", company="Verify from resume", duration=f"{years} yrs", years=years))

    missing_fields: list[str] = []
    if not name:
        missing_fields.append("candidate_name")
    if not email_match:
        missing_fields.append("email")
    if not phone_match:
        missing_fields.append("phone")
    if not skills:
        missing_fields.append("technical_skills")
    if not education:
        missing_fields.append("education")
    if years is None:
        missing_fields.append("total_experience_years")

    summary_lines = [ln for ln in lines[:4] if len(ln) > 35]
    summary = " ".join(summary_lines)[:320] if summary_lines else "Parsed from uploaded document text. Verify details against original resume."

    return ResumeAnalysisSchema(
        candidate_name=name,
        email=email_match.group(0) if email_match else None,
        phone=phone_match.group(0).strip() if phone_match else None,
        professional_summary=summary,
        technical_skills=skills,
        soft_skills=[],
        education=education,
        work_experience=experience,
        total_experience_years=years,
        projects=projects,
        certifications=certifications[:6],
        achievements=achievements[:6],
        missing_or_uncertain_fields=missing_fields,
        ai_provider="local_parser",
        model_name="deterministic-nlp-v1",
    )


def analyze_resume_with_ai(raw_text: str, filename_hint: str = "", model: Optional[str] = None) -> tuple[ResumeAnalysisSchema, str]:
    """Analyze resume with Gemini when configured; otherwise use transparent deterministic extraction."""
    if is_gemini_configured():
        prompt = f"""
You are a strict recruitment resume parser. Extract ONLY facts explicitly present in the resume text below.
NEVER invent, assume, or infer missing information (use null or empty arrays when absent).
NEVER extract or infer gender, caste, religion, race, age, disability, or marital status.

Return a single valid JSON object matching this exact schema:
{{
  "candidate_name": string | null,
  "email": string | null,
  "phone": string | null,
  "professional_summary": string,
  "technical_skills": string[],
  "soft_skills": string[],
  "education": [{{"degree": string, "institution": string, "year": string | null, "gpa_or_score": string | null}}],
  "work_experience": [{{"title": string, "company": string, "duration": string | null, "years": number | null, "highlights": string[]}}],
  "total_experience_years": number | null,
  "projects": [{{"name": string, "description": string, "technologies": string[]}}],
  "certifications": string[],
  "achievements": string[],
  "missing_or_uncertain_fields": string[]
}}

RESUME TEXT:
\"\"\"{raw_text[:18000]}\"\"\"
"""
        data, err = call_gemini_json(prompt, model=model)
        if data:
            try:
                data["ai_provider"] = "gemini"
                data["model_name"] = model or Config.GEMINI_MODEL
                return ResumeAnalysisSchema.model_validate(data), ""
            except ValidationError as exc:
                fallback = deterministic_parse_resume(raw_text, filename_hint)
                return fallback, f"Gemini output failed Pydantic validation, used local parser: {exc}"
        fallback = deterministic_parse_resume(raw_text, filename_hint)
        return fallback, f"Gemini unavailable, used local parser: {err}"

    return deterministic_parse_resume(raw_text, filename_hint), ""


def deterministic_analyze_job(title: str, description: str) -> JobAnalysisSchema:
    skills = _extract_skills_from_text(description)
    years = _extract_years_of_experience(description) or 0.0
    required = skills[:6]
    preferred = skills[6:12]
    qualifications = []
    for pat in DEGREE_PATTERNS:
        for m in re.finditer(pat, description, flags=re.IGNORECASE):
            q = m.group(0).strip(" ,.;")
            if q and q not in qualifications:
                qualifications.append(q)
    responsibilities = [
        ln.lstrip("•-* ").strip()
        for ln in description.splitlines()
        if ln.strip().startswith(("•", "-", "*")) and len(ln.strip()) > 12
    ][:8]
    return JobAnalysisSchema(
        job_title=title,
        required_skills=required,
        preferred_skills=preferred,
        qualifications=qualifications or ["Relevant degree or equivalent practical experience"],
        min_experience_years=years,
        responsibilities=responsibilities,
        certifications=[],
        summary=description[:300].strip(),
        ai_provider="local_parser",
    )


def analyze_job_description_with_ai(title: str, description: str, model: Optional[str] = None) -> tuple[JobAnalysisSchema, str]:
    if is_gemini_configured():
        prompt = f"""
Analyze the job description below and extract ONLY structured job-related requirements.
Return valid JSON matching:
{{
  "job_title": string,
  "department": string | null,
  "required_skills": string[],
  "preferred_skills": string[],
  "qualifications": string[],
  "min_experience_years": number,
  "max_experience_years": number | null,
  "responsibilities": string[],
  "certifications": string[],
  "summary": string
}}

Job Title: {title}
Description:
\"\"\"{description[:12000]}\"\"\"
"""
        data, err = call_gemini_json(prompt, model=model)
        if data:
            try:
                data["ai_provider"] = "gemini"
                return JobAnalysisSchema.model_validate(data), ""
            except ValidationError as exc:
                return deterministic_analyze_job(title, description), f"Validation fallback: {exc}"
        return deterministic_analyze_job(title, description), f"Gemini fallback: {err}"
    return deterministic_analyze_job(title, description), ""
