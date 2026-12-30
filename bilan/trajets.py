"""Lecture des trajets d'un agent : distance et durée d'un aller, pour chaque façon de rouler.

PROVISOIRE : le calcul des itinéraires arrive avec les tickets #23 et #24. En attendant, tous
les agents ont le même trajet fictif. Pour brancher les vrais, changer cette fonction et
retirer le bandeau « Démonstration » de `mon_bilan.html`.
"""

import json
from pathlib import Path

import donnees_fictives

FICHIER = Path(donnees_fictives.__file__).parent / "trajets.json"


def lire(agent):
    """{"voiture": …, "velo": …, "transports": …}. Un trajet pas encore calculé est absent."""
    return json.loads(FICHIER.read_text(encoding="utf-8"))
