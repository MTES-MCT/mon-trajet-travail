"""Page d'accueil provisoire du service."""

from django.shortcuts import render

# Liens d'évitement du DSFR : ils permettent d'aller directement au contenu au clavier.
LIENS_EVITEMENT = [
    {"link": "#content", "label": "Contenu"},
    {"link": "#footer", "label": "Pied de page"},
]


def accueil(request):
    return render(request, "accueil/accueil.html", {"skiplinks": LIENS_EVITEMENT})
