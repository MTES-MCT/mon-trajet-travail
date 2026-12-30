"""Réglages de l'application Mon Trajet Travail.

Les secrets et les réglages qui changent d'un poste ou d'un hébergeur à l'autre
sont lus dans des variables d'environnement. En local, on peut les écrire dans
un fichier `.env` à la racine du projet (hors git) : voir `.env.example`.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

DOSSIER_PROJET = Path(__file__).resolve().parent.parent


def charger_fichier_env(chemin):
    """Lit les lignes `NOM=valeur` du fichier `.env`, s'il existe.

    Une variable déjà présente dans l'environnement garde sa valeur : en ligne,
    ce sont les réglages de l'hébergeur qui comptent.
    """
    if not chemin.is_file():
        return
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        nom, valeur = ligne.split("=", 1)
        valeur = valeur.strip()
        # Une valeur écrite entre guillemets ("…" ou '…') perd ses guillemets.
        if len(valeur) >= 2 and valeur[0] == valeur[-1] and valeur[0] in "\"'":
            valeur = valeur[1:-1]
        os.environ.setdefault(nom.strip(), valeur)


charger_fichier_env(DOSSIER_PROJET / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured(
        "La variable d'environnement DJANGO_SECRET_KEY n'est pas réglée. "
        "En local, créez le fichier .env comme indiqué dans le README."
    )

# Mode développement : seulement si DJANGO_DEBUG vaut 1. Jamais en ligne.
DEBUG = os.environ.get("DJANGO_DEBUG", "") == "1"

# Les écrans qui n'ont pas encore de connexion (formulaire) ne fonctionnent
# qu'en développement, avec un agent fictif. En ligne, ils répondent « page introuvable ».
AGENT_FICTIF = "A001" if DEBUG else None

# Base Grist V2. En ligne, l'application refuse de démarrer si un réglage manque. En
# développement, elle démarre : seul un accès à Grist est alors refusé (base_grist/client.py).
GRIST_URL = os.environ.get("GRIST_URL", "")
GRIST_DOC_ID = os.environ.get("GRIST_DOC_ID", "")
GRIST_V2_API_KEY = os.environ.get("GRIST_V2_API_KEY", "")
for nom in ("GRIST_URL", "GRIST_DOC_ID", "GRIST_V2_API_KEY"):
    if not os.environ.get(nom) and not DEBUG:
        raise ImproperlyConfigured(f"La variable d'environnement {nom} n'est pas réglée.")

# Recherche d'adresses : Base adresse nationale, servie par la Géoplateforme (IGN). Sans clé.
ADRESSES_URL = "https://data.geopf.fr/geocodage/search"

# Sans clé Grist, en développement seulement, le formulaire garde les réponses en mémoire.
REPONSES_EN_MEMOIRE = DEBUG and not GRIST_V2_API_KEY

# Noms de domaine autorisés, séparés par des virgules (réglés chez l'hébergeur).
# En mode développement, Django accepte déjà localhost et 127.0.0.1.
ALLOWED_HOSTS = [
    nom.strip()
    for nom in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
    if nom.strip()
]

INSTALLED_APPS = [
    "django.contrib.humanize",
    "django.contrib.staticfiles",
    "widget_tweaks",
    "dsfr",
    "accueil",
    "formulaire",
    "bilan",
    "donnees_fictives",
    "base_grist",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Nos gabarits locaux passent avant ceux de django-dsfr (décision ADR 0001).
        "DIRS": [DOSSIER_PROJET / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Pas de base de données pour l'instant : les données vivront dans Grist.
DATABASES = {}

LANGUAGE_CODE = "fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
