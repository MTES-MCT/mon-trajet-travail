"""Structure de la base Grist V2 : les tables et leurs colonnes.

Pour faire évoluer la base, modifier ce fichier puis lancer
`manage.py mettre_a_jour_grist`. Rien ne se crée à la main dans Grist, sauf les colonnes
que l'équipe ajoute pour elle : la commande les conserve.

Types : https://support.getgrist.com/col-types/. « Ref:X » pointe vers une ligne de la
table X, « RefList:X » vers plusieurs. Une catégorie s'écrit ("Choice", ["Un", "Deux"]).
"""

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
