"""
config.py
Centralized configuration module for the Smart Lexical Analyzer and Token Management System.
Loads database and application settings securely from environment variables (.env).
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()


class Config:
    """Application and PostgreSQL database configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-smart-lexical-analyzer-secret-2026")
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", "5000"))
    DEBUG = os.getenv("FLASK_ENV", "development").lower() == "development"

    # PostgreSQL Connection Parameters
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "lexical_analyzer_db")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    @classmethod
    def get_db_params(cls) -> dict:
        """Return PostgreSQL connection parameters as a dictionary for psycopg2."""
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "dbname": cls.DB_NAME,
            "user": cls.DB_USER,
            "password": cls.DB_PASSWORD,
        }
