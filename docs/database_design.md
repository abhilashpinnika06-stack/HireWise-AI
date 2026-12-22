# HireWise AI — Firestore Database Design

All 8 collections are implemented identically in both Firebase Firestore and the local fallback JSON store (`backend/app/database/repository.py`).

| Collection | Primary Key | Key Fields | Access Policy |
|---|---|---|---|
| `recruiters` | `id` | `name`, `email`, `company`, `role`, `password_hash`, `is_demo`, `created_at` | Owner read/write |
| `jobs` | `id` | `title`, `department`, `location`, `description`, `required_skills[]`, `preferred_skills[]`, `qualifications[]`, `min_experience_years`, `scoring_weights`, `status` | Authenticated recruiters |
| `candidates` | `id` | `name`, `email`, `phone`, `job_id`, `source_filename`, `stored_filename`, `raw_text`, `parsed_resume{}`, `status` | Authenticated recruiters |
| `screening_results` | `id` | `candidate_id`, `job_id`, `overall_score`, `recruiter_override_score`, `score_breakdown{}`, `semantic_similarity`, `matching_skills[]`, `missing_skills[]`, `evidence_quotes[]`, `ai_explanation`, `fairness_flags[]` | Create/update; no delete |
| `ai_workflows` | `id` | `candidate_id`, `job_id`, `status`, `current_node`, `human_approved`, `steps[]`, `reused_cache`, `report_summary` | Create/update; no delete |
| `interview_questions` | `id` | `candidate_id`, `job_id`, `approved`, `technical_questions[]`, `hr_questions[]`, `project_questions[]`, `role_specific_questions[]`, `overall_evaluation_rubric[]` | Create/update; no delete |
| `recruiter_feedback` | `id` | `candidate_id`, `job_id`, `recruiter_id`, `previous_score`, `override_score`, `status`, `notes`, `reason` | Append-only |
| `audit_logs` | `id` | `actor`, `actor_id`, `action`, `entity_type`, `entity_id`, `details`, `timestamp` | Immutable append-only |
