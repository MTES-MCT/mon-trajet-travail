"""Tests du ticket F2 (n° 20) : ma semaine habituelle et mon carburant."""

import os
import re
import subprocess
import sys

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from formulaire import reponses
from formulaire.choix import JOURS
from tests.adresses_fictives import DOMICILE, SITE, faux_service  # noqa: F401
from tests.test_s2_squelette import DOSSIER_PROJET

AGENT = "A001"
FORFAIT = "Je perçois le forfait mobilités durables"
ABONNEMENT = "Mon abonnement de transports en commun"


@pytest.fixture(autouse=True)
def memoire_vide(faux_service):  # noqa: F811
    reponses._en_memoire.clear()
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def ecran(live_server, page):
    page.goto(live_server.url + "/mon-trajet/")
    return page


def remplir(page, modes, forfait="Non", abonnement="Je n'ai pas d'abonnement"):
    page.get_by_label("Mon adresse de départ").fill(DOMICILE["adresse"])
    for jour, mode in zip(JOURS, modes, strict=True):
        page.get_by_label(jour.capitalize()).select_option(mode)
    # Le DSFR dessine le bouton radio dans son libellé : on clique dessus, comme un agent.
    page.get_by_role("group", name=FORFAIT).get_by_text(forfait, exact=True).click()
    page.get_by_role("group", name=ABONNEMENT).get_by_text(abonnement, exact=True).click()


def continuer(page):
    page.get_by_role("button", name="Continuer").click()


SEMAINE_MIXTE = ["Voiture seule", "Voiture seule", "Télétravail", "Covoiturage", "Marche"]
SEMAINE_SANS_VOITURE = ["Transports en commun", "Marche", "Télétravail", "Vélo / trottinette", "Marche"]


def test_f2_01_les_cinq_jours_sont_enregistres(ecran):
    remplir(ecran, SEMAINE_MIXTE)
    ecran.get_by_label("Mon carburant").select_option("Diesel")
    continuer(ecran)

    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    enregistre = reponses.lire(AGENT)
    assert enregistre["semaine"] == dict(zip(JOURS, SEMAINE_MIXTE))
    assert enregistre["carburant"] == "Diesel"


def test_f2_01_un_jour_oublie_affiche_une_erreur_liee_au_champ(ecran):
    ecran.get_by_label("Mon adresse de départ").fill(DOMICILE["adresse"])
    continuer(ecran)

    lundi = ecran.get_by_label("Lundi")
    expect(lundi).to_have_accessible_description(re.compile("Choisissez un mode pour lundi"))
    expect(lundi).to_be_focused()
    assert ecran.title().startswith("Erreur")
    assert reponses.lire(AGENT) == {}


@pytest.mark.parametrize("mode", ["Voiture seule", "Covoiturage", "Scooter / moto"])
def test_f2_02_le_carburant_apparait_avec_la_voiture_le_covoiturage_ou_la_moto(ecran, mode):
    carburant = ecran.get_by_label("Mon carburant")
    expect(carburant).to_be_hidden()
    remplir(ecran, SEMAINE_SANS_VOITURE)
    expect(carburant).to_be_hidden()

    ecran.get_by_label("Vendredi").select_option(mode)
    expect(carburant).to_be_visible()
    continuer(ecran)
    expect(carburant).to_have_accessible_description(re.compile("Choisissez votre carburant"))
    assert reponses.lire(AGENT) == {}

    # Revenir à une semaine sans voiture, covoiturage, scooter ni moto retire la question et sa réponse.
    carburant.select_option("Essence")
    ecran.get_by_label("Vendredi").select_option("Marche")
    expect(carburant).to_be_hidden()
    continuer(ecran)
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["carburant"] is None


def test_f2_03_une_semaine_sans_jour_sur_site_est_expliquee(ecran):
    ecran.get_by_label("Mon adresse de départ").fill(DOMICILE["adresse"])
    for jour in JOURS[:4]:
        ecran.get_by_label(jour.capitalize()).select_option("Télétravail")
    ecran.get_by_label("Vendredi").select_option("Pas de déplacement")
    continuer(ecran)

    semaine = ecran.get_by_role("group", name="Ma semaine habituelle")
    expect(semaine).to_have_accessible_name(re.compile("aucun trajet ne peut être calculé"))
    expect(ecran.get_by_text("aucun trajet ne peut être calculé")).to_be_visible()
    # Le curseur revient sur la semaine, même si d'autres questions sont en erreur.
    expect(ecran.get_by_label("Lundi")).to_be_focused()
    assert reponses.lire(AGENT) == {}


def test_f2_04_les_choix_precedents_sont_retrouves(ecran):
    remplir(ecran, SEMAINE_MIXTE, forfait="Non", abonnement="Oui")
    ecran.get_by_label("Mon carburant").select_option("Hybride")
    continuer(ecran)
    ecran.get_by_role("button", name="Étape précédente").click()

    for jour, mode in zip(JOURS, SEMAINE_MIXTE):
        expect(ecran.get_by_label(jour.capitalize())).to_have_value(mode)
    expect(ecran.get_by_label("Mon carburant")).to_have_value("Hybride")
    forfait = ecran.get_by_role("group", name=FORFAIT)
    expect(forfait.get_by_role("radio")).to_have_count(2)  # oui ou non
    expect(forfait.get_by_role("radio", name="Non")).to_be_checked()
    abonnement = ecran.get_by_role("group", name=ABONNEMENT)
    expect(abonnement.get_by_role("radio", name="Oui")).to_be_checked()


@pytest.mark.accessibilite
@pytest.mark.parametrize("avec_erreurs", [False, True])
def test_f2_05_aucune_erreur_d_accessibilite(ecran, avec_erreurs):
    ecran.get_by_label("Lundi").select_option("Scooter / moto")  # le carburant est affiché
    if avec_erreurs:
        continuer(ecran)
        expect(ecran.locator(".fr-select-group--error").first).to_be_visible()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


@pytest.mark.accessibilite
def test_f2_05_tout_se_remplit_au_clavier(ecran):
    ecran.get_by_label("Mon adresse de départ").fill(DOMICILE["adresse"])
    ecran.get_by_label("Lundi").focus()
    for jour in JOURS:
        expect(ecran.get_by_label(jour.capitalize())).to_be_focused()
        ecran.keyboard.type("Scooter / moto")
        ecran.keyboard.press("Tab")
    expect(ecran.get_by_label("Mon carburant")).to_be_focused()
    ecran.keyboard.type("Diesel")
    ecran.keyboard.press("Tab")
    ecran.keyboard.press("Space")  # forfait : premier choix
    ecran.keyboard.press("Tab")
    ecran.keyboard.press("Space")  # abonnement : premier choix
    ecran.keyboard.press("Tab")
    ecran.keyboard.press("Enter")
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["semaine"] == dict.fromkeys(JOURS, "Scooter / moto")
    assert reponses.lire(AGENT)["carburant"] == "Diesel"


def test_f2_06_les_deux_questions_sont_enregistrees_et_obligatoires(ecran):
    for jour in JOURS:
        ecran.get_by_label(jour.capitalize()).select_option("Transports en commun")
    continuer(ecran)
    for question, message in [(FORFAIT, "Dites si vous percevez"), (ABONNEMENT, "Dites si votre")]:
        groupe = ecran.get_by_role("group", name=question)
        expect(groupe.get_by_text(message)).to_be_visible()
    assert reponses.lire(AGENT) == {}

    remplir(ecran, ["Transports en commun"] * 5, forfait="Oui", abonnement="Non")
    continuer(ecran)
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["forfait_mobilites_durables"] == "Oui"
    assert reponses.lire(AGENT)["abonnement_pris_en_charge"] == "Non"


@pytest.mark.parametrize("largeur", [390, 1280])
def test_f2_07_lisible_sur_mobile_et_sur_ordinateur(ecran, largeur):
    ecran.set_viewport_size({"width": largeur, "height": 800})
    assert ecran.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )


ECRANS = [
    "/mon-trajet/",
    "/suggestions-adresses/",
    "/mes-horaires/",
    "/mon-bilan/",
    "/mes-alternatives/",
    "/methode-et-sources/",
]


@pytest.mark.parametrize("adresse", ECRANS)
def test_f2_08_en_ligne_l_ecran_de_demonstration_n_existe_pas(client, settings, adresse):
    settings.AGENT_FICTIF = None
    assert client.get(adresse).status_code == 404
    assert client.post(adresse).status_code == 404


@pytest.mark.parametrize("debug, attendu", [("", "None"), ("1", "A001")])
def test_f2_08_l_agent_fictif_n_existe_qu_en_developpement(debug, attendu):
    code = "from django.conf import settings; print(settings.AGENT_FICTIF)"
    environnement = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings",
        "DJANGO_DEBUG": debug,
    }
    resultat = subprocess.run(
        [sys.executable, "-c", code],
        cwd=DOSSIER_PROJET,
        env=environnement,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert resultat.stdout.strip() == attendu, resultat.stderr


ENVOI_VALIDE = dict.fromkeys(JOURS, "Voiture seule") | {
    "adresse_depart": DOMICILE["adresse"],
    "lieu_travail": SITE["adresse"],
    "carburant": "Diesel",
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
}


def test_f2_09_l_envoi_de_reference_est_accepte(client):
    assert client.post("/mon-trajet/", ENVOI_VALIDE).status_code == 302


@pytest.mark.parametrize("champ", ENVOI_VALIDE)
def test_f2_09_un_choix_hors_liste_est_refuse(client, champ):
    page = client.post("/mon-trajet/", ENVOI_VALIDE | {champ: "Trottinette volante"})
    assert page.status_code == 200
    assert list(page.context["formulaire"].errors) == [champ]
    assert reponses.lire(AGENT) == {}


def test_f2_10_sans_javascript_le_carburant_reste_visible_et_le_serveur_verifie(
    live_server, browser
):
    contexte = browser.new_context(java_script_enabled=False)
    page = contexte.new_page()
    page.goto(live_server.url + "/mon-trajet/")
    expect(page.get_by_label("Mon carburant")).to_be_visible()
    remplir(page, SEMAINE_SANS_VOITURE)
    page.get_by_label("Mon carburant").select_option("Diesel")
    continuer(page)
    expect(page.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["carburant"] is None
    contexte.close()
