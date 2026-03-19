"""
App configuration — multiple AC-3 security violations.
"""
import os

# AC-3 violation: DEBUG=True in production config
DEBUG = True

# AC-3 / AC-2 violation: hardcoded credentials
SECRET_KEY = "super_secret_key_do_not_share"
ADMIN_PASSWORD = "admin123"
API_KEY = "api_key_hardcoded_1234567890"

# Session config — AC-11 violation: no timeout
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_HTTPONLY = False
SESSION_PERMANENT = True
PERMANENT_SESSION_LIFETIME = 86400 * 30   # 30 days — way too long

# Database
DATABASE_URL = "sqlite:///users.db"

# CORS — AC-4 violation: wildcard CORS
CORS_ALLOW_ALL_ORIGINS = True
CORS_ORIGINS = ["*"]

# No rate limiting configured — AC-7 violation
MAX_LOGIN_ATTEMPTS = None
LOGIN_LOCKOUT_DURATION = None

# Default permission — everyone can do everything
DEFAULT_PERMISSION = "allow_any"
REQUIRE_AUTH = False   # AC-3 violation: auth explicitly disabled
