"""Réglages utilisés par les tests.

Ils reprennent les réglages normaux, avec une clé secrète tirée au hasard à
chaque lancement : aucune valeur, même fausse, n'est écrite dans le dépôt
(voir CLAUDE.md, « Secrets »).
"""

import os
import secrets

os.environ["DJANGO_SECRET_KEY"] = secrets.token_urlsafe(50)

# Jamais le vrai Grist : une adresse locale où rien ne répond, un document et une clé tirés
# au hasard. Ces valeurs passent avant celles du fichier .env.
os.environ["GRIST_URL"] = "http://127.0.0.1:9"
os.environ["GRIST_DOC_ID"] = secrets.token_urlsafe(16)
os.environ["GRIST_V2_API_KEY"] = secrets.token_urlsafe(30)

# Le pilote du navigateur de test (Playwright) et le serveur de test de Django
# tournent ensemble : ce réglage, réservé aux tests, les laisse cohabiter.
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"

from config.settings import *  # noqa: E402, F403

# Les tests utilisent les écrans de démonstration, avec le même agent fictif qu'en local.
AGENT_FICTIF = "A001"

# Jamais le vrai service d'adresses : une adresse locale où rien ne répond.
ADRESSES_URL = "http://127.0.0.1:9"

# Les tests des écrans gardent les réponses en mémoire ; ceux du ticket F7 utilisent un faux Grist.
REPONSES_EN_MEMOIRE = True

# Le serveur de test de pytest-django exige une base de données, même si
# l'application n'en utilise pas : une base temporaire en mémoire suffit.
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
