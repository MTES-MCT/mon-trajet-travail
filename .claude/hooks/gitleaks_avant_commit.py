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


def bloquer(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def depots_a_examiner(debut, dossier):
    """Les dépôts où le commit peut avoir lieu : le dossier de Claude, puis ceux où la
    commande se déplace avant de committer (`cd dossier && git commit`, `git -C dossier`)."""
    dossiers = [dossier]
    deplacement = r"""(?:(?:^|[\s;&|("'])(?:cd|pushd|Set-Location)|\bgit\b[^|;&\n]*?\s-C)\s+("[^"]*"|'[^']*'|[^\s;&|)]+)"""
    for cible in re.findall(deplacement, debut, re.IGNORECASE):
        chemin = os.path.expandvars(os.path.expanduser(cible.strip("\"'")))
        if os.name == "nt":  # Git Bash écrit /c/Users au lieu de C:/Users.
            chemin = re.sub(r"^/([a-zA-Z])/", r"\1:/", chemin)
        dossier = os.path.join(dossier, chemin)
        if not os.path.isdir(dossier):
            bloquer(
                f"Commit bloqué : le contrôle des secrets ne trouve pas le dossier {cible}. "
                "Relancer le commit seul, avec le chemin complet : `git -C <chemin> commit`."
            )
        dossiers.append(dossier)
    depots = []
    for dossier in dossiers:
        racine = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
        ).stdout.strip()
        if racine and racine not in depots:
            depots.append(racine)
    if not depots:
        bloquer("Commit bloqué : le contrôle des secrets ne trouve pas le dépôt git à examiner.")
    return depots


def examiner(dossier):
    def gitleaks(*arguments):
        resultat = subprocess.run(
            ["gitleaks", *arguments, "--no-banner", "--redact", "--verbose"],
            cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
        )
        return resultat.returncode, (resultat.stdout + resultat.stderr).strip()

    # La commande peut enchaîner `git add` et `git commit` : on regarde donc ce qui est
    # déjà indexé, ce qui est modifié sans être indexé, et les nouveaux fichiers non ignorés.
    controles = [
        ("fichiers indexés", ("git", "--pre-commit", "--staged")),
        ("fichiers modifiés", ("git", "--pre-commit")),
    ]
    nouveaux = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "-z"],
        cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
    ).stdout.split("\0")
    controles += [(f"nouveau fichier {f}", ("dir", f)) for f in nouveaux if f]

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
    commits = list(re.finditer(r"\bgit\b[^|;&\n]*\bcommit\b", commande))
    if not commits:
        return

    if shutil.which("gitleaks") is None:
        bloquer(
            "Commit bloqué : gitleaks n'est pas installé sur ce poste, la détection de "
            "secrets ne peut pas tourner. Demander à la personne de l'installer "
            "(macOS : `brew install gitleaks` ; Windows : `gitleaks.exe`, voir README.md), "
            "puis relancer le commit."
        )

    for depot in depots_a_examiner(commande[: commits[-1].end()], appel.get("cwd") or "."):
        examiner(depot)


if __name__ == "__main__":
    main()
