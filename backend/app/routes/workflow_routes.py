from __future__ import annotations

from flask import Blueprint, g, request

from app.agents.workflow import run_workflow
from app.database.repository import repo
from app.utils.security import api_error, api_response, require_auth

workflows_bp = Blueprint("workflows", __name__, url_prefix="/api/workflows")


@workflows_bp.get("")
@require_auth
def list_workflows():
    workflows = repo.list("ai_workflows")
    cands = {c["id"]: c.get("name") for c in repo.list("candidates")}
    jobs = {j["id"]: j.get("title") for j in repo.list("jobs")}
    enriched = [
        {**w, "candidate_name": cands.get(w.get("candidate_id"), "Unknown"), "job_title": jobs.get(w.get("job_id"), "Unknown")}
        for w in workflows
    ]
    return api_response(enriched)


@workflows_bp.post("/run")
@require_auth
def trigger_workflow():
    body = request.get_json(silent=True) or {}
    candidate_id = body.get("candidate_id")
    job_id = body.get("job_id")
    if not candidate_id or not job_id:
        return api_error("candidate_id and job_id are required.", 400, "VALIDATION_ERROR")
    try:
        wf = run_workflow(
            candidate_id=candidate_id,
            job_id=job_id,
            human_approved=False,
            actor=g.current_user.get("name", "Recruiter"),
            actor_id=g.current_user.get("sub", ""),
        )
        return api_response(wf, "Multi-agent workflow executed and paused at human recruiter gate.", 201)
    except ValueError as exc:
        return api_error(str(exc), 404, "NOT_FOUND")


@workflows_bp.post("/<workflow_id>/approve")
@require_auth
def approve_workflow(workflow_id: str):
    existing = repo.get("ai_workflows", workflow_id)
    if not existing:
        return api_error("Workflow not found.", 404, "NOT_FOUND")
    try:
        wf = run_workflow(
            candidate_id=existing["candidate_id"],
            job_id=existing["job_id"],
            human_approved=True,
            workflow_id=workflow_id,
            actor=g.current_user.get("name", "Recruiter"),
            actor_id=g.current_user.get("sub", ""),
        )
        return api_response(wf, "Human approval recorded. Interview Assistant and Recruitment Report completed.")
    except ValueError as exc:
        return api_error(str(exc), 404, "NOT_FOUND")
