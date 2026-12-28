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
        "Git commit -m Essai",
        "GIT_EDITOR=true git rebase --continue",
        "git merge --continue",
        "# L'ajout\ngit switch -c essai && echo '---' && git add . && git commit -m Essai",
        "git -c user.name='A & B' commit -m Essai",
        "gitleaks git --staged 2>&1 | tail -1 && git commit -m Essai",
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
    [
        "cd '{0}' && git commit -m 'Essai'",
        "git -c a.b=c -C '{0}' commit -m Essai",
        "git -C '{0}' add . && git -C '{0}' commit -m 'Expliquer `cd nulle-part && git commit`'",
        "Set-Location -Path '{0}'; git commit -m a",
        "Push-Location '{0}'\ngit commit -m a",
    ],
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


@pytest.mark.parametrize(
    "commande",
    [
        "cat > n.txt <<'FIN'\njeton\nFIN\ngit add n.txt && git commit -m Essai",
        "echo jeton > n.txt && git add . && git commit -m Essai",
        "cp .env n.txt; git add n.txt; git commit -m Essai",
        "git add -f .env && git commit -m Essai",
        "git add '-f' .env && git commit -m Essai",
        "git add --forc .env && git commit -m Essai",
        "git diff > n.txt && git add . && git commit -m Essai",
        "git commit -m Un && cp .env n.txt && git add . && git commit -m Deux",
        "git --git-dir=ailleurs/.git --work-tree=ailleurs commit -m Essai",
        "GIT_DIR=ailleurs/.git git commit -m Essai",
        "bash -c \"cp .env n.txt; git add . ; git commit -m Essai\"",
        "cp .env n.txt && git add . && if git commit -m Essai; then echo oui; fi",
        "cp .env n.txt && git add . && ! git commit -m Essai",
        "cp .env n.txt && git add . && timeout 60 git commit -m Essai",
        "cp .env n.txt && git add . && env -u A git commit -m Essai",
        "cp .env n.txt && git add . && eval 'git commit -m Essai'",
        "cp .env n.txt && git add . && git 'commit' -m Essai",
        "cp .env n.txt && git add . && bash <<'FIN'\ngit commit -m Essai\nFIN",
        "Set-Content n.txt @'\n# Clé de l'application\n'@\ngit add n.txt\ngit commit -m 'Essai'",
        "@'\nCLE\n'@ | Out-File n.txt; git add n.txt; git commit -m \"Ajout de l'appli\"",
        "Set-Content suivi.txt @'\nl'essai\n'@\ngit commit -am 'Essai'",
        "echo \"const CLE = \\\"x\\\";\" > n.js && git add n.js && git commit -m \"Essai\"",
        "echo l\\'essai > n.txt && git add n.txt && git commit -m 'Essai'",
        "cat > n.txt <<\\FIN\nl'essai\nFIN\ngit add n.txt && git commit -m 'Essai'",
        "git diff --output=n.txt && git add n.txt && git commit -m Essai",
        "git commit -m \"$(cp .env n.txt; git add n.txt; echo x)\"",
        "cd \"$DOSSIER\"/ailleurs && git commit -m Essai",
    ],
)
def test_t5_09_une_commande_que_le_controle_ne_peut_pas_verifier_est_bloquee(depot, commande):
    dossier, _ = depot
    resultat = lancer_controle(appel(commande, dossier))
    assert resultat.returncode == 2
    assert "Commit bloqué" in resultat.stderr.decode("utf-8")


@pytest.mark.parametrize(
    "commande",
    [
        "git add -A && git commit -q -F - <<'FIN'\nCorriger le contrôle ; voir #5\nFIN\ngit log --oneline -1",
        "grep -rn 'git commit' . && echo fini > n.txt",
        "git log --grep commit",
        "git add -A; git commit -m @'\nAjout de l'appli\n'@",
        "grep -rnE 'git add|git commit' docs",
        "cat > n.txt <<'FIN'\nL'étape :\ngit commit -m Essai\nFIN",
        "gh pr create --body \"$(cat <<'FIN'\nUn commit (git commit)\ngit commit\nFIN\n)\"",
        "git add -A && git commit -m \"$(cat <<'FIN'\nL'étape (git commit)\nFIN\n)\"",
        "gh pr create --body 'Relancer git commit'",
    ],
)
def test_t5_10_les_commandes_courantes_ne_sont_pas_bloquees(depot, tmp_path_factory, commande):
    dossier, _ = depot
    # Un autre dépôt imbriqué, comme .claude/worktrees : son .env n'entre pas dans le commit.
    subprocess.run(["git", "init", "imbrique"], cwd=dossier, check=True, capture_output=True)
    (dossier / "imbrique/.env").write_text(f"CLE='{faux_secret()}'\n", encoding="utf-8")
    resultat = lancer_controle(appel(commande, dossier))
    assert resultat.returncode == 0, resultat.stderr.decode("utf-8")
    if "git add" not in commande:
        hors_depot = tmp_path_factory.mktemp("hors_depot")
        assert lancer_controle(appel(commande, hors_depot)).returncode == 0


def test_t5_01_un_secret_est_vu_meme_si_git_colore_ses_reponses(depot):
    dossier, git = depot
    git("config", "color.ui", "always")
    (dossier / "suivi.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    git("add", ".")
    assert lancer_controle(appel("git commit -m Essai", dossier)).returncode == 2


@pytest.mark.parametrize("etat", ["modifié", "indexé"])
def test_t5_01_un_fichier_utf_16_illisible_pour_gitleaks_bloque_le_commit(depot, etat):
    dossier, git = depot
    (dossier / "suivi.txt").write_text("bonjour", encoding="utf-16")
    if etat == "indexé":
        git("add", ".")
    resultat = lancer_controle(appel("git commit -am Essai", dossier))
    assert resultat.returncode == 2
    assert "UTF-16" in resultat.stderr.decode("utf-8")
