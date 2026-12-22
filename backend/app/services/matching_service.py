from __future__ import annotations

import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config import Config
from app.schemas.models import CandidateMatchSchema, ScoreBreakdown
from app.services.fairness_service import run_fairness_check

# Semantic alias groups for recognizing equivalent terminology
SYNONYM_GROUPS: list[set[str]] = [
    {"javascript", "js", "ecmascript", "es6"},
    {"typescript", "ts"},
    {"machine learning", "ml", "supervised learning", "statistical learning"},
    {"natural language processing", "nlp", "text mining", "computational linguistics"},
    {"deep learning", "dl", "neural networks"},
    {"react", "react.js", "reactjs"},
    {"node", "node.js", "nodejs"},
    {"next", "next.js", "nextjs"},
    {"google cloud", "gcp", "google cloud platform"},
    {"kubernetes", "k8s"},
    {"amazon web services", "aws"},
    {"rest api", "rest apis", "restful api", "restful apis"},
    {"postgres", "postgresql", "psql"},
    {"mongo", "mongodb"},
    {"firestore", "firebase firestore", "cloud firestore"},
    {"python flask", "flask"},
    {"scikit-learn", "sklearn", "scikit learn"},
    {"large language model", "llm", "llms", "generative ai", "genai"},
    {"retrieval augmented generation", "rag"},
    {"ci/cd", "cicd", "continuous integration"},
    {"powerbi", "power bi"},
    {"data visualization", "data viz", "dashboarding"},
]

# Build lookup from normalized term -> canonical group id
_SYNONYM_INDEX: dict[str, int] = {}
for idx, group in enumerate(SYNONYM_GROUPS):
    for term in group:
        _SYNONYM_INDEX[term] = idx


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def _match_skill(required: str, candidate_skills: list[str]) -> tuple[str | None, str | None]:
    req_n = _norm(required)
    req_group = _SYNONYM_INDEX.get(req_n)
    for cand in candidate_skills:
        cand_n = _norm(cand)
        if req_n == cand_n:
            return cand, None  # exact match
        if req_group is not None and _SYNONYM_INDEX.get(cand_n) == req_group:
            return cand, "Normalized semantic synonym / acronym match"
        if len(req_n) >= 4 and (req_n in cand_n or cand_n in req_n):
            return cand, "Related skill phrase overlap"
    return None, None


_ST_MODEL = None
_ST_ATTEMPTED = False


def _compute_semantic_similarity(text_a: str, text_b: str) -> tuple[float, str]:
    """Use Sentence Transformers when installed; otherwise fall back to Scikit-learn TF-IDF cosine similarity."""
    global _ST_MODEL, _ST_ATTEMPTED
    if not _ST_ATTEMPTED:
        _ST_ATTEMPTED = True
        try:
            from sentence_transformers import SentenceTransformer

            _ST_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            _ST_MODEL = None

    if _ST_MODEL is not None:
        try:
            embeddings = _ST_MODEL.encode([text_a, text_b])
            sim = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
            return round(max(0.0, min(1.0, sim)), 3), "sentence-transformers-minilm"
        except Exception:
            pass

    if not text_a.strip() or not text_b.strip():
        return 0.0, "tfidf-synonym-cosine"
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        mat = vec.fit_transform([text_a, text_b])
        sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
        return round(max(0.0, min(1.0, sim)), 3), "tfidf-synonym-cosine"
    except ValueError:
        return 0.0, "tfidf-synonym-cosine"


def _resolve_weights(job: dict[str, Any]) -> dict[str, float]:
    raw = job.get("scoring_weights") or Config.SCORING_WEIGHTS
    weights = {
        "required_skills": float(raw.get("required_skills", 40)),
        "experience": float(raw.get("experience", 25)),
        "education": float(raw.get("education", 15)),
        "preferred_skills": float(raw.get("preferred_skills", 10)),
        "projects_certifications": float(raw.get("projects_certifications", 10)),
    }
    total = sum(weights.values())
    if total <= 0:
        return dict(Config.SCORING_WEIGHTS)
    return {k: round((v / total) * 100.0, 2) for k, v in weights.items()}


def match_candidate_to_job(candidate: dict[str, Any], job: dict[str, Any]) -> CandidateMatchSchema:
    parsed = candidate.get("parsed_resume") or {}
    cand_skills: list[str] = list(parsed.get("technical_skills") or [])
    req_skills: list[str] = list(job.get("required_skills") or [])
    pref_skills: list[str] = list(job.get("preferred_skills") or [])
    weights = _resolve_weights(job)

    # 1. Required skills (exact + semantic alias matching)
    matching_req: list[str] = []
    missing_req: list[str] = []
    semantic_matches: list[dict[str, str]] = []
    for req in req_skills:
        matched_cand, reason = _match_skill(req, cand_skills)
        if matched_cand:
            matching_req.append(req)
            if reason:
                semantic_matches.append({"required": req, "candidate": matched_cand, "reason": reason})
        else:
            missing_req.append(req)
    req_ratio = (len(matching_req) / len(req_skills)) if req_skills else 0.7
    req_points = round(req_ratio * weights["required_skills"], 1)

    # 2. Preferred skills
    matching_pref: list[str] = []
    missing_pref: list[str] = []
    for pref in pref_skills:
        matched_cand, reason = _match_skill(pref, cand_skills)
        if matched_cand:
            matching_pref.append(pref)
            if reason:
                semantic_matches.append({"required": pref, "candidate": matched_cand, "reason": reason})
        else:
            missing_pref.append(pref)
    pref_ratio = (len(matching_pref) / len(pref_skills)) if pref_skills else 0.6
    pref_points = round(pref_ratio * weights["preferred_skills"], 1)

    # 3. Experience (unknown info does NOT count as zero/failure; give neutral partial & flag verification)
    min_exp = float(job.get("min_experience_years") or 0.0)
    cand_exp = parsed.get("total_experience_years")
    uncertain: list[str] = []
    verification: list[str] = []

    if cand_exp is None:
        exp_ratio = 0.55
        exp_comparison = f"Experience duration not explicitly specified in resume vs {min_exp:g} yrs required. Needs recruiter verification."
        uncertain.append("Total years of relevant experience not clearly stated.")
        verification.append("Confirm exact years of hands-on experience during screening call.")
    elif min_exp <= 0:
        exp_ratio = 1.0
        exp_comparison = f"{cand_exp:g} years found (no strict minimum specified)."
    elif float(cand_exp) >= min_exp:
        exp_ratio = 1.0
        diff = round(float(cand_exp) - min_exp, 1)
        exp_comparison = f"{cand_exp:g} years found vs {min_exp:g} years required (+{diff:g} yrs above minimum)."
    else:
        exp_ratio = max(0.35, float(cand_exp) / min_exp)
        diff = round(min_exp - float(cand_exp), 1)
        exp_comparison = f"{cand_exp:g} years found vs {min_exp:g} years required ({diff:g} yrs below target; review trajectory)."
        verification.append("Assess project depth and ramp-up speed relative to experience target.")
    exp_points = round(exp_ratio * weights["experience"], 1)

    # 4. Education (never auto-fail when absent)
    education_list = parsed.get("education") or []
    job_quals = job.get("qualifications") or []
    if not education_list:
        edu_ratio = 0.5
        edu_comparison = "Education details were not clearly extracted. Please verify against the original resume."
        uncertain.append("Degree/institution could not be confirmed automatically.")
        verification.append("Verify academic background or equivalent practical experience.")
    else:
        deg_text = " ".join(e.get("degree", "") for e in education_list).lower()
        target_keywords = ["computer", "software", "data", "information", "statistics", "mathematics", "engineering", "b.tech", "m.tech", "b.e", "b.sc", "m.sc", "mba"]
        if any(k in deg_text for k in target_keywords) or not job_quals:
            edu_ratio = 0.9
            edu_comparison = f"{education_list[0].get('degree', 'Degree')} aligns with listed qualification criteria."
        else:
            edu_ratio = 0.7
            edu_comparison = f"{education_list[0].get('degree', 'Degree')} listed; verify domain relevance with hiring manager."
    edu_points = round(edu_ratio * weights["education"], 1)

    # 5. Projects & certifications
    projects = parsed.get("projects") or []
    certs = parsed.get("certifications") or []
    proj_score = min(1.0, (len(projects) * 0.35) + (len(certs) * 0.4))
    if not projects and not certs:
        proj_score = 0.25
        uncertain.append("No standalone projects or certifications section detected.")
    proj_points = round(proj_score * weights["projects_certifications"], 1)

    # Overall document semantic similarity (excluding sensitive attributes)
    fairness = run_fairness_check(candidate.get("raw_text", ""), parsed)
    job_text = f"{job.get('title', '')} {job.get('description', '')} {' '.join(req_skills)} {' '.join(pref_skills)}"
    cand_text = f"{parsed.get('professional_summary', '')} {' '.join(cand_skills)} " + " ".join(
        p.get("name", "") + " " + p.get("description", "") for p in projects
    )
    semantic_sim, emb_backend = _compute_semantic_similarity(job_text, cand_text)

    overall_score = round(min(100.0, req_points + exp_points + edu_points + pref_points + proj_points), 1)

    # Evidence quotes from resume
    evidence: list[str] = []
    for exp in (parsed.get("work_experience") or [])[:2]:
        for hl in (exp.get("highlights") or [])[:1]:
            evidence.append(f"{exp.get('title', 'Role')} ({exp.get('company', '')}): {hl}")
    for proj in projects[:2]:
        evidence.append(f"Project '{proj.get('name', '')}': {proj.get('description', '')}".strip())
    for cert in certs[:2]:
        evidence.append(f"Certification: {cert}")

    strengths: list[str] = []
    if req_skills and len(matching_req) == len(req_skills):
        strengths.append("Matches 100% of required technical skills via exact and semantic alignment.")
    elif matching_req:
        strengths.append(f"Covers {len(matching_req)}/{len(req_skills)} required skills ({', '.join(matching_req[:5])}).")
    if matching_pref:
        strengths.append(f"Brings preferred skills: {', '.join(matching_pref[:5])}.")
    if cand_exp is not None and float(cand_exp) >= min_exp:
        strengths.append(f"Meets or exceeds minimum experience ({cand_exp:g} yrs).")
    if semantic_matches:
        strengths.append("Semantic normalization resolved alternate skill phrasing without penalization.")

    skill_gaps = [f"'{s}' not explicitly documented in resume — confirm familiarity." for s in missing_req]
    if missing_pref:
        skill_gaps.append(f"Preferred skills not listed: {', '.join(missing_pref[:4])}.")
    for s in missing_req[:2]:
        verification.append(f"Ask candidate about hands-on experience with {s}.")

    if overall_score >= 82:
        rec_label = "Strong Match — Recommended for Interview"
    elif overall_score >= 65:
        rec_label = "Partial Match — Worth Screening"
    else:
        rec_label = "Needs Recruiter Review"

    explanation = (
        f"Score {overall_score}/100 reflects weighted alignment across required skills ({req_points}/{weights['required_skills']}), "
        f"experience ({exp_points}/{weights['experience']}), education ({edu_points}/{weights['education']}), "
        f"preferred skills ({pref_points}/{weights['preferred_skills']}), and projects/certifications ({proj_points}/{weights['projects_certifications']}). "
        f"Document semantic similarity is {semantic_sim:.2f} ({emb_backend}). "
        "Unknown fields are flagged for verification instead of automatic rejection. Final hiring decisions belong solely to human recruiters."
    )

    fairness_flags = list(fairness.unsupported_claims_detected)
    if fairness.detected_sensitive_mentions_in_resume:
        fairness_flags.append(
            f"Sensitive terms detected in raw text ({', '.join(fairness.detected_sensitive_mentions_in_resume)}) and strictly excluded from scoring."
        )

    return CandidateMatchSchema(
        overall_score=overall_score,
        score_breakdown=ScoreBreakdown(
            required_skills=req_points,
            experience=exp_points,
            education=edu_points,
            preferred_skills=pref_points,
            projects_certifications=proj_points,
            weights_used=weights,
        ),
        semantic_similarity=semantic_sim,
        embedding_backend=emb_backend,
        matching_skills=matching_req,
        semantic_skill_matches=semantic_matches,
        missing_skills=missing_req,
        matching_preferred_skills=matching_pref,
        missing_preferred_skills=missing_pref,
        experience_comparison=exp_comparison,
        education_comparison=edu_comparison,
        evidence_quotes=evidence[:6],
        strengths=strengths,
        skill_gaps=skill_gaps,
        uncertain_information=uncertain,
        recruiter_verification_areas=verification[:5],
        ai_explanation=explanation,
        recommendation_label=rec_label,
        fairness_flags=fairness_flags,
    )
