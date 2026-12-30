"""Tests du ticket A3 (n° 36) : écran « Mes alternatives »."""

import json
import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from bilan import alternatives, bilans
from formulaire import reponses
from formulaire.choix import JOURS

AGENT = "A001"
EXEMPLES = json.loads(alternatives.FICHIER.read_text(encoding="utf-8"))
GAIN = {
    "jours": 1,
    "gain_an": 0,
    "gain_mois": 0,
    "forfait_an": 0,
    "minutes_en_plus": 0,
    "co2_en_moins": 0,
    "activite_en_plus": 0,
}


@pytest.fixture(autouse=True)
def formulaire_termine():
    reponses._en_memoire.clear()
    semaine = dict.fromkeys(JOURS, "Voiture seule")
    reponses.enregistrer(
        AGENT, {"semaine": semaine, "carburant": "Diesel", "formulaire_termine": True}
    )
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def donner(monkeypatch):
    """Remplace les alternatives lues par l'écran."""
    return lambda valeur: monkeypatch.setattr(alternatives, "lire", lambda agent: valeur)


@pytest.fixture
def ecran(live_server, page):
    page.goto(live_server.url + "/mes-alternatives/")
    return page


def simple(texte):
    """Les espaces insécables deviennent des espaces simples, pour comparer les textes."""
    return re.sub(r"\s+", " ", texte)


def cartes(page):
    return [simple(carte.inner_text()) for carte in page.locator("[data-alternative]").all()]


def page_simple(client):
    return simple(client.get("/mes-alternatives/").content.decode())


def test_a3_01_trois_cartes_dans_l_ordre_fixe_sans_recommandation(ecran):
    expect(ecran.get_by_role("heading", level=2)).to_have_text(
        ["Covoiturage", "Vélo", "Transports en commun", "Comment c'est calculé ?"]
    )
    assert "1 000 € par an dépensés" in simple(ecran.locator("#content").inner_text())
    expect(ecran.get_by_role("heading", level=1)).to_have_text("Mes alternatives de trajets domicile-travail")
    covoiturage, velo, _ = cartes(ecran)
    for texte in [
        "380 € par an d'économies pour vous",
        "Forfait mobilités durables compris : 100 € par an en plus",
        "23 € de moins par mois",
        "5 min de plus par trajet",
        "11 kg de CO₂ de moins par mois",
        "Activité physique inchangée",
        "Les collègues compatibles arriveront bientôt",
    ]:
        assert texte in covoiturage
    assert "1 h 10 d'activité physique de plus par semaine" in velo
    assert "recommand" not in ecran.content().lower()


def test_a3_01_l_ordre_ne_depend_pas_de_l_ordre_enregistre(client, donner):
    modes = [{"mode": mode, "gains": [GAIN]} for mode in reversed(alternatives.ORDRE)]
    donner({"jours_max": 1, "modes": modes})
    contexte = client.get("/mes-alternatives/").context
    assert [mode["nom"] for mode in contexte["modes"]] == alternatives.ORDRE


def test_a3_02_le_curseur_montre_les_gains_enregistres(ecran):
    curseur = ecran.get_by_role("slider", name="Jours d'alternatives par semaine")
    modes = EXEMPLES["trois_modes"]["modes"]
    ecran.evaluate("window.memePage = true")
    curseur.focus()
    for jours in [1, 2, 3, 4]:
        if jours > 1:
            ecran.keyboard.press("ArrowRight")
        expect(curseur).to_have_attribute("aria-valuetext", re.compile(rf"^{jours} jours? par"))
        for carte, mode in zip(cartes(ecran), modes, strict=True):
            montant = abs(mode["gains"][jours - 1]["gain_an"])
            assert f"{montant:,} € par an".replace(",", " ") in carte
            assert carte.count("par semaine") == carte.count("physique de plus") + 1, "un seul bloc"
    # Le changement est annoncé, et la page n'a pas été rechargée.
    annonce = simple(ecran.get_by_role("status").inner_text())
    assert annonce.startswith("4 jours par semaine. Covoiturage : 1 300 € par an d'économies")
    assert ecran.evaluate("window.memePage") is True


def test_a3_02_sans_javascript_tous_les_gains_restent_lisibles(live_server, browser):
    contexte = browser.new_context(java_script_enabled=False)
    page = contexte.new_page()
    page.goto(live_server.url + "/mes-alternatives/")
    expect(page.locator("[data-jours]:visible")).to_have_count(12)
    expect(page.get_by_role("slider")).to_have_count(0)
    contexte.close()


def test_a3_02_avec_un_seul_jour_en_voiture_il_n_y_a_pas_de_curseur(ecran, donner):
    donner({"jours_max": 1, "modes": [{"mode": "Vélo", "gains": [GAIN]}]})
    ecran.reload()
    expect(ecran.get_by_role("slider")).to_have_count(0)
    assert "1 jour par semaine" in cartes(ecran)[0]


def test_a3_03_sans_mode_realiste_un_message_l_explique(ecran, donner):
    donner(EXEMPLES["aucun_mode"])
    ecran.reload()
    texte = simple(ecran.locator("#content").inner_text())
    assert "Pas encore d'alternative adaptée à votre trajet" in texte
    assert "pas à vous" in texte
    assert "un collègue qui fait la même route peut s'inscrire" in texte
    assert "mettez vos réponses à jour" in texte
    expect(ecran.locator("[data-alternative], input[type=range]")).to_have_count(0)
    ecran.get_by_role("link", name="Modifier mes réponses").click()
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mon trajet")


def test_a3_03_sans_jour_en_voiture_l_agent_n_a_rien_a_changer(client):
    reponses.enregistrer(AGENT, {"semaine": dict.fromkeys(JOURS, "Marche")})
    page = page_simple(client)
    assert "vous n'avez rien à changer" in page
    assert "Pas encore d'alternative" not in page


@pytest.mark.parametrize("largeur", [390, 1280])
@pytest.mark.parametrize("cas", EXEMPLES)
def test_a3_04_aucun_defilement_horizontal(ecran, donner, largeur, cas):
    donner(EXEMPLES[cas])
    ecran.set_viewport_size({"width": largeur, "height": 800})
    ecran.reload()
    assert ecran.evaluate("document.documentElement.scrollWidth") <= largeur


@pytest.mark.accessibilite
@pytest.mark.parametrize("cas", EXEMPLES)
def test_a3_04_aucune_erreur_d_accessibilite(ecran, donner, cas):
    donner(EXEMPLES[cas])
    ecran.reload()
    if cas == "trois_modes":
        ecran.get_by_role("button", name="Comment c'est calculé ?").click()
        expect(ecran.locator("#calcul-gains")).to_be_visible()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


def test_a3_05_un_gain_negatif_n_est_pas_une_economie(ecran):
    transports = cartes(ecran)[2]
    assert "140 € par an de dépenses en plus" in transports
    assert "12 € de plus par mois" in transports
    assert "économie" not in transports


def test_a3_05_un_gain_nul_le_dit(client, donner):
    donner({"jours_max": 1, "modes": [{"mode": "Marche", "gains": [GAIN]}]})
    page = page_simple(client)
    for texte in ["Même dépense qu&#x27;aujourd&#x27;hui", "Même durée de trajet", "Même CO₂"]:
        assert texte in page


def test_a3_06_un_bilan_en_attente_ferme_aussi_les_alternatives(client, monkeypatch):
    monkeypatch.setattr(bilans, "lire", lambda agent: {"etat": "en_attente"})
    page = page_simple(client)
    assert "<h1>Mes alternatives de trajets domicile-travail</h1>" in page
    assert "pas encore prêt" in page
    assert "€" not in page


def test_a3_07_les_gains_fictifs_sont_coherents():
    exemple = EXEMPLES["trois_modes"]
    for mode in exemple["modes"]:
        jours = [gain["jours"] for gain in mode["gains"]]
        assert jours == list(range(1, exemple["jours_max"] + 1))
        for gain in mode["gains"]:
            assert gain["gain_an"] == round(gain["gain_mois"] * 12, -1) + gain["forfait_an"]
        # L'agent de l'exemple vient déjà un jour à vélo (100 €) : seul le supplément compte.
        attendu = [0] * 4 if mode["mode"] == "Transports en commun" else [100, 200, 200, 200]
        assert [gain["forfait_an"] for gain in mode["gains"]] == attendu
