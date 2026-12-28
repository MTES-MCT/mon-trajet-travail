from functools import wraps

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render

from accueil.views import LIENS_EVITEMENT
from formulaire import reponses
from formulaire.choix import MODES_AVEC_CARBURANT
from formulaire.forms import FormulaireHoraires, FormulaireSemaine


def ecran_de_demonstration(vue):
    """Sans connexion (ticket C1), l'écran n'existe qu'en développement, pour l'agent fictif."""

    @wraps(vue)
    def vue_protegee(request):
        if not settings.AGENT_FICTIF:
            raise Http404
        return vue(request, settings.AGENT_FICTIF)

    return vue_protegee


def afficher_etape(request, agent, classe, gabarit, titre, suivante, precedente=None, **contexte):
    """Affiche une étape avec les réponses déjà données, ou enregistre et passe à la suivante."""
    if request.method == "POST":
        formulaire = classe(request.POST)
        valide = formulaire.is_valid()
        retour = precedente and "precedente" in request.POST
        if valide or retour:
            # Au retour, les réponses valables sont gardées même s'il en manque.
            reponses.enregistrer(agent, formulaire.reponses())
            return redirect(precedente if retour else suivante)
        # Le clavier et le lecteur d'écran arrivent sur la première erreur.
        premier = formulaire.premier_champ_en_erreur()
        formulaire.fields[premier].widget.attrs["autofocus"] = True
    else:
        formulaire = classe(initial=classe.depuis_reponses(reponses.lire(agent)))
    contexte |= {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": f"Erreur — {titre}" if formulaire.errors else titre,
        "formulaire": formulaire,
    }
    return render(request, gabarit, contexte)


@ecran_de_demonstration
def mon_trajet(request, agent):
    """Étape 1. L'adresse et le lieu de travail viendront avec le ticket F1."""
    return afficher_etape(
        request,
        agent,
        FormulaireSemaine,
        "formulaire/mon_trajet.html",
        titre="Mon trajet",
        suivante="mes_horaires",
        modes_avec_carburant=MODES_AVEC_CARBURANT,
    )


@ecran_de_demonstration
def mes_horaires(request, agent):
    """Étape 2. La contrainte de santé ou de handicap relève du ticket F3b, en attente."""
    return afficher_etape(
        request,
        agent,
        FormulaireHoraires,
        "formulaire/mes_horaires.html",
        titre="Mes horaires et mes contraintes",
        suivante="mes_collegues",
        precedente="mon_trajet",
    )


@ecran_de_demonstration
def mes_collegues(request, agent):
    """Étape 3, page d'attente : son contenu arrive avec le ticket F4."""
    contexte = {"skiplinks": LIENS_EVITEMENT, "titre_page": "Avec mes collègues"}
    return render(request, "formulaire/mes_collegues.html", contexte)
