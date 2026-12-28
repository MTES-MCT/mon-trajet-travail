#!/usr/bin/env python3
"""Hook Claude Code : bloque un `git commit` lancé par Claude si gitleaks trouve un secret.

Déclaré dans .claude/settings.json (PreToolUse, outils Bash et PowerShell). Claude Code
envoie sur l'entrée standard la commande que Claude s'apprête à lancer. Code de sortie 2 =
commande bloquée, et le message d'erreur est renvoyé à Claude. Voir CLAUDE.md, « Sécurité ».

La commande écrite dans settings.json fait un premier tri et cherche Python (`python3` sur
Mac, `python` ou `py` sous Windows). Dans le doute, le contrôle bloque : il ne laisse
jamais passer un commit qu'il n'a pas pu vérifier.
"""
import json
import os
import re
import shutil
import subprocess
import sys


# Un mot de la commande : `mot`, "entre guillemets" ou 'entre apostrophes'.
MOT = r"""(?:"[^"]*"|'[^']*'|[^\s;&|<>()"'])+"""
# git, `git.exe` ou son chemin complet, entre guillemets ou non.
GIT = r"""(?:"[^"\n]*[\\/]|'[^'\n]*[\\/]|[^\s"';&|()]*[\\/])?(?i:git(?:\.exe)?)["']?"""
OPTIONS = rf"(?P<options>(?:\s+(?:-[Cc]\s+{MOT}|--no-pager))*)"
COMMIT = r"\s+commit(?![\w-])"

# Un commit lancé quelque part dans la commande, quelle que soit la façon de l'écrire.
COMMIT_LANCE = re.compile(
    rf"""(?:^|[;&|({{\n]|\s-(?i:c|command)\s+["'])\s*(?:\w+={MOT}\s+|(?:env|command|exec|sudo|time|then|do)\s+)*"""
    rf"{GIT}(?:\s+-\S+(?:\s+{MOT})?)*?{COMMIT}"
)
# Les seules étapes acceptées avant un commit : elles ne créent aucun fichier.
DEPLACEMENT = re.compile(
    rf"(?i:cd|chdir|pushd|sl|Set-Location|Push-Location)(?:\s+-(?i:Path|LiteralPath))?\s+(?P<dossier>{MOT})"
)
LECTURE = re.compile(
    rf"(?:{GIT}{OPTIONS}\s+(?P<action>add|status|diff|log|branch)|gitleaks|head|tail)"
    rf"(?P<reste>(?:[ \t]+(?!2>){MOT})*)(?:[ \t]*2>[ \t]*(?:&1|/dev/null|\$null))?"
)
COMMIT_SIMPLE = re.compile(rf"(?:(?!GIT_)\w+={MOT}\s+)*(?:&\s*)?{GIT}{OPTIONS}{COMMIT}(?:[ \t]+{MOT})*")
SEPARATEUR = re.compile(r"\s*(?:&&|\|\||[;|\n])\s*")


def bloquer(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def aller(depart, cible):
    chemin = os.path.expandvars(os.path.expanduser(cible.replace('"', "").replace("'", "")))
    if os.name == "nt":  # Git Bash écrit /c/Users au lieu de C:/Users.
        chemin = re.sub(r"^/([a-zA-Z])/", r"\1:/", chemin)
    dossier = os.path.join(depart, chemin)
    if not os.path.isdir(dossier):
        bloquer(
            f"Commit bloqué : le contrôle des secrets ne trouve pas le dossier {cible}. "
            "Relancer le commit avec le chemin complet : `git -C <chemin> commit`."
        )
    return dossier


def racine_du_depot(dossier):
    return subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
    ).stdout.strip()


def dossier_du_commit(commande, dossier):
    """Suit la commande étape par étape jusqu'au commit et rend le dossier où il a lieu.

    Le contrôle passe avant la commande : il ne voit pas un fichier qu'elle créerait. Il
    bloque donc dès qu'une étape n'est pas dans la courte liste de celles qu'il comprend."""

    def dossier_vise(etape):
        vise = dossier
        for cible in re.findall(rf"\s-C\s+({MOT})", etape["options"] or ""):
            vise = aller(vise, cible)
        return vise

    position = 0
    while True:
        commit = COMMIT_SIMPLE.match(commande, position)
        if commit:
            if COMMIT_LANCE.search(commande, commit.end()):
                break
            return dossier_vise(commit)
        etape = DEPLACEMENT.match(commande, position)
        if etape:
            dossier = aller(dossier, etape["dossier"])
        else:
            etape = LECTURE.match(commande, position)
            if not etape or re.search(r"\$\(|`", etape[0]):
                break
            if etape["action"] == "add" and re.search(r"\s(?:-\w*f\w*|--force)\b", etape["reste"]):
                break
        suite = SEPARATEUR.match(commande, etape.end())
        if not suite:
            break
        position = suite.end()
    bloquer(
        "Commit bloqué : le contrôle des secrets ne peut pas vérifier cette commande. Créer et "
        "ajouter les fichiers d'abord, puis relancer le commit dans une commande à part. "
        "Avant `git commit`, seuls sont acceptés `cd`, `git add` (sans --force), `git status`, "
        "`git diff`, `git log`, `git branch` et `gitleaks` ; un seul commit par commande."
    )


def examiner(dossier):
    # Si git est réglé pour toujours colorer ses réponses, gitleaks ne sait plus les lire.
    sans_couleur = {
        **os.environ,
        "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "false",
    }

    def gitleaks(*arguments):
        resultat = subprocess.run(
            ["gitleaks", *arguments, "--no-banner", "--redact", "--verbose"],
            cwd=dossier, capture_output=True, encoding="utf-8", errors="replace", env=sans_couleur,
        )
        return resultat.returncode, (resultat.stdout + resultat.stderr).strip()

    # La commande peut enchaîner `git add` et `git commit` : on regarde donc ce qui est
    # déjà indexé, ce qui est modifié sans être indexé, et les nouveaux fichiers non ignorés.
    # Un nom qui finit par « / » est un autre dépôt : son contenu n'entre pas dans le commit.
    controles = [
        ("fichiers indexés", ("git", "--pre-commit", "--staged")),
        ("fichiers modifiés", ("git", "--pre-commit")),
    ]
    nouveaux = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "-z"],
        cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
    ).stdout.split("\0")
    controles += [(f"nouveau fichier {f}", ("dir", f)) for f in nouveaux if f and not f.endswith("/")]

    for quoi, arguments in controles:
        code, sortie = gitleaks(*arguments)
        if code != 0:
            bloquer(
                f"Commit bloqué : gitleaks signale un problème ({quoi}).\n{sortie}\n\n"
                "Ne pas committer. Retirer le secret du fichier et le lire dans une variable "
                "d'environnement (CLAUDE.md, partie « Sécurité »). Si ce secret a déjà été "
                "poussé, dire à la personne de le révoquer aussitôt. Ne pas contourner ce contrôle."
            )


def main():
    # Sous Windows, Python n'utilise pas l'UTF-8 par défaut : sans ces réglages, certains
    # caractères de la commande rendent la lecture ou le message impossibles.
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    try:
        appel = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        commande = appel["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        bloquer("Commit bloqué : le contrôle des secrets n'a pas pu lire la commande.")
    # Une commande coupée sur plusieurs lignes (\ en Bash, ` en PowerShell) se lit d'un bloc.
    commande = re.sub(r"[\\`]\r?\n", " ", commande)
    commande = commande.strip()
    if not re.search(rf"(?i:\bgit\b)[^\n]*{COMMIT}", commande):
        return
    dossier = appel.get("cwd") or "."
    commit_lance = COMMIT_LANCE.search(commande)
    # « git commit » n'est que cité (recherche, texte d'une PR) : rien à examiner hors d'un dépôt.
    if not commit_lance and not racine_du_depot(dossier):
        return

    if shutil.which("gitleaks") is None:
        bloquer(
            "Commit bloqué : gitleaks n'est pas installé sur ce poste, la détection de "
            "secrets ne peut pas tourner. Demander à la personne de l'installer "
            "(macOS : `brew install gitleaks` ; Windows : `gitleaks.exe`, voir README.md), "
            "puis relancer le commit."
        )

    if commit_lance:
        dossier = dossier_du_commit(commande, dossier)
    depot = racine_du_depot(dossier)
    if not depot:
        bloquer("Commit bloqué : le contrôle des secrets ne trouve pas le dépôt git à examiner.")
    examiner(depot)


if __name__ == "__main__":
    main()
