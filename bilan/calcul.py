"""Calcul du bilan d'un agent : coût, temps et CO₂ de ses trajets actuels (ticket B2).

Les formules et leurs raisons sont dans `docs/METHODE_DE_CALCUL.md`. Ce fichier ne lit rien :
il reçoit les réponses, les trajets et les valeurs de `Parametres`.
"""

from formulaire.choix import (
    COVOITURAGE,
    MARCHE,
    MODES,
    MODES_SANS_TRAJET,
    MOTO,
    TRANSPORTS,
    VELO,
    VOITURE,
)

# Carburant -> noms des valeurs : consommation, prix, entretien, CO₂.
CARBURANTS = {
    "Essence": ("Consommation essence", "Prix essence", "Entretien voiture", "CO₂ voiture essence"),
    "Diesel": ("Consommation diesel", "Prix diesel", "Entretien voiture", "CO₂ voiture diesel"),
    "Éthanol E85": ("Consommation E85", "Prix E85", "Entretien voiture", "CO₂ voiture E85"),
    "GPL": ("Consommation GPL", "Prix GPL", "Entretien voiture", "CO₂ voiture GPL"),
    "Hybride": ("Consommation hybride", "Prix essence", "Entretien voiture", "CO₂ voiture hybride"),
    "Électrique": (
        "Consommation électrique",
        "Prix électricité",
        "Entretien voiture électrique",
        "CO₂ voiture électrique",
    ),
}
# Tous comptés à l'essence, même électriques : `Parametres` n'a pas de valeurs pour ceux-là.
# L'écran le dit à l'agent (NON_COMPTE).
VALEURS_MOTO = ("Consommation moto", "Prix essence", "Entretien moto", "CO₂ moto")

# Le trajet dont chaque mode reprend la distance et la durée.
TRAJET_DU_MODE = {
    VOITURE: "voiture",
    COVOITURAGE: "voiture",
    MOTO: "voiture",
    VELO: "velo",
    MARCHE: "velo",
    TRANSPORTS: "transports",
}
PERSONNES_EN_COVOITURAGE = 2

RYTHME = ["Semaines par mois travaillé", "Mois travaillés par an"]
FACTEUR_MARCHE = "Durée marche par rapport au vélo"
ACHAT_VOITURE = ["L'achat de la voiture", "Le stationnement et les péages", "Le temps pour se garer"]
NON_COMPTE = {
    VOITURE: ACHAT_VOITURE,
    COVOITURAGE: [*ACHAT_VOITURE, "L'assurance de la voiture, les jours de covoiturage"],
    MOTO: [
        "L'achat et l'assurance du scooter ou de la moto",
        "L'énergie réelle du scooter ou de la moto : de l'essence est comptée pour tous",
    ],
    VELO: ["L'achat du vélo ou de la trottinette"],
}


def modes_pratiques(reponses):
    """Les modes de la semaine qui donnent lieu à un trajet, dans l'ordre du formulaire."""
    semaine = reponses["semaine"].values()
    return [mode for mode in MODES if mode in semaine and mode not in MODES_SANS_TRAJET]


def trajets_complets(reponses, trajets):
    """Faux s'il manque le trajet d'un seul mode : le bilan serait partiel."""
    return all(trajets.get(TRAJET_DU_MODE[mode]) for mode in modes_pratiques(reponses))


def noms_utiles(reponses, trajets):
    """Les valeurs de `Parametres` nécessaires à cet agent, et elles seules."""
    noms = list(RYTHME)
    for mode in modes_pratiques(reponses):
        noms += {
            VOITURE: lambda: [*CARBURANTS[reponses["carburant"]], "Assurance voiture"],
            COVOITURAGE: lambda: [*CARBURANTS[reponses["carburant"]], "Part passager covoiturage"],
            MOTO: lambda: VALEURS_MOTO,
            VELO: lambda: ["Coût vélo", "CO₂ vélo"],
            MARCHE: lambda: [FACTEUR_MARCHE],
            TRANSPORTS: lambda: [
                "Abonnement transports",
                "Ticket transports",
                "Part abonnement remboursée",
                *[f"CO₂ {troncon['mode']}" for troncon in trajets["transports"]["troncons"]],
            ],
        }[mode]()
    return sorted(set(noms))


def calculer(reponses, trajets, valeurs):
    """Le bilan affiché : montants en euros entiers, dont les parts font toujours le total."""
    jours = list(reponses["semaine"].values())
    # Rentrer manger chez soi ajoute un aller-retour.
    trajets_par_jour = 4 if reponses.get("retour_le_midi") else 2
    voiture, minutes_par_trajet, non_compte = None, {}, []
    trajets_mois = km_mois = minutes_mois = cout_autres = co2 = 0

    for mode in modes_pratiques(reponses):
        trajet = trajets[TRAJET_DU_MODE[mode]]
        nombre = jours.count(mode) * trajets_par_jour * valeurs["Semaines par mois travaillé"]
        km = trajet["km"] * nombre
        minutes = trajet["minutes"] * (valeurs[FACTEUR_MARCHE] if mode == MARCHE else 1)
        trajets_mois += nombre
        km_mois += km
        minutes_mois += minutes * nombre
        minutes_par_trajet[mode] = round(minutes)
        non_compte += [element for element in NON_COMPTE.get(mode, []) if element not in non_compte]

        if mode in [VOITURE, COVOITURAGE, MOTO]:
            noms = VALEURS_MOTO if mode == MOTO else CARBURANTS[reponses["carburant"]]
            consommation, prix, entretien, co2_par_km = [valeurs[nom] for nom in noms]
            energie = km * consommation / 100 * prix
            entretien = km * entretien
            if mode == VOITURE:
                voiture = {
                    "carburant": reponses["carburant"],
                    "cout_carburant": round(energie),
                    "cout_usure": round(entretien),
                    "cout_assurance": round(km * valeurs["Assurance voiture"]),
                    "heures_mois": round(minutes * nombre / 60),
                }
                co2 += km * co2_par_km
            elif mode == COVOITURAGE:
                # Moitié-moitié à deux : le coût est le même pour le conducteur et le passager.
                cout_autres += (energie + entretien) * valeurs["Part passager covoiturage"]
                co2 += km * co2_par_km / PERSONNES_EN_COVOITURAGE
            else:
                cout_autres += energie + entretien
                co2 += km * co2_par_km
        elif mode == VELO:
            cout_autres += km * valeurs["Coût vélo"]
            co2 += km * valeurs["CO₂ vélo"]
        elif mode == TRANSPORTS:
            # Un abonnement se paie au mois, quel que soit le nombre de jours. Sans abonnement,
            # l'agent paie des tickets, jamais plus cher que l'abonnement.
            cout = valeurs["Abonnement transports"]
            if reponses["abonnement_pris_en_charge"] == "Oui":
                cout *= 1 - valeurs["Part abonnement remboursée"]
            elif reponses["abonnement_pris_en_charge"] == "Je n'ai pas d'abonnement":
                cout = min(cout, nombre * valeurs["Ticket transports"])
            cout_autres += cout
            co2 += nombre * sum(
                troncon["km"] * valeurs[f"CO₂ {troncon['mode']}"] for troncon in trajet["troncons"]
            )

    parts = ["cout_carburant", "cout_usure", "cout_assurance"]
    cout_mois = round(cout_autres) + (sum(voiture[part] for part in parts) if voiture else 0)
    # En euros, l'année part du montant affiché par mois : l'agent peut refaire la multiplication.
    # Le temps et le CO₂ sont arrondis à la fin : sur un trajet court, l'écart serait trop grand.
    mois = valeurs["Mois travaillés par an"]
    return {
        "etat": "calcule",
        "semaine": reponses["semaine"],
        "cout_mois": cout_mois,
        "cout_an": round(cout_mois * mois),
        "voiture": voiture,
        "cout_autres_modes": round(cout_autres),
        "heures_mois": round(minutes_mois / 60),
        "heures_an": round(minutes_mois / 60 * mois),
        "co2_mois": round(co2),
        "co2_an": round(co2 * mois),
        "km_mois": round(km_mois),
        "trajets_mois": round(trajets_mois),
        "minutes_par_trajet": minutes_par_trajet,
        "non_compte": non_compte,
    }
