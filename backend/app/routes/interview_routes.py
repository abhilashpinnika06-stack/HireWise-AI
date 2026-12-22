from __future__ import annotations

from flask import Blueprint, g, request

from app.database.repository import repo
from app.services.interview_service import generate_interview_pack
from app.utils.security import api_error, api_response, require_auth

interviews_bp = Blueprint("interviews", __name__, url_prefix="/api/interviews")


@interviews_bp.get("")
@require_auth
def list_interviews():
    packs = repo.list("interview_questions")
    cands = {c["id"]: c.get("name") for c in repo.list("candidates")}
    jobs = {j["id"]: j.get("title") for j in repo.list("jobs")}
    enriched = [
        {**p, "candidate_name": cands.get(p.get("candidate_id"), "Unknown"), "job_title": jobs.get(p.get("job_id"), "Unknown")}
        for p in packs
    ]
    return api_response(enriched)


@interviews_bp.post("/generate")
@require_auth
def generate_questions():
    body = request.get_json(silent=True) or {}
    candidate_id = body.get("candidate_id")
    job_id = body.get("job_id")
    if not candidate_id:
        return api_error("candidate_id is required.", 400, "VALIDATION_ERROR")
    cand = repo.get("candidates", candidate_id)
    if not cand:
        return api_error("Candidate not found.", 404, "NOT_FOUND")
    job = repo.get("jobs", job_id or cand.get("job_id", ""))
    if not job:
        return api_error("Job opening not found for this candidate.", 404, "NOT_FOUND")

    screening = repo.find_one("screening_results", {"candidate_id": candidate_id, "job_id": job["id"]})
    pack_schema, note = generate_interview_pack(cand, job, screening)
    existing = repo.find_one("interview_questions", {"candidate_id": candidate_id, "job_id": job["id"]})
    payload = {**pack_schema.model_dump(), "candidate_id": candidate_id, "job_id": job["id"], "approved": False}
    if existing:
        saved = repo.update("interview_questions", existing["id"], payload)
    else:
        saved = repo.create("interview_questions", payload)

    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "INTERVIEW_PACK_GENERATED", "interview_questions", saved["id"], f"Generated interview guide for {cand.get('name')} ({job.get('title')}).")
    return api_response(saved, note or "Interview question guide generated (awaiting recruiter approval).", 201)


@interviews_bp.post("/<pack_id>/approve")
@require_auth
def approve_pack(pack_id: str):
    existing = repo.get("interview_questions", pack_id)
    if not existing:
        return api_error("Interview pack not found.", 404, "NOT_FOUND")
    updated = repo.update("interview_questions", pack_id, {"approved": True})
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "INTERVIEW_PACK_APPROVED", "interview_questions", pack_id, "Recruiter approved interview question guide.")
    return api_response(updated, "Interview guide approved by recruiter.")
