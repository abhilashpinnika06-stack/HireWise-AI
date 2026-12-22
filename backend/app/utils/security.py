from __future__ import annotations

import datetime
import functools
import re
import uuid
from typing import Any, Callable, Tuple

import jwt
from flask import jsonify, request, g
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config


def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def new_id(prefix: str = "") -> str:
    raw = uuid.uuid4().hex[:12]
    return f"{prefix}_{raw}" if prefix else raw


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)


def create_access_token(recruiter_id: str, email: str, name: str, role: str = "recruiter") -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": recruiter_id,
        "email": email,
        "name": name,
        "role": role,
        "iat": now,
        "exp": now + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])


def sanitize_filename(filename: str) -> str:
    base = re.sub(r"[^a-zA-Z0-9._-]", "_", filename.strip())
    base = base.lstrip(".") or "resume"
    return base[:120]


def make_safe_storage_name(original_filename: str) -> str:
    ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else ""
    if ext not in Config.ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension '.{ext}'. Only PDF and DOCX are allowed.")
    return f"{uuid.uuid4().hex}.{ext}"


def validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", (email or "").strip()))


def api_response(data: Any = None, message: str = "OK", status: int = 200, **meta: Any) -> Tuple[Any, int]:
    body: dict[str, Any] = {"success": status < 400, "message": message, "data": data}
    if meta:
        body["meta"] = meta
    return jsonify(body), status


def api_error(message: str, status: int = 400, code: str = "BAD_REQUEST", details: Any = None) -> Tuple[Any, int]:
    body: dict[str, Any] = {
        "success": False,
        "error": {"code": code, "message": message},
    }
    if details is not None:
        body["error"]["details"] = details
    return jsonify(body), status


def _try_verify_firebase_token(token: str) -> dict[str, Any] | None:
    try:
        import firebase_admin
        from firebase_admin import auth as fb_auth

        if not firebase_admin._apps:
            return None
        decoded = fb_auth.verify_id_token(token)
        return {
            "sub": decoded.get("uid"),
            "email": decoded.get("email", ""),
            "name": decoded.get("name", decoded.get("email", "Recruiter").split("@")[0]),
            "role": "recruiter",
            "auth_source": "firebase",
        }
    except Exception:
        return None


def require_auth(fn: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return api_error("Authentication required. Please log in.", 401, "UNAUTHORIZED")
        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            return api_error("Empty authorization token.", 401, "UNAUTHORIZED")

        # Try Firebase ID token first when Firebase Admin is initialized
        fb_user = _try_verify_firebase_token(token)
        if fb_user:
            g.current_user = fb_user
            return fn(*args, **kwargs)

        # Fall back to signed JWT issued by this backend
        try:
            payload = decode_access_token(token)
            payload["auth_source"] = "jwt"
            g.current_user = payload
        except jwt.ExpiredSignatureError:
            return api_error("Session expired. Please log in again.", 401, "TOKEN_EXPIRED")
        except jwt.InvalidTokenError:
            return api_error("Invalid authentication token.", 401, "INVALID_TOKEN")
        return fn(*args, **kwargs)

    return wrapper
