from __future__ import annotations

from flask import Blueprint, g, request
from pydantic import ValidationError

from app.database.repository import repo
from app.schemas.models import RecruiterCorrectionRequest
from app.services.fairness_service import EXCLUDED_ATTRIBUTES, run_fairness_check
from app.services.matching_service import match_candidate_to_job
from app.utils.security import api_error, api_response, require_auth

screening_bp = Blueprint("screening", __name__, url_prefix="/api/screening")


@screening_bp.post("/match")
@require_auth
def run_match():
    body = request.get_json(silent=True) or {}
    candidate_id = body.get("candidate_id")
    job_id = body.get("job_id")
    if not candidate_id or not job_id:
        return api_error("candidate_id and job_id are required.", 400, "VALIDATION_ERROR")

    cand = repo.get("candidates", candidate_id)
    job = repo.get("jobs", job_id)
    if not cand or not job:
        return api_error("Candidate or job not found.", 404, "NOT_FOUND")

    match = match_candidate_to_job(cand, job)
    existing = repo.find_one("screening_results", {"candidate_id": candidate_id, "job_id": job_id})
    payload = {
        **match.model_dump(),
        "candidate_id": candidate_id,
        "job_id": job_id,
        "recruiter_override_score": existing.get("recruiter_override_score") if existing else None,
    }
    if existing:
        saved = repo.update("screening_results", existing["id"], payload)
    else:
        saved = repo.create("screening_results", payload)

    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "CANDIDATE_MATCHED", "screening_result", saved["id"], f"Matched {cand.get('name')} against {job.get('title')} → {saved['overall_score']}/100.")
    return api_response(saved, "Candidate matching completed.")


@screening_bp.get("/results")
@require_auth
def list_results():
    job_id = request.args.get("job_id")
    results = repo.list("screening_results", {"job_id": job_id} if job_id else None)
    cands = {c["id"]: c for c in repo.list("candidates")}
    jobs = {j["id"]: j for j in repo.list("jobs")}

    enriched = []
    for r in results:
        c = cands.get(r.get("candidate_id"), {})
        j = jobs.get(r.get("job_id"), {})
        enriched.append(
            {
                **r,
                "candidate_name": c.get("name", "Unknown"),
                "candidate_status": c.get("status", "awaiting_review"),
                "candidate_skills": (c.get("parsed_resume") or {}).get("technical_skills", []),
                "job_title": j.get("title", "Unknown"),
                "effective_score": r.get("recruiter_override_score") if r.get("recruiter_override_score") is not None else r.get("overall_score", 0),
            }
        )
    enriched.sort(key=lambda x: x["effective_score"], reverse=True)
    return api_response(enriched)


@screening_bp.post("/compare")
@require_auth
def compare_candidates():
    body = request.get_json(silent=True) or {}
    ids = body.get("candidate_ids") or []
    if len(ids) < 2:
        return api_error("Select at least 2 candidates to compare.", 400, "VALIDATION_ERROR")

    items = []
    jobs = {j["id"]: j for j in repo.list("jobs")}
    for cid in ids[:5]:
        c = repo.get("candidates", cid)
        if not c:
            continue
        scr = repo.find_one("screening_results", {"candidate_id": cid, "job_id": c.get("job_id")}) if c.get("job_id") else None
        items.append({"candidate": c, "job": jobs.get(c.get("job_id")), "screening": scr})
    return api_response(items)


@screening_bp.post("/<screening_id>/correction")
@require_auth
def submit_correction(screening_id: str):
    scr = repo.get("screening_results", screening_id)
    if not scr:
        return api_error("Screening result not found.", 404, "NOT_FOUND")
    body = request.get_json(silent=True) or {}
    try:
        req = RecruiterCorrectionRequest.model_validate(body)
    except ValidationError as exc:
        return api_error("Invalid correction payload.", 400, "VALIDATION_ERROR", exc.errors())

    feedback = repo.create(
        "recruiter_feedback",
        {
            "candidate_id": scr["candidate_id"],
            "job_id": scr["job_id"],
            "recruiter_id": g.current_user.get("sub"),
            "previous_score": scr.get("overall_score"),
            "override_score": req.override_score,
            "status": req.status,
            "notes": req.notes,
            "reason": req.reason,
        },
    )
    if req.override_score is not None:
        repo.update("screening_results", screening_id, {"recruiter_override_score": req.override_score})
    if req.status:
        repo.update("candidates", scr["candidate_id"], {"status": req.status})

    repo.log_audit(
        g.current_user.get("name", "Recruiter"),
        g.current_user.get("sub", ""),
        "RECRUITER_CORRECTION",
        "screening_result",
        screening_id,
        f"Recruiter submitted manual correction (override={req.override_score}, reason={req.reason}).",
    )
    return api_response(feedback, "Recruiter correction recorded in audit history.", 201)


@screening_bp.get("/fairness")
@require_auth
def fairness_overview():
    candidates = repo.list("candidates")
    screenings = {s["candidate_id"]: s for s in repo.list("screening_results")}
    audits = []
    flagged = 0
    for c in candidates:
        res = run_fairness_check(c.get("raw_text", ""), c.get("parsed_resume") or {})
        if res.consistency_status != "Consistent" or res.detected_sensitive_mentions_in_resume:
            flagged += 1
        scr = screenings.get(c["id"])
        audits.append(
            {
                "candidate_id": c["id"],
                "candidate_name": c.get("name"),
                "score": (scr or {}).get("overall_score"),
                **res.model_dump(),
            }
        )

    feedback_list = repo.list("recruiter_feedback")
    audit_logs = sorted(repo.list("audit_logs"), key=lambda x: x.get("timestamp", ""), reverse=True)[:30]
    return api_response(
        {
            "excluded_attributes": EXCLUDED_ATTRIBUTES,
            "total_audited": len(audits),
            "flagged_for_review": flagged,
            "human_overrides_count": sum(1 for f in feedback_list if f.get("override_score") is not None),
            "audits": audits,
            "recent_audit_logs": audit_logs,
            "disclaimer": (
                "HireWise AI excludes protected/sensitive attributes from scoring and checks for unsupported AI claims. "
                "It does NOT guarantee completely unbiased decisions. Final hiring authority always remains with human recruiters."
            ),
        }
    )
