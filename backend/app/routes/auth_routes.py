from __future__ import annotations

from flask import Blueprint, g, request

from app.database.repository import repo
from app.utils.security import (
    api_error,
    api_response,
    create_access_token,
    hash_password,
    require_auth,
    validate_email,
    verify_password,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _safe_user(recruiter: dict) -> dict:
    return {k: v for k, v in recruiter.items() if k != "password_hash"}


@auth_bp.post("/register")
def register():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    company = (body.get("company") or "Independent Team").strip()

    if len(name) < 2:
        return api_error("Please enter your full name (at least 2 characters).", 400, "VALIDATION_ERROR")
    if not validate_email(email):
        return api_error("Please enter a valid work email address.", 400, "VALIDATION_ERROR")
    if len(password) < 6:
        return api_error("Password must be at least 6 characters long.", 400, "VALIDATION_ERROR")

    if repo.find_one("recruiters", {"email": email}):
        return api_error("An account with this email already exists.", 409, "EMAIL_EXISTS")

    recruiter = repo.create(
        "recruiters",
        {
            "name": name,
            "email": email,
            "company": company,
            "role": "Recruiter",
            "password_hash": hash_password(password),
            "is_demo": False,
        },
    )
    repo.log_audit(name, recruiter["id"], "RECRUITER_REGISTERED", "recruiter", recruiter["id"], f"New recruiter account registered ({email}).")
    token = create_access_token(recruiter["id"], email, name, recruiter["role"])
    return api_response({"token": token, "user": _safe_user(recruiter)}, "Account created successfully.", 201)


@auth_bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    if not validate_email(email) or not password:
        return api_error("Email and password are required.", 400, "VALIDATION_ERROR")

    recruiter = repo.find_one("recruiters", {"email": email})
    if not recruiter or not verify_password(recruiter.get("password_hash", ""), password):
        return api_error("Invalid email or password.", 401, "INVALID_CREDENTIALS")

    token = create_access_token(recruiter["id"], recruiter["email"], recruiter["name"], recruiter.get("role", "Recruiter"))
    repo.log_audit(recruiter["name"], recruiter["id"], "RECRUITER_LOGIN", "recruiter", recruiter["id"], "Recruiter logged in.")
    return api_response({"token": token, "user": _safe_user(recruiter)}, "Login successful.")


@auth_bp.get("/me")
@require_auth
def me():
    user_id = g.current_user.get("sub")
    recruiter = repo.get("recruiters", user_id)
    if recruiter:
        return api_response(_safe_user(recruiter))
    return api_response(
        {
            "id": user_id,
            "name": g.current_user.get("name", "Recruiter"),
            "email": g.current_user.get("email", ""),
            "role": g.current_user.get("role", "Recruiter"),
            "auth_source": g.current_user.get("auth_source", "jwt"),
        }
    )


@auth_bp.post("/logout")
@require_auth
def logout():
    repo.log_audit(g.current_user.get("name", "Recruiter"), g.current_user.get("sub", ""), "RECRUITER_LOGOUT", "recruiter", g.current_user.get("sub", ""), "Recruiter logged out.")
    return api_response(None, "Logged out successfully.")
