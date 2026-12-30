from functools import wraps

from django.contrib.humanize.templatetags.humanize import intcomma
from django.shortcuts import redirect, render

from accueil.views import LIENS_EVITEMENT
from bilan import alternatives, bilans
from formulaire import reponses
from formulaire.choix import MODES, MODES_SANS_TRAJET, VOITURE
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
        return render(
            request,
            "bilan/en_attente.html",
            contexte | {"titre": "Bilan de mes trajets domicile-travail actuels"},
        )
    contexte["rythme"] = rythme(bilan)
    voiture = bilan["voiture"]
    if voiture:
        contexte["cout_cache"] = voiture["cout_usure"] + voiture["cout_assurance"]
        contexte["cout_voiture"] = voiture["cout_carburant"] + contexte["cout_cache"]
        contexte["autres_modes"] = [
            ligne["mode"]
            for ligne in contexte["rythme"]
            if ligne["mode"] not in [VOITURE, *MODES_SANS_TRAJET]
        ]
    return render(request, "bilan/mon_bilan.html", contexte)


def ecart(valeur, unite, periode):
    """« 7 min de plus par trajet » : en toutes lettres, car le signe « − » est souvent mal lu."""
    if not valeur:
        return None
    sens = "de plus" if valeur > 0 else "de moins"
    return f"{intcomma(abs(valeur))}\N{NO-BREAK SPACE}{unite} {sens} {periode}"


def duree(minutes):
    """70 → « 1 h 10 », 60 → « 1 h », 20 → « 20 min »."""
    heures, reste = divmod(minutes, 60)
    if not heures:
        return f"{reste} min"
    return f"{heures} h {reste:02}" if reste else f"{heures} h"


def textes_du_gain(gain):
    """Les textes d'une carte pour un nombre de jours. Un surcoût n'est jamais une « économie »."""
    montant = f"{intcomma(abs(gain['gain_an']))}\N{NO-BREAK SPACE}€ par an"
    if gain["gain_an"] > 0:
        titre = f"{montant} d'économies pour vous"
    elif gain["gain_an"] < 0:
        titre = f"{montant} de dépenses en plus"
    else:
        titre = "Même dépense qu'aujourd'hui"
    activite = gain["activite_en_plus"]
    return {
        "jours": gain["jours"],
        "titre": titre,
        "forfait": gain["forfait_an"],
        "euros": ecart(-gain["gain_mois"], "€", "par mois") or "Même dépense par mois",
        "minutes": ecart(gain["minutes_en_plus"], "min", "par trajet") or "Même durée de trajet",
        "co2": ecart(-gain["co2_en_moins"], "kg de CO₂", "par mois") or "Même CO₂ par mois",
        "activite": f"{duree(activite)} d'activité physique de plus par semaine"
        if activite > 0
        else "Activité physique inchangée",
    }


@apres_le_formulaire
def mes_alternatives(request, agent):
    """Deuxième onglet de l'espace de l'agent (ticket A3)."""
    bilan = bilans.lire(agent)
    contexte = {
        "skiplinks": LIENS_EVITEMENT,
        "titre_page": "Mes alternatives",
        "onglet": "mes_alternatives",
        "bilan": bilan,
    }
    if bilan["etat"] == bilans.EN_ATTENTE:
        return render(request, "bilan/en_attente.html", contexte | {"titre": "Mes alternatives de trajets domicile-travail"})
    trouvees = alternatives.lire(agent)
    contexte["jours_max"] = trouvees["jours_max"]
    contexte["modes"] = [
        {"nom": mode["mode"], "gains": [textes_du_gain(gain) for gain in mode["gains"]]}
        for mode in sorted(trouvees["modes"], key=lambda m: alternatives.ORDRE.index(m["mode"]))
    ]
    return render(request, "bilan/mes_alternatives.html", contexte)


@ecran_de_demonstration
def methode(request, agent):
    """Méthode et sources du bilan : résumé de docs/METHODE_DE_CALCUL.md."""
    contexte = {"skiplinks": LIENS_EVITEMENT, "titre_page": "Méthode et sources"}
    return render(request, "bilan/methode.html", contexte)
