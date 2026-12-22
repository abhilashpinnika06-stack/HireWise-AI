from __future__ import annotations

from flask import Blueprint, g, request
from pydantic import ValidationError

from app.database.repository import repo
from app.schemas.models import JobCreateRequest
from app.services.gemini_service import analyze_job_description_with_ai
from app.utils.security import api_error, api_response, require_auth

jobs_bp = Blueprint("jobs", __name__, url_prefix="/api/jobs")


@jobs_bp.get("")
@require_auth
def list_jobs():
    jobs = repo.list("jobs")
    candidates = repo.list("candidates")
    screenings = repo.list("screening_results")

    enriched = []
    for job in jobs:
        job_cands = [c for c in candidates if c.get("job_id") == job["id"]]
        job_scr = [s for s in screenings if s.get("job_id") == job["id"]]
        avg_score = round(sum(s.get("overall_score", 0) for s in job_scr) / len(job_scr), 1) if job_scr else 0.0
        enriched.append(
            {
                **job,
                "applicant_count": len(job_cands),
                "shortlisted_count": sum(1 for c in job_cands if c.get("status") == "shortlisted"),
                "avg_score": avg_score,
            }
        )
    return api_response(enriched)


@jobs_bp.get("/<job_id>")
@require_auth
def get_job(job_id: str):
    job = repo.get("jobs", job_id)
    if not job:
        return api_error("Job not found.", 404, "NOT_FOUND")
    candidates = repo.list("candidates", {"job_id": job_id})
    screenings = {s["candidate_id"]: s for s in repo.list("screening_results", {"job_id": job_id})}
    applicants = [
        {**c, "screening": screenings.get(c["id"])}
        for c in candidates
    ]
    applicants.sort(key=lambda x: (x.get("screening") or {}).get("overall_score", 0), reverse=True)
    return api_response({**job, "applicants": applicants})


@jobs_bp.post("")
@require_auth
def create_job():
    body = request.get_json(silent=True) or {}
    try:
        parsed = JobCreateRequest.model_validate(body)
    except ValidationError as exc:
        return api_error("Invalid job payload.", 400, "VALIDATION_ERROR", exc.errors())

    payload = parsed.model_dump()
    if not payload["scoring_weights"]:
        payload["scoring_weights"] = {
            "required_skills": 40,
            "experience": 25,
            "education": 15,
            "preferred_skills": 10,
            "projects_certifications": 10,
        }
    payload["created_by"] = g.current_user.get("sub")
    payload["ai_provider"] = "manual"
    job = repo.create("jobs", payload)
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "JOB_CREATED", "job", job["id"], f"Created job opening: {job['title']}")
    return api_response(job, "Job created successfully.", 201)


@jobs_bp.put("/<job_id>")
@require_auth
def update_job(job_id: str):
    existing = repo.get("jobs", job_id)
    if not existing:
        return api_error("Job not found.", 404, "NOT_FOUND")
    body = request.get_json(silent=True) or {}
    allowed_fields = {
        "title", "department", "location", "employment_type", "description",
        "required_skills", "preferred_skills", "qualifications", "min_experience_years",
        "responsibilities", "certifications", "status", "scoring_weights",
    }
    updates = {k: v for k, v in body.items() if k in allowed_fields}
    updated = repo.update("jobs", job_id, updates)
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "JOB_UPDATED", "job", job_id, f"Updated job opening: {updated['title']}")
    return api_response(updated, "Job updated successfully.")


@jobs_bp.delete("/<job_id>")
@require_auth
def delete_job(job_id: str):
    existing = repo.get("jobs", job_id)
    if not existing:
        return api_error("Job not found.", 404, "NOT_FOUND")
    repo.delete("jobs", job_id)
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "JOB_DELETED", "job", job_id, f"Deleted job opening: {existing['title']}")
    return api_response(None, "Job deleted successfully.")


@jobs_bp.post("/analyze")
@require_auth
def analyze_job_description():
    body = request.get_json(silent=True) or {}
    title = (body.get("title") or "").strip()
    description = (body.get("description") or "").strip()
    if len(description) < 15:
        return api_error("Please provide a fuller job description to analyze.", 400, "VALIDATION_ERROR")

    schema, note = analyze_job_description_with_ai(title or "Untitled Role", description)
    return api_response(schema.model_dump(), note or "Job description analyzed successfully.")
