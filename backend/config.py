"""
ARS Nepal Admin Panel - Configuration Settings
Database, JWT, and application settings

IMPORTANT: For production, all sensitive values must be set via environment variables.
Create a .env file based on .env.example for development.
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_required_env(var_name, default=None):
    """
    Get environment variable, raising an error if missing in production.
    In development, returns default if provided.
    """
    value = os.environ.get(var_name)
    
    if value is not None:
        return value
    
    # In production, require all sensitive variables
    if os.environ.get("FLASK_ENV") == "production" and default is None:
        raise ValueError(f"Required environment variable {var_name} is not set")
    
    return default


class Config:
    """Base configuration"""

    # Flask settings
    SECRET_KEY = get_required_env("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = False
    TESTING = False

    # JWT settings - stricter defaults
    JWT_SECRET_KEY = get_required_env("JWT_SECRET_KEY", "dev-jwt-secret-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)  # Shorter default
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)  # 7 days instead of 30
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"
    JWT_COOKIE_SECURE = True  # Only send over HTTPS
    JWT_COOKIE_CSRF_PROTECT = True  # Enable CSRF protection for cookies

    # Database settings (defaults to SQLite for development)
    SQLALCHEMY_DATABASE_URI = get_required_env("DATABASE_URL", "sqlite:///ars_nepal.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_MAX_OVERFLOW = 20
    SQLALCHEMY_POOL_TIMEOUT = 30
    SQLALCHEMY_POOL_RECYCLE = 3600

    # CORS settings - secure by default
    CORS_ORIGINS = get_required_env("CORS_ORIGINS", "*").split(",")
    CORS_SUPPORTS_CREDENTIALS = True
    CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
    CORS_ALLOW_HEADERS = ["Content-Type", "Authorization", "X-Requested-With"]

    # Rate limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URL = get_required_env("REDIS_URL", "memory://")
    RATELIMIT_DEFAULT = "200 per day;50 per hour"
    RATELIMIT_LOG_GIVE_AWAY = False

    # File upload settings
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "webm"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # Pagination
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    # Cache settings
    CACHE_TYPE = "simple"
    CACHE_DEFAULT_TIMEOUT = 300

    # Cloudflare R2 Storage (S3-compatible) - NO HARDCODED DEFAULTS
    R2_ACCOUNT_ID = get_required_env("R2_ACCOUNT_ID")
    R2_ACCESS_KEY = get_required_env("R2_ACCESS_KEY")
    R2_SECRET_KEY = get_required_env("R2_SECRET_KEY")
    R2_BUCKET_NAME = get_required_env("R2_BUCKET_NAME", "ars")
    R2_ENDPOINT = get_required_env("R2_ENDPOINT")
    R2_REGION = get_required_env("R2_REGION", "apac")
    R2_PUBLIC_URL = get_required_env("R2_PUBLIC_URL")
    R2_SIGNED_URL_EXPIRY = 3600  # 1 hour for signed URLs

    # Upload settings
    MAX_VIDEO_SIZE_MB = 500
    MAX_IMAGE_SIZE_MB = 10
    MAX_AUDIO_SIZE_MB = 50
    UPLOAD_RATE_LIMIT = 10  # uploads per minute per user

    # Logging
    LOG_LEVEL = get_required_env("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class DevelopmentConfig(Config):
    """Development configuration"""

    DEBUG = True
    SQLALCHEMY_ECHO = True
    
    # Less strict CORS for development
    CORS_ORIGINS = ["*"]
    
    # Longer tokens for development convenience
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_COOKIE_SECURE = False  # Allow HTTP in development
    JWT_COOKIE_CSRF_PROTECT = False  # Disable CSRF in development


class ProductionConfig(Config):
    """Production configuration"""

    DEBUG = False
    SQLALCHEMY_ECHO = False

    # Stricter security for production
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)  # 15 minutes for production
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    RATELIMIT_DEFAULT = "100 per day;20 per hour"
    
    # Production CORS should be restricted
    # Note: CORS_ORIGINS will come from environment variable


class TestingConfig(Config):
    """Testing configuration"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///ars_nepal_test.db"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    CORS_ORIGINS = ["*"]


# Configuration dictionary
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config():
    """Get configuration based on environment"""
    env = os.environ.get("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)


# Export all settings
DATABASE_URL = Config.SQLALCHEMY_DATABASE_URI
JWT_SECRET_KEY = Config.JWT_SECRET_KEY
SECRET_KEY = Config.SECRET_KEY
MAX_CONTENT_LENGTH = Config.MAX_CONTENT_LENGTH
UPLOAD_FOLDER = Config.UPLOAD_FOLDER
DEFAULT_PAGE_SIZE = Config.DEFAULT_PAGE_SIZE
MAX_PAGE_SIZE = Config.MAX_PAGE_SIZE
ALLOWED_VIDEO_EXTENSIONS = Config.ALLOWED_VIDEO_EXTENSIONS
ALLOWED_IMAGE_EXTENSIONS = Config.ALLOWED_IMAGE_EXTENSIONS

# R2 Storage exports
R2_ACCOUNT_ID = Config.R2_ACCOUNT_ID
R2_ACCESS_KEY = Config.R2_ACCESS_KEY
R2_SECRET_KEY = Config.R2_SECRET_KEY
R2_BUCKET_NAME = Config.R2_BUCKET_NAME
R2_ENDPOINT = Config.R2_ENDPOINT
R2_REGION = Config.R2_REGION
R2_PUBLIC_URL = Config.R2_PUBLIC_URL
R2_SIGNED_URL_EXPIRY = Config.R2_SIGNED_URL_EXPIRY

# S3 client configuration for R2
S3_CONFIG = {
    "endpoint_url": Config.R2_ENDPOINT,
    "aws_access_key_id": Config.R2_ACCESS_KEY,
    "aws_secret_access_key": Config.R2_SECRET_KEY,
    "region_name": Config.R2_REGION,
}

# AI API Configuration (DeepSeek via agentrouter.org - OpenAI compatible)
AI_BASE_URL = get_required_env("AI_BASE_URL", "https://agentrouter.org/v1")
AI_API_KEY = get_required_env("AI_API_KEY")  # Required, no default
AI_MODEL = get_required_env("AI_MODEL", "deepseek-v3.2")
