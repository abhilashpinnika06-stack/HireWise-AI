from __future__ import annotations

from app.utils.security import hash_password, utc_now_iso


def build_seed_data() -> dict[str, list[dict]]:
    now = utc_now_iso()
    demo_recruiter_id = "rec_demo001"

    recruiters = [
        {
            "id": demo_recruiter_id,
            "name": "Ananya Sharma",
            "email": "recruiter@hirewise.ai",
            "company": "HireWise Demo Corp",
            "role": "Lead Technical Recruiter",
            "password_hash": hash_password("Demo@12345"),
            "is_demo": True,
            "created_at": "2026-12-01T09:00:00+00:00",
        }
    ]

    jobs = [
        {
            "id": "job_ml_eng",
            "title": "Senior Machine Learning Engineer",
            "department": "AI & Data Science",
            "location": "Bengaluru / Hybrid",
            "employment_type": "Full-time",
            "description": (
                "We are seeking a Senior Machine Learning Engineer to design, build, and deploy "
                "scalable NLP and LLM-powered recruitment intelligence systems. You will collaborate "
                "with product engineers to productionize transformer models, semantic search pipelines, "
                "and evaluation harnesses using Python, PyTorch, LangChain, and Google Cloud Platform."
            ),
            "required_skills": ["Python", "Machine Learning", "NLP", "PyTorch", "REST APIs", "SQL"],
            "preferred_skills": ["LangChain", "LangGraph", "Google Cloud", "Docker", "Transformers", "FastAPI"],
            "qualifications": ["B.Tech / M.Tech / BS in Computer Science, Data Science, or equivalent"],
            "min_experience_years": 3.0,
            "responsibilities": [
                "Design semantic matching and document understanding pipelines.",
                "Integrate LLM APIs with structured output validation and guardrails.",
                "Monitor model accuracy, latency, and fairness metrics in production.",
            ],
            "certifications": ["Google Cloud Professional ML Engineer (Preferred)"],
            "scoring_weights": {
                "required_skills": 40,
                "experience": 25,
                "education": 15,
                "preferred_skills": 10,
                "projects_certifications": 10,
            },
            "status": "open",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-05T10:00:00+00:00",
            "updated_at": now,
            "ai_provider": "local_parser",
        },
        {
            "id": "job_fullstack",
            "title": "Full-Stack Software Engineer (React & Python)",
            "department": "Product Engineering",
            "location": "Hyderabad / Remote",
            "employment_type": "Full-time",
            "description": (
                "Join our core product team to build responsive SaaS dashboards and reliable REST APIs. "
                "Ideal candidates have strong experience with React.js, TypeScript, Tailwind CSS, Python Flask, "
                "and NoSQL databases such as Firestore or MongoDB."
            ),
            "required_skills": ["React", "TypeScript", "JavaScript", "Python", "Flask", "REST APIs"],
            "preferred_skills": ["Tailwind CSS", "Firebase", "Docker", "Git", "PostgreSQL"],
            "qualifications": ["Bachelor's degree in Computer Science or Software Engineering"],
            "min_experience_years": 2.0,
            "responsibilities": [
                "Develop accessible, modular UI components with React and TypeScript.",
                "Build and secure Flask backend endpoints with input validation.",
                "Write unit and integration tests across frontend and backend services.",
            ],
            "certifications": [],
            "scoring_weights": {
                "required_skills": 40,
                "experience": 25,
                "education": 15,
                "preferred_skills": 10,
                "projects_certifications": 10,
            },
            "status": "open",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-08T11:30:00+00:00",
            "updated_at": now,
            "ai_provider": "local_parser",
        },
        {
            "id": "job_data_analyst",
            "title": "Product Data Analyst",
            "department": "Analytics & Insights",
            "location": "Mumbai / Hybrid",
            "employment_type": "Full-time",
            "description": (
                "Analyze hiring funnel metrics, build executive KPI dashboards, and uncover actionable "
                "insights across recruiter workflows. Requires strong SQL, Python, statistics, and "
                "data visualization skills."
            ),
            "required_skills": ["SQL", "Python", "Data Visualization", "Statistics", "Excel"],
            "preferred_skills": ["Power BI", "Tableau", "Pandas", "Scikit-learn", "BigQuery"],
            "qualifications": ["Bachelor's in Statistics, Mathematics, Economics, or CS"],
            "min_experience_years": 1.5,
            "responsibilities": [
                "Own weekly recruitment funnel reporting and cohort analysis.",
                "Partner with leadership to define fair evaluation KPIs.",
                "Automate CSV and PDF reporting pipelines.",
            ],
            "certifications": ["Google Data Analytics Certificate (Preferred)"],
            "scoring_weights": {
                "required_skills": 40,
                "experience": 25,
                "education": 15,
                "preferred_skills": 10,
                "projects_certifications": 10,
            },
            "status": "open",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-10T14:15:00+00:00",
            "updated_at": now,
            "ai_provider": "local_parser",
        },
    ]

    candidates = [
        {
            "id": "cand_aarav",
            "name": "Aarav Mehta (Sample)",
            "email": "aarav.mehta@example.com",
            "phone": "+91 98765 11001",
            "job_id": "job_ml_eng",
            "source_filename": "aarav_mehta_ml_resume.pdf",
            "stored_filename": None,
            "file_type": "pdf",
            "page_count": 2,
            "raw_text": (
                "Aarav Mehta. Senior ML Engineer with 4.5 years experience building NLP and LLM systems. "
                "Skills: Python, PyTorch, Natural Language Processing, ML, LangChain, LangGraph, REST APIs, "
                "SQL, Docker, GCP, Transformers, Scikit-learn. Education: B.Tech Computer Science, NIT Surathkal (2021). "
                "Experience: ML Engineer at NovaAI Labs (3 yrs) - built semantic resume search reducing triage time by 42%. "
                "Data Scientist at FinPulse (1.5 yrs). Projects: DocRanker RAG Engine using LangGraph & Gemini. "
                "Certifications: Google Cloud Professional ML Engineer."
            ),
            "parsed_resume": {
                "candidate_name": "Aarav Mehta (Sample)",
                "email": "aarav.mehta@example.com",
                "phone": "+91 98765 11001",
                "professional_summary": "Senior ML Engineer with 4.5 years building NLP, semantic search, and LangGraph agent workflows.",
                "technical_skills": ["Python", "PyTorch", "Natural Language Processing", "ML", "LangChain", "LangGraph", "REST APIs", "SQL", "Docker", "GCP", "Transformers", "Scikit-learn"],
                "soft_skills": ["Cross-functional collaboration", "Technical mentoring"],
                "education": [{"degree": "B.Tech in Computer Science", "institution": "NIT Surathkal", "year": "2021", "gpa_or_score": "8.7/10"}],
                "work_experience": [
                    {"title": "ML Engineer", "company": "NovaAI Labs", "duration": "2023 - Present", "years": 3.0, "highlights": ["Built semantic document matching pipeline improving shortlist precision by 31%.", "Deployed containerized FastAPI inference services on GCP."]},
                    {"title": "Data Scientist", "company": "FinPulse Analytics", "duration": "2021 - 2023", "years": 1.5, "highlights": ["Engineered NLP classification models using PyTorch and Scikit-learn."]},
                ],
                "total_experience_years": 4.5,
                "projects": [
                    {"name": "DocRanker RAG Engine", "description": "Multi-agent PDF evaluation engine with structured Pydantic verification.", "technologies": ["LangGraph", "Python", "Gemini"]},
                    {"name": "SkillGraph Normalizer", "description": "Synonym-aware taxonomy mapping acronyms like ML/NLP/JS.", "technologies": ["NLP", "Scikit-learn"]},
                ],
                "certifications": ["Google Cloud Professional ML Engineer"],
                "achievements": ["Winner, National Applied AI Hackathon 2024"],
                "missing_or_uncertain_fields": [],
                "ai_provider": "seed_demo",
                "model_name": "sample-dataset",
            },
            "status": "shortlisted",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-12T08:00:00+00:00",
            "updated_at": now,
        },
        {
            "id": "cand_diya",
            "name": "Diya Nair (Sample)",
            "email": "diya.nair@example.com",
            "phone": "+91 98765 11002",
            "job_id": "job_fullstack",
            "source_filename": "diya_nair_fullstack.docx",
            "stored_filename": None,
            "file_type": "docx",
            "page_count": 2,
            "raw_text": (
                "Diya Nair. Full-stack engineer with 3 years experience. Skills: React.js, TypeScript, JS, "
                "Tailwind CSS, Python, Flask, REST APIs, Firebase, Git, PostgreSQL, Docker. "
                "Education: B.E. Software Engineering, RVCE Bengaluru (2022). "
                "Experience: Software Engineer at CloudDesk (3 yrs) building SaaS dashboards and Flask microservices. "
                "Projects: HireBoard ATS UI with Recharts analytics and role-based Firebase Auth."
            ),
            "parsed_resume": {
                "candidate_name": "Diya Nair (Sample)",
                "email": "diya.nair@example.com",
                "phone": "+91 98765 11002",
                "professional_summary": "Full-stack engineer focused on clean React.js interfaces, TypeScript reliability, and Python Flask APIs.",
                "technical_skills": ["React.js", "TypeScript", "JS", "Tailwind CSS", "Python", "Flask", "REST APIs", "Firebase", "Git", "PostgreSQL", "Docker"],
                "soft_skills": ["UI/UX sensibility", "Agile delivery"],
                "education": [{"degree": "B.E. in Software Engineering", "institution": "RVCE Bengaluru", "year": "2022", "gpa_or_score": "8.9/10"}],
                "work_experience": [
                    {"title": "Software Engineer", "company": "CloudDesk SaaS", "duration": "2022 - Present", "years": 3.0, "highlights": ["Led migration of 18 legacy screens to React.js and TypeScript.", "Built Flask REST endpoints serving 50k daily requests."]},
                ],
                "total_experience_years": 3.0,
                "projects": [
                    {"name": "HireBoard ATS Dashboard", "description": "Responsive recruitment portal with Recharts visualizations.", "technologies": ["React.js", "TypeScript", "Tailwind CSS", "Firebase"]},
                ],
                "certifications": ["Meta Front-End Developer Certificate"],
                "achievements": ["Open-source contributor to React accessibility tooling"],
                "missing_or_uncertain_fields": [],
                "ai_provider": "seed_demo",
                "model_name": "sample-dataset",
            },
            "status": "shortlisted",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-13T10:20:00+00:00",
            "updated_at": now,
        },
        {
            "id": "cand_rohan",
            "name": "Rohan Kulkarni (Sample)",
            "email": "rohan.k@example.com",
            "phone": "+91 98765 11003",
            "job_id": "job_ml_eng",
            "source_filename": "rohan_kulkarni_ds.pdf",
            "stored_filename": None,
            "file_type": "pdf",
            "page_count": 1,
            "raw_text": (
                "Rohan Kulkarni. Data Science graduate with 2 years experience in Python, Machine Learning, "
                "SQL, Scikit-learn, Pandas, Data Visualization, and Flask REST APIs. "
                "Education: M.Sc Data Science, Pune University (2023). "
                "Projects: Churn Predictor and Job Skill Extractor using TF-IDF."
            ),
            "parsed_resume": {
                "candidate_name": "Rohan Kulkarni (Sample)",
                "email": "rohan.k@example.com",
                "phone": "+91 98765 11003",
                "professional_summary": "Applied data scientist experienced in supervised ML, SQL analytics, and Flask deployment.",
                "technical_skills": ["Python", "Machine Learning", "SQL", "Scikit-learn", "Pandas", "Data Visualization", "Flask", "REST APIs"],
                "soft_skills": ["Analytical thinking", "Clear documentation"],
                "education": [{"degree": "M.Sc in Data Science", "institution": "Savitribai Phule Pune University", "year": "2023", "gpa_or_score": "8.4/10"}],
                "work_experience": [
                    {"title": "Associate Data Scientist", "company": "MetricWorks", "duration": "2024 - Present", "years": 2.0, "highlights": ["Automated churn modeling pipeline with Scikit-learn.", "Delivered REST scoring endpoints for CRM integration."]},
                ],
                "total_experience_years": 2.0,
                "projects": [
                    {"name": "Job Skill Extractor", "description": "TF-IDF cosine similarity matcher comparing resumes to JDs.", "technologies": ["Python", "Scikit-learn", "Flask"]},
                ],
                "certifications": ["DeepLearning.AI Machine Learning Specialization"],
                "achievements": ["Published university paper on text clustering"],
                "missing_or_uncertain_fields": ["PyTorch experience not mentioned", "NLP transformer deployment not specified"],
                "ai_provider": "seed_demo",
                "model_name": "sample-dataset",
            },
            "status": "awaiting_review",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-14T12:45:00+00:00",
            "updated_at": now,
        },
        {
            "id": "cand_meera",
            "name": "Meera Iyer (Sample)",
            "email": "meera.iyer@example.com",
            "phone": "+91 98765 11004",
            "job_id": "job_fullstack",
            "source_filename": "meera_iyer_frontend.pdf",
            "stored_filename": None,
            "file_type": "pdf",
            "page_count": 1,
            "raw_text": (
                "Meera Iyer. Frontend Developer with 2.2 years experience in JavaScript, React, TypeScript, "
                "Tailwind CSS, HTML, CSS, Git, and REST APIs. Education: B.Tech IT, VIT Vellore (2023). "
                "Projects: Design System Component Library and Analytics Dashboard."
            ),
            "parsed_resume": {
                "candidate_name": "Meera Iyer (Sample)",
                "email": "meera.iyer@example.com",
                "phone": "+91 98765 11004",
                "professional_summary": "UI-focused frontend developer specializing in accessible React, TypeScript, and Tailwind CSS applications.",
                "technical_skills": ["JavaScript", "React", "TypeScript", "Tailwind CSS", "Git", "REST APIs", "HTML", "CSS"],
                "soft_skills": ["Design empathy", "Fast learner"],
                "education": [{"degree": "B.Tech in Information Technology", "institution": "VIT Vellore", "year": "2023", "gpa_or_score": "8.6/10"}],
                "work_experience": [
                    {"title": "Frontend Developer", "company": "PixelCraft Labs", "duration": "2023 - Present", "years": 2.2, "highlights": ["Built responsive design system used across 4 SaaS apps.", "Improved Core Web Vitals LCP by 38%."]},
                ],
                "total_experience_years": 2.2,
                "projects": [
                    {"name": "Analytics Dashboard UI", "description": "Interactive KPI dashboard with Recharts.", "technologies": ["React", "TypeScript", "Recharts"]},
                ],
                "certifications": [],
                "achievements": ["Best UI Craft Award, VIT Tech Fest 2023"],
                "missing_or_uncertain_fields": ["Backend Python/Flask experience not listed"],
                "ai_provider": "seed_demo",
                "model_name": "sample-dataset",
            },
            "status": "awaiting_review",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-15T09:10:00+00:00",
            "updated_at": now,
        },
        {
            "id": "cand_kabir",
            "name": "Kabir Verma (Sample)",
            "email": "kabir.verma@example.com",
            "phone": "+91 98765 11005",
            "job_id": "job_data_analyst",
            "source_filename": "kabir_verma_analytics.docx",
            "stored_filename": None,
            "file_type": "docx",
            "page_count": 1,
            "raw_text": (
                "Kabir Verma. Product Data Analyst with 2.5 years experience in SQL, Python, Pandas, "
                "Statistics, Data Visualization, Excel, Power BI, and BigQuery. "
                "Education: B.Sc Statistics, Delhi University (2022). "
                "Certifications: Google Data Analytics Certificate."
            ),
            "parsed_resume": {
                "candidate_name": "Kabir Verma (Sample)",
                "email": "kabir.verma@example.com",
                "phone": "+91 98765 11005",
                "professional_summary": "Detail-oriented data analyst translating recruitment and product funnels into clear KPI dashboards.",
                "technical_skills": ["SQL", "Python", "Pandas", "Statistics", "Data Visualization", "Excel", "Power BI", "BigQuery"],
                "soft_skills": ["Executive storytelling", "Stakeholder alignment"],
                "education": [{"degree": "B.Sc in Statistics", "institution": "University of Delhi", "year": "2022", "gpa_or_score": "8.8/10"}],
                "work_experience": [
                    {"title": "Data Analyst", "company": "InsightGrid", "duration": "2023 - Present", "years": 2.5, "highlights": ["Automated weekly KPI decks saving 10 recruiter hours/week.", "Built BigQuery funnel models tracking conversion trends."]},
                ],
                "total_experience_years": 2.5,
                "projects": [
                    {"name": "Recruitment Funnel Tracker", "description": "Interactive Power BI dashboard monitoring stage drop-offs.", "technologies": ["SQL", "Power BI", "Python"]},
                ],
                "certifications": ["Google Data Analytics Certificate"],
                "achievements": ["Presented analytics case study at campus symposium"],
                "missing_or_uncertain_fields": [],
                "ai_provider": "seed_demo",
                "model_name": "sample-dataset",
            },
            "status": "awaiting_review",
            "created_by": demo_recruiter_id,
            "created_at": "2026-12-16T15:30:00+00:00",
            "updated_at": now,
        },
    ]

    screening_results = [
        {
            "id": "scr_aarav_ml",
            "candidate_id": "cand_aarav",
            "job_id": "job_ml_eng",
            "overall_score": 93.4,
            "score_breakdown": {"required_skills": 40.0, "experience": 25.0, "education": 13.5, "preferred_skills": 8.3, "projects_certifications": 6.6, "weights_used": {"required_skills": 40, "experience": 25, "education": 15, "preferred_skills": 10, "projects_certifications": 10}},
            "semantic_similarity": 0.89,
            "embedding_backend": "tfidf-synonym-cosine",
            "matching_skills": ["Python", "Machine Learning", "NLP", "PyTorch", "REST APIs", "SQL"],
            "semantic_skill_matches": [
                {"required": "Machine Learning", "candidate": "ML", "reason": "Normalized acronym match"},
                {"required": "NLP", "candidate": "Natural Language Processing", "reason": "Normalized domain synonym"},
            ],
            "missing_skills": [],
            "matching_preferred_skills": ["LangChain", "LangGraph", "Google Cloud", "Docker", "Transformers"],
            "missing_preferred_skills": ["FastAPI"],
            "experience_comparison": "4.5 years found vs 3.0 years required (+1.5 yrs above minimum).",
            "education_comparison": "B.Tech in Computer Science (NIT Surathkal) aligns with CS/Data Science requirement.",
            "evidence_quotes": [
                "ML Engineer at NovaAI Labs (3.0 yrs): Built semantic document matching pipeline improving shortlist precision by 31%.",
                "Project DocRanker RAG Engine using LangGraph, Python, Gemini.",
                "Certification: Google Cloud Professional ML Engineer.",
            ],
            "strengths": ["Matches 100% of required technical skills via exact and semantic alignment.", "Direct LangGraph + GCP production experience.", "Exceeds minimum experience threshold by 1.5 years."],
            "skill_gaps": ["FastAPI not explicitly listed in resume (confirm framework familiarity)."],
            "uncertain_information": [],
            "recruiter_verification_areas": ["Verify production scale and latency SLAs of NovaAI Labs pipeline.", "Confirm hands-on FastAPI or equivalent ASGI experience."],
            "ai_explanation": "Aarav demonstrates strong alignment across all weighted criteria (93.4/100). Required skills matched completely including semantic equivalences (ML ↔ Machine Learning, NLP ↔ Natural Language Processing). Final hiring decision remains with the human recruiter.",
            "recommendation_label": "Strong Match — Recommended for Interview",
            "fairness_flags": [],
            "recruiter_override_score": None,
            "created_at": "2026-12-12T08:05:00+00:00",
            "updated_at": now,
        },
        {
            "id": "scr_diya_fs",
            "candidate_id": "cand_diya",
            "job_id": "job_fullstack",
            "overall_score": 91.2,
            "score_breakdown": {"required_skills": 40.0, "experience": 25.0, "education": 13.5, "preferred_skills": 10.0, "projects_certifications": 2.7, "weights_used": {"required_skills": 40, "experience": 25, "education": 15, "preferred_skills": 10, "projects_certifications": 10}},
            "semantic_similarity": 0.86,
            "embedding_backend": "tfidf-synonym-cosine",
            "matching_skills": ["React", "TypeScript", "JavaScript", "Python", "Flask", "REST APIs"],
            "semantic_skill_matches": [
                {"required": "React", "candidate": "React.js", "reason": "Normalized framework alias"},
                {"required": "JavaScript", "candidate": "JS", "reason": "Normalized acronym match"},
            ],
            "missing_skills": [],
            "matching_preferred_skills": ["Tailwind CSS", "Firebase", "Docker", "Git", "PostgreSQL"],
            "missing_preferred_skills": [],
            "experience_comparison": "3.0 years found vs 2.0 years required (+1.0 yr above minimum).",
            "education_comparison": "B.E. in Software Engineering (RVCE Bengaluru) meets degree requirement.",
            "evidence_quotes": [
                "Led migration of 18 legacy screens to React.js and TypeScript.",
                "Built Flask REST endpoints serving 50k daily requests.",
            ],
            "strengths": ["Matches 100% of required and preferred skills.", "Strong full-stack SaaS dashboard delivery."],
            "skill_gaps": ["Limited detail on automated backend testing depth."],
            "uncertain_information": [],
            "recruiter_verification_areas": ["Verify unit/integration testing practices with Flask and React.", "Confirm Firestore security rule experience."],
            "ai_explanation": "Diya strongly aligns with the Full-Stack role (91.2/100), demonstrating both exact and semantic skill coverage (React ↔ React.js, JavaScript ↔ JS). Human review recommended to confirm testing maturity.",
            "recommendation_label": "Strong Match — Recommended for Interview",
            "fairness_flags": [],
            "recruiter_override_score": None,
            "created_at": "2026-12-13T10:25:00+00:00",
            "updated_at": now,
        },
        {
            "id": "scr_rohan_ml",
            "candidate_id": "cand_rohan",
            "job_id": "job_ml_eng",
            "overall_score": 66.8,
            "score_breakdown": {"required_skills": 26.7, "experience": 16.7, "education": 13.5, "preferred_skills": 1.7, "projects_certifications": 8.2, "weights_used": {"required_skills": 40, "experience": 25, "education": 15, "preferred_skills": 10, "projects_certifications": 10}},
            "semantic_similarity": 0.61,
            "embedding_backend": "tfidf-synonym-cosine",
            "matching_skills": ["Python", "Machine Learning", "REST APIs", "SQL"],
            "semantic_skill_matches": [],
            "missing_skills": ["NLP", "PyTorch"],
            "matching_preferred_skills": [],
            "missing_preferred_skills": ["LangChain", "LangGraph", "Google Cloud", "Docker", "Transformers", "FastAPI"],
            "experience_comparison": "2.0 years found vs 3.0 years required (1.0 yr below target; review growth trajectory).",
            "education_comparison": "M.Sc in Data Science meets academic requirement.",
            "evidence_quotes": ["Automated churn modeling pipeline with Scikit-learn.", "Project: Job Skill Extractor using TF-IDF."],
            "strengths": ["Strong ML fundamentals and graduate degree.", "Relevant text-matching project experience."],
            "skill_gaps": ["PyTorch not explicitly documented.", "NLP deep learning / transformer stack not listed."],
            "uncertain_information": ["Resume does not confirm whether NLP coursework included transformers."],
            "recruiter_verification_areas": ["Ask about deep learning exposure beyond Scikit-learn.", "Clarify cloud deployment experience."],
            "ai_explanation": "Rohan shows promising ML foundations (66.8/100) with a relevant TF-IDF skill extractor project. Missing PyTorch/LangGraph mentions are flagged for recruiter verification rather than automatic rejection.",
            "recommendation_label": "Partial Match — Worth Screening",
            "fairness_flags": [],
            "recruiter_override_score": None,
            "created_at": "2026-12-14T12:50:00+00:00",
            "updated_at": now,
        },
        {
            "id": "scr_meera_fs",
            "candidate_id": "cand_meera",
            "job_id": "job_fullstack",
            "overall_score": 71.5,
            "score_breakdown": {"required_skills": 26.7, "experience": 25.0, "education": 13.5, "preferred_skills": 4.0, "projects_certifications": 2.3, "weights_used": {"required_skills": 40, "experience": 25, "education": 15, "preferred_skills": 10, "projects_certifications": 10}},
            "semantic_similarity": 0.68,
            "embedding_backend": "tfidf-synonym-cosine",
            "matching_skills": ["React", "TypeScript", "JavaScript", "REST APIs"],
            "semantic_skill_matches": [],
            "missing_skills": ["Python", "Flask"],
            "matching_preferred_skills": ["Tailwind CSS", "Git"],
            "missing_preferred_skills": ["Firebase", "Docker", "PostgreSQL"],
            "experience_comparison": "2.2 years found vs 2.0 years required (+0.2 yrs above minimum).",
            "education_comparison": "B.Tech in Information Technology meets degree requirement.",
            "evidence_quotes": ["Built responsive design system used across 4 SaaS apps.", "Improved Core Web Vitals LCP by 38%."],
            "strengths": ["Excellent frontend architecture and performance metrics.", "Matches all UI required skills."],
            "skill_gaps": ["Backend Python/Flask skills not documented."],
            "uncertain_information": ["Unconfirmed if candidate has personal or academic Python backend projects."],
            "recruiter_verification_areas": ["Verify willingness/experience in Python Flask backend work."],
            "ai_explanation": "Meera is a strong frontend match (71.5/100) exceeding the minimum experience bar. Backend Python/Flask experience is missing from the resume and flagged as an open question for the recruiter.",
            "recommendation_label": "Partial Match — Needs Recruiter Review",
            "fairness_flags": [],
            "recruiter_override_score": None,
            "created_at": "2026-12-15T09:15:00+00:00",
            "updated_at": now,
        },
        {
            "id": "scr_kabir_da",
            "candidate_id": "cand_kabir",
            "job_id": "job_data_analyst",
            "overall_score": 94.0,
            "score_breakdown": {"required_skills": 40.0, "experience": 25.0, "education": 13.5, "preferred_skills": 6.0, "projects_certifications": 9.5, "weights_used": {"required_skills": 40, "experience": 25, "education": 15, "preferred_skills": 10, "projects_certifications": 10}},
            "semantic_similarity": 0.91,
            "embedding_backend": "tfidf-synonym-cosine",
            "matching_skills": ["SQL", "Python", "Data Visualization", "Statistics", "Excel"],
            "semantic_skill_matches": [],
            "missing_skills": [],
            "matching_preferred_skills": ["Power BI", "Pandas", "BigQuery"],
            "missing_preferred_skills": ["Tableau", "Scikit-learn"],
            "experience_comparison": "2.5 years found vs 1.5 years required (+1.0 yr above minimum).",
            "education_comparison": "B.Sc in Statistics aligns directly with analytical requirements.",
            "evidence_quotes": ["Automated weekly KPI decks saving 10 recruiter hours/week.", "Certification: Google Data Analytics Certificate."],
            "strengths": ["100% required skill coverage.", "Directly relevant recruitment funnel dashboard experience.", "Google Data Analytics certified."],
            "skill_gaps": ["Tableau and Scikit-learn not mentioned (Power BI already strong)."],
            "uncertain_information": [],
            "recruiter_verification_areas": ["Explore SQL query optimization depth on large warehouse datasets."],
            "ai_explanation": "Kabir strongly fits the Product Data Analyst role (94.0/100) with directly relevant recruitment funnel analytics and automation results.",
            "recommendation_label": "Strong Match — Recommended for Interview",
            "fairness_flags": [],
            "recruiter_override_score": None,
            "created_at": "2026-12-16T15:35:00+00:00",
            "updated_at": now,
        },
    ]

    ai_workflows = [
        {
            "id": "wf_aarav_01",
            "candidate_id": "cand_aarav",
            "job_id": "job_ml_eng",
            "status": "awaiting_human_approval",
            "current_node": "human_recruiter_review",
            "human_approved": False,
            "steps": [
                {"node": "resume_analysis", "agent": "Resume Analysis Agent", "status": "completed", "summary": "Parsed 12 technical skills, 2 roles (4.5 yrs), 2 projects, 1 certification.", "timestamp": "2026-12-12T08:04:00+00:00"},
                {"node": "job_description_analysis", "agent": "Job Description Analysis Agent", "status": "completed", "summary": "Reused structured JD analysis for Senior Machine Learning Engineer (6 required skills).", "timestamp": "2026-12-12T08:04:10+00:00"},
                {"node": "candidate_matching", "agent": "Candidate Matching Agent", "status": "completed", "summary": "Computed 93.4/100 weighted match score (semantic similarity 0.89).", "timestamp": "2026-12-12T08:04:20+00:00"},
                {"node": "candidate_evaluation", "agent": "Candidate Evaluation Agent", "status": "completed", "summary": "Generated explainability evidence, fairness exclusion check, and verification areas.", "timestamp": "2026-12-12T08:04:30+00:00"},
                {"node": "human_recruiter_review", "agent": "Human Recruiter Review Gate", "status": "paused", "summary": "Awaiting recruiter approval before generating final interview pack and report.", "timestamp": "2026-12-12T08:04:35+00:00"},
            ],
            "reused_cache": True,
            "error": None,
            "created_at": "2026-12-12T08:04:00+00:00",
            "updated_at": now,
        }
    ]

    interview_questions = [
        {
            "id": "int_aarav_01",
            "candidate_id": "cand_aarav",
            "job_id": "job_ml_eng",
            "approved": False,
            "technical_questions": [
                {"category": "technical", "question": "How would you design a hybrid semantic + keyword matching pipeline to avoid penalizing candidates with equivalent terminology?", "intent": "Assess NLP retrieval architecture and synonym normalization.", "evaluation_criteria": ["Discusses bi-encoders/embeddings and lexical fallback", "Addresses precision vs recall tradeoffs"], "difficulty": "Hard"},
                {"category": "technical", "question": "How do you enforce strict Pydantic JSON schemas when calling LLM APIs in production?", "intent": "Verify reliability and error-handling rigor.", "evaluation_criteria": ["Covers retry/fallback strategies", "Prevents hallucinated fields"], "difficulty": "Medium"},
            ],
            "hr_questions": [
                {"category": "hr", "question": "Tell us about a time you disagreed with a model evaluation metric chosen by stakeholders. How did you handle it?", "intent": "Evaluate communication and collaborative judgment.", "evaluation_criteria": ["Structured reasoning", "Respectful stakeholder alignment"], "difficulty": "Medium"},
            ],
            "project_questions": [
                {"category": "project", "question": "In your DocRanker RAG Engine project, what failure modes appeared during multi-agent routing and how did you recover from them?", "intent": "Deep-dive on candidate's actual LangGraph experience.", "evaluation_criteria": ["Concrete debugging details", "Real architecture tradeoffs"], "difficulty": "Hard"},
            ],
            "role_specific_questions": [
                {"category": "role_specific", "question": "What fairness checks would you put in place before letting recruiters view AI-assisted candidate scores?", "intent": "Check Responsible AI awareness for recruitment.", "evaluation_criteria": ["Mentions sensitive-attribute exclusion", "Emphasizes human-in-the-loop"], "difficulty": "Medium"},
            ],
            "overall_evaluation_rubric": [
                "Technical depth in NLP & LLM orchestration (35%)",
                "System reliability & schema validation (25%)",
                "Responsible AI & explainability mindset (20%)",
                "Communication & collaboration (20%)",
            ],
            "ai_provider": "seed_demo",
            "created_at": "2026-12-12T08:10:00+00:00",
        }
    ]

    recruiter_feedback = [
        {
            "id": "fb_001",
            "candidate_id": "cand_aarav",
            "job_id": "job_ml_eng",
            "recruiter_id": demo_recruiter_id,
            "previous_score": 93.4,
            "override_score": None,
            "status": "shortlisted",
            "notes": "Strong semantic match and verifiable LangGraph project. Shortlisted for technical screen.",
            "reason": "Human review verified project portfolio alignment.",
            "created_at": "2026-12-12T10:00:00+00:00",
        }
    ]

    audit_logs = [
        {
            "id": "aud_001",
            "actor": "Ananya Sharma",
            "actor_id": demo_recruiter_id,
            "action": "CANDIDATE_SHORTLISTED",
            "entity_type": "candidate",
            "entity_id": "cand_aarav",
            "details": "Shortlisted Aarav Mehta (Sample) for Senior Machine Learning Engineer after human review.",
            "timestamp": "2026-12-12T10:00:00+00:00",
        },
        {
            "id": "aud_002",
            "actor": "System",
            "actor_id": "system",
            "action": "FAIRNESS_EXCLUSION_CHECK",
            "entity_type": "screening_result",
            "entity_id": "scr_aarav_ml",
            "details": "Excluded sensitive attributes (gender, caste, religion, race, age, disability) prior to scoring.",
            "timestamp": "2026-12-12T08:05:00+00:00",
        },
        {
            "id": "aud_003",
            "actor": "Ananya Sharma",
            "actor_id": demo_recruiter_id,
            "action": "CANDIDATE_SHORTLISTED",
            "entity_type": "candidate",
            "entity_id": "cand_diya",
            "details": "Shortlisted Diya Nair (Sample) for Full-Stack Software Engineer.",
            "timestamp": "2026-12-13T11:00:00+00:00",
        },
        {
            "id": "aud_004",
            "actor": "System",
            "actor_id": "system",
            "action": "WORKFLOW_PAUSED_HITL",
            "entity_type": "ai_workflow",
            "entity_id": "wf_aarav_01",
            "details": "LangGraph workflow paused at human_recruiter_review waiting for recruiter approval.",
            "timestamp": "2026-12-12T08:04:35+00:00",
        },
    ]

    return {
        "recruiters": recruiters,
        "jobs": jobs,
        "candidates": candidates,
        "screening_results": screening_results,
        "ai_workflows": ai_workflows,
        "interview_questions": interview_questions,
        "recruiter_feedback": recruiter_feedback,
        "audit_logs": audit_logs,
    }
