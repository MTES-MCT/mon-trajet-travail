#!/bin/sh
# Lancé par Claude Code avant une commande qui contient « git » et « commit » (.claude/settings.json).
# La recherche de secrets est faite par git (.githooks/pre-commit). Ce script vérifie seulement
# que ce contrôle est activé sur le poste, et que la commande ne le saute pas.
# Code de sortie 2 = commande bloquée ; le message est renvoyé à Claude.

appel=$(cat)

bloquer() {
    echo "Commit bloqué : $1" >&2
    exit 2
}

# La commande seule, sans la description que Claude y joint. Dans le doute, tout l'appel.
commande=$(printf '%s' "$appel" | sed -En 's/.*"command" *: *"(([^"\\]|\\.)*)".*/\1/p')
[ -n "$commande" ] || commande=$appel

contient() { printf '%s' "$commande" | grep -Eq -- "$1"; }

# `git commit`, avec d'éventuelles options entre les deux (`git -C dossier commit`).
commit='[gG][iI][tT](\.[eE][xX][eE])?(\\"|'"'"')?( +-[^;&|]*)? +commit'
contient "$commit([^[:alnum:]_-]|\$)" || exit 0

if contient "$commit .*--no-v" || contient "$commit([^;&|\\\\]|\\\\\")* -[aeqsv]*n[a-z]*([ \\\\]|\$)" || contient 'core\.hooks[pP]ath *[= ]'; then
    bloquer "cette commande sauterait le contrôle des secrets (--no-verify, -n ou core.hooksPath). Committer sans cette option. Si elle est seulement citée dans un texte ou un message, écrire ce texte dans un fichier avec l'outil Write, puis utiliser git commit -F."
fi

# Le dossier où Claude travaille ; sous Windows, C:\\Users\\… devient C:/Users/…
dossier=$(printf '%s' "$appel" | sed -n 's/.*"cwd" *: *"\([^"]*\)".*/\1/p' | sed 's/\\\\/\//g')
racine=$(git -C "$dossier" rev-parse --show-toplevel 2>/dev/null) || racine=$CLAUDE_PROJECT_DIR

if [ "$(git -C "$racine" config core.hooksPath)" != ".githooks" ]; then
    bloquer "le contrôle des secrets n'est pas activé sur ce poste. Demander à la personne de lancer, dans le dossier du projet : git config core.hooksPath .githooks"
fi
if [ ! -x "$racine/.githooks/pre-commit" ]; then
    bloquer "le contrôle des secrets (.githooks/pre-commit) est absent de cette branche. Y intégrer d'abord main."
fi
