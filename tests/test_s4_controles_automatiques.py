"""Tests du ticket S4 (n° 7) : contrôles automatiques sur chaque Pull Request."""

import re
from pathlib import Path

import pytest
from axe_playwright_python.sync_playwright import Axe

DOSSIER_PROJET = Path(__file__).resolve().parent.parent
CONTROLES = (DOSSIER_PROJET / ".github/workflows/controles.yml").read_text(encoding="utf-8")


@pytest.mark.accessibilite
def test_s4_03_une_erreur_d_accessibilite_est_detectee(page):
    page.set_content('<html lang="fr"><title>Essai</title><main><img src="x.png"></main></html>')
    resultats = Axe().run(page)
    assert "image-alt" in [erreur["id"] for erreur in resultats.response["violations"]]


@pytest.mark.parametrize(
    "commande",
    [
        "pytest",
        "pytest -m accessibilite",
        'gitleaks git --redact --verbose --log-opts="-m HEAD"',
        "pip-audit --no-deps --disable-pip -r requirements.txt -r requirements-dev.txt",
        "ruff check .",
    ],
)
def test_s4_05_la_ci_lance_les_commandes_du_claude_md(commande):
    consignes = (DOSSIER_PROJET / "CLAUDE.md").read_text(encoding="utf-8")
    assert f"      - run: {commande}\n" in CONTROLES
    assert re.search(rf"`(\.venv/bin/)?{re.escape(commande)}`", consignes)


# Seule exception à « aucun secret » : le contrôle du Grist (ticket n° 10, accord de Baptiste le
# 29/12/2026). Une adresse et deux identifiants, jamais une clé.
SECRETS_PERMIS = {
    "acces_grist.yml": {"GRIST_URL", "GRIST_DOC_ID_TEST", "GRIST_DOC_ID_REEL"},
}


@pytest.mark.parametrize(
    "fichier", sorted((DOSSIER_PROJET / ".github/workflows").glob("*.y*ml")), ids=lambda f: f.name
)
def test_s4_06_les_actions_sont_epinglees_et_sans_droit_d_ecriture(fichier):
    flux = fichier.read_text(encoding="utf-8")
    actions = re.findall(r"uses: (\S+)", flux)
    assert all(re.fullmatch(r"actions/[\w-]+@[0-9a-f]{40}", action) for action in actions)
    # Un seul réglage des droits, pour tout le fichier : la lecture.
    assert flux.count("permissions:") == 1
    assert "\npermissions:\n  contents: read\n\n" in flux
    assert "write" not in flux
    # Ce déclencheur donnerait les secrets à une PR venue d'une copie du dépôt.
    assert "pull_request_target" not in flux
    # Ni secret, ni donnée de la PR. Un secret permis se donne en réglage, jamais dans une commande.
    for nom in SECRETS_PERMIS.get(fichier.name, ()):
        flux = re.sub(rf"(?m)^( +[A-Z_]+: )\$\{{\{{ secrets\.{nom} \}}\}}$", r"\1permis", flux)
    assert "${{" not in flux
    assert not re.search(r"\bsecrets(\.[A-Z]|\[)", flux)
