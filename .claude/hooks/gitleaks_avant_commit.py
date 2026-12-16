#!/usr/bin/env python3
"""Hook Claude Code : bloque un `git commit` lancé par Claude si gitleaks trouve un secret.

Déclaré dans .claude/settings.json (PreToolUse, outil Bash). Claude Code envoie sur
l'entrée standard la commande que Claude s'apprête à lancer. Code de sortie 2 = commande
bloquée, et le message d'erreur est renvoyé à Claude. Voir CLAUDE.md, partie « Sécurité ».
"""
import json
import re
import shutil
import subprocess
import sys


def bloquer(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def main():
    try:
        appel = json.load(sys.stdin)
    except ValueError:
        return
    commande = (appel.get("tool_input") or {}).get("command") or ""
    if not re.search(r"\bgit\b[^|;&\n]*\bcommit\b", commande):
        return

    dossier = appel.get("cwd") or "."
    if shutil.which("gitleaks") is None:
        bloquer(
            "Commit bloqué : gitleaks n'est pas installé sur ce poste, la détection de "
            "secrets ne peut pas tourner. Demander à la personne de l'installer "
            "(macOS : `brew install gitleaks`), puis relancer le commit."
        )

    def gitleaks(*arguments):
        resultat = subprocess.run(
            ["gitleaks", *arguments, "--no-banner", "--redact", "--verbose"],
            cwd=dossier, capture_output=True, text=True,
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
        cwd=dossier, capture_output=True, text=True,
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


if __name__ == "__main__":
    main()
