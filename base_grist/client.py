"""Lecture et écriture dans le document Grist V2, par son API.

Les messages d'erreur ne contiennent ni la clé, ni l'identifiant du document, ni la
réponse de Grist, qui pourrait citer des données d'agents.
"""

import json
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings

DELAI_SECONDES = 20
REGLAGES = ("GRIST_URL", "GRIST_DOC_ID", "GRIST_V2_API_KEY")


class ErreurGrist(Exception):
    """Grist n'est pas réglé, ne répond pas ou refuse la demande."""


class _SansRedirection(HTTPRedirectHandler):
    """Ne suit aucune redirection : la clé partirait vers une autre adresse."""

    def redirect_request(self, *args, **kwargs):
        return None


def _appeler(methode, chemin, corps=None):
    manquants = [nom for nom in REGLAGES if not getattr(settings, nom)]
    if manquants:
        raise ErreurGrist(f"Réglage manquant : {', '.join(manquants)}. Voir README.md, étape 6.")
    adresse = urlsplit(settings.GRIST_URL)
    if adresse.scheme != "https" and adresse.hostname != "127.0.0.1":
        raise ErreurGrist("GRIST_URL doit commencer par https:// : sinon la clé circulerait en clair.")

    requete = Request(
        f"{settings.GRIST_URL.rstrip('/')}/api/docs/{quote(settings.GRIST_DOC_ID, safe='')}{chemin}",
        method=methode,
        data=None if corps is None else json.dumps(corps).encode(),
        headers={
            "Authorization": f"Bearer {settings.GRIST_V2_API_KEY}",
            "Content-Type": "application/json",
        },
    )
    try:
        with build_opener(_SansRedirection).open(requete, timeout=DELAI_SECONDES) as reponse:
            return json.load(reponse)
    except HTTPError as erreur:
        code = erreur.code
        erreur.close()
    except (OSError, HTTPException):
        raise ErreurGrist("Grist ne répond pas. Vérifier GRIST_URL et la connexion.") from None
    except ValueError:
        raise ErreurGrist("Réponse illisible. Vérifier GRIST_URL.") from None
    aide = {
        401: " Vérifier GRIST_V2_API_KEY.",
        403: " Le compte de la clé n'a pas le droit de le faire.",
        404: " Vérifier GRIST_URL et GRIST_DOC_ID.",
    }.get(code, "")
    raise ErreurGrist(f"Grist a refusé la demande (code {code}).{aide}")


def nom_du_document():
    return _appeler("GET", "")["name"]


def lire_tables():
    """Les identifiants des tables du document."""
    return [table["id"] for table in _appeler("GET", "/tables")["tables"]]


def creer_table(table, colonnes):
    _appeler("POST", "/tables", {"tables": [{"id": table, "columns": colonnes}]})


def lire_colonnes(table):
    """Les colonnes d'une table : {identifiant: réglages}."""
    colonnes = _appeler("GET", f"/tables/{quote(table)}/columns")["columns"]
    return {colonne["id"]: colonne["fields"] for colonne in colonnes}


def creer_colonnes(table, colonnes):
    _appeler("POST", f"/tables/{quote(table)}/columns", {"columns": colonnes})


def modifier_colonnes(table, colonnes):
    _appeler("PATCH", f"/tables/{quote(table)}/columns", {"columns": colonnes})


def ajouter_ligne(table, valeurs):
    """Ajoute une ligne et renvoie son numéro."""
    reponse = _appeler("POST", f"/tables/{quote(table)}/records", {"records": [{"fields": valeurs}]})
    return reponse["records"][0]["id"]


def ajouter_ou_remplacer(table, lignes):
    """Pour chaque couple (clé, valeurs) : modifie la ligne qui a cette clé, ou l'ajoute."""
    corps = {"records": [{"require": cle, "fields": valeurs} for cle, valeurs in lignes]}
    _appeler("PUT", f"/tables/{quote(table)}/records", corps)


def lire_lignes(table, **filtres):
    """Les lignes dont chaque colonne citée a la valeur donnée ; sans filtre, toutes.

    Les filtres figurent dans l'adresse web appelée : jamais de donnée personnelle ici.
    """
    chemin = f"/tables/{quote(table)}/records"
    if filtres:
        valeurs = json.dumps({colonne: [valeur] for colonne, valeur in filtres.items()})
        chemin += "?" + urlencode({"filter": valeurs})
    return [{"id": ligne["id"], **ligne["fields"]} for ligne in _appeler("GET", chemin)["records"]]
