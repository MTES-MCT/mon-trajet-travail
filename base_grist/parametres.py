"""Valeurs de calcul du bilan et des alternatives (ticket B1).

Elles vivent dans la table `Parametres` de Grist, où l'équipe les corrige : le code lit
toujours Grist. `DEPART` sert seulement à remplir la table la première fois. Le détail des
sources est dans `docs/METHODE_DE_CALCUL.md`.
"""

from datetime import UTC, date, datetime
from math import isfinite

from base_grist import client

TABLE = "Parametres"
A_SOURCER = "À sourcer"

ADEME = "Impact CO₂ (ADEME), fabrication comprise"
CARBURANT = "Ministère de la Transition écologique, moyenne de décembre 2026, TTC"
EQUIPE = "Décision de l'équipe"
CCFA = "CCFA, 2025, d'après le SDES"
FMD = "Arrêté du 13 décembre 2022 (forfait mobilités durables)"
SDES = "SDES, Bilan annuel des transports 2024"

JOUR = "2026-12-30"  # valeur relevée ou décidée ce jour-là

# (nom, valeur, unité, source, date de la valeur)
DEPART = [
    ("Prix essence", 1.888, "€/L", f"{CARBURANT} (SP95-E10)", "2026-12-01"),
    ("Prix diesel", 1.943, "€/L", CARBURANT, "2026-12-01"),
    ("Prix E85", 0.870, "€/L", CARBURANT, "2026-12-01"),
    ("Prix GPL", 1.055, "€/L", CARBURANT, "2026-12-01"),
    ("Prix électricité", 0.2001, "€/kWh", f"{A_SOURCER} : tarif réglementé, option base", "2026-08-01"),
    ("Consommation essence", 6.7, "L/100 km", CCFA, "2024-12-31"),
    ("Consommation diesel", 5.9, "L/100 km", CCFA, "2024-12-31"),
    ("Consommation E85", 8.4, "L/100 km", f"{A_SOURCER} : essence + 25 % (maquette)", JOUR),
    ("Consommation GPL", 8.0, "L/100 km", f"{A_SOURCER} : essence + 20 %", JOUR),
    ("Consommation hybride", 5.2, "L/100 km", f"{A_SOURCER} : essence - 22 %, écart de CO₂ ADEME", JOUR),
    ("Consommation électrique", 18, "kWh/100 km", f"{A_SOURCER} : milieu de la plage ADEME, 12 à 24", JOUR),
    ("Consommation moto", 3, "L/100 km", f"{A_SOURCER} : entre 125 cm³ (2,1) et moyenne cylindrée (3,7)", JOUR),
    ("Entretien voiture", 0.11, "€/km", "ADETEC 2022, actualisé avec le SDES (2023 et 2024)", "2024-12-31"),
    ("Entretien voiture électrique", 0.07, "€/km", f"{A_SOURCER} : 40 % de moins, attribué à l'ADEME", JOUR),
    ("Entretien moto", 0.05, "€/km", f"{A_SOURCER} : 300 à 650 € pour 9 000 km", JOUR),
    ("Assurance voiture", 0.025, "€/km", f"{SDES} : dépenses ÷ kilomètres", "2024-12-31"),
    ("Coût vélo", 0.03, "€/km", "FUB, 2024 : 0,029 à 0,036 €/km", "2024-11-13"),
    ("Coût vélo électrique", 0.04, "€/km", f"{A_SOURCER} : estimation de l'équipe, hors batterie", JOUR),
    ("Coût trottinette", 0.03, "€/km", f"{A_SOURCER} : estimation de l'équipe, comme le vélo", JOUR),
    ("Abonnement transports", 41, "€/mois", f"{A_SOURCER} : valeur de la V1", JOUR),
    ("Ticket transports", 2, "€/trajet", f"{A_SOURCER} : ordre de grandeur, bus et tramway", JOUR),
    ("Part abonnement remboursée", 0.75, "part", "Décret n° 2023-812 du 21 août 2023", "2023-09-01"),
    ("Part passager covoiturage", 0.5, "part", f"{EQUIPE} : moitié du coût d'usage", JOUR),
    ("CO₂ voiture essence", 0.2977, "kg/km", f"{ADEME}, voiture moyenne", JOUR),
    ("CO₂ voiture diesel", 0.2557, "kg/km", f"{ADEME}, voiture moyenne", JOUR),
    ("CO₂ voiture hybride", 0.2437, "kg/km", ADEME, JOUR),
    ("CO₂ voiture électrique", 0.1172, "kg/km", ADEME, JOUR),
    ("CO₂ voiture E85", 0.179, "kg/km", f"{A_SOURCER} : essence × 0,6 (maquette)", JOUR),
    ("CO₂ voiture GPL", 0.257, "kg/km", f"{A_SOURCER} : essence - 16 % hors fabrication", JOUR),
    ("CO₂ moto", 0.0872, "kg/km", f"{ADEME}, jusqu'à 250 cm³", JOUR),
    ("CO₂ bus", 0.1224, "kg/km", f"{ADEME}, bus thermique", JOUR),
    ("CO₂ autocar", 0.0376, "kg/km", ADEME, JOUR),
    ("CO₂ TER", 0.0277, "kg/km", ADEME, JOUR),
    ("CO₂ Intercités", 0.0090, "kg/km", ADEME, JOUR),
    ("CO₂ TGV", 0.0029, "kg/km", ADEME, JOUR),
    ("CO₂ RER", 0.0098, "kg/km", ADEME, JOUR),
    ("CO₂ métro", 0.0044, "kg/km", ADEME, JOUR),
    ("CO₂ tramway", 0.0043, "kg/km", ADEME, JOUR),
    ("CO₂ vélo", 0.0002, "kg/km", ADEME, JOUR),
    ("CO₂ vélo électrique", 0.0110, "kg/km", ADEME, JOUR),
    ("CO₂ trottinette", 0.0249, "kg/km", ADEME, JOUR),
    ("Semaines par mois travaillé", 4, "semaines", EQUIPE, JOUR),
    ("Mois travaillés par an", 10, "mois", EQUIPE, JOUR),
    ("Durée marche par rapport au vélo", 3.5, "fois", f"{EQUIPE} : règle de la V1", JOUR),
    ("Forfait dès 30 jours", 100, "€/an", FMD, "2026-12-19"),
    ("Forfait dès 60 jours", 200, "€/an", FMD, "2026-12-19"),
    ("Forfait dès 100 jours", 300, "€/an", FMD, "2026-12-19"),
]
NOMS = {nom for nom, *_ in DEPART}


class ParametreInvalide(client.ErreurGrist):
    """Une valeur de calcul manque dans Grist, ou n'est pas utilisable."""


def completer():
    """Ajoute dans Grist les paramètres absents. Une valeur de l'équipe n'est jamais modifiée."""
    presents = {ligne["Nom"] for ligne in client.lire_lignes(TABLE)}
    absents = [parametre for parametre in DEPART if parametre[0] not in presents]
    if absents:
        client.ajouter_ou_remplacer(
            TABLE,
            [
                (
                    {"Nom": nom},
                    {
                        "Valeur": valeur,
                        "Unite": unite,
                        "Source": source,
                        "Date_valeur": _date_pour_grist(jour),
                    },
                )
                for nom, valeur, unite, source, jour in absents
            ],
        )
    return [nom for nom, *_ in absents]


def lire(noms):
    """Les valeurs demandées : {nom: nombre}. Refuse s'il en manque une, en la nommant."""
    inconnus = sorted(set(noms) - NOMS)
    if inconnus:
        raise ParametreInvalide(f"Paramètre absent de la liste de départ : {', '.join(inconnus)}.")
    trouvees = {}
    for ligne in client.lire_lignes(TABLE):
        trouvees.setdefault(ligne["Nom"], []).append(ligne["Valeur"])
    invalides = [nom for nom in noms if not _utilisable(trouvees.get(nom, []))]
    if invalides:
        raise ParametreInvalide(
            f"Calcul refusé. À corriger dans la table {TABLE} de Grist : {', '.join(invalides)}. "
            "Il faut une seule ligne, avec un nombre plus grand que zéro."
        )
    return {nom: trouvees[nom][0] for nom in noms}


def de_depart(noms):
    """Les valeurs de départ, pour travailler sur les écrans sans clé Grist."""
    valeurs = {nom: valeur for nom, valeur, *_ in DEPART}
    return {nom: valeurs[nom] for nom in noms}


def _utilisable(valeurs):
    """Une seule ligne, avec un vrai nombre. Zéro est refusé : Grist le met dans une case vide."""
    return (
        len(valeurs) == 1
        and isinstance(valeurs[0], int | float)
        and not isinstance(valeurs[0], bool)
        and isfinite(valeurs[0])
        and valeurs[0] > 0
    )


def _date_pour_grist(jour):
    """Grist note une date en secondes depuis 1970, à minuit en temps universel."""
    return int(datetime.combine(date.fromisoformat(jour), datetime.min.time(), UTC).timestamp())
