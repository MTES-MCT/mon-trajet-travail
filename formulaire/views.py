from functools import wraps

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render

from accueil.views import LIENS_EVITEMENT
from formulaire import reponses
from formulaire.choix import JOURS, MODES_AVEC_CARBURANT
from formulaire.forms import FormulaireSemaine


def ecran_de_demonstration(vue):
    """Sans connexion (ticket C1), l'écran n'existe qu'en développement, pour l'agent fictif."""

    @wraps(vue)
    def vue_protegee(request):
        if not settings.AGENT_FICTIF:
            raise Http404
        return vue(request, settings.AGENT_FICTIF)

    return vue_protegee


@ecran_de_demonstration
def mon_trajet(request, agent):
    """Étape 1 du formulaire. L'adresse et le lieu de travail viendront avec le ticket F1."""
    if request.method == "POST":
        formulaire = FormulaireSemaine(request.POST)
        if formulaire.is_valid():
            reponses.enregistrer(agent, formulaire.reponses())
            return redirect("mes_horaires")
        # Le clavier et le lecteur d'écran arrivent sur la première erreur.
        # Une erreur sur toute la semaine ramène au premier jour.
        en_erreur = [nom for nom in formulaire.fields if nom in formulaire.errors]
        premier = JOURS[0] if formulaire.non_field_errors() else en_erreur[0]
        formulaire.fields[premier].widget.attrs["autofocus"] = True
    else:
        formulaire = FormulaireSemaine(
            initial=FormulaireSemaine.depuis_reponses(reponses.lire(agent))
        )
    contexte = {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": "Erreur — Mon trajet" if formulaire.errors else "Mon trajet",
        "formulaire": formulaire,
        "modes_avec_carburant": MODES_AVEC_CARBURANT,
    }
    return render(request, "formulaire/mon_trajet.html", contexte)


@ecran_de_demonstration
def mes_horaires(request, agent):
    """Étape 2, page d'attente : son contenu arrive avec le ticket F3."""
    contexte = {"skiplinks": LIENS_EVITEMENT, "titre_page": "Mes horaires et mes contraintes"}
    return render(request, "formulaire/mes_horaires.html", contexte)
