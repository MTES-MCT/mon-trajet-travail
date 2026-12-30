"""Tests du ticket F3 (n° 21) : mes horaires et mes contraintes."""

import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from formulaire import reponses
from formulaire.choix import JOURS
from tests.adresses_fictives import DOMICILE, SITE

AGENT = "A001"
MATIN = "J'ai parfois une contrainte le matin"
SOIR = "J'ai parfois une contrainte le soir"


# L'étape 1 est faite et l'accord déjà donné : ces tests portent sur le reste de l'étape 2.
DEPART = {
    "adresse_depart": DOMICILE,
    "lieu_travail": SITE,
    "semaine": dict.fromkeys(JOURS, "Voiture seule"),
    "carburant": "Diesel",
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
    "accord_donnees": True,
    "accord_donnees_le": "2026-01-05",
}


@pytest.fixture(autouse=True)
def etape_1_remplie():
    reponses._en_memoire.clear()
    reponses.enregistrer(AGENT, DEPART)
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def ecran(live_server, page):
    page.goto(live_server.url + "/mes-horaires/")
    return page


def remplir_horaires(page, arrivee="08:30", depart="17:00"):
    page.get_by_label("J'arrive au travail à").fill(arrivee)
    page.get_by_role("group", name="Mon heure d'arrivée est").get_by_text("Fixe").click()
    page.get_by_label("Je repars du travail à").fill(depart)
    page.get_by_role("group", name="Mon heure de départ est").get_by_text("Souple").click()


def cocher(page, libelle):
    # Le DSFR dessine la case dans son libellé : on clique dessus, comme un agent.
    page.get_by_text(libelle).click()


def jours(page, moment):
    return page.get_by_role("group", name=f"Jours concernés le {moment}")


def terminer(page):
    page.get_by_role("button", name="Voir mon bilan").click()


def verifier_bilan(page):
    expect(page.get_by_role("heading", level=1)).to_contain_text("Bilan de mes trajets domicile-travail actuels")


def test_f3_01_les_heures_et_leur_souplesse_sont_enregistrees(ecran):
    remplir_horaires(ecran)
    terminer(ecran)

    verifier_bilan(ecran)
    enregistre = reponses.lire(AGENT)
    assert enregistre["heure_arrivee"] == "08:30"
    assert enregistre["arrivee_souple"] is False
    assert enregistre["heure_depart"] == "17:00"
    assert enregistre["depart_souple"] is True
    assert enregistre["carburant"] == "Diesel", "les réponses de l'étape 1 sont gardées"


def test_f3_01_les_horaires_sont_obligatoires(ecran):
    terminer(ecran)

    arrivee = ecran.get_by_label("J'arrive au travail à")
    expect(arrivee).to_be_focused()
    expect(arrivee).to_have_accessible_description(re.compile("Indiquez votre heure d'arrivée"))
    expect(ecran.get_by_text("Dites si votre heure d'arrivée est fixe ou souple")).to_be_visible()
    expect(ecran.get_by_text("Indiquez votre heure de départ")).to_be_visible()
    expect(ecran.get_by_text("Dites si votre heure de départ est fixe ou souple")).to_be_visible()
    assert ecran.title().startswith("Erreur")
    assert reponses.lire(AGENT) == DEPART


@pytest.mark.parametrize("depart", ["07:15", "08:30"])
def test_f3_02_le_depart_doit_suivre_l_arrivee(ecran, depart):
    remplir_horaires(ecran, arrivee="08:30", depart=depart)
    terminer(ecran)

    champ = ecran.get_by_label("Je repars du travail à")
    expect(champ).to_have_accessible_description(re.compile("après l'heure d'arrivée"))
    expect(champ).to_be_focused()
    expect(champ).to_have_value(depart)
    assert reponses.lire(AGENT) == DEPART


@pytest.mark.parametrize(
    "moment, contrainte, autre", [("matin", MATIN, "soir"), ("soir", SOIR, "matin")]
)
def test_f3_03_les_jours_d_une_contrainte(ecran, moment, contrainte, autre):
    remplir_horaires(ecran)
    expect(jours(ecran, moment)).to_be_hidden()
    cocher(ecran, contrainte)
    expect(jours(ecran, moment)).to_be_visible()
    expect(jours(ecran, autre)).to_be_hidden()

    # Contrainte cochée sans jour : on le demande.
    terminer(ecran)
    expect(jours(ecran, moment).get_by_text("Choisissez au moins un jour")).to_be_visible()
    lundi = jours(ecran, moment).get_by_role("checkbox", name="Lundi")
    expect(lundi).to_be_focused()
    assert reponses.lire(AGENT) == DEPART

    jours(ecran, moment).get_by_text("Mardi").click()
    jours(ecran, moment).get_by_text("Jeudi").click()
    terminer(ecran)
    verifier_bilan(ecran)
    assert reponses.lire(AGENT)[f"contrainte_{moment}"] == ["mardi", "jeudi"]
    assert reponses.lire(AGENT)[f"contrainte_{autre}"] == []


def test_f3_03_decocher_la_contrainte_retire_ses_jours(ecran):
    remplir_horaires(ecran)
    cocher(ecran, MATIN)
    jours(ecran, "matin").get_by_text("Mardi").click()
    cocher(ecran, MATIN)
    expect(jours(ecran, "matin")).to_be_hidden()
    terminer(ecran)
    verifier_bilan(ecran)
    assert reponses.lire(AGENT)["contrainte_matin"] == []


def test_f3_04_sans_contrainte_on_arrive_au_bilan(ecran):
    remplir_horaires(ecran)
    terminer(ecran)
    verifier_bilan(ecran)
    enregistre = reponses.lire(AGENT)
    assert enregistre["contrainte_matin"] == enregistre["contrainte_soir"] == []
    for cle in ["retour_le_midi", "covoiturage_aller_seulement", "deplacements_professionnels"]:
        assert enregistre[cle] is False


AUTRES_CONTRAINTES = {
    "Je rentre manger chez moi le midi": "retour_le_midi",
    "Covoiturer à l'aller seulement": "covoiturage_aller_seulement",
    "J'ai des déplacements professionnels": "deplacements_professionnels",
}


@pytest.mark.parametrize("coche", AUTRES_CONTRAINTES)
def test_f3_05_les_reponses_sont_retrouvees(ecran, coche):
    adresse = ecran.url
    choisis = {"matin": "lundi", "soir": "mercredi"}
    remplir_horaires(ecran)
    cocher(ecran, MATIN)
    cocher(ecran, SOIR)
    for moment, jour in choisis.items():
        jours(ecran, moment).get_by_text(jour.capitalize()).click()
    cocher(ecran, coche)
    terminer(ecran)
    verifier_bilan(ecran)
    ecran.goto(adresse)

    expect(ecran.get_by_label("J'arrive au travail à")).to_have_value("08:30")
    expect(ecran.get_by_label("Je repars du travail à")).to_have_value("17:00")
    arrivee = ecran.get_by_role("group", name="Mon heure d'arrivée est")
    expect(arrivee.get_by_role("radio", name="Fixe")).to_be_checked()
    depart = ecran.get_by_role("group", name="Mon heure de départ est")
    expect(depart.get_by_role("radio", name="Souple")).to_be_checked()
    expect(ecran.get_by_role("checkbox", name=MATIN)).to_be_checked()
    expect(ecran.get_by_role("checkbox", name=SOIR)).to_be_checked()
    for moment, choisi in choisis.items():
        for jour in JOURS:
            case = jours(ecran, moment).get_by_role("checkbox", name=jour.capitalize())
            expect(case).to_be_checked(checked=jour == choisi)
    for libelle, cle in AUTRES_CONTRAINTES.items():
        expect(ecran.get_by_role("checkbox", name=libelle)).to_be_checked(checked=libelle == coche)
        assert reponses.lire(AGENT)[cle] is (libelle == coche)


def revenir_a_l_etape_1_puis_a_l_etape_2(page):
    adresse = page.url
    page.get_by_role("button", name="Étape précédente").click()
    expect(page.get_by_role("heading", level=1)).to_contain_text("Mon trajet")
    page.goto(adresse)


def test_f3_10_etape_precedente_garde_les_reponses_sans_valider(ecran):
    # Cas signalé en recette : des horaires déjà enregistrés, puis des contraintes ajoutées.
    adresse = ecran.url
    remplir_horaires(ecran)
    terminer(ecran)
    verifier_bilan(ecran)
    ecran.goto(adresse)
    for moment, contrainte in [("matin", MATIN), ("soir", SOIR)]:
        cocher(ecran, contrainte)
        jours(ecran, moment).get_by_text("Mardi").click()

    revenir_a_l_etape_1_puis_a_l_etape_2(ecran)
    for moment, contrainte in [("matin", MATIN), ("soir", SOIR)]:
        expect(ecran.get_by_role("checkbox", name=contrainte)).to_be_checked()
        mardi = jours(ecran, moment).get_by_role("checkbox", name="Mardi")
        expect(mardi).to_be_checked()
        expect(mardi).to_be_visible()
    expect(ecran.get_by_label("J'arrive au travail à")).to_have_value("08:30")


def test_f3_10_etape_precedente_n_exige_pas_un_ecran_complet(ecran):
    ecran.get_by_label("J'arrive au travail à").fill("09:15")
    ecran.get_by_role("group", name="Mon heure de départ est").get_by_text("Souple").click()
    cocher(ecran, "Je rentre manger chez moi le midi")

    revenir_a_l_etape_1_puis_a_l_etape_2(ecran)
    expect(ecran.get_by_label("J'arrive au travail à")).to_have_value("09:15")
    expect(ecran.get_by_label("Je repars du travail à")).to_have_value("")
    depart = ecran.get_by_role("group", name="Mon heure de départ est")
    expect(depart.get_by_role("radio", name="Souple")).to_be_checked()
    arrivee = ecran.get_by_role("group", name="Mon heure d'arrivée est")
    expect(arrivee.get_by_role("radio", name="Fixe")).not_to_be_checked()
    expect(ecran.get_by_role("checkbox", name="Je rentre manger")).to_be_checked()
    # « Voir mon bilan » exige toujours les réponses manquantes.
    terminer(ecran)
    expect(ecran.get_by_text("Indiquez votre heure de départ")).to_be_visible()


def test_f3_05_le_retour_du_navigateur_montre_les_jours_choisis(ecran):
    remplir_horaires(ecran)
    cocher(ecran, MATIN)
    jours(ecran, "matin").get_by_text("Mardi").click()
    terminer(ecran)
    verifier_bilan(ecran)
    ecran.go_back()
    expect(jours(ecran, "matin").get_by_role("checkbox", name="Mardi")).to_be_checked()
    expect(jours(ecran, "matin")).to_be_visible()


@pytest.mark.accessibilite
@pytest.mark.parametrize("avec_erreurs", [False, True])
def test_f3_06_aucune_erreur_d_accessibilite(ecran, avec_erreurs):
    cocher(ecran, MATIN)
    cocher(ecran, SOIR)
    if avec_erreurs:
        terminer(ecran)
        expect(ecran.get_by_text("Choisissez au moins un jour").first).to_be_visible()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


@pytest.mark.accessibilite
def test_f3_06_les_choix_se_font_au_clavier(ecran):
    remplir_horaires(ecran)
    ecran.get_by_role("group", name="Mon heure de départ est").get_by_role(
        "radio", name="Souple"
    ).focus()
    ecran.keyboard.press("ArrowUp")  # départ fixe
    ecran.keyboard.press("Tab")
    expect(ecran.get_by_role("checkbox", name=MATIN)).to_be_focused()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Tab")
    expect(jours(ecran, "matin").get_by_role("checkbox", name="Lundi")).to_be_focused()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Enter")
    verifier_bilan(ecran)
    assert reponses.lire(AGENT)["depart_souple"] is False
    assert reponses.lire(AGENT)["contrainte_matin"] == ["lundi"]


@pytest.mark.parametrize("largeur", [390, 1280])
def test_f3_07_lisible_sur_mobile_et_sur_ordinateur(ecran, largeur):
    ecran.set_viewport_size({"width": largeur, "height": 800})
    cocher(ecran, MATIN)
    assert ecran.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )


ENVOI_VALIDE = {
    "heure_arrivee": "08:30",
    "arrivee": "Fixe",
    "heure_depart": "17:00",
    "depart": "Souple",
    "matin": "on",
    "contrainte_matin": ["lundi"],
    "soir": "on",
    "contrainte_soir": ["lundi"],
    "accord_donnees": "on",
}


def test_f3_08_l_envoi_de_reference_est_accepte(client):
    assert client.post("/mes-horaires/", ENVOI_VALIDE).status_code == 302


@pytest.mark.parametrize(
    "champ", ["heure_arrivee", "arrivee", "heure_depart", "depart", "contrainte_matin", "contrainte_soir"]
)
def test_f3_08_une_valeur_impossible_est_refusee(client, champ):
    page = client.post("/mes-horaires/", ENVOI_VALIDE | {champ: "25:99"})
    assert page.status_code == 200
    assert list(page.context["formulaire"].errors) == [champ]
    assert reponses.lire(AGENT) == DEPART


def test_f3_08_les_jours_d_une_contrainte_decochee_sont_ignores(client):
    envoi = ENVOI_VALIDE | {"contrainte_matin": ["dimanche"]}
    del envoi["matin"]
    assert client.post("/mes-horaires/", envoi).status_code == 302
    assert reponses.lire(AGENT)["contrainte_matin"] == []


@pytest.mark.parametrize(
    "champ, valeur, cle",
    [
        ("heure_arrivee", "", "heure_arrivee"),
        ("heure_arrivee", "25:99", "heure_arrivee"),
        ("heure_arrivee", "18:00", "heure_depart"),  # le départ n'est plus après l'arrivée
        ("arrivee", "", "arrivee_souple"),
        ("contrainte_matin", [], "contrainte_matin"),
        ("contrainte_matin", ["dimanche"], "contrainte_matin"),
    ],
)
def test_f3_10_une_reponse_retiree_ne_revient_pas(client, champ, valeur, cle):
    client.post("/mes-horaires/", ENVOI_VALIDE)
    avant = reponses.lire(AGENT)
    assert avant[cle] is not None

    retour = client.post("/mes-horaires/", ENVOI_VALIDE | {champ: valeur, "precedente": ""})
    assert retour.url == "/mon-trajet/"
    apres = reponses.lire(AGENT)
    assert apres[cle] is None
    if valeur == "18:00":
        avant["heure_arrivee"] = "18:00"
    assert apres == avant | {cle: None, "formulaire_termine": False}, "les autres réponses sont gardées"

    # À l'écran : le champ est vide, mais la contrainte reste cochée.
    initial = client.get("/mes-horaires/").context["formulaire"].initial
    assert not initial.get(cle)
    assert initial["matin"] and initial["soir"]
    if cle == "arrivee_souple":
        assert "arrivee" not in initial


def test_f3_10_une_contrainte_cochee_sans_jour_reste_cochee(ecran):
    cocher(ecran, MATIN)
    revenir_a_l_etape_1_puis_a_l_etape_2(ecran)
    expect(ecran.get_by_role("checkbox", name=MATIN)).to_be_checked()
    expect(jours(ecran, "matin")).to_be_visible()
    expect(ecran.get_by_role("checkbox", name=SOIR)).not_to_be_checked()


def test_f3_09_sans_javascript_les_jours_restent_visibles_et_le_serveur_verifie(
    live_server, browser
):
    contexte = browser.new_context(java_script_enabled=False)
    page = contexte.new_page()
    page.goto(live_server.url + "/mes-horaires/")
    remplir_horaires(page)
    expect(jours(page, "matin")).to_be_visible()
    jours(page, "matin").get_by_text("Mardi").click()  # sans cocher la contrainte
    terminer(page)
    verifier_bilan(page)
    assert reponses.lire(AGENT)["contrainte_matin"] == []
    contexte.close()


CONTRAINTES_DU_COVOITURAGE = [
    MATIN,
    SOIR,
    "Covoiturer à l'aller seulement",
    "J'ai des déplacements professionnels",
]


@pytest.mark.parametrize(
    "mode, demandees",
    [
        ("Voiture seule", True),
        ("Covoiturage", True),
        ("Vélo / trottinette", False),
        ("Transports en commun", False),
        ("Marche", False),
        ("Scooter / moto", False),
    ],
)
def test_f3_11_les_contraintes_dependent_du_mode(ecran, mode, demandees):
    # Un seul jour suffit.
    semaine = dict.fromkeys(JOURS, "Télétravail") | {"mardi": mode}
    reponses.enregistrer(AGENT, {"semaine": semaine})
    ecran.reload()
    for libelle in CONTRAINTES_DU_COVOITURAGE:
        expect(ecran.get_by_role("checkbox", name=libelle)).to_have_count(int(demandees))
    cocher(ecran, "Je rentre manger chez moi le midi")
    remplir_horaires(ecran)
    terminer(ecran)
    verifier_bilan(ecran)
    assert reponses.lire(AGENT)["retour_le_midi"] is True


@pytest.mark.accessibilite
def test_f3_11_l_ecran_court_n_a_pas_d_erreur_d_accessibilite(ecran):
    reponses.enregistrer(AGENT, {"semaine": dict.fromkeys(JOURS, "Marche")})
    ecran.reload()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


def test_f3_11_ne_plus_venir_en_voiture_efface_les_contraintes(client):
    donnees = {
        "contrainte_matin": ["mardi"],
        "contrainte_soir": None,
        "covoiturage_aller_seulement": True,
        "deplacements_professionnels": True,
        "retour_le_midi": True,
    }
    reponses.enregistrer(AGENT, donnees)
    etape_1 = {
        "adresse_depart": DOMICILE["adresse"],
        "lieu_travail": SITE["adresse"],
        "carburant": "Diesel",
        "forfait_mobilites_durables": "Non",
        "abonnement_pris_en_charge": "Non",
    }
    client.post("/mon-trajet/", etape_1 | dict.fromkeys(JOURS, "Voiture seule"))
    assert reponses.lire(AGENT).items() >= donnees.items()

    client.post("/mon-trajet/", etape_1 | dict.fromkeys(JOURS, "Marche"))
    enregistre = reponses.lire(AGENT)
    assert enregistre["contrainte_matin"] == enregistre["contrainte_soir"] == []
    assert enregistre["covoiturage_aller_seulement"] is False
    assert enregistre["deplacements_professionnels"] is False
    assert enregistre["retour_le_midi"] is True
