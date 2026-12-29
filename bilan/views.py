from functools import wraps

from django.shortcuts import redirect, render

from accueil.views import LIENS_EVITEMENT
from bilan import bilans
from formulaire import reponses
from formulaire.choix import MODES
from formulaire.views import ecran_de_demonstration


def apres_le_formulaire(vue):
    """L'espace de l'agent s'ouvre quand son formulaire est terminé."""

    @ecran_de_demonstration
    @wraps(vue)
    def vue_protegee(request, agent):
        if not reponses.lire(agent).get("formulaire_termine"):
            return redirect("mon_trajet")
        return vue(request, agent)

    return vue_protegee


def rythme(bilan):
    """Une ligne par mode de la semaine : nombre de jours et durée d'un trajet."""
    jours = list(bilan["semaine"].values())
    return [
        {
            "mode": mode,
            "jours": jours.count(mode),
            "minutes": bilan["minutes_par_trajet"].get(mode),
        }
        for mode in MODES
        if mode in jours
    ]


@apres_le_formulaire
def mon_bilan(request, agent):
    """Premier onglet de l'espace de l'agent (ticket B3)."""
    bilan = bilans.lire(agent)
    contexte = {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": "Mon bilan",
        "onglet": "mon_bilan",
        "bilan": bilan,
    }
    if bilan["etat"] == bilans.EN_ATTENTE:
        return render(request, "bilan/en_attente.html", contexte)
    contexte["rythme"] = rythme(bilan)
    voiture = bilan["voiture"]
    if voiture:
        contexte["cout_cache"] = voiture["cout_usure"] + voiture["cout_assurance"]
        contexte["cout_voiture"] = voiture["cout_carburant"] + contexte["cout_cache"]
    return render(request, "bilan/mon_bilan.html", contexte)


@apres_le_formulaire
def mes_alternatives(request, agent):
    """Page d'attente : l'écran arrive avec le ticket A3."""
    contexte = {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": "Mes alternatives",
        "onglet": "mes_alternatives",
    }
    return render(request, "bilan/mes_alternatives.html", contexte)


@ecran_de_demonstration
def methode(request, agent):
    """Méthode et sources du bilan. À compléter avec les sources (question 12)."""
    contexte = {"skiplinks": LIENS_EVITEMENT, "titre_page": "Méthode et sources"}
    return render(request, "bilan/methode.html", contexte)
