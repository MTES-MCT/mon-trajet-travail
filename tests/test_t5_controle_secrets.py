"""Tests du ticket n° 5 : contrôle des secrets avant un commit fait par Claude.

Ils lancent la commande écrite dans .claude/settings.json comme le fait Claude Code : dans
`sh` sur Mac, dans Git Bash sous Windows. gitleaks doit être installé (voir README.md).
"""

import json
import os
import secrets
import shutil
import string
import subprocess
import sys
from pathlib import Path

import pytest

DOSSIER_PROJET = Path(__file__).resolve().parent.parent
REGLAGES = json.loads((DOSSIER_PROJET / ".claude/settings.json").read_text(encoding="utf-8"))
[GROUPE] = REGLAGES["hooks"]["PreToolUse"]
[CONTROLE] = GROUPE["hooks"]


def interpreteur():
    if sys.platform != "win32":
        return "/bin/sh"
    # Le `bash` du PATH peut être celui de WSL : on prend celui de Git for Windows.
    dossier_git = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, check=True)
    return str(Path(dossier_git.stdout.strip()).parents[2] / "bin" / "bash.exe")


def lancer_controle(entree, dossier_projet=DOSSIER_PROJET, **environnement):
    return subprocess.run(
        [interpreteur(), "-c", CONTROLE["command"]],
        input=entree.encode("utf-8"),
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(dossier_projet), **environnement},
        capture_output=True,
        timeout=60,
    )


def appel(commande, dossier):
    return json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": commande}, "cwd": str(dossier)},
        ensure_ascii=False,
    )


def faux_secret():
    """Une clé d'apparence réelle, tirée au hasard : rien n'est écrit dans le dépôt."""
    alphabet = string.ascii_letters + string.digits
    return "ghp_" + "".join(secrets.choice(alphabet) for _ in range(36))


@pytest.fixture
def depot(tmp_path):
    """Un dépôt git temporaire, avec un premier commit."""

    def git(*arguments):
        identite = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
        subprocess.run(
            ["git", *identite, "-c", "commit.gpgsign=false", *arguments],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        )

    git("init")
    (tmp_path / "suivi.txt").write_text("bonjour\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Premier commit")
    return tmp_path, git


@pytest.mark.parametrize("etat", ["nouveau", "modifié", "indexé"])
def test_t5_01_un_secret_bloque_le_commit(depot, etat):
    dossier, git = depot
    fichier = dossier / ("nouveau.txt" if etat == "nouveau" else "suivi.txt")
    secret = faux_secret()
    fichier.write_text(f"jeton = '{secret}'\n", encoding="utf-8")
    if etat == "indexé":
        git("add", ".")

    resultat = lancer_controle(appel("git add . && git commit -m 'Essai'", dossier))

    assert resultat.returncode == 2
    assert "gitleaks signale un problème" in resultat.stderr.decode("utf-8")
    assert secret not in resultat.stderr.decode("utf-8")


def test_t5_01_sans_secret_le_commit_passe(depot):
    dossier, _ = depot
    (dossier / "été.txt").write_text("rien à signaler\n", encoding="utf-8")
    resultat = lancer_controle(appel("git add . && git commit -m 'Essai'", dossier))
    assert resultat.returncode == 0, resultat.stderr.decode("utf-8")


@pytest.mark.parametrize("panne", ["script absent", "Python introuvable"])
def test_t5_02_et_03_en_panne_le_controle_bloque_les_commits_seulement(depot, tmp_path_factory, panne):
    dossier, _ = depot
    vide = tmp_path_factory.mktemp("vide")
    if panne == "script absent":
        reglages = {"dossier_projet": vide}
    else:
        # Un PATH qui ne contient que `cat` (Git Bash ajoute lui-même ses outils au sien).
        if sys.platform != "win32":
            (vide / "cat").symlink_to(shutil.which("cat"))
        reglages = {"PATH": str(vide)}

    assert lancer_controle(appel("git commit -m 'Essai'", dossier), **reglages).returncode == 2
    assert lancer_controle(appel("ls", dossier), **reglages).returncode == 0


def test_t5_06_le_controle_surveille_bash_et_powershell_et_bloque_en_cas_d_echec():
    assert set(GROUPE["matcher"].split("|")) >= {"Bash", "PowerShell"}
    assert CONTROLE["onFailure"] == "block"


@pytest.mark.parametrize(
    "commande",
    [
        "git commit -m 'Où ? “Ici”, dit-il'",
        "git `\n  commit -m 'Essai'",
        "git \\\n  commit -m 'Essai'",
        "bash -c \"git commit -m 'Essai'\"",
        "& 'C:\\Program Files\\Git\\cmd\\git.exe' commit -m 'Essai'",
    ],
)
def test_t5_07_le_controle_comprend_les_commandes_inhabituelles(depot, commande):
    dossier, _ = depot
    (dossier / "nouveau.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    # PYTHONIOENCODING imite l'encodage par défaut de Python sous Windows.
    resultat = lancer_controle(appel(commande, dossier), PYTHONIOENCODING="cp1252")
    assert resultat.returncode == 2
    assert "gitleaks signale un problème" in resultat.stderr.decode("utf-8")


@pytest.mark.parametrize(
    "commande",
    ["cd '{0}' && git commit -m 'Essai'", 'git -C "{0}" commit -m Essai', "Set-Location '{0}'; git commit -m a"],
)
def test_t5_08_le_controle_examine_le_dossier_ou_le_commit_a_lieu(depot, tmp_path_factory, commande):
    dossier, _ = depot
    ailleurs = tmp_path_factory.mktemp("ailleurs")
    commande = commande.format(dossier.as_posix())
    assert lancer_controle(appel(commande, ailleurs)).returncode == 0

    (dossier / "nouveau.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    resultat = lancer_controle(appel(commande, ailleurs))
    assert resultat.returncode == 2
    assert "gitleaks signale un problème" in resultat.stderr.decode("utf-8")


def test_t5_08_un_dossier_introuvable_bloque_le_commit(depot):
    dossier, _ = depot
    resultat = lancer_controle(appel("cd $DOSSIER_INCONNU && git commit -m 'Essai'", dossier))
    assert resultat.returncode == 2
    assert "ne trouve pas le dossier" in resultat.stderr.decode("utf-8")


def test_t5_07_une_commande_illisible_est_bloquee():
    resultat = lancer_controle("ceci n'est pas du JSON : git commit")
    assert resultat.returncode == 2
    assert "n'a pas pu lire" in resultat.stderr.decode("utf-8")
