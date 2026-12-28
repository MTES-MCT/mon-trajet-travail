"""Tests du ticket S2 : squelette de l'application.

Chaque test porte l'identifiant de sa ligne dans docs/tests-fonctionnels.md.
"""

import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from axe_playwright_python.sync_playwright import Axe

DOSSIER_PROJET = Path(__file__).resolve().parent.parent
PHRASE = "Le service qui aide les agents publics à changer leur façon de venir au travail."


def lancer_commande_django(*arguments, cle_secrete, **reglages):
    """Lance une commande de manage.py dans un processus séparé, avec les réglages normaux."""
    environnement = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings",
        "DJANGO_SECRET_KEY": cle_secrete,
        **reglages,
    }
    return subprocess.run(
        [sys.executable, "manage.py", *arguments],
        cwd=DOSSIER_PROJET,
        env=environnement,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_s2_01_l_application_demarre_sans_erreur():
    resultat = lancer_commande_django("check", cle_secrete=os.environ["DJANGO_SECRET_KEY"])
    assert resultat.returncode == 0, resultat.stderr
    assert "no issues" in resultat.stdout


def test_s2_02_la_page_d_accueil_affiche_les_elements_dsfr_sans_site_exterieur(live_server, page):
    adresses_appelees = []
    page.on("request", lambda requete: adresses_appelees.append(requete.url))

    page.goto(live_server.url + "/")

    assert page.title() == "Mon Trajet Travail"
    assert page.locator("header.fr-header").is_visible()
    assert page.locator(".fr-header__service-title").inner_text() == "Mon Trajet Travail"
    assert page.get_by_role("heading", level=1).inner_text() == "Mon Trajet Travail"
    assert page.get_by_text(PHRASE).is_visible()
    assert page.locator("footer.fr-footer").is_visible()

    # La feuille de style du DSFR est bien chargée : la marque Marianne est mise en forme.
    assert page.locator("header .fr-logo").evaluate("e => getComputedStyle(e).fontWeight") == "700"

    serveur = urlsplit(live_server.url).netloc
    exterieures = [
        url
        for url in adresses_appelees
        if urlsplit(url).scheme in ("http", "https") and urlsplit(url).netloc != serveur
    ]
    assert exterieures == []


@pytest.mark.parametrize("largeur", [390, 1280])
def test_s2_03_la_page_est_lisible_sur_mobile_et_sur_ordinateur(live_server, page, largeur):
    page.set_viewport_size({"width": largeur, "height": 800})
    page.goto(live_server.url + "/")

    assert page.get_by_role("heading", level=1).is_visible()
    assert page.get_by_text(PHRASE).is_visible()
    defilement_horizontal = page.evaluate(
        "document.documentElement.scrollWidth > document.documentElement.clientWidth"
    )
    assert not defilement_horizontal


@pytest.mark.accessibilite
def test_s2_04_aucune_erreur_d_accessibilite_et_lien_d_evitement(live_server, page):
    page.goto(live_server.url + "/")

    resultats = Axe().run(page)
    assert resultats.violations_count == 0, resultats.generate_report()

    page.keyboard.press("Tab")
    lien = page.evaluate("document.activeElement.textContent.trim()")
    assert lien == "Contenu"
    page.keyboard.press("Enter")
    assert page.evaluate("location.hash") == "#content"


def test_s2_05_sans_cle_secrete_l_application_refuse_de_demarrer():
    resultat = lancer_commande_django("check", cle_secrete="")
    assert resultat.returncode != 0
    assert "DJANGO_SECRET_KEY" in resultat.stderr


def test_s2_06_la_page_s_affiche_avec_les_reglages_normaux_sans_base_de_donnees():
    # Les autres tests ajoutent une base temporaire (config/reglages_tests.py). Celui-ci
    # s'en passe, comme en vrai : une page qui lirait une base y échouerait.
    code = (
        "from django.conf import settings; from django.test import Client; "
        "moteur = settings.DATABASES['default']['ENGINE']; "
        "assert moteur == 'django.db.backends.dummy', moteur; "
        "reponse = Client(SERVER_NAME='localhost').get('/'); "
        "assert reponse.status_code == 200, reponse.status_code; "
        "assert 'Mon Trajet Travail' in reponse.content.decode()"
    )
    resultat = lancer_commande_django(
        "shell",
        "-c",
        code,
        cle_secrete=os.environ["DJANGO_SECRET_KEY"],
        DJANGO_DEBUG="",
        DJANGO_ALLOWED_HOSTS="localhost",
    )
    assert resultat.returncode == 0, resultat.stderr
