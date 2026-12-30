"""Recherche d'adresses dans la Base adresse nationale (service de géocodage de la Géoplateforme).

Le navigateur ne l'appelle jamais : il interroge notre serveur, qui interroge ce service.
Il reçoit seulement le texte tapé : ni le nom de l'agent, ni son adresse IP. Ce texte n'est
jamais écrit dans un journal, ni dans un message d'erreur.
"""

import json
from http.client import HTTPException
from math import asin, cos, radians, sin, sqrt
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, build_opener

from django.conf import settings

DELAI_SECONDES = 5
LONGUEUR_MIN, LONGUEUR_MAX = 3, 200  # limites du service
SUGGESTIONS = 5
# Une commune seule est trop imprécise pour calculer un trajet.
TYPES_PRECIS = ["housenumber", "street", "locality"]


class ServiceIndisponible(Exception):
    """Le service d'adresses ne répond pas ou refuse la demande."""


class _SansRedirection(HTTPRedirectHandler):
    """Ne suit aucune redirection : l'adresse tapée partirait ailleurs."""

    def redirect_request(self, *args, **kwargs):
        return None


def chercher(texte):
    """Les adresses proches du texte : [{"adresse", "latitude", "longitude"}], la meilleure d'abord."""
    texte = " ".join(texte.split())[:LONGUEUR_MAX]
    if len(texte) < LONGUEUR_MIN or not texte[0].isalnum():
        return []
    demande = urlencode({"q": texte, "index": "address", "autocomplete": 1, "limit": 10})
    try:
        ouvreur = build_opener(_SansRedirection)
        with ouvreur.open(f"{settings.ADRESSES_URL}?{demande}", timeout=DELAI_SECONDES) as reponse:
            trouvees = json.load(reponse)["features"]
        adresses = [
            {
                "adresse": trouvee["properties"]["label"],
                "latitude": trouvee["geometry"]["coordinates"][1],
                "longitude": trouvee["geometry"]["coordinates"][0],
            }
            for trouvee in trouvees
            if trouvee["properties"]["type"] in TYPES_PRECIS
        ]
    except HTTPError as erreur:
        code = erreur.code
        erreur.close()
        if code == 400:  # texte que le service ne sait pas lire
            return []
        raise ServiceIndisponible from None
    except (OSError, HTTPException, ValueError, KeyError, IndexError, TypeError):
        raise ServiceIndisponible from None
    return adresses[:SUGGESTIONS]


def meme_adresse(a, b):
    """Même texte, aux majuscules et aux espaces près."""
    return " ".join(a.split()).casefold() == " ".join(b.split()).casefold()


def distance_km(a, b):
    """Distance à vol d'oiseau entre deux points (`latitude`, `longitude`)."""
    lat_a, lat_b = radians(a["latitude"]), radians(b["latitude"])
    ecart_lon = radians(b["longitude"] - a["longitude"])
    h = sin((lat_b - lat_a) / 2) ** 2 + cos(lat_a) * cos(lat_b) * sin(ecart_lon / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))
