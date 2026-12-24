import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
import dj_database_url


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-before-deploying")
DEBUG = os.getenv("DEBUG", "True").lower() in {"true", "1", "yes"}
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost, dacacaterers.onrender.com").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "unfold",
    "cloudinary",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "catering.apps.CateringConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "daca_site.urls"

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
                "catering.context_processors.site_settings",
            ],
        },
    },
]

WSGI_APPLICATION = "daca_site.wsgi.application"

# Database configuration
DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # Production - PostgreSQL on Render
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=600,
            conn_health_checks=True,
        )
    }
else:
    # Local development - SQLite
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
CLOUDINARY_CREDENTIALS = {
    "CLOUD_NAME": os.getenv("CLOUDINARY_CLOUD_NAME", "").strip(),
    "API_KEY": os.getenv("CLOUDINARY_API_KEY", "").strip(),
    "API_SECRET": os.getenv("CLOUDINARY_API_SECRET", "").strip(),
}
cloudinary_credentials_present = [bool(value) for value in CLOUDINARY_CREDENTIALS.values()]
if any(cloudinary_credentials_present) and not all(cloudinary_credentials_present):
    raise ImproperlyConfigured(
        "Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET together."
    )

CLOUDINARY_STORAGE = {}
if all(cloudinary_credentials_present):
    CLOUDINARY_STORAGE = {
        **CLOUDINARY_CREDENTIALS,
        "SECURE": True,
        "PREFIX": MEDIA_URL,
        "MEDIA_TAG": "daca-media",
    }

STORAGES = {
    "default": {
        "BACKEND": (
            "cloudinary_storage.storage.MediaCloudinaryStorage"
            if CLOUDINARY_STORAGE
            else "django.core.files.storage.FileSystemStorage"
        ),
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

DEFAULT_FROM_EMAIL = os.getenv(
    "DEFAULT_FROM_EMAIL",
    "Daca Caterers <dmgichaba@yahoo.com>",
)
MANAGER_EMAIL = os.getenv("MANAGER_EMAIL", DEFAULT_FROM_EMAIL)
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend" if os.getenv("EMAIL_HOST") else (
    "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() in {"true", "1", "yes"}

UNFOLD = {
    "SITE_TITLE": "Daca Caterers Administration",
    "SITE_HEADER": "Daca Caterers",
    "SITE_SUBHEADER": "Fine catering & events",
    "SITE_URL": "/",
    "SITE_SYMBOL": "local_dining",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "THEME": "light",
    "THEME_ACCENT": "red",
    "THEME_BASE": "stone",
    "COLORS": {
        "base": {
            "50": "#f8f6f2",
            "100": "#efede8",
            "200": "#dedbd5",
            "300": "#c5c0b9",
            "400": "#a29b94",
            "500": "#827a73",
            "600": "#69625c",
            "700": "#504a46",
            "800": "#383431",
            "900": "#272423",
            "950": "#181616",
        },
        "primary": {
            "50": "#fbf5f4",
            "100": "#f5e8e7",
            "200": "#edcfce",
            "300": "#dfaaa8",
            "400": "#cb7778",
            "500": "#ad4d53",
            "600": "#8f353e",
            "700": "#64232e",
            "800": "#501b25",
            "900": "#3e1720",
            "950": "#271015",
        },
    },
    "BORDER_RADIUS": "8px",
    "DASHBOARD_CALLBACK": "catering.dashboard.dashboard_callback",
    "STYLES": [
        lambda request: "/static/css/admin.css",
    ],
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "dark": True,
        "navigation": [
            {
                "title": "Overview",
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": "/admin/",
                    },
                ],
            },
            {
                "title": "Content",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Our story & pages",
                        "icon": "article",
                        "link": "/admin/catering/contentblock/",
                    },
                    {
                        "title": "Services",
                        "icon": "restaurant_menu",
                        "link": "/admin/catering/service/",
                    },
                    {
                        "title": "Photo gallery",
                        "icon": "photo_library",
                        "link": "/admin/catering/galleryimage/",
                    },
                    {
                        "title": "Journal",
                        "icon": "auto_stories",
                        "link": "/admin/catering/article/",
                    },
                ],
            },
            {
                "title": "Hospitality",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Inquiries",
                        "icon": "mark_email_unread",
                        "link": "/admin/catering/inquiry/",
                    },
                    {
                        "title": "Booking requests",
                        "icon": "event_available",
                        "link": "/admin/catering/bookingrequest/",
                    },
                ],
            },
            {
                "title": "Configuration",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Site settings",
                        "icon": "tune",
                        "link": "/admin/catering/sitesettings/",
                    },
                    {
                        "title": "User accounts",
                        "icon": "manage_accounts",
                        "link": "/admin/auth/user/",
                    },
                ],
            },
        ],
    },
}
