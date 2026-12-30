"""Tests du ticket B3 (n° 30) : écran « Mon bilan »."""

import json
import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from bilan import bilans
from formulaire import reponses
from formulaire.choix import JOURS

AGENT = "A001"
EXEMPLES = json.loads(bilans.FICHIER.read_text(encoding="utf-8"))
EN_VOITURE = dict.fromkeys(JOURS, "Voiture seule")
SANS_VOITURE = dict.fromkeys(JOURS, "Transports en commun")
EN_ATTENTE = {"etat": "en_attente"}


@pytest.fixture(autouse=True)
def formulaire_termine():
    reponses._en_memoire.clear()
    reponses.enregistrer(AGENT, {"semaine": EN_VOITURE, "formulaire_termine": True})
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def donner_bilan(monkeypatch):
    """Remplace le bilan lu par l'écran."""
    return lambda bilan: monkeypatch.setattr(bilans, "lire", lambda agent: bilan)


def ouvrir(page, live_server, adresse="/mon-bilan/"):
    page.goto(live_server.url + adresse)
    # Les espaces insécables deviennent des espaces simples, pour comparer les textes.
    return re.sub(r"\s+", " ", page.locator("main, #content").first.inner_text())


def test_b3_01_un_agent_en_voiture_lit_son_bilan(live_server, page):
    texte = ouvrir(page, live_server)
    # À retirer avec le bandeau, quand le calcul (B2) remplacera l'exemple.
    assert "ces chiffres sont un exemple fictif" in texte
    assert "1 440 € par an dépensés" in texte
    assert "120 € par mois" in texte
    assert "Ma voiture : 118 € par mois" in texte
    for part in ["Diesel : 52 €", "Usure et entretien : 40 €", "Assurance : 26 €"]:
        assert part in texte
    assert "Dont 66 € invisibles à la pompe." in texte
    assert "Mes autres trajets (vélo / trottinette) : 2 € par mois" in texte
    assert "Ces montants sont des estimations" in texte
    assert "18 h de trajet par mois, dont 13 h au volant" in texte
    assert "91 kg de CO₂ par mois" in texte


def test_b3_01_un_agent_toujours_en_voiture_ne_lit_qu_une_duree(live_server, page, donner_bilan):
    exemple = EXEMPLES["avec_voiture"]
    donner_bilan(exemple | {"heures_mois": 13, "cout_mois": 118, "cout_autres_modes": 0})
    texte = ouvrir(page, live_server)
    assert "13 h au volant par mois" in texte
    assert "de trajet par mois" not in texte
    assert "Mes autres trajets" not in texte


def test_b3_01_une_voiture_electrique_ne_passe_pas_a_la_pompe(live_server, page, donner_bilan):
    exemple = EXEMPLES["avec_voiture"]
    donner_bilan(exemple | {"voiture": exemple["voiture"] | {"carburant": "Électrique"}})
    texte = ouvrir(page, live_server)
    assert "Dont 66 € en plus de la recharge." in texte
    assert "pompe" not in texte


def test_b3_01_sans_voiture_l_ecran_ne_parle_ni_de_pompe_ni_de_volant(live_server, page):
    reponses.enregistrer(AGENT, {"semaine": SANS_VOITURE})
    texte = ouvrir(page, live_server)
    assert "516 € par an dépensés" in texte
    assert "43 € par mois" in texte
    assert "20 h de trajet par mois" in texte
    assert "12 kg de CO₂ par mois" in texte
    source = page.content().lower()
    for mot in ["pompe", "volant", "assurance", "carburant", "voiture", "se garer", "parking"]:
        assert mot not in source, mot


def test_b3_02_le_detail_du_calcul_se_deplie(live_server, page):
    ouvrir(page, live_server)
    bouton = page.get_by_role("button", name="Détail du calcul")
    expect(bouton).to_have_attribute("aria-expanded", "false")
    bouton.click()
    detail = page.locator("#detail-calcul")
    expect(detail).to_be_visible()
    for texte in [
        "Voiture seule : 4 jours par semaine, 23 min par trajet",
        "Vélo / trottinette : 1 jour par semaine, 35 min par trajet",
        "520 km en 43 trajets par mois",
        "216 h par an",
        "1 092 kg de CO₂ par an",
        "Le temps pour se garer",
        "Le parking payant",
    ]:
        expect(detail).to_contain_text(texte)
    detail.get_by_role("link", name="Méthode et sources").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Méthode et sources")


def test_b3_02_un_jour_sans_trajet_n_a_pas_de_duree(client):
    reponses.enregistrer(AGENT, {"semaine": SANS_VOITURE})
    page = client.get("/mon-bilan/").content.decode()
    assert "<li>Télétravail : 1 jour par semaine</li>" in page


@pytest.mark.parametrize("largeur", [390, 1280])
@pytest.mark.parametrize("cas", ["avec_voiture", "sans_voiture", "en_attente"])
def test_b3_03_aucun_defilement_horizontal(live_server, page, donner_bilan, largeur, cas):
    donner_bilan(EXEMPLES.get(cas, EN_ATTENTE))
    page.set_viewport_size({"width": largeur, "height": 800})
    ouvrir(page, live_server)
    if cas != "en_attente":
        page.get_by_role("button", name="Détail du calcul").click()
        expect(page.locator("#detail-calcul")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= largeur


@pytest.mark.accessibilite
@pytest.mark.parametrize("cas", ["avec_voiture", "sans_voiture", "en_attente"])
def test_b3_03_aucune_erreur_d_accessibilite(live_server, page, donner_bilan, cas):
    donner_bilan(EXEMPLES.get(cas, EN_ATTENTE))
    ouvrir(page, live_server)
    if cas != "en_attente":
        page.get_by_role("button", name="Détail du calcul").click()
        expect(page.locator("#detail-calcul")).to_be_visible()
    resultats = Axe().run(page)
    assert resultats.violations_count == 0, resultats.generate_report()


@pytest.mark.accessibilite
@pytest.mark.parametrize("adresse", ["/mes-alternatives/", "/methode-et-sources/"])
def test_b3_03_pages_liees_sans_erreur_d_accessibilite(live_server, page, adresse):
    ouvrir(page, live_server, adresse)
    resultats = Axe().run(page)
    assert resultats.violations_count == 0, resultats.generate_report()


def test_b3_04_un_bilan_en_attente_est_explique_sans_montant(live_server, page, donner_bilan):
    donner_bilan(EN_ATTENTE)
    texte = ouvrir(page, live_server)
    assert "Votre bilan n'est pas encore prêt" in texte
    assert "€" not in texte
    assert not re.search(r"\d", texte)


def test_b3_05_chacun_ne_lit_que_son_bilan(client, monkeypatch):
    par_agent = {
        AGENT: EXEMPLES["avec_voiture"],
        "A002": EXEMPLES["avec_voiture"] | {"cout_an": 9999},
    }
    monkeypatch.setattr(bilans, "lire", lambda agent: par_agent[agent])
    for adresse in ["/mon-bilan/", "/mon-bilan/?agent=A002", "/mon-bilan/?id=A002"]:
        page = client.get(adresse)
        assert page.context["bilan"] == par_agent[AGENT]
        assert "9999" not in re.sub(r"\s", "", page.content.decode())
    assert client.get("/mon-bilan/A002/").status_code == 404


def test_b3_06_les_onglets_menent_aux_deux_ecrans(live_server, page):
    page.set_viewport_size({"width": 1280, "height": 800})
    ouvrir(page, live_server)
    menu = page.get_by_role("navigation", name="Menu principal")
    expect(menu.get_by_role("link", name="Mon bilan")).to_have_attribute("aria-current", "page")
    page.get_by_role("link", name="Voir mes alternatives").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Mes alternatives de trajets domicile-travail")
    expect(menu.get_by_role("link", name="Mes alternatives")).to_have_attribute(
        "aria-current", "page"
    )
    menu.get_by_role("link", name="Mon bilan").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bilan de mes trajets domicile-travail actuels")


def test_b3_06_sur_mobile_le_menu_s_ouvre_au_clavier(live_server, page):
    page.set_viewport_size({"width": 390, "height": 800})
    ouvrir(page, live_server)
    page.get_by_role("button", name="Menu", exact=True).press("Enter")
    lien = page.get_by_role("link", name="Mes alternatives", exact=True)
    expect(lien).to_be_visible()
    lien.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Mes alternatives de trajets domicile-travail")


def test_b3_06_sans_formulaire_termine_l_espace_reste_ferme(client):
    reponses.enregistrer(AGENT, {"formulaire_termine": False})
    for adresse in ["/mon-bilan/", "/mes-alternatives/"]:
        assert client.get(adresse).url == "/mon-trajet/"


def test_b3_06_le_formulaire_n_a_pas_d_onglets(client):
    assert "fr-nav" not in client.get("/mon-trajet/").content.decode()


@pytest.mark.parametrize("exemple", EXEMPLES.values(), ids=EXEMPLES)
def test_b3_07_les_exemples_fictifs_sont_coherents(exemple):
    voiture = exemple["voiture"]
    parts = ["cout_carburant", "cout_usure", "cout_assurance"]
    cout_voiture = sum(voiture[part] for part in parts) if voiture else 0
    assert cout_voiture + exemple["cout_autres_modes"] == exemple["cout_mois"]
    assert exemple["cout_an"] == 12 * exemple["cout_mois"]
    assert exemple["heures_an"] == 12 * exemple["heures_mois"]
    assert exemple["co2_an"] == 12 * exemple["co2_mois"]
