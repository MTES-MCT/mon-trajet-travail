"""Tests du ticket F1 (n° 19) : mon adresse de départ et mon lieu de travail."""

import json
import logging
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

import pytest
from axe_playwright_python.sync_playwright import Axe
from django.test import Client
from playwright.sync_api import expect

from base_grist import client as base
from base_grist.mise_a_jour import mettre_a_jour
from base_grist.structure import TABLES
from formulaire import adresses, reponses
from formulaire.choix import JOURS
from tests.adresses_fictives import ANNEXE, DOMICILE, LOIN, RUE, SITE, faux_service  # noqa: F401

AGENT = "A001"
DEPART = "Mon adresse de départ"
TRAVAIL = "Mon lieu de travail"
PANNE = "Le service d'adresses ne répond pas. Votre saisie est conservée"

SEMAINE = dict.fromkeys(JOURS, "Marche") | {
    "forfait_mobilites_durables": "Non",
    "abonnement_pris_en_charge": "Non",
}
ENVOI = SEMAINE | {"adresse_depart": DOMICILE["adresse"], "lieu_travail": SITE["adresse"]}


@pytest.fixture(autouse=True)
def memoire_vide():
    reponses._en_memoire.clear()
    yield
    reponses._en_memoire.clear()


@pytest.fixture
def ecran(live_server, page, faux_service):  # noqa: F811
    page.goto(live_server.url + "/mon-trajet/")
    return page


@pytest.fixture
def en_panne(monkeypatch):
    def chercher(texte):
        raise adresses.ServiceIndisponible

    monkeypatch.setattr(adresses, "chercher", chercher)


def remplir_la_suite(page):
    for jour in JOURS:
        page.get_by_label(jour.capitalize()).select_option("Marche")
    for question in ["Je perçois le forfait", "Mon abonnement"]:
        page.get_by_role("group", name=question).get_by_text("Non", exact=True).click()


def erreurs(page):
    return page.context["formulaire"].errors


# Critère 1 : suggestions, choix, enregistrement.


def test_f1_01_l_adresse_choisie_est_enregistree_avec_ses_coordonnees(ecran):
    expect(ecran.get_by_text("Mon administration : DDFIP")).to_be_visible()
    expect(ecran.get_by_label(TRAVAIL)).to_have_value(SITE["adresse"])
    champ = ecran.get_by_label(DEPART)
    champ.press_sequentially("rue des ex")
    expect(ecran.get_by_role("listbox").get_by_role("option")).to_have_text([DOMICILE["adresse"], RUE["adresse"]])
    ecran.get_by_role("option", name=DOMICILE["adresse"]).click()
    expect(champ).to_have_value(DOMICILE["adresse"])
    expect(ecran.get_by_role("listbox")).to_have_count(0)
    remplir_la_suite(ecran)
    ecran.get_by_role("button", name="Continuer").click()
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    enregistre = reponses.lire(AGENT)
    assert enregistre["adresse_depart"] == DOMICILE
    assert enregistre["lieu_travail"] == SITE


def test_f1_01_la_liste_s_utilise_au_clavier(ecran):
    champ = ecran.get_by_label(DEPART)
    champ.press_sequentially("rue des ex")
    expect(champ).to_have_attribute("aria-expanded", "true")
    expect(ecran.get_by_role("status").first).to_have_text("2 adresses proposées.")
    champ.press("ArrowDown")
    champ.press("ArrowDown")
    active = champ.get_attribute("aria-activedescendant")
    expect(ecran.locator(f"#{active}")).to_have_attribute("aria-selected", "true")
    champ.press("Enter")
    expect(champ).to_have_value(RUE["adresse"])
    expect(champ).to_have_attribute("aria-expanded", "false")
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mon trajet")
    # Échap ferme la liste sans rien changer.
    champ.press("Backspace")
    expect(champ).to_have_attribute("aria-expanded", "true")
    champ.press("Escape")
    expect(champ).to_have_attribute("aria-expanded", "false")
    expect(champ).to_have_value(RUE["adresse"][:-1])
    expect(ecran.get_by_role("status").first).to_be_empty()
    # Flèche bas la rouvre.
    champ.press("ArrowDown")
    expect(champ).to_have_attribute("aria-expanded", "true")


def test_f1_01_echap_annule_la_recherche_en_cours(ecran, faux_service):  # noqa: F811
    champ = ecran.get_by_label(DEPART)
    champ.press_sequentially("rue des ex")
    champ.press("Escape")
    ecran.wait_for_timeout(600)
    expect(champ).to_have_attribute("aria-expanded", "false")
    assert "rue des ex" not in faux_service


def test_f1_01_une_adresse_deja_enregistree_est_reaffichee_sans_nouvel_appel(client, faux_service):  # noqa: F811
    assert client.post("/mon-trajet/", ENVOI).status_code == 302
    faux_service.clear()
    page = client.get("/mon-trajet/").content.decode()
    assert f'value="{DOMICILE["adresse"]}"' in page
    assert client.post("/mon-trajet/", ENVOI).status_code == 302
    assert faux_service == []


# Critère 2 : adresse vide ou non choisie.


@pytest.mark.parametrize(
    "champ, saisie, message",
    [
        ("adresse_depart", "", "Indiquez votre adresse de départ."),
        ("lieu_travail", "", "Indiquez l'adresse de votre lieu de travail."),
        ("adresse_depart", "8 rue des exem", f"La plus proche\xa0: «\xa0{DOMICILE['adresse']}"),
        ("adresse_depart", "nulle part", "Choisissez une adresse dans la liste"),
    ],
)
def test_f1_02_une_adresse_manquante_ou_non_choisie_est_refusee(
    client,
    faux_service,  # noqa: F811
    champ,
    saisie,
    message,
):
    page = client.post("/mon-trajet/", ENVOI | {champ: saisie})
    assert page.status_code == 200
    assert list(erreurs(page)) == [champ]
    assert message in erreurs(page)[champ][0]
    assert reponses.lire(AGENT) == {}


def test_f1_02_l_erreur_est_liee_au_champ_qui_recoit_le_clavier(ecran):
    remplir_la_suite(ecran)
    ecran.get_by_role("button", name="Continuer").click()
    champ = ecran.get_by_label(DEPART)
    expect(champ).to_be_focused()
    expect(champ).to_have_attribute("aria-invalid", "true")
    expect(champ).to_have_accessible_description(re.compile("Indiquez votre adresse de départ"))


def test_f1_02_le_curseur_reste_sur_l_erreur_si_le_script_arrive_tard(ecran):
    en_attente = []
    ecran.route("**/adresses.js", en_attente.append)
    ecran.get_by_role("button", name="Continuer").click()
    champ = ecran.get_by_label(DEPART)
    expect(champ).to_be_focused()
    for route in en_attente:
        route.continue_()
    expect(champ).to_have_attribute("aria-expanded", "false")
    expect(champ).to_be_focused()


def test_f1_02_entree_sans_choix_montre_la_premiere_adresse(ecran):
    remplir_la_suite(ecran)
    champ = ecran.get_by_label(DEPART)
    champ.press_sequentially("rue des ex")
    premiere = ecran.get_by_role("listbox").get_by_role("option").first
    expect(premiere).to_be_visible()
    champ.press("Enter")
    expect(premiere).to_have_attribute("aria-selected", "true")
    expect(champ).to_have_value("rue des ex")
    champ.press("Enter")
    expect(champ).to_have_value(DOMICILE["adresse"])
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mon trajet")


def test_f1_02_la_liste_se_rouvre_apres_une_erreur(ecran):
    remplir_la_suite(ecran)
    champ = ecran.get_by_label(DEPART)
    champ.fill("rue des ex")
    ecran.get_by_role("button", name="Continuer").click()
    erreur = ecran.get_by_text("Choisissez une adresse dans la liste")
    liste = ecran.get_by_role("listbox", name="Adresses proposées")
    expect(liste).to_be_visible()
    # La liste ne cache pas le message.
    cadre = liste.bounding_box()
    assert erreur.bounding_box()["y"] >= cadre["y"] + cadre["height"]
    ecran.get_by_role("listbox").get_by_role("option", name=DOMICILE["adresse"]).click()
    expect(champ).to_have_value(DOMICILE["adresse"])
    ecran.get_by_role("button", name="Continuer").click()
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")


def test_f1_02_les_majuscules_et_les_espaces_ne_comptent_pas(client, faux_service):  # noqa: F811
    saisie = f"  {DOMICILE['adresse'].upper()} "
    assert client.post("/mon-trajet/", ENVOI | {"adresse_depart": saisie}).status_code == 302
    assert reponses.lire(AGENT)["adresse_depart"] == DOMICILE


def test_f1_02_les_coordonnees_envoyees_par_le_navigateur_sont_ignorees(client, faux_service):  # noqa: F811
    client.post("/mon-trajet/", ENVOI | {"latitude": "0", "longitude": "0"})
    assert reponses.lire(AGENT)["adresse_depart"] == DOMICILE


def test_f1_02_sans_javascript_l_adresse_exacte_suffit(live_server, browser, faux_service):  # noqa: F811
    contexte = browser.new_context(java_script_enabled=False)
    page = contexte.new_page()
    page.goto(live_server.url + "/mon-trajet/")
    page.get_by_label(DEPART).fill(DOMICILE["adresse"])
    remplir_la_suite(page)
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    contexte.close()


# Critère 3 : service en panne.


def test_f1_03_en_panne_l_ecran_le_dit_pendant_la_saisie(live_server, page, en_panne):
    page.goto(live_server.url + "/mon-trajet/")
    champ = page.get_by_label(DEPART)
    champ.press_sequentially("8 rue des ex")
    expect(page.get_by_text(PANNE)).to_be_visible()
    expect(champ).to_have_value("8 rue des ex")


def test_f1_03_en_panne_l_envoi_garde_la_saisie(client, en_panne):
    page = client.post("/mon-trajet/", ENVOI)
    assert PANNE in erreurs(page)["adresse_depart"][0]
    assert "lieu_travail" not in erreurs(page), "l'adresse du site est déjà connue"
    assert f'value="{DOMICILE["adresse"]}"' in page.content.decode()


# Critère 4 : le lieu de travail prérempli peut être faux, l'agent le corrige sans limite de distance.


def test_f1_04_le_lieu_de_travail_se_corrige_meme_loin_du_site(ecran):
    champ = ecran.get_by_label(TRAVAIL)
    expect(champ).to_have_value(SITE["adresse"])
    expect(champ).to_have_accessible_description(re.compile("Si vous travaillez ailleurs, corrigez-la"))
    ecran.get_by_label(DEPART).fill(DOMICILE["adresse"])
    remplir_la_suite(ecran)
    champ.fill("lointain")
    ecran.get_by_role("option", name=LOIN["adresse"]).click()
    ecran.get_by_role("button", name="Continuer").click()
    expect(ecran.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert reponses.lire(AGENT)["lieu_travail"] == LOIN


def test_f1_04_un_lieu_de_travail_corrige_doit_etre_dans_la_liste(client, faux_service):  # noqa: F811
    page = client.post("/mon-trajet/", ENVOI | {"lieu_travail": "rue du lointain"})
    assert list(erreurs(page)) == ["lieu_travail"]
    assert LOIN["adresse"] in erreurs(page)["lieu_travail"][0]
    assert reponses.lire(AGENT) == {}


# Critère 5 : le navigateur n'appelle que notre serveur, rien dans les adresses web.


def test_f1_05_aucun_appel_ailleurs_et_aucune_adresse_dans_les_adresses_web(
    live_server,
    page,
    faux_service,  # noqa: F811
):
    appels = []
    page.on("request", lambda requete: appels.append(requete.url))
    page.goto(live_server.url + "/mon-trajet/")
    page.get_by_label(DEPART).press_sequentially("rue des ex")
    page.get_by_role("listbox").get_by_role("option").first.click()
    remplir_la_suite(page)
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_role("heading", level=1)).to_contain_text("Mes horaires")
    assert any(url.endswith("/suggestions-adresses/") for url in appels)
    for url in appels:
        assert url.startswith((live_server.url, "data:")), url
        assert "xemples" not in url and "?" not in url.removeprefix("data:")[:200], url


def test_f1_05_la_recherche_est_refusee_dans_une_adresse_web_ou_sans_jeton(faux_service):  # noqa: F811
    client = Client(enforce_csrf_checks=True)
    assert client.get("/suggestions-adresses/?texte=rue").status_code == 405
    assert client.post("/suggestions-adresses/", {"texte": "rue"}).status_code == 403
    assert faux_service == []


# L'appel au service d'adresses, avec un faux serveur local.


class FauxServeur(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.demandes.append((self.path, dict(self.headers)))
        self.send_response(self.server.code)
        self.send_header("Location", "/ailleurs")
        self.end_headers()
        self.wfile.write(self.server.corps)

    def log_message(self, *args):
        pass


def trouvee(nom, genre="housenumber"):
    return {
        "geometry": {"coordinates": [3.747, 49.553]},
        "properties": {"label": nom, "type": genre},
    }


@pytest.fixture
def serveur(settings):
    serveur = HTTPServer(("127.0.0.1", 0), FauxServeur)
    serveur.demandes, serveur.code = [], 200
    serveur.corps = json.dumps({"features": [trouvee(DOMICILE["adresse"])]}).encode()
    settings.ADRESSES_URL = f"http://127.0.0.1:{serveur.server_port}/search"
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    yield serveur
    serveur.shutdown()
    serveur.server_close()


def test_f1_06_seul_le_texte_tape_part_au_service(serveur):
    assert adresses.chercher("  8 rue  des exemples ") == [DOMICILE]
    ((chemin, entetes),) = serveur.demandes
    assert parse_qs(urlsplit(chemin).query) == {
        "q": ["8 rue des exemples"],
        "index": ["address"],
        "autocomplete": ["1"],
        "limit": ["10"],
    }
    assert set(entetes) == {"Accept-Encoding", "Host", "User-Agent", "Connection"}


def test_f1_06_une_commune_seule_n_est_pas_proposee(serveur):
    features = [trouvee("Laon", "municipality")] + [trouvee(f"{n} Rue") for n in range(8)]
    serveur.corps = json.dumps({"features": features}).encode()
    assert [a["adresse"] for a in adresses.chercher("laon")] == [f"{n} Rue" for n in range(5)]


@pytest.mark.parametrize("texte", ["", "la", "   la ", "!!!!"])
def test_f1_06_un_texte_trop_court_ne_part_pas(serveur, texte):
    assert adresses.chercher(texte) == []
    assert serveur.demandes == []


def test_f1_06_un_texte_illisible_ne_donne_aucune_adresse(serveur):
    serveur.code = 400
    assert adresses.chercher("8 rue") == []


@pytest.mark.parametrize("code, corps", [(500, b""), (429, b""), (302, b""), (200, b"<html>"), (200, b"{}")])
def test_f1_06_une_reponse_anormale_est_une_panne(serveur, code, corps):
    serveur.code, serveur.corps = code, corps
    with pytest.raises(adresses.ServiceIndisponible) as erreur:
        adresses.chercher("8 rue des exemples")
    assert str(erreur.value) == ""
    assert len(serveur.demandes) == 1, "aucune redirection suivie"


def test_f1_06_un_service_injoignable_est_une_panne_sans_trace_de_la_saisie(client, caplog):
    caplog.set_level(logging.DEBUG)
    reponse = client.post("/suggestions-adresses/", {"texte": "8 rue des exemples"})
    assert reponse.status_code == 503
    assert "exemples" not in caplog.text


# Tout l'écran.


@pytest.mark.parametrize("largeur", [390, 1280])
def test_f1_07_aucun_defilement_horizontal_liste_ouverte(ecran, largeur):
    ecran.set_viewport_size({"width": largeur, "height": 800})
    ecran.get_by_label(DEPART).press_sequentially("rue des ex")
    expect(ecran.get_by_role("listbox")).to_be_visible()
    assert ecran.evaluate("document.documentElement.scrollWidth") <= largeur


@pytest.mark.accessibilite
@pytest.mark.parametrize("etat", ["liste", "erreur"])
def test_f1_07_aucune_erreur_d_accessibilite(ecran, etat):
    if etat == "liste":
        ecran.get_by_label(DEPART).press_sequentially("rue des ex")
        expect(ecran.get_by_role("listbox")).to_be_visible()
        ecran.get_by_label(DEPART).press("ArrowDown")
    else:
        ecran.get_by_role("button", name="Continuer").click()
        expect(ecran.get_by_text("Indiquez votre adresse de départ.")).to_be_visible()
    resultats = Axe().run(ecran)
    assert resultats.violations_count == 0, resultats.generate_report()


# Critère 1, dans Grist (faux Grist de conftest.py).


@pytest.fixture
def base_prete(grist, settings, faux_service):  # noqa: F811
    settings.REPONSES_EN_MEMOIRE = False
    mettre_a_jour(TABLES)
    base.ajouter_ligne("Agents", {"Identifiant_ProConnect": AGENT})
    return grist


def test_f1_08_les_adresses_sont_gardees_dans_grist(base_prete, client):
    # Une ligne sans adresse, où Grist met 0 dans les coordonnées : aucune adresse n'est donnée.
    reponses.enregistrer(AGENT, {"carburant": "GPL"})
    assert reponses.lire(AGENT)["adresse_depart"] is None
    page = client.get("/mon-trajet/")
    assert page.context["formulaire"]["adresse_depart"].value() is None
    assert page.context["formulaire"]["lieu_travail"].value() == SITE["adresse"]

    assert client.post("/mon-trajet/", ENVOI | {"lieu_travail": ANNEXE["adresse"]}).status_code == 302
    assert reponses.lire(AGENT)["adresse_depart"] == DOMICILE
    assert reponses.lire(AGENT)["lieu_travail"] == ANNEXE
    formulaire = client.get("/mon-trajet/").context["formulaire"]
    assert formulaire["adresse_depart"].value() == DOMICILE["adresse"]
    assert formulaire["lieu_travail"].value() == ANNEXE["adresse"]

    # Une adresse changée remplace l'ancienne, coordonnées comprises.
    client.post("/mon-trajet/", ENVOI | {"adresse_depart": RUE["adresse"]})
    assert reponses.lire(AGENT)["adresse_depart"] == RUE
    assert len(base_prete.lignes["Reponses"]) == 1


@pytest.mark.parametrize("abimee", [None, 0, "illisible"])
def test_f1_08_une_adresse_aux_coordonnees_abimees_est_redemandee(base_prete, client, abimee):
    client.post("/mon-trajet/", ENVOI)
    ligne = base_prete.lignes["Reponses"][0]["fields"]
    ligne |= {"Latitude_depart": abimee, "Latitude_travail": abimee}
    assert reponses.lire(AGENT)["adresse_depart"] is None
    # Valider de nouveau remet les bonnes coordonnées.
    assert client.post("/mon-trajet/", ENVOI).status_code == 302
    assert reponses.lire(AGENT)["adresse_depart"] == DOMICILE
    assert reponses.lire(AGENT)["lieu_travail"] == SITE
