"""Lecture du bilan d'un agent.

Il est calculé à chaque lecture et n'est enregistré nulle part : il suit donc toujours les
réponses de l'agent et les valeurs de `Parametres`.
"""

from django.conf import settings

from base_grist import parametres
from base_grist.client import ErreurGrist
from bilan import calcul, trajets
from formulaire import reponses
from formulaire.choix import (
    ABONNEMENT_PRIS_EN_CHARGE,
    CARBURANTS,
    COVOITURAGE,
    JOURS,
    MODES,
    TRANSPORTS,
    VOITURE,
)

EN_ATTENTE = "en_attente"


def lire(agent):
    """Le bilan de l'agent. Son `etat` vaut « calcule » ou « en_attente » (sans montant)."""
    donnees = reponses.lire(agent)
    _verifier(donnees)
    parcours = trajets.lire(agent)
    if not calcul.trajets_complets(donnees, parcours):
        return {"etat": EN_ATTENTE}
    noms = calcul.noms_utiles(donnees, parcours)
    # Sur un poste sans clé Grist, les valeurs de départ remplacent la table `Parametres`.
    lire_valeurs = parametres.de_depart if settings.REPONSES_EN_MEMOIRE else parametres.lire
    return calcul.calculer(donnees, parcours, lire_valeurs(noms))


def _verifier(donnees):
    """Une réponse corrigée à la main dans Grist, ou d'un ancien formulaire, peut être inconnue."""
    semaine = donnees.get("semaine", {})
    modes = set(semaine.values())
    if set(semaine) != set(JOURS) or not modes <= set(MODES):
        raise ErreurGrist("Bilan impossible : jour manquant ou mode inconnu dans Semaine_type.")
    if modes & {VOITURE, COVOITURAGE} and donnees.get("carburant") not in CARBURANTS:
        raise ErreurGrist("Bilan impossible : carburant absent ou inconnu dans Reponses.")
    prise_en_charge = donnees.get("abonnement_pris_en_charge")
    if TRANSPORTS in modes and prise_en_charge not in ABONNEMENT_PRIS_EN_CHARGE:
        raise ErreurGrist("Bilan impossible : prise en charge de l'abonnement absente de Reponses.")
