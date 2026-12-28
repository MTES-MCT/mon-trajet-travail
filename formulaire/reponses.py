"""Lecture et enregistrement des réponses d'un agent.

PROVISOIRE : tant que la base Grist V2 n'existe pas, les réponses restent en mémoire et
disparaissent à l'arrêt de l'application. Pour brancher Grist, seules ces deux fonctions
changent ; les écrans ne savent pas où vivent les réponses.
"""

from copy import deepcopy

_en_memoire = {}


def lire(agent):
    """Les réponses déjà données par l'agent, ou un dictionnaire vide."""
    return deepcopy(_en_memoire.get(agent, {}))


def enregistrer(agent, reponses):
    """Ajoute ou remplace des réponses, sans toucher aux autres."""
    _en_memoire.setdefault(agent, {}).update(deepcopy(reponses))
