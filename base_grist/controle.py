"""Contrôle : un visiteur sans clé n'obtient rien du document Grist (ticket S7).

Aucune clé n'est utilisée, aucune ligne n'est lue : seul le code de réponse compte.
Un refus n'est retenu que s'il vient de Grist. Une panne ou un blocage par un pare-feu ne
prouve pas que le document est fermé : le contrôle échoue alors aussi.
"""

import json
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import Request, build_opener

from django.conf import settings

from base_grist.client import DELAI_SECONDES, ErreurGrist, _SansRedirection
from base_grist.structure import TABLES

FERME, OUVERT, NON_VERIFIE = "fermé", "OUVERT", "NON VÉRIFIÉ"


def controler(essayer_d_ecrire=False):
    """Renvoie la liste des essais : (ce qui est essayé, verdict, code de réponse)."""
    if not settings.GRIST_URL or not settings.GRIST_DOC_ID:
        raise ErreurGrist("Réglage manquant : GRIST_URL ou GRIST_DOC_ID. Voir README.md, étape 6.")
    adresse = urlsplit(settings.GRIST_URL)
    if adresse.scheme != "https" and adresse.hostname != "127.0.0.1":
        raise ErreurGrist("GRIST_URL doit commencer par https://.")

    essais = [("document", *_essayer("GET", "")[:2])]
    verdict, code, liste = _essayer("GET", "/tables", garder=True)
    essais.append(("liste des tables", verdict, code))
    # Si la liste est ouverte, elle donne aussi les tables ajoutées par l'équipe.
    ajoutees = [table["id"] for table in liste["tables"]] if verdict == OUVERT else []
    for table in dict.fromkeys([*TABLES, *ajoutees]):
        chemin = f"/tables/{quote(table, safe='')}/records"
        essais.append((f"{table}, lecture", *_essayer("GET", chemin)[:2]))
        if essayer_d_ecrire:
            corps = {"records": [{"fields": {}}]}
            essais.append((f"{table}, écriture", *_essayer("POST", chemin, corps)[:2]))
    return essais


def _essayer(methode, chemin, corps=None, garder=False):
    """Une demande sans clé : (verdict, code, contenu si `garder`)."""
    requete = Request(
        f"{settings.GRIST_URL.rstrip('/')}/api/docs/{quote(settings.GRIST_DOC_ID, safe='')}{chemin}",
        method=methode,
        data=None if corps is None else json.dumps(corps).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with build_opener(_SansRedirection).open(requete, timeout=DELAI_SECONDES) as reponse:
            return OUVERT, reponse.status, json.load(reponse) if garder else None
    except HTTPError as erreur:
        with erreur:
            # Grist répond en JSON ; le pare-feu, par une page web.
            de_grist = erreur.headers.get_content_type() == "application/json"
        refus = erreur.code in (401, 403) and de_grist
        return FERME if refus else NON_VERIFIE, erreur.code, None
    except (OSError, HTTPException, ValueError):
        return NON_VERIFIE, "sans réponse", None
