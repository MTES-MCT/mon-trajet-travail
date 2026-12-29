"""Tests du ticket S7 (n° 10) : le Grist V2 est fermé aux visiteurs sans clé.

Un faux Grist tourne sur le poste : le vrai n'est jamais appelé.
"""

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO

import pytest
from django.conf import settings as reglages
from django.core.management import CommandError, call_command

from base_grist.structure import TABLES

SECRET_LU = "contenu d'une ligne"


class Visite:
    """Ce que le faux Grist répond à un visiteur, et ce qu'il a reçu."""

    def __init__(self):
        self.ouverts = {}
        self.code, self.type = 403, "application/json"
        self.recues = []


@pytest.fixture
def visite(settings):
    visite = Visite()
    debut = f"/api/docs/{settings.GRIST_DOC_ID}"

    class Traitement(BaseHTTPRequestHandler):
        def traiter(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            chemin = self.path.removeprefix(debut)
            visite.recues.append((self.command, chemin, self.headers.get("Authorization")))
            ouvert = visite.ouverts.get((self.command, chemin))
            corps = json.dumps(ouvert or {"error": "No view access"}).encode()
            self.send_response(200 if ouvert else visite.code)
            self.send_header("Content-Type", visite.type)
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        do_GET = do_POST = traiter

        def log_message(self, *args):
            pass

    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Traitement)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    settings.GRIST_URL = f"http://127.0.0.1:{serveur.server_port}"
    yield visite
    serveur.shutdown()
    serveur.server_close()


def controler(*options):
    """Lance la commande : (réussie, tout ce qu'elle affiche)."""
    sortie = StringIO()
    try:
        call_command("verifier_acces_grist", *options, stdout=sortie)
    except CommandError as erreur:
        return False, f"{sortie.getvalue()}\n{erreur}"
    return True, sortie.getvalue()


def test_s7_01_un_document_ferme_passe_au_vert_sans_utiliser_de_cle(visite):
    reussi, rapport = controler()
    assert reussi, rapport
    for table in TABLES:
        assert f"{table}, lecture : fermé (403)" in rapport
    assert {cle for _, _, cle in visite.recues} == {None}
    assert {methode for methode, _, _ in visite.recues} == {"GET"}, "aucun essai d'écriture"


def test_s7_02_une_table_lisible_passe_au_rouge_et_est_nommee(visite):
    lignes = {"records": [{"id": 1, "fields": {"Nom": SECRET_LU}}]}
    visite.ouverts["GET", "/tables/Sites/records"] = lignes
    reussi, rapport = controler()
    assert not reussi
    assert "OUVERT sans clé : Sites, lecture." in rapport


def test_s7_02_une_table_ajoutee_par_l_equipe_est_controlee_aussi(visite):
    visite.ouverts["GET", "/tables"] = {"tables": [{"id": "Notes"}]}
    visite.ouverts["GET", "/tables/Notes/records"] = {"records": []}
    reussi, rapport = controler()
    assert not reussi
    assert "OUVERT sans clé : liste des tables, Notes, lecture." in rapport


def test_s7_03_l_ecriture_est_essayee_sur_le_document_de_test_seulement(visite):
    reussi, rapport = controler("--document-de-test")
    assert reussi and "Agents, écriture : fermé (403)" in rapport

    visite.ouverts["POST", "/tables/Agents/records"] = {"records": [{"id": 1}]}
    reussi, rapport = controler("--document-de-test")
    assert not reussi
    assert "OUVERT sans clé : Agents, écriture." in rapport


def test_s7_05_le_rapport_ne_contient_ni_donnee_ni_identifiant(visite, settings):
    lignes = {"records": [{"id": 1, "fields": {"Nom": SECRET_LU}}]}
    visite.ouverts["GET", "/tables/Sites/records"] = lignes
    _, rapport = controler()
    assert SECRET_LU not in rapport
    assert settings.GRIST_DOC_ID not in rapport
    assert settings.GRIST_V2_API_KEY not in rapport


@pytest.mark.parametrize(
    ("code", "type_"),
    [(404, "application/json"), (403, "text/html"), (500, "application/json"), (302, "text/html")],
    ids=["document introuvable", "pare-feu", "panne", "redirection"],
)
def test_s7_06_un_doute_ne_passe_jamais_au_vert(visite, code, type_):
    visite.code, visite.type = code, type_
    reussi, rapport = controler()
    assert not reussi
    assert "NON VÉRIFIÉ sans clé : document" in rapport


def test_s7_06_un_grist_qui_ne_repond_pas_ne_passe_pas_au_vert():
    reussi, rapport = controler()
    assert not reussi
    assert "sans réponse" in rapport


@pytest.mark.parametrize(
    ("reglage", "valeur", "message"),
    [
        ("GRIST_DOC_ID", "", "Réglage manquant"),
        ("GRIST_URL", "", "Réglage manquant"),
        ("GRIST_URL", "http://grist.exemple.fr", "https://"),
    ],
    ids=["document absent", "adresse absente", "adresse non protégée"],
)
def test_s7_06_un_mauvais_reglage_ne_passe_pas_au_vert(settings, reglage, valeur, message):
    setattr(settings, reglage, valeur)
    reussi, rapport = controler()
    assert not reussi
    assert message in rapport


def test_s7_04_le_controle_tourne_chaque_jour_et_a_chaque_pr():
    chemin = reglages.DOSSIER_PROJET / ".github/workflows/acces_grist.yml"
    flux = chemin.read_text(encoding="utf-8")
    assert "\n  pull_request:\n" in flux
    assert re.search(r'- cron: "\d+ \d+ \* \* \*"', flux)

    # L'ajout de lignes n'est essayé que sur le document de test.
    etapes = {
        document: commande
        for document, commande in re.findall(
            r"GRIST_DOC_ID: \$\{\{ secrets\.(\w+) \}\}\n +run: (.+)", flux
        )
    }
    assert etapes == {
        "GRIST_DOC_ID_TEST": "python manage.py verifier_acces_grist --document-de-test",
        "GRIST_DOC_ID_REEL": "python manage.py verifier_acces_grist",
    }
