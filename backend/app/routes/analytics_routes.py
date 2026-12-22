from __future__ import annotations

from collections import Counter

from flask import Blueprint, Response, request

from config import Config
from app.database.repository import repo
from app.services.gemini_service import is_gemini_configured
from app.services.report_service import generate_csv_report, generate_pdf_report
from app.utils.security import api_error, api_response, require_auth

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api")


@analytics_bp.get("/health")
def health():
    return api_response(
        {
            "status": "healthy",
            "storage_mode": repo.mode,
            "gemini_configured": is_gemini_configured(),
            "gemini_model": Config.GEMINI_MODEL,
            "scoring_weights": Config.SCORING_WEIGHTS,
        },
        "HireWise AI backend is running.",
    )


@analytics_bp.get("/analytics/overview")
@require_auth
def overview():
    jobs = repo.list("jobs")
    candidates = repo.list("candidates")
    screenings = repo.list("screening_results")
    workflows = repo.list("ai_workflows")
    audit_logs = sorted(repo.list("audit_logs"), key=lambda x: x.get("timestamp", ""), reverse=True)[:10]

    skills_counter: Counter[str] = Counter()
    for c in candidates:
        for sk in (c.get("parsed_resume") or {}).get("technical_skills", []):
            skills_counter[sk] += 1

    gaps_counter: Counter[str] = Counter()
    for s in screenings:
        for sk in s.get("missing_skills") or []:
            gaps_counter[sk] += 1

    job_dist = []
    for j in jobs:
        j_cands = [c for c in candidates if c.get("job_id") == j["id"]]
        j_scr = [s for s in screenings if s.get("job_id") == j["id"]]
        avg = round(sum(s.get("overall_score", 0) for s in j_scr) / len(j_scr), 1) if j_scr else 0
        job_dist.append(
            {
                "job_id": j["id"],
                "name": j["title"][:26] + ("…" if len(j["title"]) > 26 else ""),
                "full_title": j["title"],
                "candidates": len(j_cands),
                "shortlisted": sum(1 for c in j_cands if c.get("status") == "shortlisted"),
                "avg_score": avg,
            }
        )

    score_buckets = {"0-49": 0, "50-69": 0, "70-84": 0, "85-100": 0}
    for s in screenings:
        sc = s.get("recruiter_override_score") if s.get("recruiter_override_score") is not None else s.get("overall_score", 0)
        if sc < 50:
            score_buckets["0-49"] += 1
        elif sc < 70:
            score_buckets["50-69"] += 1
        elif sc < 85:
            score_buckets["70-84"] += 1
        else:
            score_buckets["85-100"] += 1

    status_counts = Counter(c.get("status", "awaiting_review") for c in candidates)

    return api_response(
        {
            "kpis": {
                "total_jobs": len(jobs),
                "open_jobs": sum(1 for j in jobs if j.get("status", "open") == "open"),
                "total_resumes": len(candidates),
                "processed_candidates": len(screenings),
                "awaiting_review": status_counts.get("awaiting_review", 0),
                "shortlisted": status_counts.get("shortlisted", 0),
                "workflows_awaiting_approval": sum(1 for w in workflows if w.get("status") == "awaiting_human_approval"),
                "avg_match_score": round(sum(s.get("overall_score", 0) for s in screenings) / len(screenings), 1) if screenings else 0,
            },
            "skills_distribution": [{"skill": k, "count": v} for k, v in skills_counter.most_common(10)],
            "skill_gaps": [{"skill": k, "count": v} for k, v in gaps_counter.most_common(8)],
            "job_distribution": job_dist,
            "score_distribution": [{"range": k, "count": v} for k, v in score_buckets.items()],
            "status_breakdown": [{"status": k.replace("_", " ").title(), "count": v} for k, v in status_counts.items()],
            "recent_activities": audit_logs,
        }
    )


@analytics_bp.get("/reports/export")
@require_auth
def export_report():
    report_type = request.args.get("type", "candidate_screening")
    fmt = request.args.get("format", "csv").lower()
    job_id = request.args.get("job_id")
    candidate_id = request.args.get("candidate_id")

    jobs_map = {j["id"]: j for j in repo.list("jobs")}
    cands_map = {c["id"]: c for c in repo.list("candidates")}
    screenings = repo.list("screening_results", {"job_id": job_id} if job_id else None)
    if candidate_id:
        screenings = [s for s in screenings if s.get("candidate_id") == candidate_id]

    rows = []
    for s in screenings:
        c = cands_map.get(s.get("candidate_id"), {})
        j = jobs_map.get(s.get("job_id"), {})
        rows.append(
            {
                "Candidate": c.get("name", "Unknown"),
                "Email": c.get("email") or "Not specified",
                "Job Title": j.get("title", "Unknown"),
                "Score": s.get("recruiter_override_score") if s.get("recruiter_override_score") is not None else s.get("overall_score", 0),
                "Status": (c.get("status") or "awaiting_review").replace("_", " ").title(),
                "Matching Skills": ", ".join(s.get("matching_skills") or []),
                "Missing Skills": ", ".join(s.get("missing_skills") or []),
                "Recommendation": s.get("recommendation_label", ""),
            }
        )

    if fmt == "csv":
        csv_data = generate_csv_report(report_type, rows)
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename=hirewise_{report_type}.csv"},
        )

    if fmt == "pdf":
        titles = {
            "candidate_screening": "Candidate Screening Report",
            "candidate_comparison": "Candidate Comparison Report",
            "job_recruitment": "Job Recruitment Report",
            "ai_analysis": "AI Analysis & Explainability Report",
        }
        table_data = [["Candidate", "Role", "Score", "Status", "Missing Skills"]]
        for r in rows:
            table_data.append(
                [
                    str(r["Candidate"])[:24],
                    str(r["Job Title"])[:24],
                    f"{r['Score']}/100",
                    str(r["Status"]),
                    str(r["Missing Skills"] or "None")[:28],
                ]
            )
        sections = []
        for s in screenings[:6]:
            c = cands_map.get(s.get("candidate_id"), {})
            sections.append(
                (
                    f"{c.get('name', 'Candidate')} — {s.get('overall_score')}/100 ({s.get('recommendation_label', '')})",
                    [
                        f"Explanation: {s.get('ai_explanation', '')}",
                        f"Experience: {s.get('experience_comparison', '')}",
                        f"Education: {s.get('education_comparison', '')}",
                        f"Verification Areas: {'; '.join(s.get('recruiter_verification_areas') or ['None noted'])}",
                    ],
                )
            )
        pdf_bytes = generate_pdf_report(
            title=titles.get(report_type, "HireWise AI Recruitment Report"),
            subtitle=f"Report type: {report_type.replace('_', ' ').title()} | Records: {len(rows)}",
            sections=sections or [("Summary", ["No screening records matched your selected filter."])],
            table_data=table_data if len(table_data) > 1 else None,
        )
        return Response(
            pdf_bytes,
            mimetype="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=hirewise_{report_type}.pdf"},
        )

    return api_error("Unsupported export format. Use 'csv' or 'pdf'.", 400, "INVALID_FORMAT")


@analytics_bp.get("/settings")
@require_auth
def get_settings():
    return api_response(
        {
            "gemini_configured": is_gemini_configured(),
            "gemini_model": Config.GEMINI_MODEL,
            "storage_mode": repo.mode,
            "max_upload_mb": Config.MAX_CONTENT_LENGTH_MB,
            "allowed_extensions": sorted(Config.ALLOWED_EXTENSIONS),
            "scoring_weights": Config.SCORING_WEIGHTS,
        }
    )
