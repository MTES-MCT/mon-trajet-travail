"""Tests du ticket n° 5 : contrôle des secrets avant chaque commit.

Les commits sont faits par git dans un dépôt temporaire, avec le contrôle du projet
(.githooks/pre-commit). gitleaks doit être installé (voir README.md).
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
[CONTROLE_CLAUDE] = GROUPE["hooks"]


def lancer_git(dossier, *arguments, **environnement):
    # Sans les variables GIT_* : pytest peut lui-même être lancé par git.
    propre = {nom: valeur for nom, valeur in os.environ.items() if not nom.startswith("GIT_")}
    identite = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    return subprocess.run(
        ["git", *identite, "-c", "commit.gpgsign=false", *arguments],
        cwd=dossier,
        env={**propre, "GIT_EDITOR": "true", **environnement},
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )


def nombre_de_commits(dossier):
    return int(lancer_git(dossier, "rev-list", "--count", "HEAD").stdout)


def faux_secret():
    """Une clé d'apparence réelle, tirée au hasard : rien n'est écrit dans le dépôt."""
    alphabet = string.ascii_letters + string.digits
    return "ghp_" + "".join(secrets.choice(alphabet) for _ in range(36))


@pytest.fixture
def depot(tmp_path):
    """Un dépôt git temporaire, avec le contrôle activé et un premier commit."""
    shutil.copytree(DOSSIER_PROJET / ".githooks", tmp_path / ".githooks")
    (tmp_path / "suivi.txt").write_text("bonjour\n", encoding="utf-8")
    for commande in (
        ["init", "-b", "main"],
        ["config", "core.hooksPath", ".githooks"],
        ["add", "."],
        ["commit", "-m", "Premier commit"],
    ):
        resultat = lancer_git(tmp_path, *commande)
        assert resultat.returncode == 0, resultat.stderr
    return tmp_path


# --- Le contrôle lancé par git ---


@pytest.mark.parametrize("fichier", ["nouveau.txt", "suivi.txt", "clé d'été.txt"])
def test_t5_01_un_secret_bloque_le_commit(depot, fichier):
    secret = faux_secret()
    (depot / fichier).write_text(f"jeton = '{secret}'\n", encoding="utf-8")
    lancer_git(depot, "add", ".")
    resultat = lancer_git(depot, "commit", "-m", "Essai")
    assert resultat.returncode != 0
    assert "gitleaks signale un problème" in resultat.stderr
    assert secret not in resultat.stdout + resultat.stderr
    assert nombre_de_commits(depot) == 1


@pytest.mark.parametrize("arguments", [["-am", "Essai"], ["-m", "Essai", "suivi.txt"]])
def test_t5_01_un_secret_ajoute_par_la_commande_de_commit_est_bloque(depot, arguments):
    (depot / "suivi.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    assert lancer_git(depot, "commit", *arguments).returncode != 0
    assert nombre_de_commits(depot) == 1


def test_t5_01_un_secret_est_vu_meme_si_git_colore_ses_reponses(depot):
    lancer_git(depot, "config", "color.ui", "always")
    (depot / "suivi.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    assert lancer_git(depot, "commit", "-am", "Essai").returncode != 0


def test_t5_01_un_fichier_utf_16_illisible_pour_gitleaks_bloque_le_commit(depot):
    (depot / "été.txt").write_text("bonjour", encoding="utf-16")
    lancer_git(depot, "add", ".")
    resultat = lancer_git(depot, "commit", "-m", "Essai")
    assert resultat.returncode != 0
    assert "UTF-16" in resultat.stderr


@pytest.mark.parametrize("operation", ["merge", "cherry-pick"])
def test_t5_01_un_secret_ajoute_en_resolvant_un_conflit_est_bloque(depot, operation):
    lancer_git(depot, "switch", "-c", "autre")
    (depot / "suivi.txt").write_text("version A\n", encoding="utf-8")
    lancer_git(depot, "commit", "-am", "A")
    lancer_git(depot, "switch", "main")
    (depot / "suivi.txt").write_text("version B\n", encoding="utf-8")
    lancer_git(depot, "commit", "-am", "B")
    assert lancer_git(depot, operation, "autre").returncode != 0  # conflit
    avant = nombre_de_commits(depot)

    (depot / "suivi.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    lancer_git(depot, "add", ".")
    assert lancer_git(depot, operation, "--continue").returncode != 0
    assert nombre_de_commits(depot) == avant


def test_t5_01_sans_secret_le_commit_passe(depot):
    (depot / "été.txt").write_text("rien à signaler\n", encoding="utf-8")
    # Un secret laissé hors du commit ne le bloque pas.
    (depot / "brouillon.txt").write_text(f"jeton = '{faux_secret()}'\n", encoding="utf-8")
    lancer_git(depot, "add", "été.txt")
    resultat = lancer_git(depot, "commit", "-m", "Essai")
    assert resultat.returncode == 0, resultat.stderr
    assert nombre_de_commits(depot) == 2


@pytest.mark.skipif(sys.platform == "win32", reason="Git Bash ajoute ses propres dossiers au PATH")
@pytest.mark.skipif(
    any(Path(d, "gitleaks").exists() for d in ("/usr/bin", "/bin")), reason="gitleaks toujours visible"
)
def test_t5_02_sans_gitleaks_le_commit_est_bloque(depot):
    # Le contrôle complète le PATH : on retire cette ligne, pour cacher aussi celui de Homebrew.
    controle = depot / ".githooks/pre-commit"
    lignes = controle.read_text(encoding="utf-8").splitlines(keepends=True)
    controle.write_text("".join(l for l in lignes if not l.startswith("PATH=")), encoding="utf-8")
    resultat = lancer_git(depot, "commit", "--allow-empty", "-m", "Essai", PATH="/usr/bin:/bin")
    assert resultat.returncode != 0
    assert "gitleaks n'est pas installé" in resultat.stderr


def test_t5_02_le_controle_est_executable_et_garde_ses_fins_de_ligne():
    # Sans le droit d'exécution, git l'ignore sur Mac ; avec des fins de ligne Windows, il échoue.
    fiche = lancer_git(DOSSIER_PROJET, "ls-files", "--stage", ".githooks/pre-commit").stdout
    assert fiche.startswith("100755")
    for script in (".githooks/pre-commit", ".claude/hooks/verifier_pre_commit.sh"):
        assert "eol: lf" in lancer_git(DOSSIER_PROJET, "check-attr", "eol", "--", script).stdout


# --- La vérification faite par Claude Code avant la commande ---


# Le texte que Claude joint à sa commande : il ne doit pas compter.
DESCRIPTION = 'Vérifier le "pre-commit" git avant un git commit'


def interpreteur():
    if sys.platform != "win32":
        return "/bin/sh"
    # Le `bash` du PATH peut être celui de WSL : on prend celui de Git for Windows.
    dossier_git = subprocess.run(["git", "--exec-path"], capture_output=True, text=True, check=True)
    return str(Path(dossier_git.stdout.strip()).parents[2] / "bin" / "bash.exe")


def lancer_verification(commande, dossier, dossier_projet=DOSSIER_PROJET, description=DESCRIPTION):
    """Lance la commande de .claude/settings.json comme le fait Claude Code."""
    entree = {"command": commande, "description": description}
    appel = {"cwd": str(dossier), "tool_name": "Bash", "tool_input": entree}
    return subprocess.run(
        [interpreteur(), "-c", CONTROLE_CLAUDE["command"]],
        input=json.dumps(appel, ensure_ascii=False).encode("utf-8"),
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(dossier_projet)},
        capture_output=True,
        timeout=60,
    )


def test_t5_03_controle_non_active_les_commits_de_claude_sont_bloques(depot):
    assert lancer_verification("git commit -m 'Où ? “Ici”'", depot).returncode == 0
    lancer_git(depot, "config", "--unset", "core.hooksPath")
    resultat = lancer_verification("git commit -m Essai", depot)
    assert resultat.returncode == 2
    assert "git config core.hooksPath .githooks" in resultat.stderr.decode("utf-8")
    assert lancer_verification("ls", depot).returncode == 0


def test_t5_03_controle_absent_de_la_branche_les_commits_de_claude_sont_bloques(depot):
    shutil.rmtree(depot / ".githooks")
    assert lancer_verification("git commit -m Essai", depot).returncode == 2
    assert lancer_verification("ls", depot).returncode == 0


def test_t5_03_script_de_verification_absent_seuls_les_commits_sont_bloques(depot, tmp_path_factory):
    vide = tmp_path_factory.mktemp("vide")
    # Tout code différent de 0 bloque, grâce à `onFailure` (test T5-06).
    assert lancer_verification("git commit -m Essai", depot, dossier_projet=vide).returncode != 0
    assert lancer_verification("ls", depot, dossier_projet=vide, description="Lister").returncode == 0


@pytest.mark.parametrize(
    "commande",
    [
        "git commit --no-verify -m Essai",
        "git add . && git commit -m Essai --no-verify",
        "git commit -n -m Essai",
        "git commit -q -anm Essai",
        'git commit -m "Essai" -n',
        'git commit -m "a & b ; c" --no-verify',
        'git -C "mon dossier" commit --no-verify -m Essai',
        "git -c core.hooksPath=/dev/null commit -m Essai",
        "git config core.hooksPath ailleurs && git commit -m Essai",
    ],
)
def test_t5_07_claude_ne_peut_pas_sauter_le_controle(depot, commande):
    assert lancer_verification(commande, depot).returncode == 2


@pytest.mark.parametrize(
    "commande",
    [
        "git add -A && git commit -q -F - <<'FIN'\nCorriger ; voir #5\nFIN\ngit log --oneline -n 1",
        "git commit --amend --no-edit",
        "git commit -mCorrection",
        "git log --grep=commit -n 5",
        "git log --oneline .githooks/pre-commit -n 5",
        "grep -rn 'git commit' .",
        "gh pr create --body 'Relancer git commit'",
    ],
)
def test_t5_08_les_commandes_courantes_de_claude_ne_sont_pas_bloquees(depot, commande):
    resultat = lancer_verification(commande, depot)
    assert resultat.returncode == 0, resultat.stderr.decode("utf-8")


@pytest.mark.parametrize(
    "commande",
    ["git status", "git log --oneline -5", "cat .githooks/pre-commit", "git config core.hooksPath .githooks"],
)
def test_t5_08_controle_non_active_les_autres_commandes_passent(depot, commande):
    lancer_git(depot, "config", "--unset", "core.hooksPath")
    assert lancer_verification(commande, depot).returncode == 0


def test_t5_07_les_scripts_n_executent_rien_dans_leurs_messages():
    # Entre guillemets, sh exécute ce qui est entre accents graves.
    for script in (".githooks/pre-commit", ".claude/hooks/verifier_pre_commit.sh"):
        lignes = (DOSSIER_PROJET / script).read_text(encoding="utf-8").splitlines()
        assert not [ligne for ligne in lignes if "`" in ligne and not ligne.startswith("#")]


def test_t5_06_la_verification_couvre_bash_et_powershell_et_bloque_en_cas_d_echec():
    assert set(GROUPE["matcher"].split("|")) >= {"Bash", "PowerShell"}
    assert CONTROLE_CLAUDE["onFailure"] == "block"
