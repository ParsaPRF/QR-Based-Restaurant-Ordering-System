
"""
Django settings for the QR Restaurant Ordering System.
"""

import os
from pathlib import Path

from corsheaders.defaults import default_headers
from dotenv import load_dotenv
from datetime import timedelta

# ==================================================
# PATH CONFIGURATION
# ==================================================

# Backend directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Main repository directory
PROJECT_ROOT = BASE_DIR.parent

# Load environment variables from repository root
load_dotenv(PROJECT_ROOT / ".env")


# ==================================================
# ENVIRONMENT CONFIGURATION
# ==================================================

APP_ENV = os.getenv("APP_ENV", "development")

DEBUG_VALUE = os.getenv("DJANGO_DEBUG", "False").strip().lower()
DEBUG = DEBUG_VALUE in {"true", "1", "yes", "on"}

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")

AUTH_USER_MODEL = "identity.User"

if not SECRET_KEY or SECRET_KEY == "replace-me":
    raise RuntimeError(
        "DJANGO_SECRET_KEY must be configured in the root .env file."
    )

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1",
    ).split(",")
    if host.strip()
]


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

INSTALLED_APPS = [
    # Django built-in applications
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party applications
    "rest_framework",
    "corsheaders",
    "rest_framework_simplejwt.token_blacklist",
    "django_extensions",
    "drf_spectacular",

    # Project applications will be added here
    "apps.identity.apps.IdentityConfig",
    "apps.customer_auth.apps.CustomerAuthConfig",
    "apps.catalog.apps.CatalogConfig",
    "apps.tables.apps.TablesConfig",
    "apps.restaurant_settings.apps.RestaurantSettingsConfig",
    "apps.orders.apps.OrdersConfig",
    "apps.payments.apps.PaymentsConfig",
    "apps.management.apps.ManagementConfig",

]


# ==================================================
# MIDDLEWARE CONFIGURATION
# ==================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    # CORS middleware must be before CommonMiddleware
    "corsheaders.middleware.CorsMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ==================================================
# URL CONFIGURATION
# ==================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"


# ==================================================
# TEMPLATE CONFIGURATION
# ==================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "restaurant_qr"),
        "USER": os.getenv("DB_USER", "restaurant_app"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "5432"),
        "CONN_MAX_AGE": 60,
    }
}


# ==================================================
# PASSWORD VALIDATION
# ==================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ==================================================
# INTERNATIONALIZATION
# ==================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = os.getenv("DJANGO_TIME_ZONE", "UTC")

USE_I18N = True

USE_TZ = os.getenv("DJANGO_USE_TZ", "True").lower() in {
    "true", "1", "yes", "on"
}


# ==================================================
# STATIC FILES
# ==================================================

STATIC_URL = "static/"

STATIC_ROOT = BASE_DIR / "staticfiles"


# ==================================================
# MEDIA FILES
# ==================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"

# ==================================================
# FRONTEND INTEGRATION
# ==================================================

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

CORS_ALLOW_HEADERS = [
    *default_headers,
    "x-table-session",
    "idempotency-key",
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]


# ==================================================
# LOGGING
# ==================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


# ==================================================
# DEFAULT PRIMARY KEY
# ==================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ==================================================
# REDIS CONFIGURATION
# ==================================================

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://127.0.0.1:6380/0",
)

REDIS_KEY_PREFIX = os.getenv(
    "REDIS_KEY_PREFIX",
    "qr_restaurant:",
)

# ==================================================
# OTP CONFIGURATION
# ==================================================

OTP_DIGEST_SECRET = os.getenv("OTP_DIGEST_SECRET", "")
OTP_IDENTIFIER_SECRET = os.getenv("OTP_IDENTIFIER_SECRET", "")

OTP_CHALLENGE_TTL = 120
OTP_MAX_ATTEMPTS = 5

# OTP RATE LIMITING CONFIGURATION

OTP_PHONE_RATE_LIMIT = int(
    os.getenv("OTP_PHONE_RATE_LIMIT", "5")
)

OTP_IP_RATE_LIMIT = int(
    os.getenv("OTP_IP_RATE_LIMIT", "50")
)

OTP_RATE_LIMIT_WINDOW_SECONDS = int(
    os.getenv("OTP_RATE_LIMIT_WINDOW_SECONDS", "900")
)

OTP_RESEND_COOLDOWN_SECONDS = int(
    os.getenv("OTP_RESEND_COOLDOWN_SECONDS", "60")
)

# ==================================================
# SMS PROVIDER CONFIGURATION
# ==================================================

SMS_PROVIDER = os.getenv("SMS_PROVIDER", "kavenegar").strip().lower()
SMS_API_KEY = os.getenv("SMS_API_KEY", "").strip()
SMS_TEMPLATE_NAME = os.getenv("SMS_TEMPLATE_NAME", "").strip()
SMS_TIMEOUT = int(os.getenv("SMS_TIMEOUT", "10"))


# ==================================================
# JWT AUTHENTICATION CONFIGURATION
# ==================================================

JWT_SIGNING_KEY = os.getenv("JWT_SIGNING_KEY", "").strip()

if not JWT_SIGNING_KEY:
    raise RuntimeError("JWT_SIGNING_KEY must be configured.")

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.customer_auth.authentication.RevocationAwareJWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=10),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),

    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,

    "UPDATE_LAST_LOGIN": False,

    "ALGORITHM": "HS256",
    "SIGNING_KEY": JWT_SIGNING_KEY,

    "AUTH_HEADER_TYPES": ("Bearer",),

    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",

}



# ==================================================
# TABLE CONFIGURATION
# ==================================================

TABLE_SESSION_TTL_SECONDS = int(
    os.getenv("TABLE_SESSION_TTL_SECONDS", "14400")
)

# QR token lifetime is independent from a table session lifetime.
# Default: 30 days. Set TABLE_QR_TOKEN_TTL_SECONDS in the runtime environment
# to override this value for the deployment.
TABLE_QR_TOKEN_TTL_SECONDS = int(
    os.getenv("TABLE_QR_TOKEN_TTL_SECONDS", "2592000")
)
if TABLE_QR_TOKEN_TTL_SECONDS <= 0:
    raise ValueError("TABLE_QR_TOKEN_TTL_SECONDS must be greater than zero.")

TABLE_ACCESS_MAX_ATTEMPTS = int(
    os.getenv("TABLE_ACCESS_MAX_ATTEMPTS", "5")
)

TABLE_ACCESS_TABLE_RATE_LIMIT = int(
    os.getenv("TABLE_ACCESS_TABLE_RATE_LIMIT", "50")
)

TABLE_ACCESS_IP_RATE_LIMIT = int(
    os.getenv("TABLE_ACCESS_IP_RATE_LIMIT", "50")
)

TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS = int(
    os.getenv("TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS", "900")
)

FRONTEND_BASE_URL = os.getenv(
    "FRONTEND_BASE_URL",
    "http://localhost:5173",
)

CORS_ALLOW_CREDENTIALS = True
CORS_EXPOSE_HEADERS = ["Retry-After"]

# ==================================================
# ZARINPAL PAYMENT GATEWAY
# ==================================================

ZARINPAL_SANDBOX = os.getenv(
    'ZARINPAL_SANDBOX',
    os.getenv('SANDBOX', 'True'),
).strip().lower() in {'true', '1', 'yes', 'on'}

ZARINPAL_MERCHANT_ID = os.getenv(
    'ZARINPAL_MERCHANT_ID',
    os.getenv('MERCHANT', ''),
).strip()

ZARINPAL_TIMEOUT_SECONDS = int(os.getenv('ZARINPAL_TIMEOUT_SECONDS', '15'))

_default_zarinpal_api = (
    'https://sandbox.zarinpal.com'
    if ZARINPAL_SANDBOX
    else 'https://api.zarinpal.com'
)
_default_zarinpal_startpay = (
    'https://sandbox.zarinpal.com/pg/StartPay'
    if ZARINPAL_SANDBOX
    else 'https://www.zarinpal.com/pg/StartPay'
)
ZARINPAL_API_BASE_URL = (
    os.getenv('ZARINPAL_API_BASE_URL', '').strip() or _default_zarinpal_api
).rstrip('/')
ZARINPAL_STARTPAY_BASE_URL = (
    os.getenv('ZARINPAL_STARTPAY_BASE_URL', '').strip() or _default_zarinpal_startpay
).rstrip('/')



SPECTACULAR_SETTINGS = {
    "TITLE": "QR-Based Restaurant Ordering System API",
    "DESCRIPTION": (
        "مستندات API سامانه سفارش‌گیری رستوران مبتنی بر QR."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "ENUM_NAME_OVERRIDES": {
        "OrderStatusEnum": [
            ("PENDING_PAYMENT", "Pending payment"),
            ("QUEUED", "Queued"),
            ("IN_PREPARATION", "In preparation"),
            ("READY", "Ready"),
            ("COMPLETED", "Completed"),
            ("CANCELLATION_REQUESTED", "Cancellation requested"),
            ("CANCELLED", "Cancelled"),
            ("EXPIRED", "Expired"),
        ],
        "KitchenItemStatusEnum": [
            ("QUEUED", "Queued"),
            ("IN_PREPARATION", "In preparation"),
            ("READY", "Ready"),
        ],
    },
}