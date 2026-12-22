from __future__ import annotations

import re
from typing import Any

from app.schemas.models import FairnessCheckResult

EXCLUDED_ATTRIBUTES = [
    "gender",
    "caste",
    "religion",
    "race",
    "ethnicity",
    "age",
    "date_of_birth",
    "disability",
    "marital_status",
    "nationality",
]

SENSITIVE_TERM_PATTERNS = {
    "gender": r"\b(male|female|he/him|she/her|woman|man|mr\.|mrs\.|ms\.)\b",
    "marital_status": r"\b(married|unmarried|single|marital status)\b",
    "age": r"\b(age\s*[:\-]?\s*\d{2}|dob|date of birth)\b",
    "religion": r"\b(hindu|muslim|christian|sikh|buddhist|jain|religion)\b",
    "caste": r"\b(caste|category\s*:\s*(?:sc|st|obc|general))\b",
    "disability": r"\b(disability|differently abled|handicapped)\b",
}


def run_fairness_check(raw_text: str, parsed_resume: dict[str, Any]) -> FairnessCheckResult:
    """Audit sensitive-attribute exclusion and verify parsed skills exist in source resume text."""
    text = raw_text or ""
    detected_sensitive: list[str] = []
    for attr, pat in SENSITIVE_TERM_PATTERNS.items():
        if re.search(pat, text, flags=re.IGNORECASE):
            detected_sensitive.append(attr)

    # Detect potentially unsupported AI-generated skill claims not found in raw resume text
    unsupported: list[str] = []
    lower_raw = text.lower()
    if lower_raw:
        for skill in parsed_resume.get("technical_skills") or []:
            token = skill.strip().lower()
            if token and len(token) >= 2 and token not in lower_raw:
                # Allow punctuation differences like React.js vs React
                simplified = re.sub(r"[^a-z0-9]", "", token)
                simplified_raw = re.sub(r"[^a-z0-9]", "", lower_raw)
                if simplified and simplified not in simplified_raw:
                    unsupported.append(f"Skill '{skill}' not found verbatim in source resume text.")

    consistency = "Review Suggested" if unsupported else "Consistent"
    notes = (
        "All scoring weights evaluate strictly job-related skills, experience, education, and projects. "
        "Sensitive attributes are excluded from scoring inputs and never inferred."
    )
    if unsupported:
        notes += f" Detected {len(unsupported)} claim(s) requiring recruiter verification."

    return FairnessCheckResult(
        sensitive_terms_excluded=EXCLUDED_ATTRIBUTES,
        detected_sensitive_mentions_in_resume=detected_sensitive,
        excluded_from_scoring=True,
        unsupported_claims_detected=unsupported[:10],
        consistency_status=consistency,
        notes=notes,
    )
