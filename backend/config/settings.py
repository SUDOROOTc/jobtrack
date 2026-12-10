"""
Settings Django de JobTrack.

Toute la configuration variable vient de l'environnement (django-environ) :
- en Docker : docker-compose.yml injecte le .env de la racine + DATABASE_URL ;
- en CI : variables définies dans le workflow GitHub Actions ;
- en prod : config vars Heroku.
Aucun secret n'est écrit dans ce fichier.
"""

from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    # (type, valeur par défaut) : DEBUG est désactivé si la variable est absente.
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, []),
    CORS_ALLOWED_ORIGINS=(list, []),
)

# Hors Docker (ex. lancement direct sur la machine), lit le .env de la racine s'il existe.
# Les variables déjà présentes dans l'environnement ne sont pas écrasées.
ENV_FILE = BASE_DIR.parent / ".env"
if ENV_FILE.exists():
    environ.Env.read_env(ENV_FILE)

SECRET_KEY = env("SECRET_KEY")  # obligatoire : Django refuse de démarrer sans
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")


# --- Applications ---

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",  # ArrayField et fonctionnalités propres à PostgreSQL
    # Tierces
    "rest_framework",
    "corsheaders",
    # Projet
    "tracker",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # CORS doit passer avant CommonMiddleware pour ajouter ses en-têtes à toutes les réponses.
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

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

WSGI_APPLICATION = "config.wsgi.application"


# --- Base de données ---
# Ex. postgres://user:password@db:5432/jobtrack (parsé par django-environ).

DATABASES = {"default": env.db("DATABASE_URL")}


# --- Mots de passe ---

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# --- Langue et fuseau horaire ---

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Ouagadougou"
USE_I18N = True
USE_TZ = True  # dates stockées en UTC, converties dans TIME_ZONE à l'affichage


# --- Fichiers statiques ---

STATIC_URL = "static/"

# Fichiers envoyés (CV). En local : backend/media/ (ignoré par git).
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# --- CORS (front Vite) ---

CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")


# --- Mails ---
# Console par défaut : aucun mail ne part tant qu'on ne change pas EMAIL_BACKEND.

EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", default="localhost")
EMAIL_PORT = env.int("EMAIL_PORT", default=1025)
