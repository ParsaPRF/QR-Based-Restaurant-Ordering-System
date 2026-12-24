"""HTTPS-only deployment behind the local Hestia nginx proxy."""
from .settings import *  # noqa: F403

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_NAME = "__Host-qr_session"
CSRF_COOKIE_NAME = "__Host-qr_csrf"
SESSION_COOKIE_AGE = 28800
STATIC_URL = "/static/"
