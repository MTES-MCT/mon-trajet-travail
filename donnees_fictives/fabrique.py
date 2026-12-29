"""Fabrique des agents fictifs pour développer, tester et faire des démonstrations.

Aucune donnée réelle : les domiciles sont des points tirés au hasard autour de deux villes,
et tout le reste est inventé. Même graine, mêmes agents.
"""

import math
import random

from formulaire.choix import (
    ABONNEMENT_PRIS_EN_CHARGE,
    CARBURANTS,
    COVOITURAGE,
    FORFAIT_MOBILITES_DURABLES,
    JOURS,
    MARCHE,
    MOTO,
    PAS_DE_DEPLACEMENT,
    TELETRAVAIL,
    TRANSPORTS,
    VELO,
    VOITURE,
)

# Distance du domicile au travail, à vol d'oiseau, en km (au moins, au plus).
DISTANCES = {
    VOITURE: (3, 20),
    COVOITURAGE: (8, 20),
    VELO: (1, 8),
    TRANSPORTS: (2, 18),
    MARCHE: (0.3, 1.5),
    MOTO: (3, 18),
}

# Un tiers environ des agents viennent seuls en voiture, comme en V1 ; le reste est inventé.
SITES = [
    {
        "nom": "Site fictif de Laon",
        "type": "urbain",
        "latitude": 49.564,
        "longitude": 3.620,
        "administrations": {"Préfecture": 20, "DDT": 17, "DDFIP": 20, "ARS": 3},
        "modes": {VOITURE: 17, COVOITURAGE: 6, VELO: 10, TRANSPORTS: 17, MARCHE: 7, MOTO: 3},
        "part_avec_transports": 0.8,
    },
    {
        "nom": "Site fictif de Vervins",
        "type": "rural",
        "latitude": 49.835,
        "longitude": 3.907,
        "administrations": {"Sous-préfecture": 12, "DDT": 10, "DDFIP": 18},
        "modes": {VOITURE: 16, COVOITURAGE: 7, VELO: 4, TRANSPORTS: 5, MARCHE: 5, MOTO: 3},
        "part_avec_transports": 0.4,
    },
]

PRENOMS = [
    "Alix", "Ange", "Camille", "Charlie", "Claude", "Dominique", "Eden", "Lou",
    "Louison", "Maxime", "Morgan", "Noa", "Sacha", "Sam", "Swann", "Yaël",
]  # fmt: skip

# Une route est plus longue que la ligne droite : rapport courant, pour une simple estimation.
DETOUR_DE_LA_ROUTE = 1.3


def distance_km(a, b):
    """Distance à vol d'oiseau entre deux points (`latitude`, `longitude`)."""
    lat_a, lat_b = math.radians(a["latitude"]), math.radians(b["latitude"])
    ecart_lon = math.radians(b["longitude"] - a["longitude"])
    h = (
        math.sin((lat_b - lat_a) / 2) ** 2
        + math.cos(lat_a) * math.cos(lat_b) * math.sin(ecart_lon / 2) ** 2
    )
    return 2 * 6371 * math.asin(math.sqrt(h))


def point_autour(site, distance, angle):
    """Un point arrondi à une centaine de mètres : il ne désigne aucune maison."""
    nord = distance * math.cos(angle) / 111.2
    est = distance * math.sin(angle) / (111.2 * math.cos(math.radians(site["latitude"])))
    return {
        "latitude": round(site["latitude"] + nord, 3),
        "longitude": round(site["longitude"] + est, 3),
    }


def distance_estimee(site, domicile):
    return round(distance_km(site, domicile) * DETOUR_DE_LA_ROUTE, 1)


def semaine(hasard, mode, a_des_transports):
    """Le mode de chaque jour. Le mode principal reste toujours le plus fréquent."""
    jours = [mode] * 5
    sans_trajet = [TELETRAVAIL] * hasard.choice([0, 1, 1, 2])
    sans_trajet += [PAS_DE_DEPLACEMENT] * hasard.choice([0, 0, 0, 1])
    jours[: len(sans_trajet)] = sans_trajet
    if len(sans_trajet) <= 1 and hasard.random() < 0.3:
        autre = TRANSPORTS if a_des_transports else COVOITURAGE
        jours[-1] = autre if autre != mode else VOITURE
    hasard.shuffle(jours)
    return dict(zip(JOURS, jours))


def heure(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def fabriquer_agent(hasard, numero, site, administration, mode):
    domicile = point_autour(
        site, hasard.uniform(*DISTANCES[mode]), hasard.uniform(0, 2 * math.pi)
    )
    a_des_transports = mode == TRANSPORTS or hasard.random() < site["part_avec_transports"]
    jours = semaine(hasard, mode, a_des_transports)
    modes = set(jours.values())
    carburant = None
    a_une_voiture = bool(modes & {VOITURE, COVOITURAGE})
    if a_une_voiture:
        carburant = hasard.choices(CARBURANTS, weights=[40, 35, 3, 12, 2, 8])[0]
    elif MOTO in modes:
        carburant = "Essence"
    # À moto, on ne prend pas de passagers.
    roles = ["Conduire", "Être passager", "Les deux"] if a_une_voiture else ["Être passager"]
    role = hasard.choice(roles)
    conduit = role != "Être passager"
    arrivee = hasard.randrange(7 * 60 + 30, 9 * 60 + 31, 15)

    def contrainte():
        return sorted(hasard.sample(JOURS, hasard.choice([0, 0, 0, 1, 2])), key=JOURS.index)

    return {
        "id": f"A{numero:03d}",
        "prenom": hasard.choice(PRENOMS),
        # « .invalid » n'existe jamais sur Internet (RFC 2606).
        "email": f"agent.{numero:03d}@exemple.invalid",
        # 06 39 98 XX XX : plage réservée à la fiction par l'Arcep.
        "telephone": f"06 39 98 {numero // 100:02d} {numero % 100:02d}",
        "site": site["nom"],
        "administration": administration,
        "domicile": {"adresse": f"Adresse fictive {numero:03d}", **domicile},
        "distance_estimee_km": distance_estimee(site, domicile),
        "transports_en_commun_possibles": a_des_transports,
        "semaine": jours,
        "carburant": carburant,
        "forfait_mobilites_durables": hasard.choice(FORFAIT_MOBILITES_DURABLES),
        "abonnement_pris_en_charge": (
            hasard.choice(ABONNEMENT_PRIS_EN_CHARGE[:2])
            if TRANSPORTS in modes
            else ABONNEMENT_PRIS_EN_CHARGE[2]
        ),
        "heure_arrivee": heure(arrivee),
        "arrivee_souple": hasard.random() < 0.6,
        "heure_depart": heure(arrivee + hasard.randrange(8 * 60, 9 * 60 + 31, 15)),
        "depart_souple": hasard.random() < 0.6,
        "contrainte_matin": contrainte(),
        "contrainte_soir": contrainte(),
        "retour_le_midi": hasard.random() < 0.1,
        "covoiturage_aller_seulement": hasard.random() < 0.3,
        "deplacements_professionnels": a_une_voiture and hasard.random() < 0.15,
        "role_covoiturage": role,
        "places": hasard.choice([1, 2, 3]) if conduit else None,
        "detour_minutes": hasard.choice([5, 10, 15]) if conduit else None,
        "accompagnement_velo": VELO in modes and hasard.random() < 0.5,
        # Participation par défaut, refus possible dans le profil : un agent sur quatre environ refuse.
        # Deux tirages, comme avant le 29/12, pour ne pas changer les autres agents.
        "mise_en_relation": max(hasard.random(), hasard.random()) < 0.87,
    }


def deplacer(agent, site, distance, angle):
    domicile = point_autour(site, distance, angle)
    agent["domicile"].update(domicile)
    agent["distance_estimee_km"] = distance_estimee(site, domicile)


def fabriquer(graine):
    hasard = random.Random(graine)
    agents = []
    for site in SITES:
        administrations = [nom for nom, n in site["administrations"].items() for _ in range(n)]
        modes = [mode for mode, n in site["modes"].items() for _ in range(n)]
        hasard.shuffle(administrations)
        hasard.shuffle(modes)
        for administration, mode in zip(administrations, modes, strict=True):
            agents.append(fabriquer_agent(hasard, len(agents) + 1, site, administration, mode))

    # Deux cas limites que le hasard ne garantit pas. Les autres sont dans SITES.
    laon, vervins = SITES
    au_seuil = next(a for a in agents if a["site"] == laon["nom"] and VOITURE in a["semaine"].values())
    while au_seuil["distance_estimee_km"] != 12:
        deplacer(au_seuil, laon, 12 / DETOUR_DE_LA_ROUTE, hasard.uniform(0, 2 * math.pi))
    # Plus loin que tous ses collègues (20 km au plus) : aucun à moins de 5 km.
    isole = next(
        a
        for a in agents
        if a["site"] == vervins["nom"]
        and VOITURE in a["semaine"].values()
        and not a["transports_en_commun_possibles"]
    )
    deplacer(isole, vervins, 28, math.pi / 2)

    return {
        "avertissement": "Données entièrement fictives. Ne pas modifier à la main : voir README.md.",
        "graine": graine,
        "sites": [
            {
                **{cle: site[cle] for cle in ("nom", "type", "latitude", "longitude")},
                "administrations": list(site["administrations"]),
            }
            for site in SITES
        ],
        "agents": agents,
    }
