"""Tests du ticket F4 (n° 22) : accompagnement à vélo, précisions et accord, fin de l'étape 2."""

import re
from datetime import date

import pytest
from axe_playwright_python.sync_playwright import Axe
from django.utils import timezone
from playwright.sync_api import expect

from formulaire import reponses
from formulaire.choix import JOURS

AGENT = "A001"
VELO = "Je peux accompagner un collègue"
ACCORD = "J'accepte le traitement de mes données"
PRECISIONS = "Précisions complémentaires"

ETAPE_1 = {
    "semaine": dict.fromkeys(JOURS, "Voiture seule") | {"jeudi": "Vélo / trottinette"},
    "carburant": "Diesel",
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
}
SANS_VELO = dict.fromkeys(JOURS, "Voiture seule")
HORAIRES = {
    "heure_arrivee": "08:30",
    "arrivee_souple": False,
    "heure_depart": "17:00",
    "depart_souple": True,
}
DEPART = ETAPE_1 | HORAIRES
ENVOI_VALIDE = {
    "heure_arrivee": "08:30",
    "arrivee": "Fixe",
    "heure_depart": "17:00",
    "depart": "Souple",
    "accord_donnees": "on",
}


@pytest.fixture(autouse=True)
def horaires_remplis():
    reponses._en_memoire.clear()
    reponses.enregistrer(AGENT, DEPART)
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def ecran(live_server, page):
    page.goto(live_server.url + "/mes-horaires/")
    return page


def cocher(page, libelle):
    # Le DSFR dessine la case dans son libellé : on clique dessus, comme un agent.
    page.get_by_text(libelle).click()


def voir_mon_bilan(page):
    page.get_by_role("button", name="Voir mon bilan").click()


def verifier_titre(page, titre):
    expect(page.get_by_role("heading", level=1)).to_contain_text(titre)


def test_f4_01_l_accompagnement_a_velo_est_propose_avec_un_jour_a_velo(ecran):
    cocher(ecran, VELO)
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mon bilan")
    assert reponses.lire(AGENT)["accompagnement_velo"] is True


def test_f4_01_sans_jour_a_velo_la_question_n_est_pas_posee(ecran):
    expect(ecran.get_by_text(VELO)).to_be_visible()
    reponses.enregistrer(AGENT, {"semaine": SANS_VELO})
    ecran.reload()
    verifier_titre(ecran, "Mes horaires et mes contraintes")
    expect(ecran.get_by_text(VELO)).to_have_count(0)


def test_f4_01_retirer_le_velo_de_sa_semaine_retire_le_volontariat(client):
    client.post("/mes-horaires/", ENVOI_VALIDE | {"accompagnement_velo": "on"})
    assert reponses.lire(AGENT)["accompagnement_velo"] is True
    etape_1 = {cle: valeur for cle, valeur in ETAPE_1.items() if cle != "semaine"} | SANS_VELO
    assert client.post("/mon-trajet/", etape_1).status_code == 302
    assert reponses.lire(AGENT)["accompagnement_velo"] is False


def test_f4_02_sans_accord_le_formulaire_n_est_pas_termine(ecran, live_server):
    accord = ecran.get_by_role("checkbox", name=ACCORD)
    expect(accord).not_to_be_checked()
    voir_mon_bilan(ecran)

    expect(ecran.get_by_text("vous devez donner votre accord")).to_be_visible()
    expect(accord).to_be_focused()
    expect(accord).to_have_accessible_description(re.compile("vous devez donner votre accord"))
    assert ecran.title().startswith("Erreur")
    assert reponses.lire(AGENT) == DEPART, "rien n'est enregistré"
    # Le bilan reste fermé.
    ecran.goto(live_server.url + "/mon-bilan/")
    verifier_titre(ecran, "Mon trajet")


def test_f4_03_l_accord_annonce_la_mise_en_relation_et_le_refus_possible(ecran):
    accord = ecran.get_by_role("checkbox", name=ACCORD)
    expect(accord).to_have_accessible_name(re.compile("éventuelle mise en relation"))
    expect(accord).to_have_accessible_description(
        re.compile("refuser la mise en relation à tout moment dans « Mes alternatives »")
    )


def test_f4_04_le_formulaire_est_termine_et_l_accord_est_date(ecran):
    ecran.get_by_label(PRECISIONS).fill("Je peux partir plus tôt le mardi.")
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)

    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["formulaire_termine"] is True
    assert enregistre["accord_donnees"] is True
    assert enregistre["accord_donnees_le"] == timezone.localdate().isoformat()
    assert enregistre["precisions"] == "Je peux partir plus tôt le mardi."
    assert enregistre["semaine"] == ETAPE_1["semaine"], "l'étape 1 est gardée"


def test_f4_04_la_date_suit_le_choix_et_non_l_envoi(client, monkeypatch):
    def envoyer(jour, envoi):
        monkeypatch.setattr(timezone, "localdate", lambda: date(2026, 1, jour))
        client.post("/mes-horaires/", envoi)
        return reponses.lire(AGENT)["accord_donnees_le"]

    sans_accord = {cle: valeur for cle, valeur in ENVOI_VALIDE.items() if cle != "accord_donnees"}
    assert envoyer(4, sans_accord | {"precedente": ""}) is None, "accord pas encore donné"
    assert envoyer(5, ENVOI_VALIDE) == "2026-01-05"
    assert envoyer(6, ENVOI_VALIDE | {"heure_arrivee": "09:00"}) == "2026-01-05", "confirmé"
    assert envoyer(7, sans_accord | {"precedente": ""}) == "2026-01-07", "retiré"
    assert envoyer(8, ENVOI_VALIDE) == "2026-01-08", "donné de nouveau"


def test_f4_05_une_etape_1_incomplete_empeche_de_terminer(ecran):
    reponses.enregistrer(AGENT, {"semaine": {}})
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mes horaires et mes contraintes")
    message = ecran.locator("#etape-1-incomplete")
    expect(message).to_contain_text("Il manque des réponses à l'étape 1")
    expect(message).to_be_focused()
    assert "formulaire_termine" not in reponses.lire(AGENT)


def test_f4_06_etape_precedente_garde_les_reponses(ecran):
    cocher(ecran, VELO)
    cocher(ecran, ACCORD)
    ecran.get_by_label(PRECISIONS).fill("Départ de la gare possible.")
    ecran.get_by_role("button", name="Étape précédente").click()
    verifier_titre(ecran, "Mon trajet")
    assert reponses.lire(AGENT)["formulaire_termine"] is False

    ecran.get_by_role("button", name="Continuer").click()
    verifier_titre(ecran, "Mes horaires et mes contraintes")
    expect(ecran.get_by_role("checkbox", name=VELO)).to_be_checked()
    expect(ecran.get_by_role("checkbox", name=ACCORD)).to_be_checked()
    expect(ecran.get_by_label(PRECISIONS)).to_have_value("Départ de la gare possible.")


def test_f4_06_etape_precedente_sans_rien_changer_laisse_le_bilan_ouvert(client):
    client.post("/mes-horaires/", ENVOI_VALIDE)
    client.post("/mes-horaires/", ENVOI_VALIDE | {"precedente": ""})
    assert client.get("/mon-bilan/").status_code == 200


@pytest.mark.parametrize("bouton", ["Voir mon bilan", "Étape précédente"])
def test_f4_07_un_accord_retire_compte_tout_de_suite(ecran, live_server, client, bouton):
    client.post("/mes-horaires/", ENVOI_VALIDE)
    assert client.get("/mon-bilan/").status_code == 200
    ecran.reload()
    cocher(ecran, ACCORD)  # décoche
    ecran.get_by_role("button", name=bouton).click()
    if bouton == "Voir mon bilan":
        expect(ecran.get_by_text("vous devez donner votre accord")).to_be_visible()
    else:
        verifier_titre(ecran, "Mon trajet")

    enregistre = reponses.lire(AGENT)
    assert enregistre["accord_donnees"] is enregistre["formulaire_termine"] is False
    assert enregistre["heure_arrivee"] == "08:30", "les autres réponses ne changent pas"
    assert client.get("/mon-bilan/").url == "/mon-trajet/"


def test_f4_08_des_precisions_trop_longues_sont_refusees(client):
    page = client.post("/mes-horaires/", ENVOI_VALIDE | {"precisions": "a" * 501})
    assert list(page.context["formulaire"].errors) == ["precisions"]
    assert reponses.lire(AGENT) == DEPART


@pytest.mark.parametrize("bouton", [{}, {"precedente": ""}])
def test_f4_08_un_retour_a_la_ligne_compte_pour_un_caractere(client, bouton):
    texte = "ligne\r\n" * 83 + "ab"  # 500 caractères à l'écran, 583 envoyés
    page = client.post("/mes-horaires/", ENVOI_VALIDE | {"precisions": texte} | bouton)
    assert page.status_code == 302
    assert reponses.lire(AGENT)["precisions"] == "ligne\n" * 83 + "ab"


def test_f4_08_les_precisions_deconseillent_les_donnees_de_sante(ecran):
    expect(ecran.get_by_label(PRECISIONS)).to_have_accessible_description(
        re.compile("N'écrivez rien sur votre santé")
    )


def test_f4_09_les_questions_de_covoiturage_ne_sont_plus_dans_le_formulaire(ecran, client):
    for question in ["Pour covoiturer, je peux", "Places disponibles", "Détour accepté"]:
        expect(ecran.get_by_text(question)).to_have_count(0)
    expect(ecran.get_by_text("Étape 2 sur 2")).to_be_visible()
    assert client.get("/mes-collegues/").status_code == 404


@pytest.mark.accessibilite
@pytest.mark.parametrize("avec_erreurs", [False, True])
def test_f4_10_aucune_erreur_d_accessibilite(ecran, avec_erreurs):
    if avec_erreurs:
        reponses.enregistrer(AGENT, {"semaine": {"jeudi": "Vélo / trottinette"}})
        voir_mon_bilan(ecran)
        expect(ecran.locator("#etape-1-incomplete")).to_be_visible()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


@pytest.mark.accessibilite
def test_f4_10_page_d_attente_du_bilan_sans_erreur_d_accessibilite(live_server, page):
    reponses.enregistrer(AGENT, {"formulaire_termine": True})
    page.goto(live_server.url + "/mon-bilan/")
    verifier_titre(page, "Mon bilan")
    resultats = Axe().run(page)
    assert resultats.violations_count == 0, resultats.generate_report()


@pytest.mark.accessibilite
def test_f4_10_tout_se_remplit_au_clavier(ecran):
    ecran.get_by_role("checkbox", name=VELO).focus()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Tab")
    ecran.keyboard.type("Texte")
    ecran.keyboard.press("Tab")
    expect(ecran.get_by_role("checkbox", name=ACCORD)).to_be_focused()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Enter")
    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["accompagnement_velo"] is True
    assert enregistre["precisions"] == "Texte"
