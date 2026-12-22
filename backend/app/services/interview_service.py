from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.schemas.models import InterviewPackSchema, InterviewQuestionItem
from app.services.gemini_service import call_gemini_json, is_gemini_configured


def _build_local_interview_pack(candidate: dict[str, Any], job: dict[str, Any], screening: dict[str, Any] | None) -> InterviewPackSchema:
    parsed = candidate.get("parsed_resume") or {}
    skills = list((screening or {}).get("matching_skills") or parsed.get("technical_skills") or job.get("required_skills") or [])
    gaps = list((screening or {}).get("missing_skills") or [])
    projects = list(parsed.get("projects") or [])
    job_title = job.get("title", "this role")

    tech_q: list[InterviewQuestionItem] = []
    for sk in skills[:2]:
        tech_q.append(
            InterviewQuestionItem(
                category="technical",
                question=f"Can you walk through a challenging problem you solved using {sk}, including trade-offs you considered?",
                intent=f"Validate depth of practical experience with {sk}.",
                evaluation_criteria=[
                    f"Explains concrete implementation choices using {sk}",
                    "Identifies measurable outcomes or debugging approach",
                ],
                difficulty="Medium",
            )
        )
    if gaps:
        tech_q.append(
            InterviewQuestionItem(
                category="technical",
                question=f"Your resume does not highlight {gaps[0]}. How would you ramp up quickly or relate prior tools you used to {gaps[0]}?",
                intent=f"Explore adaptability regarding skill gap: {gaps[0]}.",
                evaluation_criteria=["Demonstrates transferable fundamentals", "Shows honest self-assessment"],
                difficulty="Medium",
            )
        )

    project_q: list[InterviewQuestionItem] = []
    if projects:
        p = projects[0]
        project_q.append(
            InterviewQuestionItem(
                category="project",
                question=f"In your project '{p.get('name', 'listed project')}', what was the hardest technical bottleneck and how did you measure success?",
                intent="Verify ownership, problem-solving, and authenticity of project work.",
                evaluation_criteria=["Clear individual contribution", "Concrete metrics or architecture reasoning"],
                difficulty="Hard",
            )
        )
    else:
        project_q.append(
            InterviewQuestionItem(
                category="project",
                question="Describe a recent technical project from end to end—architecture, key decisions, and what you would improve today.",
                intent="Evaluate end-to-end engineering maturity.",
                evaluation_criteria=["Coherent architecture explanation", "Thoughtful retrospective"],
                difficulty="Medium",
            )
        )

    hr_q = [
        InterviewQuestionItem(
            category="hr",
            question="Tell us about a time you collaborated across teams with competing priorities. How did you keep delivery moving smoothly?",
            intent="Assess teamwork, empathy, and communication clarity.",
            evaluation_criteria=["Structured STAR response", "Constructive conflict resolution"],
            difficulty="Easy",
        ),
        InterviewQuestionItem(
            category="hr",
            question=f"What excites you most about contributing as a {job_title}, and how do you approach feedback during code or design reviews?",
            intent="Evaluate role motivation and growth mindset.",
            evaluation_criteria=["Aligned role understanding", "Openness to iterative feedback"],
            difficulty="Easy",
        ),
    ]

    role_q = [
        InterviewQuestionItem(
            category="role_specific",
            question=f"In the first 90 days as {job_title}, what signals would you track to verify your work is improving quality and reliability?",
            intent="Assess outcome-oriented thinking tailored to the job description.",
            evaluation_criteria=["Connects technical work to measurable KPIs", "Prioritizes pragmatic milestones"],
            difficulty="Medium",
        )
    ]

    return InterviewPackSchema(
        technical_questions=tech_q,
        hr_questions=hr_q,
        project_questions=project_q,
        role_specific_questions=role_q,
        overall_evaluation_rubric=[
            "Core technical competence aligned with required skills (35%)",
            "Project ownership & problem-solving rigor (25%)",
            "Adaptability & willingness to bridge skill gaps (20%)",
            "Communication, collaboration & role clarity (20%)",
        ],
        ai_provider="local_template",
    )


def generate_interview_pack(candidate: dict[str, Any], job: dict[str, Any], screening: dict[str, Any] | None) -> tuple[InterviewPackSchema, str]:
    if is_gemini_configured():
        parsed = candidate.get("parsed_resume") or {}
        prompt = f"""
Create a structured, fair, job-related interview guide for the candidate and role below.
Avoid any personal or sensitive-attribute questions. Return valid JSON matching:
{{
  "technical_questions": [{{"category":"technical","question":"","intent":"","evaluation_criteria":[""],"difficulty":"Medium"}}],
  "hr_questions": [{{"category":"hr","question":"","intent":"","evaluation_criteria":[""],"difficulty":"Easy"}}],
  "project_questions": [{{"category":"project","question":"","intent":"","evaluation_criteria":[""],"difficulty":"Hard"}}],
  "role_specific_questions": [{{"category":"role_specific","question":"","intent":"","evaluation_criteria":[""],"difficulty":"Medium"}}],
  "overall_evaluation_rubric": [""]
}}

Job Title: {job.get('title')}
Required Skills: {job.get('required_skills')}
Candidate Skills: {parsed.get('technical_skills')}
Candidate Projects: {parsed.get('projects')}
Skill Gaps: {(screening or {}).get('missing_skills', [])}
"""
        data, err = call_gemini_json(prompt)
        if data:
            try:
                data["ai_provider"] = "gemini"
                return InterviewPackSchema.model_validate(data), ""
            except ValidationError as exc:
                return _build_local_interview_pack(candidate, job, screening), f"Validation fallback: {exc}"
        return _build_local_interview_pack(candidate, job, screening), f"Gemini fallback: {err}"

    return _build_local_interview_pack(candidate, job, screening), ""
