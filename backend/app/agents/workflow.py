from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.database.repository import repo
from app.services.fairness_service import run_fairness_check
from app.services.gemini_service import analyze_job_description_with_ai, analyze_resume_with_ai
from app.services.interview_service import generate_interview_pack
from app.services.matching_service import match_candidate_to_job
from app.utils.security import utc_now_iso


class RecruitmentWorkflowState(TypedDict, total=False):
    workflow_id: str
    candidate_id: str
    job_id: str
    candidate: dict[str, Any]
    job: dict[str, Any]
    parsed_resume: dict[str, Any]
    job_analysis: dict[str, Any]
    screening_result: dict[str, Any]
    fairness_audit: dict[str, Any]
    interview_pack: dict[str, Any]
    report_summary: dict[str, Any]
    human_approved: bool
    reused_cache: bool
    current_node: str
    status: str
    steps: list[dict[str, Any]]
    error: str | None


def _append_step(state: RecruitmentWorkflowState, node: str, agent: str, status: str, summary: str) -> list[dict[str, Any]]:
    steps = list(state.get("steps") or [])
    steps.append(
        {
            "node": node,
            "agent": agent,
            "status": status,
            "summary": summary,
            "timestamp": utc_now_iso(),
        }
    )
    return steps


def resume_analysis_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    candidate = dict(state.get("candidate") or repo.get("candidates", state["candidate_id"]) or {})
    reused = bool(state.get("reused_cache", False))
    parsed = candidate.get("parsed_resume")
    if parsed and parsed.get("technical_skills"):
        reused = True
        msg = f"Reused cached resume analysis ({len(parsed.get('technical_skills', []))} skills, provider: {parsed.get('ai_provider', 'cache')})."
    else:
        schema, note = analyze_resume_with_ai(candidate.get("raw_text", ""), candidate.get("source_filename", ""))
        parsed = schema.model_dump()
        repo.update("candidates", state["candidate_id"], {"parsed_resume": parsed})
        candidate["parsed_resume"] = parsed
        msg = f"Parsed {len(parsed.get('technical_skills', []))} skills via {parsed.get('ai_provider')}."
        if note:
            msg += f" ({note})"

    return {
        "candidate": candidate,
        "parsed_resume": parsed,
        "reused_cache": reused,
        "current_node": "resume_analysis",
        "steps": _append_step(state, "resume_analysis", "Resume Analysis Agent", "completed", msg),
    }


def job_analysis_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    job = dict(state.get("job") or repo.get("jobs", state["job_id"]) or {})
    reused = bool(state.get("reused_cache", False))
    if job.get("required_skills"):
        reused = True
        msg = f"Reused structured JD requirements for '{job.get('title')}' ({len(job.get('required_skills', []))} required skills)."
        job_analysis = {
            "job_title": job.get("title"),
            "required_skills": job.get("required_skills", []),
            "preferred_skills": job.get("preferred_skills", []),
            "qualifications": job.get("qualifications", []),
            "min_experience_years": job.get("min_experience_years", 0),
        }
    else:
        schema, note = analyze_job_description_with_ai(job.get("title", ""), job.get("description", ""))
        job_analysis = schema.model_dump()
        repo.update(
            "jobs",
            state["job_id"],
            {
                "required_skills": job_analysis["required_skills"],
                "preferred_skills": job_analysis["preferred_skills"],
                "qualifications": job_analysis["qualifications"],
                "min_experience_years": job_analysis["min_experience_years"],
                "ai_provider": job_analysis["ai_provider"],
            },
        )
        job.update(job_analysis)
        msg = f"Analyzed JD via {job_analysis['ai_provider']} ({len(job_analysis['required_skills'])} required skills)."
        if note:
            msg += f" ({note})"

    return {
        "job": job,
        "job_analysis": job_analysis,
        "reused_cache": reused,
        "current_node": "job_description_analysis",
        "steps": _append_step(state, "job_description_analysis", "Job Description Analysis Agent", "completed", msg),
    }


def candidate_matching_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    candidate = state["candidate"]
    job = state["job"]
    existing = repo.find_one("screening_results", {"candidate_id": state["candidate_id"], "job_id": state["job_id"]})
    reused = bool(state.get("reused_cache", False))
    if existing and state.get("human_approved"):
        result = existing
        reused = True
        msg = f"Reused existing screening score ({result.get('overall_score')}/100) during post-approval phase."
    else:
        match = match_candidate_to_job(candidate, job)
        payload = {
            **match.model_dump(),
            "candidate_id": state["candidate_id"],
            "job_id": state["job_id"],
            "recruiter_override_score": existing.get("recruiter_override_score") if existing else None,
        }
        if existing:
            result = repo.update("screening_results", existing["id"], payload) or payload
        else:
            result = repo.create("screening_results", payload)
        msg = (
            f"Computed {result['overall_score']}/100 weighted match score "
            f"(semantic similarity {result['semantic_similarity']:.2f}, backend: {result['embedding_backend']})."
        )

    return {
        "screening_result": result,
        "reused_cache": reused,
        "current_node": "candidate_matching",
        "steps": _append_step(state, "candidate_matching", "Candidate Matching Agent", "completed", msg),
    }


def candidate_evaluation_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    candidate = state["candidate"]
    screening = state["screening_result"]
    fairness = run_fairness_check(candidate.get("raw_text", ""), state.get("parsed_resume") or {})
    fairness_dict = fairness.model_dump()
    msg = (
        f"Explainability verified ({len(screening.get('evidence_quotes', []))} evidence quotes). "
        f"Fairness consistency: {fairness_dict['consistency_status']}. "
        f"Sensitive attributes excluded."
    )
    return {
        "fairness_audit": fairness_dict,
        "current_node": "candidate_evaluation",
        "steps": _append_step(state, "candidate_evaluation", "Candidate Evaluation Agent", "completed", msg),
    }


def human_review_gate_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    if state.get("human_approved"):
        msg = "Human recruiter approved continuation to Interview Assistant and Recruitment Report."
        return {
            "current_node": "human_recruiter_review",
            "status": "running",
            "steps": _append_step(state, "human_recruiter_review", "Human Recruiter Review Gate", "completed", msg),
        }
    msg = "Paused at human-in-the-loop gate. Recruiter approval required before generating final interview pack and report."
    return {
        "current_node": "human_recruiter_review",
        "status": "awaiting_human_approval",
        "steps": _append_step(state, "human_recruiter_review", "Human Recruiter Review Gate", "paused", msg),
    }


def route_after_human_review(state: RecruitmentWorkflowState) -> str:
    return "approved" if state.get("human_approved") else "pause"


def interview_assistant_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    pack_schema, note = generate_interview_pack(state["candidate"], state["job"], state.get("screening_result"))
    pack = pack_schema.model_dump()
    existing = repo.find_one("interview_questions", {"candidate_id": state["candidate_id"], "job_id": state["job_id"]})
    record = {**pack, "candidate_id": state["candidate_id"], "job_id": state["job_id"], "approved": True}
    if existing:
        saved = repo.update("interview_questions", existing["id"], record) or record
    else:
        saved = repo.create("interview_questions", record)
    q_count = (
        len(pack["technical_questions"])
        + len(pack["hr_questions"])
        + len(pack["project_questions"])
        + len(pack["role_specific_questions"])
    )
    msg = f"Generated {q_count} tailored interview questions and evaluation rubric ({pack['ai_provider']})."
    if note:
        msg += f" ({note})"
    return {
        "interview_pack": saved,
        "current_node": "interview_assistant",
        "steps": _append_step(state, "interview_assistant", "Interview Assistant Agent", "completed", msg),
    }


def recruitment_report_node(state: RecruitmentWorkflowState) -> RecruitmentWorkflowState:
    scr = state.get("screening_result") or {}
    report_summary = {
        "candidate_name": state["candidate"].get("name"),
        "job_title": state["job"].get("title"),
        "overall_score": scr.get("overall_score"),
        "recommendation_label": scr.get("recommendation_label"),
        "fairness_status": (state.get("fairness_audit") or {}).get("consistency_status", "Consistent"),
        "generated_at": utc_now_iso(),
        "ready_for_export": True,
    }
    msg = f"Compiled final recruitment summary report for {state['candidate'].get('name')} (ready for PDF/CSV export)."
    return {
        "report_summary": report_summary,
        "current_node": "recruitment_report",
        "status": "completed",
        "steps": _append_step(state, "recruitment_report", "Recruitment Report Agent", "completed", msg),
    }


def build_recruitment_graph():
    graph = StateGraph(RecruitmentWorkflowState)
    graph.add_node("resume_analysis", resume_analysis_node)
    graph.add_node("job_description_analysis", job_analysis_node)
    graph.add_node("candidate_matching", candidate_matching_node)
    graph.add_node("candidate_evaluation", candidate_evaluation_node)
    graph.add_node("human_recruiter_review", human_review_gate_node)
    graph.add_node("interview_assistant", interview_assistant_node)
    graph.add_node("recruitment_report", recruitment_report_node)

    graph.add_edge(START, "resume_analysis")
    graph.add_edge("resume_analysis", "job_description_analysis")
    graph.add_edge("job_description_analysis", "candidate_matching")
    graph.add_edge("candidate_matching", "candidate_evaluation")
    graph.add_edge("candidate_evaluation", "human_recruiter_review")
    graph.add_conditional_edges(
        "human_recruiter_review",
        route_after_human_review,
        {"approved": "interview_assistant", "pause": END},
    )
    graph.add_edge("interview_assistant", "recruitment_report")
    graph.add_edge("recruitment_report", END)
    return graph.compile()


_COMPILED_GRAPH = build_recruitment_graph()


def run_workflow(candidate_id: str, job_id: str, human_approved: bool = False, workflow_id: str | None = None, actor: str = "Recruiter", actor_id: str = "recruiter") -> dict[str, Any]:
    candidate = repo.get("candidates", candidate_id)
    job = repo.get("jobs", job_id)
    if not candidate or not job:
        raise ValueError("Candidate or Job not found.")

    initial_state: RecruitmentWorkflowState = {
        "workflow_id": workflow_id or "",
        "candidate_id": candidate_id,
        "job_id": job_id,
        "candidate": candidate,
        "job": job,
        "human_approved": human_approved,
        "reused_cache": False,
        "steps": [],
        "error": None,
    }

    try:
        final_state = _COMPILED_GRAPH.invoke(initial_state)
        record = {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "status": final_state.get("status", "awaiting_human_approval"),
            "current_node": final_state.get("current_node", "human_recruiter_review"),
            "human_approved": human_approved,
            "steps": final_state.get("steps", []),
            "reused_cache": final_state.get("reused_cache", False),
            "report_summary": final_state.get("report_summary"),
            "fairness_audit": final_state.get("fairness_audit"),
            "error": None,
        }
    except Exception as exc:
        record = {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "status": "failed",
            "current_node": "error",
            "human_approved": human_approved,
            "steps": initial_state.get("steps", []),
            "reused_cache": False,
            "error": str(exc),
        }

    if workflow_id:
        saved = repo.update("ai_workflows", workflow_id, record) or {**record, "id": workflow_id}
    else:
        saved = repo.create("ai_workflows", record)

    repo.log_audit(
        actor=actor,
        actor_id=actor_id,
        action="WORKFLOW_APPROVED_COMPLETED" if human_approved and record["status"] == "completed" else "WORKFLOW_EXECUTED",
        entity_type="ai_workflow",
        entity_id=saved["id"],
        details=f"LangGraph workflow status '{record['status']}' at node '{record['current_node']}' for {candidate.get('name')} → {job.get('title')}.",
    )
    return saved
