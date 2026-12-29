"""Lecture du bilan d'un agent.

PROVISOIRE : le calcul arrive avec le ticket B2. En attendant, cette fonction rend un exemple
fictif, avec ou sans voiture selon la semaine de l'agent. Pour brancher les vrais bilans,
changer cette fonction et retirer le bandeau « Démonstration » de `mon_bilan.html`.
"""

import json
from pathlib import Path

import donnees_fictives
from formulaire import reponses
from formulaire.choix import VOITURE

EN_ATTENTE = "en_attente"

FICHIER = Path(donnees_fictives.__file__).parent / "bilans.json"


def lire(agent):
    """Le bilan de l'agent. Son `etat` vaut « calcule » ou « en_attente » (sans montant)."""
    exemples = json.loads(FICHIER.read_text(encoding="utf-8"))
    semaine = reponses.lire(agent).get("semaine", {})
    return exemples["avec_voiture" if VOITURE in semaine.values() else "sans_voiture"]
