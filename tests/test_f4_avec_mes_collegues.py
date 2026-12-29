"""Tests du ticket F4 (n° 22) : covoiturage, accompagnement à vélo et accords."""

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
REFUS = "Je ne veux pas être mis en relation"
ACCORD = "J'accepte le traitement de mes données"
SANTE = "N'écrivez rien sur votre santé"

ETAPE_1 = {
    "semaine": dict.fromkeys(JOURS, "Voiture seule") | {"jeudi": "Vélo / trottinette"},
    "carburant": "Diesel",
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
}
SANS_VELO = {"semaine": dict.fromkeys(JOURS, "Voiture seule")}
ETAPE_2 = {
    "heure_arrivee": "08:30",
    "arrivee_souple": False,
    "heure_depart": "17:00",
    "depart_souple": True,
    "contrainte_matin": ["lundi"],
    "contrainte_soir": [],
}


@pytest.fixture(autouse=True)
def etapes_1_et_2_remplies():
    reponses._en_memoire.clear()
    reponses.enregistrer(AGENT, ETAPE_1 | ETAPE_2)
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def ecran(live_server, page):
    page.goto(live_server.url + "/mes-collegues/")
    return page


def groupe(page, nom):
    return page.get_by_role("group", name=nom)


def choisir(page, question, reponse):
    groupe(page, question).get_by_text(reponse, exact=True).click()


def cocher(page, libelle):
    # Le DSFR dessine la case dans son libellé : on clique dessus, comme un agent.
    page.get_by_text(libelle).click()


def voir_mon_bilan(page):
    page.get_by_role("button", name="Voir mon bilan").click()


def verifier_titre(page, titre):
    expect(page.get_by_role("heading", level=1)).to_contain_text(titre)


@pytest.mark.parametrize("role", ["Conduire", "Les deux"])
def test_f4_01_les_places_et_le_detour_sont_demandes_au_conducteur(ecran, role):
    expect(groupe(ecran, "Places disponibles")).to_be_hidden()
    choisir(ecran, "Pour covoiturer", role)
    expect(groupe(ecran, "Places disponibles")).to_be_visible()
    expect(groupe(ecran, "Détour accepté")).to_be_visible()
    cocher(ecran, ACCORD)

    voir_mon_bilan(ecran)
    expect(ecran.get_by_text("Choisissez un nombre de places")).to_be_visible()
    expect(ecran.get_by_text("Choisissez le détour accepté")).to_be_visible()
    expect(groupe(ecran, "Places disponibles").get_by_role("radio", name="1")).to_be_focused()

    choisir(ecran, "Places disponibles", "2")
    choisir(ecran, "Détour accepté", "10 min")
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["role_covoiturage"] == role
    assert (enregistre["places"], enregistre["detour_minutes"]) == (2, 10)


def test_f4_01_un_passager_n_a_ni_places_ni_detour(ecran):
    choisir(ecran, "Pour covoiturer", "Conduire")
    choisir(ecran, "Places disponibles", "3")
    choisir(ecran, "Pour covoiturer", "Être passager")
    expect(groupe(ecran, "Places disponibles")).to_be_hidden()
    expect(groupe(ecran, "Détour accepté")).to_be_hidden()
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["role_covoiturage"] == "Être passager"
    assert enregistre["places"] is enregistre["detour_minutes"] is None


def test_f4_02_l_accompagnement_a_velo_est_propose_avec_un_jour_a_velo(ecran):
    choisir(ecran, "Pour covoiturer", "Être passager")
    cocher(ecran, VELO)
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mon bilan")
    assert reponses.lire(AGENT)["accompagnement_velo"] is True


def test_f4_02_sans_jour_a_velo_la_question_n_est_pas_posee(ecran):
    reponses.enregistrer(AGENT, SANS_VELO)
    ecran.reload()
    verifier_titre(ecran, "Avec mes collègues")
    expect(ecran.get_by_text(VELO)).to_have_count(0)


def test_f4_02_retirer_le_velo_de_sa_semaine_retire_le_volontariat(client):
    client.post("/mes-collegues/", ENVOI_VALIDE | {"accompagnement_velo": "on"})
    assert reponses.lire(AGENT)["accompagnement_velo"] is True
    etape_1 = {**ETAPE_1, **SANS_VELO["semaine"]}
    del etape_1["semaine"]
    assert client.post("/mon-trajet/", etape_1).status_code == 302
    assert reponses.lire(AGENT)["accompagnement_velo"] is False


def test_f4_03_sans_accord_sur_les_donnees_le_formulaire_n_est_pas_termine(ecran, live_server):
    choisir(ecran, "Pour covoiturer", "Être passager")
    accord = ecran.get_by_role("checkbox", name=ACCORD)
    expect(accord).not_to_be_checked()
    voir_mon_bilan(ecran)

    expect(ecran.get_by_text("vous devez accepter le traitement")).to_be_visible()
    expect(accord).to_be_focused()
    expect(accord).to_have_accessible_description(re.compile("vous devez accepter"))
    assert ecran.title().startswith("Erreur")
    assert reponses.lire(AGENT) == ETAPE_1 | ETAPE_2, "rien n'est enregistré"
    # Le bilan reste fermé.
    ecran.goto(live_server.url + "/mon-bilan/")
    verifier_titre(ecran, "Mon trajet")


def test_f4_04_l_ecran_annonce_la_mise_en_relation(ecran):
    expect(ecran.get_by_text("Vous y participez, sauf si vous refusez")).to_be_visible()
    for annonce in ["votre administration", "jamais l'adresse de votre domicile", "le prénom et l'adresse e-mail"]:
        expect(ecran.get_by_role("listitem").filter(has_text=annonce).first).to_be_visible()
    expect(ecran.get_by_role("checkbox", name=REFUS)).not_to_be_checked()


@pytest.mark.parametrize("refuse", [False, True])
def test_f4_04_la_participation_ou_le_refus_est_enregistre(ecran, refuse):
    choisir(ecran, "Pour covoiturer", "Être passager")
    if refuse:
        cocher(ecran, REFUS)
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["mise_en_relation"] is not refuse
    assert enregistre["mise_en_relation_le"] == timezone.localdate().isoformat()


def test_f4_05_le_formulaire_est_termine_et_l_accord_est_date(ecran):
    choisir(ecran, "Pour covoiturer", "Être passager")
    ecran.get_by_label("Précisions complémentaires").fill("Je peux partir plus tôt le mardi.")
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)

    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert enregistre["formulaire_termine"] is True
    assert enregistre["accord_donnees"] is True
    assert enregistre["accord_donnees_le"] == timezone.localdate().isoformat()
    assert enregistre["precisions"] == "Je peux partir plus tôt le mardi."
    assert enregistre["heure_arrivee"] == "08:30", "les réponses des autres étapes sont gardées"


ENVOI_VALIDE = {
    "role_covoiturage": "Les deux",
    "places": "2",
    "detour_minutes": "10",
    "accord_donnees": "on",
}


def test_f4_05_la_date_suit_le_choix_et_non_l_envoi(client, monkeypatch):
    def envoyer(jour, **champs):
        monkeypatch.setattr(timezone, "localdate", lambda: date(2026, 1, jour))
        assert client.post("/mes-collegues/", ENVOI_VALIDE | champs).url == "/mon-bilan/"
        enregistre = reponses.lire(AGENT)
        return enregistre["accord_donnees_le"], enregistre["mise_en_relation_le"]

    assert envoyer(5) == ("2026-01-05", "2026-01-05")
    assert envoyer(6, places="3") == ("2026-01-05", "2026-01-05"), "choix confirmés"
    assert envoyer(7, refus_mise_en_relation="on") == ("2026-01-05", "2026-01-07")


@pytest.mark.parametrize(
    "manque, etape", [({"heure_depart": None}, "l'étape 2"), ({"semaine": {}}, "l'étape 1")]
)
def test_f4_06_une_etape_incomplete_empeche_de_terminer(ecran, manque, etape):
    reponses.enregistrer(AGENT, manque)
    ecran.reload()
    choisir(ecran, "Pour covoiturer", "Être passager")
    cocher(ecran, ACCORD)
    voir_mon_bilan(ecran)
    verifier_titre(ecran, "Avec mes collègues")
    message = ecran.locator("#etapes-incompletes")
    expect(message).to_contain_text(f"Il manque des réponses à {etape}")
    expect(message).to_be_focused()
    assert "formulaire_termine" not in reponses.lire(AGENT)


def test_f4_07_etape_precedente_garde_les_reponses(ecran, live_server):
    choisir(ecran, "Pour covoiturer", "Conduire")
    choisir(ecran, "Places disponibles", "3")  # le détour manque
    cocher(ecran, VELO)
    cocher(ecran, REFUS)
    ecran.get_by_label("Précisions complémentaires").fill("Départ de la gare possible.")
    ecran.get_by_role("button", name="Étape précédente").click()
    verifier_titre(ecran, "Mes horaires et mes contraintes")
    assert reponses.lire(AGENT)["formulaire_termine"] is False

    ecran.get_by_role("button", name="Continuer").click()
    verifier_titre(ecran, "Avec mes collègues")
    role = groupe(ecran, "Pour covoiturer")
    expect(role.get_by_role("radio", name="Conduire")).to_be_checked()
    places = groupe(ecran, "Places disponibles")
    expect(places).to_be_visible()
    expect(places.get_by_role("radio", name="3")).to_be_checked()
    expect(groupe(ecran, "Détour accepté").get_by_role("radio", checked=True)).to_have_count(0)
    expect(ecran.get_by_role("checkbox", name=VELO)).to_be_checked()
    expect(ecran.get_by_role("checkbox", name=REFUS)).to_be_checked()
    expect(ecran.get_by_role("checkbox", name=ACCORD)).not_to_be_checked()
    expect(ecran.get_by_label("Précisions complémentaires")).to_have_value(
        "Départ de la gare possible."
    )


def test_f4_07_retirer_son_accord_rouvre_le_formulaire(client):
    client.post("/mes-collegues/", ENVOI_VALIDE)
    assert client.get("/mon-bilan/").status_code == 200
    # Revenir en arrière sans rien changer ne le rouvre pas.
    client.post("/mes-collegues/", ENVOI_VALIDE | {"precedente": ""})
    assert client.get("/mon-bilan/").status_code == 200

    sans_accord = {cle: valeur for cle, valeur in ENVOI_VALIDE.items() if cle != "accord_donnees"}
    client.post("/mes-collegues/", sans_accord | {"precedente": ""})
    assert reponses.lire(AGENT)["accord_donnees"] is False
    assert client.get("/mon-bilan/").url == "/mon-trajet/"


def test_f4_07_un_retrait_compte_meme_si_l_ecran_affiche_une_erreur(ecran, live_server, client):
    client.post("/mes-collegues/", ENVOI_VALIDE)
    ecran.reload()
    cocher(ecran, REFUS)
    cocher(ecran, ACCORD)  # décoche
    voir_mon_bilan(ecran)
    expect(ecran.get_by_text("vous devez accepter le traitement")).to_be_visible()

    # L'agent ferme la page : son accord et sa participation sont bien retirés.
    enregistre = reponses.lire(AGENT)
    assert enregistre["accord_donnees"] is enregistre["mise_en_relation"] is False
    assert enregistre["formulaire_termine"] is False
    assert enregistre["places"] == 2, "les autres réponses ne changent pas"
    ecran.goto(live_server.url + "/mon-bilan/")
    verifier_titre(ecran, "Mon trajet")


def test_f4_07_un_refus_compte_meme_s_il_manque_une_autre_reponse(client):
    client.post("/mes-collegues/", ENVOI_VALIDE)
    page = client.post(
        "/mes-collegues/", ENVOI_VALIDE | {"places": "", "refus_mise_en_relation": "on"}
    )
    assert page.status_code == 200
    enregistre = reponses.lire(AGENT)
    assert enregistre["mise_en_relation"] is False
    assert enregistre["accord_donnees"] is enregistre["formulaire_termine"] is True


@pytest.mark.parametrize("champ", ["role_covoiturage", "places", "detour_minutes"])
def test_f4_08_une_valeur_impossible_est_refusee(client, champ):
    page = client.post("/mes-collegues/", ENVOI_VALIDE | {champ: "99"})
    assert page.status_code == 200
    assert list(page.context["formulaire"].errors) == [champ]
    assert reponses.lire(AGENT) == ETAPE_1 | ETAPE_2


def test_f4_08_des_precisions_trop_longues_sont_refusees(client):
    page = client.post("/mes-collegues/", ENVOI_VALIDE | {"precisions": "a" * 501})
    assert list(page.context["formulaire"].errors) == ["precisions"]


@pytest.mark.parametrize("bouton", [{}, {"precedente": ""}])
def test_f4_08_un_retour_a_la_ligne_compte_pour_un_caractere(client, bouton):
    texte = "ligne\r\n" * 83 + "ab"  # 500 caractères à l'écran, 583 envoyés
    assert client.post("/mes-collegues/", ENVOI_VALIDE | {"precisions": texte} | bouton).url
    assert reponses.lire(AGENT)["precisions"] == "ligne\n" * 83 + "ab"
    assert len(reponses.lire(AGENT)["precisions"]) == 500


def test_f4_09_les_precisions_deconseillent_les_donnees_de_sante(ecran):
    precisions = ecran.get_by_label("Précisions complémentaires")
    expect(precisions).to_have_accessible_description(re.compile(SANTE))


@pytest.mark.accessibilite
@pytest.mark.parametrize("avec_erreurs", [False, True])
def test_f4_10_aucune_erreur_d_accessibilite(ecran, avec_erreurs):
    if avec_erreurs:
        reponses.enregistrer(AGENT, {"heure_depart": None})
        choisir(ecran, "Pour covoiturer", "Conduire")
        voir_mon_bilan(ecran)
        expect(ecran.locator("#etapes-incompletes")).to_be_visible()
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
    groupe(ecran, "Pour covoiturer").get_by_role("radio", name="Conduire").focus()
    ecran.keyboard.press("Space")
    for _ in ["places", "détour"]:
        ecran.keyboard.press("Tab")
        ecran.keyboard.press("Space")
    ecran.keyboard.press("Tab")
    expect(ecran.get_by_role("checkbox", name=VELO)).to_be_focused()
    ecran.keyboard.press("Tab")
    expect(ecran.get_by_role("checkbox", name=REFUS)).to_be_focused()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Tab")
    ecran.keyboard.press("Tab")
    expect(ecran.get_by_role("checkbox", name=ACCORD)).to_be_focused()
    ecran.keyboard.press("Space")
    ecran.keyboard.press("Enter")
    verifier_titre(ecran, "Mon bilan")
    enregistre = reponses.lire(AGENT)
    assert (enregistre["places"], enregistre["detour_minutes"]) == (1, 5)
    assert enregistre["mise_en_relation"] is False


@pytest.mark.parametrize("largeur", [390, 1280])
def test_f4_11_lisible_sur_mobile_et_sur_ordinateur(ecran, largeur):
    ecran.set_viewport_size({"width": largeur, "height": 800})
    choisir(ecran, "Pour covoiturer", "Conduire")
    assert ecran.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )


def test_f4_12_sans_javascript_les_places_restent_visibles_et_le_serveur_verifie(
    live_server, browser
):
    contexte = browser.new_context(java_script_enabled=False)
    page = contexte.new_page()
    page.goto(live_server.url + "/mes-collegues/")
    expect(groupe(page, "Places disponibles")).to_be_visible()
    choisir(page, "Pour covoiturer", "Être passager")
    choisir(page, "Places disponibles", "2")
    cocher(page, ACCORD)
    voir_mon_bilan(page)
    verifier_titre(page, "Mon bilan")
    assert reponses.lire(AGENT)["places"] is None
    contexte.close()
