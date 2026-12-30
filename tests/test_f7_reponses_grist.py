"""Tests du ticket F7 (n° 71) : les réponses du formulaire vivent dans Grist.

Un faux Grist tourne sur le poste (conftest.py) : le vrai n'est jamais appelé.
"""

import os
import re
import secrets

import pytest
from axe_playwright_python.sync_playwright import Axe
from django.utils import timezone
from playwright.sync_api import expect

from base_grist import client as base
from base_grist import parametres
from base_grist.mise_a_jour import mettre_a_jour
from base_grist.structure import TABLES
from formulaire import reponses
from formulaire.choix import JOURS
from tests.adresses_fictives import DOMICILE, SITE, faux_service  # noqa: F401
from tests.test_s2_squelette import lancer_commande_django

AGENT = "A001"
ETAPE_1 = dict.fromkeys(JOURS, "Voiture seule") | {
    "jeudi": "Vélo / trottinette",
    "carburant": "Diesel",
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
    "adresse_depart": DOMICILE["adresse"],
    "lieu_travail": SITE["adresse"],
}
ETAPE_2 = {
    "heure_arrivee": "08:30",
    "arrivee": "Fixe",
    "heure_depart": "17:00",
    "depart": "Souple",
    "matin": "on",
    "contrainte_matin": ["mardi", "jeudi"],
    "retour_le_midi": "on",
    "accompagnement_velo": "on",
    "precisions": "Première ligne\r\nDeuxième ligne",
    "accord_donnees": "on",
}


@pytest.fixture
def base_prete(grist, settings, faux_service):  # noqa: F811
    """Le formulaire branché sur le faux Grist, où deux agents ont déjà une ligne."""
    settings.REPONSES_EN_MEMOIRE = False
    mettre_a_jour(TABLES)
    parametres.completer()
    base.ajouter_ligne("Agents", {"Identifiant_ProConnect": "A002"})
    base.ajouter_ligne("Agents", {"Identifiant_ProConnect": AGENT})
    yield grist
    assert reponses._en_memoire == {}, "rien ne reste en mémoire"


@pytest.fixture
def grist_en_panne(settings):
    """L'adresse des tests ne répond pas (config/reglages_tests.py)."""
    settings.REPONSES_EN_MEMOIRE = False


def test_f7_01_toutes_les_reponses_sont_retrouvees(base_prete, client):
    assert client.post("/mon-trajet/", ETAPE_1).status_code == 302
    assert client.post("/mes-horaires/", ETAPE_2).url == "/mon-bilan/"

    assert reponses.lire(AGENT) == {
        "adresse_depart": DOMICILE,
        "lieu_travail": SITE,
        "semaine": {jour: ETAPE_1[jour] for jour in JOURS},
        "carburant": "Diesel",
        "forfait_mobilites_durables": "Non",
        "abonnement_pris_en_charge": "Non",
        "heure_arrivee": "08:30",
        "arrivee_souple": False,
        "heure_depart": "17:00",
        "depart_souple": True,
        "contrainte_matin": ["mardi", "jeudi"],
        "contrainte_soir": [],
        "retour_le_midi": True,
        "covoiturage_aller_seulement": False,
        "deplacements_professionnels": False,
        "accompagnement_velo": True,
        "precisions": "Première ligne\nDeuxième ligne",
        "accord_donnees": True,
        "accord_donnees_le": timezone.localdate().isoformat(),
        "formulaire_termine": True,
    }
    assert client.get("/mon-bilan/").status_code == 200
    etape_1 = client.get("/mon-trajet/").context["formulaire"]
    assert {nom: etape_1[nom].value() for nom in ETAPE_1} == ETAPE_1
    etape_2 = client.get("/mes-horaires/").context["formulaire"]
    assert etape_2["contrainte_matin"].value() == ["mardi", "jeudi"]
    assert etape_2["arrivee"].value() == "Fixe" and etape_2["depart"].value() == "Souple"


def test_f7_02_deux_validations_ne_creent_pas_de_doublon(base_prete, client):
    client.post("/mon-trajet/", ETAPE_1)
    client.post("/mon-trajet/", ETAPE_1 | {"lundi": "Marche", "carburant": "Essence"})

    assert len(base_prete.lignes["Semaine_type"]) == 5
    assert len(base_prete.lignes["Reponses"]) == 1
    enregistre = reponses.lire(AGENT)
    assert enregistre["semaine"]["lundi"] == "Marche"
    assert enregistre["carburant"] == "Essence"


def test_f7_02_les_reponses_d_un_autre_agent_ne_bougent_pas(base_prete, client):
    reponses.enregistrer("A002", {"semaine": dict.fromkeys(JOURS, "Scooter / moto"), "carburant": "GPL"})
    client.post("/mon-trajet/", ETAPE_1)
    assert reponses.lire("A002")["semaine"] == dict.fromkeys(JOURS, "Scooter / moto")
    assert reponses.lire("A002")["carburant"] == "GPL"


def test_f7_03_une_contrainte_sans_jour_reste_cochee(base_prete, client):
    client.post("/mon-trajet/", ETAPE_1)
    client.post("/mes-horaires/", {"matin": "on", "precedente": ""})

    formulaire = client.get("/mes-horaires/").context["formulaire"]
    assert formulaire["matin"].value() is True
    assert formulaire["soir"].value() is False
    assert reponses.lire(AGENT)["contrainte_matin"] is None
    assert reponses.lire(AGENT)["contrainte_soir"] == []


def test_f7_04_une_reponse_effacee_remplace_l_ancienne_et_referme_le_bilan(base_prete, client):
    client.post("/mon-trajet/", ETAPE_1)
    client.post("/mes-horaires/", ETAPE_2)
    client.post("/mes-horaires/", {"accord_donnees": "on", "precedente": ""})

    enregistre = reponses.lire(AGENT)
    for nom in ["heure_arrivee", "arrivee_souple", "precisions"]:
        assert enregistre[nom] is None
    assert enregistre["contrainte_matin"] == []
    assert enregistre["formulaire_termine"] is False
    assert client.get("/mon-bilan/").url == "/mon-trajet/"


def test_f7_05_grist_injoignable_a_l_ouverture_d_un_ecran(grist_en_panne, live_server, page):
    reponse = page.goto(live_server.url + "/mon-trajet/")
    assert reponse.status == 503
    expect(page.get_by_text("Vos réponses ne peuvent pas être affichées")).to_be_visible()
    expect(page.get_by_role("link", name="Réessayer")).to_be_visible()


def test_f7_05_les_reponses_sont_gardees_dans_la_page_et_renvoyees(
    base_prete, live_server, page, settings
):
    adresse = settings.GRIST_URL
    page.goto(live_server.url + "/mon-trajet/")
    page.get_by_label("Mon adresse de départ").fill(DOMICILE["adresse"])
    for jour in JOURS:
        page.get_by_label(jour.capitalize()).select_option("Marche")
    page.get_by_role("group", name="Je perçois le forfait").get_by_text("Oui").click()
    page.get_by_role("group", name="Mon abonnement").get_by_text("Non").click()

    settings.GRIST_URL = "http://127.0.0.1:9"
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_text("Vos réponses ne sont pas enregistrées")).to_be_visible()
    assert page.url.endswith("/mon-trajet/")
    assert page.title().startswith("Erreur")

    settings.GRIST_URL = adresse
    page.get_by_role("button", name="Réessayer").click()
    expect(page.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["semaine"] == dict.fromkeys(JOURS, "Marche")
    assert reponses.lire(AGENT)["forfait_mobilites_durables"] == "Oui"
    assert reponses.lire(AGENT)["adresse_depart"] == DOMICILE


def test_f7_05_toutes_les_valeurs_d_une_reponse_multiple_sont_gardees(grist_en_panne, client):
    page = client.post("/mes-horaires/", ETAPE_2)
    assert page.status_code == 503
    html = page.content.decode()
    gardees = re.findall(r'<input type="hidden" name="contrainte_matin" value="(\w+)"', html)
    assert gardees == ["mardi", "jeudi"]


@pytest.mark.accessibilite
def test_f7_05_les_pages_d_indisponibilite_sont_accessibles(
    base_prete, live_server, page, settings
):
    client_ok = settings.GRIST_URL
    settings.GRIST_URL = "http://127.0.0.1:9"
    page.goto(live_server.url + "/mon-trajet/")
    assert Axe().run(page).violations_count == 0
    settings.GRIST_URL = client_ok
    page.goto(live_server.url + "/mon-trajet/")
    settings.GRIST_URL = "http://127.0.0.1:9"
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_text("Vos réponses ne sont pas enregistrées")).to_be_visible()
    assert Axe().run(page).violations_count == 0


def test_f7_04_un_accord_retire_compte_meme_avec_des_erreurs(base_prete, client):
    client.post("/mon-trajet/", ETAPE_1)
    client.post("/mes-horaires/", ETAPE_2)
    sans_accord = {nom: v for nom, v in ETAPE_2.items() if nom != "accord_donnees"}
    assert client.post("/mes-horaires/", sans_accord).status_code == 200

    enregistre = reponses.lire(AGENT)
    assert enregistre["accord_donnees"] is False
    assert enregistre["formulaire_termine"] is False
    assert enregistre["heure_arrivee"] == "08:30"


@pytest.mark.parametrize("ecritures_reussies", [0, 1, 2])
def test_f7_09_une_panne_en_cours_ne_laisse_pas_termine_un_melange(
    base_prete, client, ecritures_reussies
):
    client.post("/mon-trajet/", ETAPE_1)
    client.post("/mes-horaires/", ETAPE_2)
    avant = reponses.lire(AGENT)
    changee = ETAPE_1 | {"lundi": "Marche", "carburant": "Essence"}

    base_prete.ecritures.clear()
    base_prete.ecritures_avant_panne = ecritures_reussies
    assert client.post("/mon-trajet/", changee).status_code == 503
    assert reponses.lire(AGENT) == avant or not reponses.lire(AGENT)["formulaire_termine"]

    # « Réessayer » répare tout ; « Voir mon bilan » rouvrira le bilan.
    base_prete.ecritures_avant_panne = None
    assert client.post("/mon-trajet/", changee).status_code == 302
    assert reponses.lire(AGENT)["carburant"] == "Essence"
    assert client.post("/mes-horaires/", ETAPE_2).url == "/mon-bilan/"


@pytest.mark.parametrize(
    ("table", "colonne"),
    [("Reponses", "Precisions"), ("Semaine_type", "Jour"), ("Semaine_type", "Mode")],
)
def test_f7_10_une_colonne_absente_de_grist_est_signalee(
    base_prete, client, caplog, table, colonne
):
    client.post("/mon-trajet/", ETAPE_1)
    for ligne in base_prete.lignes[table]:
        del ligne["fields"][colonne]
    assert client.get("/mon-trajet/").status_code == 503
    assert f"table {table} : '{colonne}'" in caplog.text

    # La saisie n'est pas perdue : elle reste dans la page, prête à être renvoyée.
    page = client.post("/mon-trajet/", ETAPE_1)
    assert page.status_code == 503
    assert 'name="lundi" value="Voiture seule"' in page.content.decode()


def test_f7_06_un_agent_inconnu_n_ecrit_rien(base_prete, client, caplog):
    base_prete.lignes["Agents"].clear()
    base_prete.ecritures.clear()
    assert client.post("/mon-trajet/", ETAPE_1).status_code == 503
    assert base_prete.ecritures == []
    assert "table Agents" in caplog.text
    assert AGENT not in caplog.text


@pytest.mark.parametrize(
    ("cle", "attendu"), [("", "True"), (secrets.token_urlsafe(30), "False")], ids=["sans", "avec"]
)
def test_f7_07_la_memoire_ne_sert_que_sans_cle(cle, attendu):
    code = "from django.conf import settings; print(settings.REPONSES_EN_MEMOIRE)"
    resultat = lancer_commande_django(
        "shell", "-v", "0", "-c", code,
        cle_secrete=os.environ["DJANGO_SECRET_KEY"], DJANGO_DEBUG="1", GRIST_V2_API_KEY=cle,
    )  # fmt: skip
    assert resultat.stdout.strip() == attendu, resultat.stderr
