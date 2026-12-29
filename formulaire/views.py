import logging
from functools import wraps

from django.conf import settings
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accueil.views import LIENS_EVITEMENT
from base_grist.client import ErreurGrist
from formulaire import adresses, rattachement, reponses
from formulaire.choix import MODES_AVEC_CARBURANT
from formulaire.forms import FormulaireHoraires, FormulaireSemaine

journal = logging.getLogger(__name__)


def ecran_de_demonstration(vue):
    """Sans connexion (ticket C1), l'écran n'existe qu'en développement, pour l'agent fictif."""

    @wraps(vue)
    def vue_protegee(request):
        if not settings.AGENT_FICTIF:
            raise Http404
        try:
            return vue(request, settings.AGENT_FICTIF)
        except ErreurGrist as erreur:
            journal.error("Formulaire : %s", erreur)
            return page_indisponible(request)

    return vue_protegee


def page_indisponible(request):
    """Grist ne répond pas. « Réessayer » renvoie les réponses, gardées dans la page."""
    envoi = [
        (nom, valeur)
        for nom, valeurs in request.POST.lists()
        if nom != "csrfmiddlewaretoken"
        for valeur in valeurs
    ]
    contexte = {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": "Erreur — Service momentanément indisponible",
        "envoi": envoi,
    }
    return render(request, "formulaire/indisponible.html", contexte, status=503)


def afficher_etape(
    request, agent, classe, gabarit, titre, suivante, precedente=None, options=None, **contexte
):
    """Affiche une étape avec les réponses déjà données, ou enregistre et passe à la suivante.

    `options` : ce que le formulaire de cette étape a besoin de savoir en plus.
    """
    options = options or {}
    deja = reponses.lire(agent)
    if request.method == "POST":
        formulaire = classe(request.POST, deja=deja, **options)
        valide = formulaire.is_valid()
        retour = precedente and "precedente" in request.POST
        if valide or retour:
            # Au retour, les réponses valables sont gardées même s'il en manque.
            # Seul « Voir mon bilan » termine le formulaire ; une réponse retirée le rouvre.
            vient_de_terminer = suivante == "mon_bilan" and not retour
            termine = valide and (vient_de_terminer or deja.get("formulaire_termine", False))
            # Dans le même envoi : un formulaire incomplet ne doit jamais rester « terminé ».
            reponses.enregistrer(agent, formulaire.reponses() | {"formulaire_termine": termine})
            return redirect(precedente if retour else suivante)
        reponses.enregistrer(agent, formulaire.retrait())
        # Le clavier et le lecteur d'écran arrivent sur la première erreur.
        premier = formulaire.premier_champ_en_erreur()
        if premier:
            formulaire.fields[premier].widget.attrs["autofocus"] = True
    else:
        formulaire = classe(initial=classe.depuis_reponses(deja), deja=deja, **options)
    contexte |= {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": f"Erreur — {titre}" if formulaire.errors else titre,
        "formulaire": formulaire,
    }
    return render(request, gabarit, contexte)


@ecran_de_demonstration
def mon_trajet(request, agent):
    """Étape 1 : les adresses, la semaine habituelle et le carburant."""
    agent_rattache = rattachement.lire(agent)
    return afficher_etape(
        request,
        agent,
        FormulaireSemaine,
        "formulaire/mon_trajet.html",
        titre="Mon trajet",
        suivante="mes_horaires",
        options={"site": agent_rattache["site"]},
        administration=agent_rattache["administration"],
        modes_avec_carburant=MODES_AVEC_CARBURANT,
    )


@ecran_de_demonstration
@require_POST
def suggestions_adresses(request, agent):
    """Les adresses proposées pendant la saisie. En POST : le texte n'est pas dans l'adresse web."""
    try:
        trouvees = adresses.chercher(request.POST.get("texte", ""))
    except adresses.ServiceIndisponible:
        return JsonResponse({}, status=503)
    return JsonResponse({"adresses": [trouvee["adresse"] for trouvee in trouvees]})


@ecran_de_demonstration
def mes_horaires(request, agent):
    """Étape 2, la dernière. La contrainte de santé ou de handicap relève du ticket F3b."""
    return afficher_etape(
        request,
        agent,
        FormulaireHoraires,
        "formulaire/mes_horaires.html",
        titre="Mes horaires et mes contraintes",
        suivante="mon_bilan",
        precedente="mon_trajet",
    )
