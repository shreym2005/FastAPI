from dotenv import load_dotenv
import os
from typing import Dict, Tuple, List

load_dotenv()

class Settings:
    """
    Loads environment variables and stores application-wide configuration values.
    Includes security settings, database connection details, and access rules.
    """

    # Basic application info
    APP_NAME: str = os.getenv("APP_NAME", "JobBoard API")

    # Security configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = os.getenv("ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

    # Database connection string
    DATABASE_URL: str = os.getenv("DATABASE_URL")

    # List of public routes that bypass authentication
    EXCLUDED_PATHS: List[str] = [
        "/auth/login",
        "/users/",
        "/docs",
        "/openapi.json",
    ]

    # Role-based access permissions for API routes
    PERMISSIONS = {
        ("GET", "/users"): ["recruiter", "admin", "jobseeker"],

        ("POST", "/company"): ["recruiter", "admin"],
        ("GET", "/company"): ["recruiter", "admin", "jobseeker"],
        ("DELETE", "/company"): ["recruiter", "admin"],

        ("POST", "/jobs"): ["recruiter", "admin"],
        ("GET", "/jobs"): ["jobseeker"],
        ("GET", "/jobs/job/"): ["jobseeker"],
        ("PUT", "/jobs"): ["recruiter", "admin"],
        ("DELETE", "/jobs"): ["recruiter", "admin"],

        ("POST", "/application"): ["jobseeker"],
        ("PUT", "/application"): ["recruiter", "admin"],
        ("GET", "/application"): ["recruiter", "admin"],
    }

# Global settings instance
settings = Settings()
