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
# Terminer une fusion après un conflit crée aussi un commit.
COMMIT = r"\s+(?:commit(?![\w-])|(?:merge|rebase|cherry-pick|revert|am)\s+--continue\b)"
COMMIT_LANCE = re.compile(rf"(?<![\w.-])(?i:git(?:\.exe)?)(?:\s+-\S+(?:\s+\S+)?)*?{COMMIT}")

# Les seules étapes acceptées avant un commit : aucune n'apporte de contenu que le contrôle
# n'aurait pas vu.
DEPLACEMENT = re.compile(
    rf"(?i:cd|chdir|pushd|sl|Set-Location|Push-Location)(?:\s+-(?i:Path|LiteralPath))?\s+(?P<dossier>{MOT})"
)
ETAPE_SURE = re.compile(
    rf"(?:{GIT}{OPTIONS}\s+(?P<action>add|status|diff|log|branch|switch|checkout|restore|rm|mv)"
    rf"|gitleaks|head|tail|echo)(?P<reste>(?:[ \t]+(?!2>){MOT})*)(?:[ \t]*2>[ \t]*(?:&1|/dev/null|\$null))?"
    r"|\#[^\n]*"
)
COMMIT_SIMPLE = re.compile(
    rf"(?:(?!GIT_(?:DIR|WORK|INDEX|OBJECT|CONFIG))\w+={MOT}\s+)*(?:&\s*)?{GIT}{OPTIONS}{COMMIT}"
)
# Un ajout de fichiers, ou un commit qui en ajoute (`-a`), en début d'étape.
AJOUT = re.compile(
    rf"(?:^|[;&|\n])[ \t]*(?:&[ \t]*)?{GIT}{OPTIONS}\s+(?:add\b|commit\b[^\n]*\s(?:-\w*a|--all\b))"
)
SEPARATEUR = re.compile(r"\s*(?:&&|\|\||[;|\n])\s*")

# Pour distinguer un commit lancé d'un commit seulement cité dans un texte.
HEREDOC = re.compile(
    r"(\b(?:ba|z|da)?sh\b[^\n]*)?<<-?[ \t]*(['\"]?)(\w+)\2([^\n]*)\n.*?^[ \t]*\3[ \t]*$",
    re.DOTALL | re.MULTILINE,
)
TEXTE = re.compile(
    r"""(?P<lanceur>\b(?i:(?:ba|z|da)?sh|pwsh|powershell|cmd|eval|iex|Invoke-Expression)\b[^;|&\n"']*)?"""
    r"""(?:"(?P<double>(?:\\"(?!\s*(?:[;&|\n]|$))|[^"])*)"|'(?P<simple>[^']*)')|(?:(?<=\s)|^)\#[^\n]*"""
)


def sans_les_textes(commande):
    """La commande sans ses textes (messages, documents, commentaires), qui ne sont pas lancés."""

    def remplacer(trouve):
        texte = trouve["double"] if trouve["double"] is not None else trouve["simple"]
        if texte is None:
            return ""
        # Lancé par un autre programme ou par $(…) : ce texte est une commande.
        if trouve["lanceur"] or (trouve["double"] and re.search(r"\$\(|`", texte)):
            return f"\n{texte}\n"
        if re.search(r"(?:^|[\\/])git(?:\.exe)?$", texte, re.IGNORECASE):
            return "git"
        return texte if re.fullmatch(r"[\w.=-]+", texte) else "texte"

    return TEXTE.sub(remplacer, HEREDOC.sub(lambda t: t[0] if t[1] else t[4] + "\n", commande))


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

    lance = sans_les_textes(commande)
    # `$(cat …)` sert à écrire un message ; tout autre `$(…)` pourrait créer un fichier.
    verifiable = len(COMMIT_LANCE.findall(lance)) == 1 and not re.search(r"\$\((?!\s*cat\b)", lance)
    position = 0
    while verifiable:
        commit = COMMIT_SIMPLE.match(commande, position)
        if commit:
            for cible in re.findall(rf"\s-C\s+({MOT})", commit["options"]):
                dossier = aller(dossier, cible)
            return dossier
        etape = DEPLACEMENT.match(commande, position)
        if etape:
            dossier = aller(dossier, etape["dossier"])
        else:
            etape = ETAPE_SURE.match(commande, position)
            if not etape:
                break
            reste = re.sub("[\"']", "", etape["reste"] or "")
            if re.search(r"\$\(|`|\s--output", reste):
                break
            if etape["action"] == "add" and re.search(r"\s(?:-\w*f|--f)", reste):
                break
        suite = SEPARATEUR.match(commande, etape.end())
        if not suite:
            break
        position = suite.end()
    bloquer(
        "Commit bloqué : le contrôle des secrets ne peut pas vérifier cette commande. Créer et "
        "ajouter les fichiers d'abord, puis relancer le commit dans une commande à part. "
        "Avant `git commit`, seuls sont acceptés `cd`, `echo`, `git add` (sans --force) et les "
        "commandes git qui lisent ou changent de branche ; un seul commit par commande. "
        "Si la commande ne fait que citer « git commit », écrire ce texte avec l'outil Write."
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

    def fichiers(*arguments):
        noms = subprocess.run(
            ["git", *arguments, "-z"],
            cwd=dossier, capture_output=True, encoding="utf-8", errors="replace",
        ).stdout.split("\0")
        return [nom for nom in noms if nom and not nom.endswith("/")]

    nouveaux = fichiers("ls-files", "--others", "--exclude-standard")
    modifies = fichiers("diff", "--name-only") + fichiers("diff", "--cached", "--name-only")
    for nom in nouveaux + modifies:
        chemin = os.path.join(dossier, nom)
        if os.path.isfile(chemin):
            with open(chemin, "rb") as fichier:
                debut = fichier.read(2)
            if debut in (b"\xff\xfe", b"\xfe\xff"):
                bloquer(
                    f"Commit bloqué : {nom} est enregistré en UTF-16, que gitleaks ne sait pas "
                    "lire (l'ancien PowerShell écrit ainsi). L'enregistrer en UTF-8, puis relancer."
                )

    controles += [(f"nouveau fichier {f}", ("dir", f)) for f in nouveaux]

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
    dossier = appel.get("cwd") or "."
    lance = COMMIT_LANCE.search(sans_les_textes(commande))
    if not lance and not COMMIT_LANCE.search(commande):
        return
    # « git commit » semble seulement cité (recherche, texte d'une PR). Mais une apostrophe ou un
    # guillemet échappé peut tromper cette lecture : si la commande ajoute aussi des fichiers, on
    # la traite comme un vrai commit. Sinon, par prudence, on examine quand même le dossier
    # courant, sans bloquer pour autant hors d'un dépôt.
    if not lance:
        lance = AJOUT.search(commande)
    if not lance and not racine_du_depot(dossier):
        return

    if shutil.which("gitleaks") is None:
        bloquer(
            "Commit bloqué : gitleaks n'est pas installé sur ce poste, la détection de "
            "secrets ne peut pas tourner. Demander à la personne de l'installer "
            "(macOS : `brew install gitleaks` ; Windows : `gitleaks.exe`, voir README.md), "
            "puis relancer le commit."
        )

    depot = racine_du_depot(dossier_du_commit(commande, dossier) if lance else dossier)
    if not depot:
        bloquer("Commit bloqué : le contrôle des secrets ne trouve pas le dépôt git à examiner.")
    examiner(depot)


if __name__ == "__main__":
    main()
