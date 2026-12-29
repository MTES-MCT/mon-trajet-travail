"""Lecture des alternatives d'un agent : modes réalistes et gain pour chaque nombre de jours.

PROVISOIRE : les calculs arrivent avec les tickets A1 et A2. En attendant, cette fonction rend
un exemple fictif. Pour brancher les vrais gains, changer cette fonction et retirer le bandeau
« Démonstration » de `mes_alternatives.html`.
"""

import json
from pathlib import Path

import donnees_fictives
from formulaire import reponses
from formulaire.choix import VOITURE

FICHIER = Path(donnees_fictives.__file__).parent / "alternatives.json"

# Ordre fixe à l'écran (décision du 19/12) : aucun mode n'est recommandé.
ORDRE = [
    "Covoiturage",
    "Vélo",
    "Vélo électrique",
    "Marche",
    "Transports en commun",
    "Vélo + transports en commun",
]


def lire(agent):
    """`jours_max` : nombre de jours en voiture seule. `modes` : vide si aucun n'est réaliste.

    Un gain négatif est un surcoût. Les minutes sont par trajet, le CO₂ par mois,
    l'activité physique en minutes par semaine.
    """
    exemples = json.loads(FICHIER.read_text(encoding="utf-8"))
    semaine = reponses.lire(agent).get("semaine", {})
    return exemples["trois_modes" if VOITURE in semaine.values() else "sans_voiture"]
