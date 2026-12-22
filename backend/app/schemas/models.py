from __future__ import annotations

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    degree: str = Field(default="Not specified")
    institution: str = Field(default="Not specified")
    year: Optional[str] = Field(default=None)
    gpa_or_score: Optional[str] = Field(default=None)


class ExperienceItem(BaseModel):
    title: str = Field(default="Not specified")
    company: str = Field(default="Not specified")
    duration: Optional[str] = Field(default=None)
    years: Optional[float] = Field(default=None)
    highlights: List[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str
    description: str = ""
    technologies: List[str] = Field(default_factory=list)


class ResumeAnalysisSchema(BaseModel):
    """Structured resume analysis returned by Gemini or local parser."""
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    professional_summary: str = ""
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    work_experience: List[ExperienceItem] = Field(default_factory=list)
    total_experience_years: Optional[float] = None
    projects: List[ProjectItem] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    missing_or_uncertain_fields: List[str] = Field(default_factory=list)
    ai_provider: str = "local_parser"
    model_name: str = "deterministic-nlp-v1"


class JobAnalysisSchema(BaseModel):
    """Structured job description analysis."""
    job_title: str
    department: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)
    min_experience_years: float = 0.0
    max_experience_years: Optional[float] = None
    responsibilities: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    summary: str = ""
    ai_provider: str = "local_parser"


class ScoreBreakdown(BaseModel):
    required_skills: float = 0.0
    experience: float = 0.0
    education: float = 0.0
    preferred_skills: float = 0.0
    projects_certifications: float = 0.0
    weights_used: Dict[str, float] = Field(default_factory=dict)


class CandidateMatchSchema(BaseModel):
    """Explainable candidate-to-job matching result."""
    overall_score: float = Field(ge=0.0, le=100.0)
    score_breakdown: ScoreBreakdown
    semantic_similarity: float = Field(ge=0.0, le=1.0)
    embedding_backend: str = "tfidf-synonym-cosine"
    matching_skills: List[str] = Field(default_factory=list)
    semantic_skill_matches: List[Dict[str, str]] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    matching_preferred_skills: List[str] = Field(default_factory=list)
    missing_preferred_skills: List[str] = Field(default_factory=list)
    experience_comparison: str = ""
    education_comparison: str = ""
    evidence_quotes: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    skill_gaps: List[str] = Field(default_factory=list)
    uncertain_information: List[str] = Field(default_factory=list)
    recruiter_verification_areas: List[str] = Field(default_factory=list)
    ai_explanation: str = ""
    recommendation_label: str = "Needs Recruiter Review"
    fairness_flags: List[str] = Field(default_factory=list)


class InterviewQuestionItem(BaseModel):
    category: str  # technical | hr | project | role_specific
    question: str
    intent: str
    evaluation_criteria: List[str] = Field(default_factory=list)
    difficulty: str = "Medium"


class InterviewPackSchema(BaseModel):
    technical_questions: List[InterviewQuestionItem] = Field(default_factory=list)
    hr_questions: List[InterviewQuestionItem] = Field(default_factory=list)
    project_questions: List[InterviewQuestionItem] = Field(default_factory=list)
    role_specific_questions: List[InterviewQuestionItem] = Field(default_factory=list)
    overall_evaluation_rubric: List[str] = Field(default_factory=list)
    ai_provider: str = "local_template"


class JobCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    department: str = Field(default="Engineering", max_length=100)
    location: str = Field(default="Hybrid", max_length=120)
    employment_type: str = Field(default="Full-time", max_length=60)
    description: str = Field(min_length=10, max_length=15000)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    qualifications: List[str] = Field(default_factory=list)
    min_experience_years: float = Field(default=0.0, ge=0.0, le=50.0)
    responsibilities: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    status: str = Field(default="open")
    scoring_weights: Optional[Dict[str, float]] = None


class RecruiterCorrectionRequest(BaseModel):
    override_score: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    status: Optional[str] = None
    notes: str = Field(default="", max_length=2000)
    reason: str = Field(min_length=3, max_length=500)


class FairnessCheckResult(BaseModel):
    sensitive_terms_excluded: List[str] = Field(default_factory=list)
    detected_sensitive_mentions_in_resume: List[str] = Field(default_factory=list)
    excluded_from_scoring: bool = True
    unsupported_claims_detected: List[str] = Field(default_factory=list)
    consistency_status: str = "Consistent"
    notes: str = ""
    disclaimer: str = (
        "Automated fairness checks detect sensitive-attribute exclusion and unsupported claims "
        "only. They do not guarantee unbiased outcomes. Final hiring decisions must remain with humans."
    )
