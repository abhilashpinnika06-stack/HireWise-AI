import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "hirewise-dev-secret-change-in-production-9f8e7d6c")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = FLASK_ENV == "development"
    PORT = int(os.getenv("PORT", "5000"))

    # CORS
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    # File Uploads
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    DATA_FOLDER = BASE_DIR / "data"
    LOCAL_DB_PATH = DATA_FOLDER / "hirewise_store.json"
    MAX_CONTENT_LENGTH_MB = int(os.getenv("MAX_CONTENT_LENGTH_MB", "10"))
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH_MB * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf", "docx"}

    # Gemini API (strictly server-side)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()

    # Firebase Admin SDK
    FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "").strip()
    FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "").strip()

    # Auth Token Expiry (hours)
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", "24"))

    # Configurable illustrative scoring weights
    SCORING_WEIGHTS = {
        "required_skills": float(os.getenv("WEIGHT_REQUIRED_SKILLS", "40")),
        "experience": float(os.getenv("WEIGHT_EXPERIENCE", "25")),
        "education": float(os.getenv("WEIGHT_EDUCATION", "15")),
        "preferred_skills": float(os.getenv("WEIGHT_PREFERRED_SKILLS", "10")),
        "projects_certifications": float(os.getenv("WEIGHT_PROJECTS_CERTS", "10")),
    }

    # Rate Limiting
    RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT", "180 per minute")

    @classmethod
    def ensure_directories(cls) -> None:
        cls.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        cls.DATA_FOLDER.mkdir(parents=True, exist_ok=True)
