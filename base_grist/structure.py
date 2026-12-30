"""Structure de la base Grist V2 : les tables et leurs colonnes.

Pour faire évoluer la base, modifier ce fichier puis lancer
`manage.py mettre_a_jour_grist`. Rien ne se crée à la main dans Grist, sauf les colonnes
que l'équipe ajoute pour elle : la commande les conserve.

Types : https://support.getgrist.com/col-types/. « Ref:X » pointe vers une ligne de la
table X, « RefList:X » vers plusieurs. Une catégorie s'écrit ("Choice", ["Un", "Deux"]).
"""

from formulaire import choix

DATE_HEURE = "DateTime:Europe/Paris"

TABLES = {
    # Remplie par l'équipe. La structure parente rassemble plusieurs administrations (SGCD).
    "Administrations": {
        "Nom": "Text",
        "Sigle": "Text",
        "Structure_parente": "Ref:Administrations",
    },
    # Remplie par l'équipe.
    "Sites": {
        "Nom": "Text",
        "Administrations": "RefList:Administrations",
    },
    # Écrite par le serveur.
    "Agents": {
        "Identifiant_ProConnect": "Text",
        "Prenom": "Text",
        "Email": "Text",
        "Administration": "Ref:Administrations",
        "Site": "Ref:Sites",
        "Date_consentement": DATE_HEURE,
        "Date_creation": DATE_HEURE,
    },
    # Écrite par le serveur : une ligne par agent et par jour.
    "Semaine_type": {
        "Agent": "Ref:Agents",
        "Jour": ("Choice", choix.JOURS),
        "Mode": ("Choice", choix.MODES),
    },
    # Écrite par le serveur : une ligne par agent. Aucune colonne n'est obligatoire.
    "Reponses": {
        "Agent": "Ref:Agents",
        "Adresse_depart": "Text",
        "Latitude_depart": "Numeric",
        "Longitude_depart": "Numeric",
        "Lieu_travail": "Text",
        "Latitude_travail": "Numeric",
        "Longitude_travail": "Numeric",
        "Carburant": ("Choice", choix.CARBURANTS),
        "Forfait_mobilites_durables": ("Choice", choix.FORFAIT_MOBILITES_DURABLES),
        "Abonnement_pris_en_charge": ("Choice", choix.ABONNEMENT_PRIS_EN_CHARGE),
        "Heure_arrivee": "Text",
        "Souplesse_arrivee": ("Choice", [choix.FIXE, choix.SOUPLE]),
        "Heure_depart": "Text",
        "Souplesse_depart": ("Choice", [choix.FIXE, choix.SOUPLE]),
        "Contrainte_matin": "Bool",
        "Jours_contrainte_matin": ("ChoiceList", choix.JOURS),
        "Contrainte_soir": "Bool",
        "Jours_contrainte_soir": ("ChoiceList", choix.JOURS),
        "Retour_le_midi": "Bool",
        "Covoiturage_aller_seulement": "Bool",
        "Deplacements_professionnels": "Bool",
        "Accompagnement_velo": "Bool",
        "Precisions": "Text",
        "Accord_donnees": "Bool",
        "Accord_donnees_le": "Date",
        "Formulaire_termine": "Bool",
    },
    # Écrite par le serveur.
    "Referents": {
        "Prenom": "Text",
        "Nom": "Text",
        "Email": "Text",
        "Sites": "RefList:Sites",
    },
    # Remplie par l'équipe : une valeur de calcul par ligne.
    "Parametres": {
        "Nom": "Text",
        "Valeur": "Numeric",
        "Unite": "Text",
        "Source": "Text",
        "Date_valeur": "Date",
    },
}
