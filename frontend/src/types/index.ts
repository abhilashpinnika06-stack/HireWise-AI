export interface User {
  id: string;
  name: string;
  email: string;
  company?: string;
  role: string;
  is_demo?: boolean;
  created_at?: string;
}

export interface ScoringWeights {
  required_skills: number;
  experience: number;
  education: number;
  preferred_skills: number;
  projects_certifications: number;
}

export interface Job {
  id: string;
  title: string;
  department: string;
  location: string;
  employment_type: string;
  description: string;
  required_skills: string[];
  preferred_skills: string[];
  qualifications: string[];
  min_experience_years: number;
  responsibilities: string[];
  certifications: string[];
  scoring_weights: ScoringWeights;
  status: string;
  ai_provider?: string;
  applicant_count?: number;
  shortlisted_count?: number;
  avg_score?: number;
  created_at?: string;
}

export interface ParsedResume {
  candidate_name?: string | null;
  email?: string | null;
  phone?: string | null;
  professional_summary: string;
  technical_skills: string[];
  soft_skills: string[];
  education: { degree: string; institution: string; year?: string | null; gpa_or_score?: string | null }[];
  work_experience: { title: string; company: string; duration?: string | null; years?: number | null; highlights: string[] }[];
  total_experience_years?: number | null;
  projects: { name: string; description: string; technologies: string[] }[];
  certifications: string[];
  achievements: string[];
  missing_or_uncertain_fields: string[];
  ai_provider: string;
  model_name: string;
}

export interface ScreeningResult {
  id: string;
  candidate_id: string;
  job_id: string;
  candidate_name?: string;
  candidate_status?: string;
  candidate_skills?: string[];
  job_title?: string;
  overall_score: number;
  recruiter_override_score?: number | null;
  effective_score?: number;
  score_breakdown: {
    required_skills: number;
    experience: number;
    education: number;
    preferred_skills: number;
    projects_certifications: number;
    weights_used: Record<string, number>;
  };
  semantic_similarity: number;
  embedding_backend: string;
  matching_skills: string[];
  semantic_skill_matches: { required: string; candidate: string; reason: string }[];
  missing_skills: string[];
  matching_preferred_skills: string[];
  missing_preferred_skills: string[];
  experience_comparison: string;
  education_comparison: string;
  evidence_quotes: string[];
  strengths: string[];
  skill_gaps: string[];
  uncertain_information: string[];
  recruiter_verification_areas: string[];
  ai_explanation: string;
  recommendation_label: string;
  fairness_flags: string[];
  created_at?: string;
}

export interface Candidate {
  id: string;
  name: string;
  email?: string | null;
  phone?: string | null;
  job_id?: string | null;
  job_title?: string;
  source_filename?: string;
  file_type?: string;
  page_count?: number;
  raw_text?: string;
  parsed_resume: ParsedResume;
  status: string;
  score?: number;
  screening?: ScreeningResult | null;
  job?: Job | null;
  feedback_history?: RecruiterFeedback[];
  interview_packs?: InterviewPack[];
  workflows?: AIWorkflow[];
  fairness_audit?: FairnessAuditItem;
  created_at?: string;
}

export interface RecruiterFeedback {
  id: string;
  candidate_id: string;
  job_id: string;
  previous_score?: number;
  override_score?: number | null;
  status?: string | null;
  notes: string;
  reason: string;
  created_at: string;
}

export interface WorkflowStep {
  node: string;
  agent: string;
  status: string;
  summary: string;
  timestamp: string;
}

export interface AIWorkflow {
  id: string;
  candidate_id: string;
  job_id: string;
  candidate_name?: string;
  job_title?: string;
  status: string;
  current_node: string;
  human_approved: boolean;
  steps: WorkflowStep[];
  reused_cache: boolean;
  report_summary?: Record<string, unknown> | null;
  error?: string | null;
  created_at: string;
}

export interface InterviewQuestion {
  category: string;
  question: string;
  intent: string;
  evaluation_criteria: string[];
  difficulty: string;
}

export interface InterviewPack {
  id: string;
  candidate_id: string;
  job_id: string;
  candidate_name?: string;
  job_title?: string;
  approved: boolean;
  technical_questions: InterviewQuestion[];
  hr_questions: InterviewQuestion[];
  project_questions: InterviewQuestion[];
  role_specific_questions: InterviewQuestion[];
  overall_evaluation_rubric: string[];
  ai_provider: string;
  created_at: string;
}

export interface FairnessAuditItem {
  candidate_id?: string;
  candidate_name?: string;
  score?: number | null;
  sensitive_terms_excluded: string[];
  detected_sensitive_mentions_in_resume: string[];
  excluded_from_scoring: boolean;
  unsupported_claims_detected: string[];
  consistency_status: string;
  notes: string;
  disclaimer: string;
}

export interface AuditLog {
  id: string;
  actor: string;
  action: string;
  entity_type: string;
  entity_id: string;
  details: string;
  timestamp: string;
}

export interface AnalyticsOverview {
  kpis: {
    total_jobs: number;
    open_jobs: number;
    total_resumes: number;
    processed_candidates: number;
    awaiting_review: number;
    shortlisted: number;
    workflows_awaiting_approval: number;
    avg_match_score: number;
  };
  skills_distribution: { skill: string; count: number }[];
  skill_gaps: { skill: string; count: number }[];
  job_distribution: { job_id: string; name: string; full_title: string; candidates: number; shortlisted: number; avg_score: number }[];
  score_distribution: { range: string; count: number }[];
  status_breakdown: { status: string; count: number }[];
  recent_activities: AuditLog[];
}
