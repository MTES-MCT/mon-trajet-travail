"""Tests du ticket S6 (n° 9) : base Grist V2.

Un faux Grist, en mémoire, tourne sur le poste : le vrai n'est jamais appelé.
"""

import json
import os
import re
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from urllib.parse import parse_qs, urlsplit

import pytest
from django.conf import settings as reglages_actifs
from django.core.management import CommandError, call_command

from base_grist import client
from base_grist.mise_a_jour import mettre_a_jour
from base_grist.structure import TABLES
from tests.test_s2_squelette import lancer_commande_django

REGLAGES = ("GRIST_URL", "GRIST_DOC_ID", "GRIST_V2_API_KEY")


class FauxGrist:
    """Imite les quelques adresses de l'API utilisées, et refuse ce que Grist refuserait."""

    def __init__(self):
        self.tables = {}
        self.lignes = {}
        self.ecritures = []
        self.redirection = None

    def colonnes(self, table):
        return {c["id"]: c["fields"] for c in self.tables[table]}

    def ajouter_colonnes(self, table, colonnes):
        for colonne in colonnes:
            presentes = {nom.lower() for nom in self.colonnes(table)}
            assert colonne["id"].lower() not in presentes, "colonne en double"
            # Comme le vrai Grist, qui ignore ce réglage à la création.
            colonne["fields"]["untieColIdFromLabel"] = False
            type_ = colonne["fields"]["type"]
            if type_.startswith(("Ref:", "RefList:")):
                assert type_.split(":")[1] in self.tables, "lien vers une table absente"
            self.tables[table].append(colonne)

    def modifier_colonne(self, table, nom, reglages):
        """Comme Grist : un nouveau titre change l'identifiant, sauf s'il est fixé."""
        colonne = next(c for c in self.tables[table] if c["id"] == nom)
        colonne["fields"].update(reglages)
        if "label" in reglages and not colonne["fields"]["untieColIdFromLabel"]:
            colonne["id"] = reglages["label"].replace(" ", "_")

    def repondre(self, methode, chemin, filtre, corps):
        if methode != "GET":
            self.ecritures.append((methode, chemin))
        if chemin == "":
            return {"name": "Document de test"}
        if chemin == "/tables" and methode == "GET":
            return {"tables": [{"id": table} for table in self.tables]}
        if chemin == "/tables":
            for table in corps["tables"]:
                presentes = {nom.lower() for nom in self.tables}
                assert table["id"].lower() not in presentes, "table en double"
                self.tables[table["id"]] = []
                self.ajouter_colonnes(table["id"], table["columns"])
            return {}
        _, _, table, quoi = chemin.split("/")
        if quoi == "columns":
            if methode == "GET":
                return {"columns": self.tables[table]}
            if methode == "POST":
                self.ajouter_colonnes(table, corps["columns"])
            else:
                for colonne in corps["columns"]:
                    self.modifier_colonne(table, colonne["id"], colonne["fields"])
            return {}
        lignes = self.lignes.setdefault(table, [])
        if methode == "POST":
            nouvelles = []
            for ligne in corps["records"]:
                assert set(ligne["fields"]) <= set(self.colonnes(table)), "colonne inconnue"
                nouvelles.append({"id": len(lignes) + 1, "fields": ligne["fields"]})
                lignes.append(nouvelles[-1])
            return {"records": [{"id": ligne["id"]} for ligne in nouvelles]}
        return {
            "records": [
                ligne
                for ligne in lignes
                if all(ligne["fields"].get(nom) in admis for nom, admis in filtre.items())
            ]
        }


@pytest.fixture
def grist(settings):
    faux = FauxGrist()

    class Traitement(BaseHTTPRequestHandler):
        def traiter(self):
            longueur = int(self.headers.get("Content-Length") or 0)
            corps = json.loads(self.rfile.read(longueur)) if longueur else None
            adresse = urlsplit(self.path)
            debut = f"/api/docs/{settings.GRIST_DOC_ID}"
            contenu = {"error": "refus"}
            if faux.redirection:
                self.send_response(302)
                self.send_header("Location", faux.redirection)
                self.end_headers()
                return
            if self.headers.get("Authorization") != f"Bearer {faux.cle}":
                code = 401
            elif not adresse.path.startswith(debut):
                code = 404
            else:
                filtre = json.loads(parse_qs(adresse.query).get("filter", ["{}"])[0])
                try:
                    chemin = adresse.path.removeprefix(debut)
                    contenu = faux.repondre(self.command, chemin, filtre, corps)
                    code = 200
                except AssertionError as erreur:
                    code, contenu = 400, {"error": str(erreur)}
            reponse = json.dumps(contenu).encode()
            self.send_response(code)
            self.send_header("Content-Length", str(len(reponse)))
            self.end_headers()
            self.wfile.write(reponse)

        do_GET = do_POST = do_PATCH = traiter

        def log_message(self, *args):
            pass

    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Traitement)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    faux.cle = settings.GRIST_V2_API_KEY
    settings.GRIST_URL = f"http://127.0.0.1:{serveur.server_port}"
    yield faux
    serveur.shutdown()
    serveur.server_close()


def lancer_la_commande():
    sortie = StringIO()
    call_command("mettre_a_jour_grist", oui=True, stdout=sortie)
    return sortie.getvalue()


def test_s6_01_les_cinq_tables_sont_creees_puis_rien_ne_change(grist):
    premiere = lancer_la_commande()
    assert "Document : Document de test" in premiere
    assert set(grist.tables) == {"Administrations", "Sites", "Agents", "Referents", "Parametres"}
    for table, colonnes in TABLES.items():
        assert {nom: c["type"] for nom, c in grist.colonnes(table).items()} == colonnes
        assert not any(c["isFormula"] for c in grist.colonnes(table).values())

    grist.ecritures.clear()
    assert "rien à modifier" in lancer_la_commande()
    assert grist.ecritures == []


def test_s6_02_ce_que_l_equipe_a_ajoute_est_conserve(grist):
    grist.tables["Notes"] = []
    lancer_la_commande()
    grist.ajouter_colonnes("Sites", [{"id": "Ma_colonne", "fields": {"type": "Text"}}])
    # Une colonne prévue manque : elle seule est ajoutée.
    grist.tables["Agents"] = [c for c in grist.tables["Agents"] if c["id"] != "Site"]

    assert "Agents : colonnes ajoutées (Site)" in lancer_la_commande()
    assert "Ma_colonne" in grist.colonnes("Sites")
    assert "Notes" in grist.tables


@pytest.mark.parametrize("ecart", [{"type": "Text"}, {"isFormula": True}])
def test_s6_03_un_type_different_arrete_tout_avant_d_ecrire(grist, ecart):
    lancer_la_commande()
    grist.colonnes("Parametres")["Valeur"].update(ecart)
    del grist.tables["Referents"]
    grist.ecritures.clear()

    with pytest.raises(CommandError, match="Parametres.Valeur"):
        lancer_la_commande()
    assert grist.ecritures == []


def test_s6_04_une_liste_de_choix_evolue_sans_rien_perdre(grist):
    mettre_a_jour({"Essai": {"Etat": ("Choice", ["Un", "Deux"])}})
    options = json.loads(grist.colonnes("Essai")["Etat"]["widgetOptions"])
    grist.colonnes("Essai")["Etat"]["widgetOptions"] = json.dumps(
        {"choices": [*options["choices"], "Équipe"], "couleurs": "bleu"}
    )

    structure = {"Essai": {"Etat": ("Choice", ["Un", "Deux", "Trois"])}}
    assert mettre_a_jour(structure) == ["Essai.Etat : choix ajoutés (Trois)"]
    options = json.loads(grist.colonnes("Essai")["Etat"]["widgetOptions"])
    assert options == {"choices": ["Un", "Deux", "Équipe", "Trois"], "couleurs": "bleu"}
    assert mettre_a_jour(structure) == []


def test_s6_05_une_administration_ajoutee_est_relue(grist):
    lancer_la_commande()
    client.ajouter_ligne("Administrations", {"Nom": "Autre", "Sigle": "A"})
    numero = client.ajouter_ligne("Administrations", {"Nom": "Mairie d'essai & Cie", "Sigle": "M"})

    lues = client.lire_lignes("Administrations", Nom="Mairie d'essai & Cie")
    assert lues == [{"id": numero, "Nom": "Mairie d'essai & Cie", "Sigle": "M"}]
    assert len(client.lire_lignes("Administrations")) == 2


@pytest.mark.parametrize("absent", REGLAGES)
def test_s6_06_sans_reglage_grist_l_application_ne_demarre_pas_en_ligne(absent):
    resultat = lancer_commande_django(
        "check", cle_secrete=os.environ["DJANGO_SECRET_KEY"], DJANGO_DEBUG="", **{absent: ""}
    )
    assert resultat.returncode != 0
    assert absent in resultat.stderr


@pytest.mark.parametrize("absent", REGLAGES)
def test_s6_07_en_developpement_seul_l_acces_a_grist_est_refuse(absent):
    reglages = {"DJANGO_DEBUG": "1", absent: ""}
    cle = os.environ["DJANGO_SECRET_KEY"]
    assert lancer_commande_django("check", cle_secrete=cle, **reglages).returncode == 0
    resultat = lancer_commande_django("mettre_a_jour_grist", cle_secrete=cle, **reglages)
    assert resultat.returncode != 0
    assert absent in resultat.stderr


def test_s6_08_les_tests_n_appellent_jamais_le_vrai_grist():
    assert urlsplit(reglages_actifs.GRIST_URL).hostname == "127.0.0.1"
    assert urlsplit(os.environ["GRIST_URL"]).hostname == "127.0.0.1"
    with pytest.raises(client.ErreurGrist, match="ne répond pas"):
        client.lire_tables()


def test_s6_09_les_erreurs_ne_montrent_ni_la_cle_ni_le_document(grist, settings):
    settings.GRIST_V2_API_KEY = secrets.token_urlsafe(30)
    with pytest.raises(client.ErreurGrist, match="401") as erreur:
        client.lire_tables()
    assert settings.GRIST_V2_API_KEY not in str(erreur.value)
    assert settings.GRIST_DOC_ID not in str(erreur.value)


def test_s6_10_la_cle_ne_part_ni_en_clair_ni_vers_une_autre_adresse(grist, settings):
    grist.redirection = f"{settings.GRIST_URL}/ailleurs"
    with pytest.raises(client.ErreurGrist, match="302"):
        client.lire_tables()
    settings.GRIST_URL = "http://grist.exemple.invalid"
    with pytest.raises(client.ErreurGrist, match="https"):
        client.lire_tables()


def test_s6_11_le_modele_env_cite_les_reglages_sans_valeur():
    texte = (reglages_actifs.DOSSIER_PROJET / ".env.example").read_text(encoding="utf-8")
    for nom in REGLAGES:
        assert re.search(rf"^{nom}=$", texte, re.MULTILINE)


@pytest.mark.parametrize("reponse", ["non", "", None])
def test_s6_13_sans_oui_la_commande_n_ecrit_rien(grist, monkeypatch, reponse):
    def repondre(question):
        if reponse is None:
            raise EOFError
        return reponse

    monkeypatch.setattr("builtins.input", repondre)
    with pytest.raises(CommandError, match="rien n'a été modifié"):
        call_command("mettre_a_jour_grist", stdout=StringIO())
    assert grist.ecritures == []


def test_s6_14_une_connexion_coupee_donne_une_erreur_claire(settings):
    with socket.create_server(("127.0.0.1", 0)) as serveur:

        def couper():
            connexion, _ = serveur.accept()
            connexion.recv(4096)
            connexion.close()

        threading.Thread(target=couper, daemon=True).start()
        settings.GRIST_URL = f"http://127.0.0.1:{serveur.getsockname()[1]}"
        with pytest.raises(client.ErreurGrist, match="ne répond pas"):
            client.lire_tables()


def test_s6_15_un_titre_change_dans_grist_ne_casse_pas_le_lien(grist):
    lancer_la_commande()
    # Une base créée avant ce réglage : la commande le pose aussi.
    grist.colonnes("Sites")["Nom"]["untieColIdFromLabel"] = False
    assert "Sites : identifiants fixés (Nom)" in lancer_la_commande()

    for table, colonnes in TABLES.items():
        for nom in colonnes:
            grist.modifier_colonne(table, nom, {"label": "Titre de l'équipe"})
    assert "rien à modifier" in lancer_la_commande()
    for table, colonnes in TABLES.items():
        assert set(grist.colonnes(table)) == set(colonnes)
        assert all(c["label"] == "Titre de l'équipe" for c in grist.colonnes(table).values())


@pytest.mark.parametrize("en_conflit", ["Agents.SITE", "referents"])
def test_s6_16_des_majuscules_differentes_arretent_tout_avant_d_ecrire(grist, en_conflit):
    lancer_la_commande()
    if en_conflit == "referents":
        grist.tables["referents"] = grist.tables.pop("Referents")
    else:
        next(c for c in grist.tables["Agents"] if c["id"] == "Site")["id"] = "SITE"
    del grist.tables["Parametres"]
    grist.ecritures.clear()

    with pytest.raises(CommandError, match=re.escape(en_conflit)):
        lancer_la_commande()
    assert grist.ecritures == []
