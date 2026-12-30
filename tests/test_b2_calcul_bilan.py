"""Tests du ticket B2 (n° 29) : calcul du bilan.

Les résultats attendus ont été calculés à la main, avec les valeurs de départ de `Parametres`
et le trajet fictif : 10 km en 20 min (voiture) ou 40 min (vélo) ; en transports, 3 km de bus
et 8 km de TER en 35 min. Un jour par semaine = 2 trajets × 4 semaines = 8 trajets par mois.
"""

import pytest

from base_grist import client, parametres
from base_grist.mise_a_jour import mettre_a_jour
from base_grist.structure import TABLES
from bilan import bilans, calcul, trajets
from formulaire import reponses
from formulaire.choix import CARBURANTS, JOURS, MODES, MODES_SANS_TRAJET

AGENT = "A001"
MODES_AVEC_TRAJET = [mode for mode in MODES if mode not in MODES_SANS_TRAJET]
QUATRE_JOURS_EN_VOITURE = dict.fromkeys(JOURS, "Voiture seule") | {"jeudi": "Vélo / trottinette"}


@pytest.fixture(autouse=True)
def memoire_vide():
    reponses._en_memoire.clear()
    yield
    reponses._en_memoire.clear()


def bilan_de(semaine, **autres):
    if isinstance(semaine, str):
        semaine = dict.fromkeys(JOURS, semaine)
    donnees = {"carburant": "Diesel", "abonnement_pris_en_charge": "Non", "formulaire_termine": True}
    reponses.enregistrer(AGENT, donnees | {"semaine": semaine} | autres)
    return bilans.lire(AGENT)


def test_b2_01_le_bilan_est_celui_calcule_a_la_main():
    # Voiture : 32 trajets, 320 km. Vélo : 8 trajets, 80 km.
    assert bilan_de(QUATRE_JOURS_EN_VOITURE) == {
        "etat": "calcule",
        "semaine": QUATRE_JOURS_EN_VOITURE,
        "voiture": {
            "carburant": "Diesel",
            "cout_carburant": 37,  # 320 × 5,9 ÷ 100 × 1,943 = 36,7
            "cout_usure": 35,  # 320 × 0,11 = 35,2
            "cout_assurance": 8,  # 320 × 0,025
            "heures_mois": 11,  # 32 × 20 min = 10 h 40
        },
        "cout_autres_modes": 2,  # 80 × 0,03 = 2,4
        "cout_mois": 82,
        "cout_an": 820,
        "heures_mois": 16,  # 10 h 40 + 8 × 40 min
        "heures_an": 160,
        "co2_mois": 82,  # 320 × 0,2557 + 80 × 0,0002
        "co2_an": 818,
        "km_mois": 400,
        "trajets_mois": 40,
        "minutes_par_trajet": {"Voiture seule": 20, "Vélo / trottinette": 40},
        "non_compte": [
            "L'achat de la voiture",
            "Le stationnement et les péages",
            "Le temps pour se garer",
            "L'achat du vélo ou de la trottinette",
        ],
    }


def test_b2_01_rentrer_le_midi_compte_un_deuxieme_aller_retour():
    bilan = bilan_de(QUATRE_JOURS_EN_VOITURE, retour_le_midi=True)
    assert (bilan["trajets_mois"], bilan["km_mois"], bilan["heures_mois"]) == (80, 800, 32)
    # 73,4 + 70,4 + 16 pour la voiture, 4,8 pour le vélo.
    assert (bilan["cout_mois"], bilan["cout_an"]) == (73 + 70 + 16 + 5, 1640)
    # Le télétravail ne donne aucun trajet, même le midi.
    semaine = dict.fromkeys(JOURS, "Télétravail") | {"lundi": "Marche"}
    assert bilan_de(semaine, retour_le_midi=True)["trajets_mois"] == 16


@pytest.mark.parametrize(
    ("carburant", "parts", "co2"),
    [
        ("Essence", (51, 44, 10), 119),
        ("Diesel", (46, 44, 10), 102),
        ("Éthanol E85", (29, 44, 10), 72),
        ("Électrique", (14, 28, 10), 47),
        ("GPL", (34, 44, 10), 103),
        ("Hybride", (39, 44, 10), 97),
    ],
)
def test_b2_02_les_trois_parts_de_la_voiture_font_le_total(carburant, parts, co2):
    bilan = bilan_de("Voiture seule", carburant=carburant)
    voiture = bilan["voiture"]
    assert (voiture["cout_carburant"], voiture["cout_usure"], voiture["cout_assurance"]) == parts
    assert bilan["cout_mois"] == sum(parts)
    assert bilan["cout_an"] == 10 * sum(parts)
    assert bilan["co2_mois"] == co2


def test_b2_02_chaque_carburant_du_formulaire_a_ses_valeurs():
    assert set(calcul.CARBURANTS) == set(CARBURANTS)
    for noms in [*calcul.CARBURANTS.values(), calcul.VALEURS_MOTO]:
        assert set(noms) <= parametres.NOMS


@pytest.mark.parametrize(
    ("mode", "cout", "heures", "co2"),
    [
        ("Covoiturage", 45, 13, 51),  # moitié de l'énergie et de l'entretien, moitié du CO₂
        ("Vélo / trottinette", 12, 27, 0),
        ("Transports en commun", 41, 23, 24),
        ("Marche", 0, 93, 0),  # 40 min à vélo × 3,5 = 140 min
        ("Scooter / moto", 43, 13, 35),
    ],
)
def test_b2_03_sans_voiture_seule_le_bilan_porte_sur_les_modes_actuels(mode, cout, heures, co2):
    bilan = bilan_de(mode)
    assert bilan["voiture"] is None
    assert (bilan["cout_mois"], bilan["heures_mois"], bilan["co2_mois"]) == (cout, heures, co2)


def test_b2_03_chaque_mode_donne_des_nombres():
    for mode in MODES_AVEC_TRAJET:
        bilan = bilan_de(mode)
        for nom in ["cout", "heures", "co2"]:
            assert type(bilan[f"{nom}_mois"]) is type(bilan[f"{nom}_an"]) is int, mode
        assert bilan["cout_an"] == 10 * bilan["cout_mois"], mode
        assert type(bilan["minutes_par_trajet"][mode]) is int, mode


@pytest.mark.parametrize("prise_en_charge, cout", [("Oui", 10), ("Non", 41)])
def test_b2_03_l_abonnement_se_paie_au_mois_moins_la_part_remboursee(prise_en_charge, cout):
    un_jour = dict.fromkeys(JOURS, "Télétravail") | {"lundi": "Transports en commun"}
    for semaine in [un_jour, "Transports en commun"]:
        bilan = bilan_de(semaine, abonnement_pris_en_charge=prise_en_charge)
        assert bilan["cout_mois"] == cout


@pytest.mark.parametrize("jours, cout", [(1, 16), (2, 32), (3, 41), (5, 41)])
def test_b2_03_sans_abonnement_des_tickets_au_plus_le_prix_de_l_abonnement(jours, cout):
    semaine = dict.fromkeys(JOURS, "Télétravail")
    semaine |= dict.fromkeys(JOURS[:jours], "Transports en commun")
    bilan = bilan_de(semaine, abonnement_pris_en_charge="Je n'ai pas d'abonnement")
    assert bilan["cout_mois"] == cout  # 8 trajets à 2 € par jour de la semaine


def test_b2_03_voiture_covoiturage_et_transports_s_additionnent():
    semaine = dict.fromkeys(JOURS, "Voiture seule")
    semaine |= {"jeudi": "Covoiturage", "vendredi": "Transports en commun"}
    bilan = bilan_de(semaine, abonnement_pris_en_charge="Oui")
    # Voiture, 240 km : 27,5 + 26,4 + 6. Covoiturage, 80 km : (9,2 + 8,8) ÷ 2. Abonnement : 10,25.
    assert bilan["voiture"]["cout_carburant"] == 28
    assert bilan["cout_mois"] == 28 + 26 + 6 + 19
    assert bilan["co2_mois"] == 76  # 61,4 + 10,2 + 4,7


def test_b2_03_un_scooter_est_compte_a_l_essence_et_l_agent_le_lit():
    electrique = bilan_de("Scooter / moto", carburant="Électrique")
    assert electrique == bilan_de("Scooter / moto", carburant="Essence")
    assert any("de l'essence est comptée pour tous" in x for x in electrique["non_compte"])


def test_b2_03_l_annee_d_un_trajet_court_n_est_pas_perdue_dans_l_arrondi(monkeypatch):
    monkeypatch.setattr(trajets, "lire", lambda agent: {"voiture": {"km": 2, "minutes": 3}})
    bilan = bilan_de(dict.fromkeys(JOURS, "Télétravail") | {"lundi": "Voiture seule"})
    assert (bilan["heures_mois"], bilan["heures_an"]) == (0, 4)  # 80 trajets de 3 min


@pytest.mark.parametrize(
    ("mode", "manquant"), [("Transports en commun", "transports"), ("Marche", "velo")]
)
def test_b2_04_chaque_mode_attend_son_trajet(monkeypatch, mode, manquant):
    connus = trajets.lire(AGENT)
    del connus[manquant]
    monkeypatch.setattr(trajets, "lire", lambda agent: connus)
    assert bilan_de(mode) == {"etat": "en_attente"}


@pytest.mark.parametrize("manquant", ["voiture", "velo"])
def test_b2_04_sans_tous_les_trajets_le_bilan_est_en_attente(monkeypatch, manquant):
    connus = trajets.lire(AGENT)
    del connus[manquant]
    monkeypatch.setattr(trajets, "lire", lambda agent: connus)
    assert bilan_de(QUATRE_JOURS_EN_VOITURE) == {"etat": "en_attente"}
    # Un trajet dont l'agent ne se sert pas ne bloque rien.
    assert bilan_de("Transports en commun")["etat"] == "calcule"


@pytest.fixture
def base(grist, settings):
    """Les réponses et les valeurs de calcul dans le faux Grist."""
    settings.REPONSES_EN_MEMOIRE = False
    mettre_a_jour(TABLES)
    parametres.completer()
    client.ajouter_ligne("Agents", {"Identifiant_ProConnect": AGENT})
    return grist


def test_b2_05_le_bilan_suit_les_reponses_et_les_parametres(base):
    assert bilan_de(QUATRE_JOURS_EN_VOITURE)["cout_mois"] == 82
    assert bilan_de("Voiture seule")["cout_mois"] == 100

    prix = next(x for x in base.lignes["Parametres"] if x["fields"]["Nom"] == "Prix diesel")
    prix["fields"]["Valeur"] = 3.0
    base.ecritures.clear()
    assert bilans.lire(AGENT)["voiture"]["cout_carburant"] == 71  # 400 × 5,9 ÷ 100 × 3
    assert base.ecritures == [], "le bilan n'est enregistré nulle part"


def test_b2_06_une_valeur_inutilisable_ne_donne_aucun_montant(base, client):
    bilan_de("Voiture seule")
    valeurs = {x["fields"]["Nom"]: x["fields"] for x in base.lignes["Parametres"]}
    valeurs["Prix E85"]["Valeur"] = None  # sans effet sur un agent qui roule au diesel
    assert client.get("/mon-bilan/").status_code == 200
    valeurs["Prix diesel"]["Valeur"] = None
    page = client.get("/mon-bilan/")
    assert page.status_code == 503
    assert "€" not in page.content.decode()


@pytest.mark.parametrize(
    "ligne", [("Semaine_type", {"Mode": "Moto"}), ("Reponses", {"Carburant": ""})], ids=["mode", "carburant"]
)
def test_b2_06_une_reponse_inconnue_dans_grist_ne_donne_aucun_montant(base, client, ligne):
    bilan_de("Voiture seule")
    table, valeurs = ligne
    base.lignes[table][0]["fields"].update(valeurs)
    assert client.get("/mon-bilan/").status_code == 503


def test_b2_06_un_jour_ou_une_aide_manquante_ne_donne_aucun_montant(base, client):
    bilan_de("Transports en commun")
    base.lignes["Reponses"][0]["fields"]["Abonnement_pris_en_charge"] = ""
    assert client.get("/mon-bilan/").status_code == 503
    bilan_de("Voiture seule")
    assert client.get("/mon-bilan/").status_code == 200
    base.lignes["Semaine_type"].pop()
    assert client.get("/mon-bilan/").status_code == 503
