"""Lecture et enregistrement des réponses d'un agent, dans les tables Grist `Semaine_type`
(une ligne par jour) et `Reponses` (une ligne par agent).

Les écrans ne connaissent que `lire` et `enregistrer`. Ils manipulent un dictionnaire où
None veut dire « réponse manquante ». Une contrainte y vaut la liste de ses jours : [] si
elle est décochée, None si elle est cochée sans jour.

Sur un poste sans clé Grist, en développement seulement, les réponses restent en mémoire
(`REPONSES_EN_MEMOIRE`, config/settings.py) : on peut ainsi travailler sur les écrans.
"""

from copy import deepcopy
from datetime import UTC, date, datetime

from django.conf import settings

from base_grist import client
from formulaire.choix import FIXE, JOURS, SOUPLE

_en_memoire = {}

# Réponse -> colonne de la table `Reponses`.
TEXTES = {
    "carburant": "Carburant",
    "forfait_mobilites_durables": "Forfait_mobilites_durables",
    "abonnement_pris_en_charge": "Abonnement_pris_en_charge",
    "heure_arrivee": "Heure_arrivee",
    "heure_depart": "Heure_depart",
    "precisions": "Precisions",
}
SOUPLESSES = {"arrivee_souple": "Souplesse_arrivee", "depart_souple": "Souplesse_depart"}
CONTRAINTES = {
    "contrainte_matin": ("Contrainte_matin", "Jours_contrainte_matin"),
    "contrainte_soir": ("Contrainte_soir", "Jours_contrainte_soir"),
}
CASES = {
    "retour_le_midi": "Retour_le_midi",
    "covoiturage_aller_seulement": "Covoiturage_aller_seulement",
    "deplacements_professionnels": "Deplacements_professionnels",
    "accompagnement_velo": "Accompagnement_velo",
    "accord_donnees": "Accord_donnees",
    "formulaire_termine": "Formulaire_termine",
}
DATES = {"accord_donnees_le": "Accord_donnees_le"}
# Une adresse occupe trois colonnes : son texte, sa latitude, sa longitude.
ADRESSES = {
    "adresse_depart": ("Adresse_depart", "Latitude_depart", "Longitude_depart"),
    "lieu_travail": ("Lieu_travail", "Latitude_travail", "Longitude_travail"),
}
PARTIES_ADRESSE = ("adresse", "latitude", "longitude")


def lire(agent):
    """Les réponses déjà données par l'agent, ou un dictionnaire vide."""
    if settings.REPONSES_EN_MEMOIRE:
        return deepcopy(_en_memoire.get(agent, {}))
    numero = _numero(agent)
    reponses = {}
    table = "Semaine_type"
    try:
        modes = {ligne["Jour"]: ligne["Mode"] for ligne in client.lire_lignes(table, Agent=numero)}
        if modes:
            reponses["semaine"] = {jour: modes[jour] for jour in JOURS if jour in modes}
        table = "Reponses"
        for ligne in client.lire_lignes(table, Agent=numero):
            reponses |= _depuis_grist(ligne)
    except KeyError as colonne:
        raise client.ErreurGrist(
            f"Colonne absente de la table {table} : {colonne}. Lancer mettre_a_jour_grist."
        ) from None
    return reponses


def enregistrer(agent, reponses):
    """Ajoute ou remplace des réponses, sans toucher aux autres."""
    if settings.REPONSES_EN_MEMOIRE:
        _en_memoire.setdefault(agent, {}).update(deepcopy(reponses))
        return
    if not reponses:
        return
    numero = _numero(agent)
    reponses = dict(reponses)
    semaine = reponses.pop("semaine", {})
    if semaine:
        # Deux tables, donc deux écritures. Le formulaire est rouvert avant et refermé après :
        # une panne entre les deux ne laisse jamais « terminé » des réponses mélangées.
        if "formulaire_termine" in reponses:
            _enregistrer_reponses(numero, {"formulaire_termine": False})
        client.ajouter_ou_remplacer(
            "Semaine_type",
            [({"Agent": numero, "Jour": jour}, {"Mode": mode}) for jour, mode in semaine.items()],
        )
    if reponses:
        _enregistrer_reponses(numero, reponses)


def _enregistrer_reponses(numero, reponses):
    client.ajouter_ou_remplacer("Reponses", [({"Agent": numero}, _vers_grist(reponses))])


def _numero(agent):
    """Le numéro de ligne de l'agent dans la table `Agents`."""
    # Agent fictif seulement : ce filtre figure dans l'adresse web appelée. À revoir avant
    # la connexion ProConnect (docs/DECISIONS.md, question 35).
    lignes = client.lire_lignes("Agents", Identifiant_ProConnect=agent)
    if len(lignes) != 1:
        raise client.ErreurGrist(
            "L'agent doit avoir une ligne, et une seule, dans la table Agents. "
            "Sur un poste de développement : README.md, étape 6."
        )
    return lignes[0]["id"]


def _vers_grist(reponses):
    colonnes = {}
    for nom, valeur in reponses.items():
        if nom in TEXTES:
            colonnes[TEXTES[nom]] = valeur or ""
        elif nom in SOUPLESSES:
            colonnes[SOUPLESSES[nom]] = {True: SOUPLE, False: FIXE, None: ""}[valeur]
        elif nom in CONTRAINTES:
            case, jours = CONTRAINTES[nom]
            colonnes[case] = valeur != []
            colonnes[jours] = ["L", *valeur] if valeur else None  # « L » : une liste, pour Grist
        elif nom in ADRESSES:
            colonnes |= {c: valeur[p] for c, p in zip(ADRESSES[nom], PARTIES_ADRESSE, strict=True)}
        elif nom in DATES:
            colonnes[DATES[nom]] = _secondes(valeur) if valeur else None
        else:
            colonnes[CASES[nom]] = bool(valeur)
    return colonnes


def _depuis_grist(ligne):
    reponses = {nom: ligne[colonne] or None for nom, colonne in TEXTES.items()}
    for nom, colonne in SOUPLESSES.items():
        reponses[nom] = {SOUPLE: True, FIXE: False}.get(ligne[colonne])
    for nom, (case, jours) in CONTRAINTES.items():
        choisis = (ligne[jours] or [])[1:]
        reponses[nom] = (choisis or None) if ligne[case] else []
    for nom, colonnes in ADRESSES.items():
        reponses[nom] = _adresse(*[ligne[colonne] for colonne in colonnes])
    for nom, colonne in DATES.items():
        secondes = ligne[colonne]
        reponses[nom] = (
            datetime.fromtimestamp(secondes, UTC).date().isoformat() if secondes else None
        )
    return reponses | {nom: bool(ligne[colonne]) for nom, colonne in CASES.items()}


def _adresse(texte, latitude, longitude):
    """None s'il manque une partie, par exemple effacée à la main dans Grist : on la redemande.

    Une coordonnée jamais remplie vaut 0 dans Grist. Seule la latitude le montre : la longitude
    0 (méridien de Greenwich) traverse la France.
    """
    nombres = all(isinstance(valeur, int | float) for valeur in (latitude, longitude))
    if not (texte and nombres and latitude):
        return None
    return dict(zip(PARTIES_ADRESSE, (texte, latitude, longitude), strict=True))


def _secondes(jour):
    """Grist note une date en secondes depuis 1970, à minuit en temps universel."""
    jour = date.fromisoformat(jour)
    return int(datetime(jour.year, jour.month, jour.day, tzinfo=UTC).timestamp())
