from __future__ import annotations

import io
import sys
from pathlib import Path

import fitz
import pytest
from docx import Document

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.factory import create_app


@pytest.fixture(scope="module")
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture(scope="module")
def auth_headers(client):
    res = client.post("/api/auth/login", json={"email": "recruiter@hirewise.ai", "password": "Demo@12345"})
    assert res.status_code == 200
    token = res.get_json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _make_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.get_json()
    assert body["success"] is True
    assert body["data"]["status"] == "healthy"


def test_protected_route_requires_auth(client):
    res = client.get("/api/jobs")
    assert res.status_code == 401


def test_job_crud_and_ai_analyze(client, auth_headers):
    analyze = client.post(
        "/api/jobs/analyze",
        headers=auth_headers,
        json={
            "title": "Applied NLP Engineer",
            "description": "Looking for 3+ years of experience in Python, Machine Learning, NLP, PyTorch, LangGraph, Docker and SQL.",
        },
    )
    assert analyze.status_code == 200
    assert "Python" in analyze.get_json()["data"]["required_skills"]

    created = client.post(
        "/api/jobs",
        headers=auth_headers,
        json={
            "title": "Test Automation Engineer",
            "department": "QA",
            "location": "Remote",
            "description": "Build automated API tests with Python, Pytest, REST APIs, and CI/CD pipelines.",
            "required_skills": ["Python", "Pytest", "REST APIs"],
            "preferred_skills": ["Docker", "Git"],
            "qualifications": ["B.Tech CS"],
            "min_experience_years": 2,
        },
    )
    assert created.status_code == 201
    job_id = created.get_json()["data"]["id"]

    updated = client.put(f"/api/jobs/{job_id}", headers=auth_headers, json={"status": "closed"})
    assert updated.status_code == 200
    assert updated.get_json()["data"]["status"] == "closed"

    deleted = client.delete(f"/api/jobs/{job_id}", headers=auth_headers)
    assert deleted.status_code == 200


def test_pdf_and_docx_upload_extraction_and_semantic_matching(client, auth_headers):
    pdf_data = _make_pdf_bytes(
        "Nikhil Rao\nnikhil.rao@example.com\n+91 90000 12345\n"
        "Skills: Python, JS, React.js, ML, Natural Language Processing, PyTorch, SQL, REST APIs\n"
        "4 years of experience building AI APIs.\n"
        "Education: B.Tech Computer Science 2022"
    )
    docx_data = _make_docx_bytes(
        [
            "Sneha Patil",
            "sneha.patil@example.com",
            "3 years experience with React, TypeScript, JavaScript, Python, Flask, REST APIs, Tailwind CSS",
            "Education: B.E. Information Technology 2023",
        ]
    )

    res = client.post(
        "/api/candidates/upload",
        headers=auth_headers,
        data={
            "job_id": "job_ml_eng",
            "auto_match": "true",
            "resumes": [
                (io.BytesIO(pdf_data), "nikhil_rao_resume.pdf"),
                (io.BytesIO(docx_data), "sneha_patil_resume.docx"),
                (io.BytesIO(b""), "empty.pdf"),
                (io.BytesIO(b"not a pdf"), "invalid.txt"),
            ],
        },
        content_type="multipart/form-data",
    )
    assert res.status_code == 201
    payload = res.get_json()["data"]
    assert len(payload["processed"]) == 2
    assert len(payload["errors"]) == 2

    # Clean up uploaded test candidates so seed data stays tidy
    for item in payload["processed"]:
        cid = item["candidate"]["id"]
        if item["candidate"]["file_type"] == "pdf":
            # Verify semantic alias matched ML <-> Machine Learning or NLP <-> Natural Language Processing
            assert item["screening"]["overall_score"] > 50
            assert len(item["screening"]["semantic_skill_matches"]) >= 1
        client.delete(f"/api/candidates/{cid}", headers=auth_headers)


def test_langgraph_workflow_hitl_pause_and_approve(client, auth_headers):
    run_res = client.post(
        "/api/workflows/run",
        headers=auth_headers,
        json={"candidate_id": "cand_rohan", "job_id": "job_ml_eng"},
    )
    assert run_res.status_code == 201
    wf = run_res.get_json()["data"]
    assert wf["status"] == "awaiting_human_approval"
    assert wf["current_node"] == "human_recruiter_review"

    approve_res = client.post(f"/api/workflows/{wf['id']}/approve", headers=auth_headers)
    assert approve_res.status_code == 200
    done_wf = approve_res.get_json()["data"]
    assert done_wf["status"] == "completed"
    assert done_wf["report_summary"]["ready_for_export"] is True


def test_fairness_analytics_and_exports(client, auth_headers):
    assert client.get("/api/screening/fairness", headers=auth_headers).status_code == 200
    assert client.get("/api/analytics/overview", headers=auth_headers).status_code == 200

    csv_res = client.get("/api/reports/export?type=candidate_screening&format=csv", headers=auth_headers)
    assert csv_res.status_code == 200
    assert b"Candidate" in csv_res.data

    pdf_res = client.get("/api/reports/export?type=candidate_screening&format=pdf", headers=auth_headers)
    assert pdf_res.status_code == 200
    assert pdf_res.data.startswith(b"%PDF")


def test_compare_and_interview_pack(client, auth_headers):
    cmp_res = client.post(
        "/api/screening/compare",
        headers=auth_headers,
        json={"candidate_ids": ["cand_aarav", "cand_rohan"]},
    )
    assert cmp_res.status_code == 200
    assert len(cmp_res.get_json()["data"]) == 2

    gen = client.post("/api/interviews/generate", headers=auth_headers, json={"candidate_id": "cand_diya"})
    assert gen.status_code == 201
    pack_id = gen.get_json()["data"]["id"]
    app_res = client.post(f"/api/interviews/{pack_id}/approve", headers=auth_headers)
    assert app_res.status_code == 200
    assert app_res.get_json()["data"]["approved"] is True
