from __future__ import annotations

from pathlib import Path

from flask import Blueprint, g, request

from config import Config
from app.database.repository import repo
from app.services.document_service import DocumentExtractionError, extract_resume_text
from app.services.fairness_service import run_fairness_check
from app.services.gemini_service import analyze_resume_with_ai
from app.services.matching_service import match_candidate_to_job
from app.utils.security import (
    api_error,
    api_response,
    make_safe_storage_name,
    require_auth,
    sanitize_filename,
)

candidates_bp = Blueprint("candidates", __name__, url_prefix="/api/candidates")


@candidates_bp.get("")
@require_auth
def list_candidates():
    job_id = request.args.get("job_id")
    status = request.args.get("status")
    search = (request.args.get("search") or "").strip().lower()
    sort_by = request.args.get("sort_by", "score")

    candidates = repo.list("candidates", {"job_id": job_id} if job_id else None)
    screenings = {(s["candidate_id"], s["job_id"]): s for s in repo.list("screening_results")}
    jobs_map = {j["id"]: j for j in repo.list("jobs")}

    rows = []
    for c in candidates:
        if status and c.get("status") != status:
            continue
        if search:
            skills_str = " ".join((c.get("parsed_resume") or {}).get("technical_skills", []))
            haystack = f"{c.get('name', '')} {c.get('email', '')} {skills_str}".lower()
            if search not in haystack:
                continue
        scr = screenings.get((c["id"], c.get("job_id")))
        job = jobs_map.get(c.get("job_id"), {})
        rows.append(
            {
                **c,
                "job_title": job.get("title", "Unassigned"),
                "screening": scr,
                "score": (
                    scr.get("recruiter_override_score")
                    if scr and scr.get("recruiter_override_score") is not None
                    else (scr.get("overall_score", 0) if scr else 0)
                ),
            }
        )

    if sort_by == "name":
        rows.sort(key=lambda r: (r.get("name") or "").lower())
    elif sort_by == "date":
        rows.sort(key=lambda r: r.get("created_at") or "", reverse=True)
    else:
        rows.sort(key=lambda r: r.get("score") or 0, reverse=True)

    return api_response(rows)


@candidates_bp.get("/<candidate_id>")
@require_auth
def get_candidate(candidate_id: str):
    cand = repo.get("candidates", candidate_id)
    if not cand:
        return api_error("Candidate not found.", 404, "NOT_FOUND")
    job = repo.get("jobs", cand.get("job_id", "")) if cand.get("job_id") else None
    screening = repo.find_one("screening_results", {"candidate_id": candidate_id, "job_id": cand.get("job_id")}) if cand.get("job_id") else None
    feedback = repo.list("recruiter_feedback", {"candidate_id": candidate_id})
    interviews = repo.list("interview_questions", {"candidate_id": candidate_id})
    workflows = repo.list("ai_workflows", {"candidate_id": candidate_id})
    fairness = run_fairness_check(cand.get("raw_text", ""), cand.get("parsed_resume") or {}).model_dump()
    return api_response(
        {
            **cand,
            "job": job,
            "screening": screening,
            "feedback_history": feedback,
            "interview_packs": interviews,
            "workflows": workflows,
            "fairness_audit": fairness,
        }
    )


@candidates_bp.post("/upload")
@require_auth
def upload_resumes():
    job_id = (request.form.get("job_id") or "").strip()
    run_matching = request.form.get("auto_match", "true").lower() != "false"
    model = (request.form.get("model") or "").strip() or None

    job = repo.get("jobs", job_id) if job_id else None
    if job_id and not job:
        return api_error("Selected job opening does not exist.", 404, "JOB_NOT_FOUND")

    files = request.files.getlist("resumes") or request.files.getlist("file")
    if not files:
        return api_error("No resume files provided. Upload one or more PDF or DOCX files.", 400, "NO_FILES")

    Config.ensure_directories()
    processed = []
    errors = []

    for f in files:
        raw_name = f.filename or ""
        safe_display = sanitize_filename(raw_name)
        try:
            stored_name = make_safe_storage_name(safe_display)
        except ValueError as exc:
            errors.append({"filename": safe_display, "error": str(exc)})
            continue

        dest = Path(Config.UPLOAD_FOLDER) / stored_name
        try:
            f.save(str(dest))
            extracted = extract_resume_text(dest)
            parsed_schema, ai_note = analyze_resume_with_ai(extracted.text, safe_display, model=model)
            parsed = parsed_schema.model_dump()

            cand_name = parsed.get("candidate_name") or Path(safe_display).stem.replace("_", " ").replace("-", " ").title()
            candidate = repo.create(
                "candidates",
                {
                    "name": cand_name,
                    "email": parsed.get("email"),
                    "phone": parsed.get("phone"),
                    "job_id": job_id or None,
                    "source_filename": safe_display,
                    "stored_filename": stored_name,
                    "file_type": extracted.file_type,
                    "page_count": extracted.page_count,
                    "word_count": extracted.word_count,
                    "raw_text": extracted.text,
                    "parsed_resume": parsed,
                    "status": "awaiting_review",
                    "created_by": g.current_user.get("sub"),
                },
            )

            screening_record = None
            if job and run_matching:
                match = match_candidate_to_job(candidate, job)
                screening_record = repo.create(
                    "screening_results",
                    {
                        **match.model_dump(),
                        "candidate_id": candidate["id"],
                        "job_id": job["id"],
                        "recruiter_override_score": None,
                    },
                )

            repo.log_audit(
                g.current_user.get("name", "Recruiter"),
                g.current_user.get("sub", ""),
                "RESUME_UPLOADED",
                "candidate",
                candidate["id"],
                f"Uploaded & processed '{safe_display}' ({extracted.page_count} page(s), provider: {parsed.get('ai_provider')}).",
            )
            processed.append(
                {
                    "candidate": candidate,
                    "screening": screening_record,
                    "notice": ai_note or None,
                }
            )
        except DocumentExtractionError as exc:
            dest.unlink(missing_ok=True)
            errors.append({"filename": safe_display, "error": str(exc)})
        except Exception as exc:
            dest.unlink(missing_ok=True)
            errors.append({"filename": safe_display, "error": f"Processing failed: {exc}"})

    status_code = 201 if processed else 400
    msg = f"Processed {len(processed)} resume(s)." + (f" {len(errors)} failed." if errors else "")
    return api_response({"processed": processed, "errors": errors}, msg, status_code)


@candidates_bp.post("/<candidate_id>/analyze")
@require_auth
def reanalyze_candidate(candidate_id: str):
    cand = repo.get("candidates", candidate_id)
    if not cand:
        return api_error("Candidate not found.", 404, "NOT_FOUND")
    body = request.get_json(silent=True) or {}
    model = body.get("model") or None
    parsed_schema, note = analyze_resume_with_ai(cand.get("raw_text", ""), cand.get("source_filename", ""), model=model)
    parsed = parsed_schema.model_dump()
    updated = repo.update("candidates", candidate_id, {"parsed_resume": parsed, "email": parsed.get("email") or cand.get("email"), "phone": parsed.get("phone") or cand.get("phone")})
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "CANDIDATE_REANALYZED", "candidate", candidate_id, f"Re-analyzed resume via {parsed.get('ai_provider')}.")
    return api_response(updated, note or "Candidate analysis refreshed.")


@candidates_bp.patch("/<candidate_id>/status")
@require_auth
def update_candidate_status(candidate_id: str):
    cand = repo.get("candidates", candidate_id)
    if not cand:
        return api_error("Candidate not found.", 404, "NOT_FOUND")
    body = request.get_json(silent=True) or {}
    status = body.get("status", "")
    valid_statuses = {"awaiting_review", "shortlisted", "interview_scheduled", "on_hold", "withdrawn"}
    if status not in valid_statuses:
        return api_error(f"Invalid status. Allowed: {', '.join(sorted(valid_statuses))}.", 400, "VALIDATION_ERROR")

    updated = repo.update("candidates", candidate_id, {"status": status})
    repo.log_audit(
        g.current_user.get("name", "Recruiter"),
        g.current_user.get("sub", ""),
        "CANDIDATE_STATUS_CHANGED",
        "candidate",
        candidate_id,
        f"Changed {cand.get('name')} status to '{status}'. (Human recruiter decision)",
    )
    return api_response(updated, f"Candidate status updated to {status.replace('_', ' ')}.")


@candidates_bp.delete("/<candidate_id>")
@require_auth
def delete_candidate(candidate_id: str):
    cand = repo.get("candidates", candidate_id)
    if not cand:
        return api_error("Candidate not found.", 404, "NOT_FOUND")
    if cand.get("stored_filename"):
        (Path(Config.UPLOAD_FOLDER) / cand["stored_filename"]).unlink(missing_ok=True)
    repo.delete("candidates", candidate_id)
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "CANDIDATE_DELETED", "candidate", candidate_id, f"Removed candidate record: {cand.get('name')}")
    return api_response(None, "Candidate deleted.")
