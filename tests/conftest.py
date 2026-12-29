"""Faux Grist, commun aux tests : le vrai n'est jamais appelé."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import pytest

# Ce que Grist attend, et ce qu'il met dans une cellule vide, selon le type de la colonne.
ATTENDU = {
    "Text": str,
    "Choice": str,
    "ChoiceList": list,
    "Bool": bool,
    "Date": int,
    "Ref": int,
    "Numeric": (int, float),
}
VIDE = {
    "Text": "",
    "Choice": "",
    "ChoiceList": None,
    "Bool": False,
    "Date": None,
    "Ref": 0,
    "Numeric": 0,
}


class FauxGrist:
    """Imite les quelques adresses de l'API utilisées, et refuse ce que Grist refuserait."""

    def __init__(self):
        self.tables = {}
        self.lignes = {}
        self.ecritures = []
        self.redirection = None
        self.ecritures_avant_panne = None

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

    def ajouter_ou_remplacer(self, table, lignes, cle, valeurs):
        colonnes = self.colonnes(table)
        for nom, valeur in (cle | valeurs).items():
            assert nom in colonnes, "colonne inconnue"
            type_ = colonnes[nom]["type"].split(":")[0]
            assert valeur is None or isinstance(valeur, ATTENDU[type_]), f"{nom} : mauvais type"
            assert type_ != "ChoiceList" or valeur is None or valeur[0] == "L", "liste sans L"
        for ligne in lignes:
            if all(ligne["fields"][nom] == valeur for nom, valeur in cle.items()):
                ligne["fields"].update(valeurs)
                return
        vides = {nom: VIDE[c["type"].split(":")[0]] for nom, c in colonnes.items()}
        lignes.append({"id": len(lignes) + 1, "fields": vides | cle | valeurs})

    def repondre(self, methode, chemin, filtre, corps):
        if methode != "GET":
            assert self.ecritures_avant_panne != len(self.ecritures), "panne simulée"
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
        if methode == "PUT":
            for demande in corps["records"]:
                self.ajouter_ou_remplacer(table, lignes, demande["require"], demande["fields"])
            return None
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

        do_GET = do_POST = do_PATCH = do_PUT = traiter

        def log_message(self, *args):
            pass

    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Traitement)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    faux.cle = settings.GRIST_V2_API_KEY
    settings.GRIST_URL = f"http://127.0.0.1:{serveur.server_port}"
    yield faux
    serveur.shutdown()
    serveur.server_close()
