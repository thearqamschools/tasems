"""
TASEMS — Django settings.

All environment-specific values (secrets, database, hosts) come from environment
variables or a local `.env` file. Nothing secret is ever committed to Git.
See `.env.example` for the full list.
"""

import os
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, []),
    CSRF_TRUSTED_ORIGINS=(list, []),
    SECURE_SSL_REDIRECT=(bool, False),
    DEMO_MODE=(bool, False),
    LOCAL_NETWORK=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY")
FIELD_ENCRYPTION_KEY = env("FIELD_ENCRYPTION_KEY")  # encrypts two-factor secrets in the database
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")
# Render.com (demo/test hosting) tells the app its own address.
if env("RENDER_EXTERNAL_HOSTNAME", default=""):
    ALLOWED_HOSTS.append(env("RENDER_EXTERNAL_HOSTNAME"))
    CSRF_TRUSTED_ORIGINS.append(f"https://{env('RENDER_EXTERNAL_HOSTNAME')}")
# Demo mode: fictional data for testing; two-step sign-in is not asked for and every page says "Demo".
# Never on a server with real data (check_security fails while it is on).
DEMO_MODE = env("DEMO_MODE")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # TASEMS modules
    "apps.core",
    "apps.organisation",
    "apps.accounts",
    "apps.academics",
    "apps.people",
    "apps.attendance",
    "apps.diary",
    "apps.exams",
    "apps.fees",
    "apps.hr",
    "apps.parents",
    "apps.admissions",
    "apps.staffapp",
    "apps.dashboards",
    "apps.setup",
    "apps.accounting",
    "apps.reports",
    "apps.jobs",
    "apps.notices",
    "apps.payroll",
    "apps.inventory",
    "apps.events",
    "apps.hifz",
    "apps.insights",
    "apps.hiring",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "apps.core.net.SecureCookiesOverHttpsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.CurrentRequestMiddleware",
    "apps.accounts.middleware.StaffAppOnlyMiddleware",
    "apps.accounts.middleware.MFAEnforcementMiddleware",
    "apps.core.rls.RowLevelSecurityMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "apps.accounts.context_processors.navigation",
                "apps.core.context_processors.demo",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# PostgreSQL only — the branch-isolation design relies on PostgreSQL features.
DATABASES = {"default": env.db("DATABASE_URL")}
DATABASES["default"]["CONN_MAX_AGE"] = 60
DATABASES["default"]["ATOMIC_REQUESTS"] = True

AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = ["apps.accounts.backends.RoleBackend"]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Languages: English and Urdu (right-to-left). Pakistan time.
LANGUAGE_CODE = "en"
LANGUAGES = [("en", "English"), ("ur", "اردو")]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedStaticFilesStorage"
    },
}
MEDIA_ROOT = env("MEDIA_ROOT", default=str(BASE_DIR / "media"))
MEDIA_URL = "media/"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "home"

# Login protection
LOGIN_MAX_FAILURES = 5  # per username, within the window below
LOGIN_MAX_FAILURES_PER_IP = 20
LOGIN_LOCKOUT_MINUTES = 15
MFA_ISSUER = "The Arqam Schools"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Security baseline (production values are switched on through environment variables).
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 8  # one school day
SECURE_SSL_REDIRECT = env("SECURE_SSL_REDIRECT")
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
# Offline test copy on one office computer (docs/OFFLINE_INSTALL.md): plain http on the office network, opened
# by the computer's own address (e.g. http://192.168.1.10:8000), so cookies cannot require https there.
LOCAL_NETWORK = env("LOCAL_NETWORK")
if LOCAL_NETWORK:
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = False
    ALLOWED_HOSTS = ["*"]
# Windows copy online through a Cloudflare Tunnel (R24, docs/CLOUDFLARE_TUNNEL.md): its address is trusted for forms,
# and the visitor's address is read from Cloudflare's header (apps/core/net.py).
PUBLIC_URL = env("PUBLIC_URL", default="").rstrip("/")
CLOUDFLARE_TUNNEL = bool(PUBLIC_URL)
if PUBLIC_URL:
    CSRF_TRUSTED_ORIGINS.append(PUBLIC_URL)
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=0)
# Behind the HTTPS proxy (Caddy) the original scheme arrives in this header.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # set in production once HTTPS is confirmed
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
# R72 (lead, 12 Dec 2026): on a school computer, errors also go to TASEMS-data\logs\errors.log (one file a day, 30
# kept) so they can be sent to the developer. Only the page address and the error lines — no form contents.
LOG_DIR = os.environ.get("TASEMS_LOG_DIR", "")
if LOG_DIR:
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
    LOGGING["handlers"]["errors"] = {
        "class": "logging.handlers.TimedRotatingFileHandler", "filename": str(Path(LOG_DIR) / "errors.log"),
        "when": "midnight", "backupCount": 30, "encoding": "utf-8", "level": "ERROR", "formatter": "plain",
    }  # fmt: skip
    LOGGING["root"]["handlers"].append("errors")
