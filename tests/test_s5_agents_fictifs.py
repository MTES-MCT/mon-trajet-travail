"""Tests du ticket S5 (n° 8) : jeu de données fictives."""

import json
import re
from collections import Counter

import pytest
from django.core.management import call_command

from donnees_fictives.fabrique import distance_km, fabriquer
from donnees_fictives.management.commands.fabriquer_agents_fictifs import FICHIER

MODES_DU_FORMULAIRE = {
    "Voiture seule",
    "Covoiturage",
    "Vélo / trottinette",
    "Transports en commun",
    "Marche",
    "Scooter / moto",
    "Télétravail",
    "Pas de déplacement",
}
JOURS_SANS_TRAJET = {"Télétravail", "Pas de déplacement"}


@pytest.fixture(scope="module")
def donnees():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def mode_principal(agent):
    trajets = [mode for mode in agent["semaine"].values() if mode not in JOURS_SANS_TRAJET]
    return Counter(trajets).most_common(1)[0][0]


def test_s5_01_meme_graine_meme_fichier(tmp_path, donnees):
    fichiers = [tmp_path / "un.json", tmp_path / "deux.json"]
    for fichier in fichiers:
        call_command("fabriquer_agents_fictifs", sortie=fichier, verbosity=0)
    assert fichiers[0].read_bytes() == fichiers[1].read_bytes()
    # Le fichier du dépôt est bien celui que produit la commande.
    assert json.loads(fichiers[0].read_text(encoding="utf-8")) == donnees
    assert fabriquer(1)["agents"] != fabriquer(2)["agents"]


def test_s5_01_cent_agents_sur_deux_sites(donnees):
    assert len(donnees["agents"]) == 100
    assert len({agent["id"] for agent in donnees["agents"]}) == 100
    sites = {site["nom"]: site["administrations"] for site in donnees["sites"]}
    assert len(sites) == 2
    assert {agent["site"] for agent in donnees["agents"]} == set(sites)
    assert all(agent["administration"] in sites[agent["site"]] for agent in donnees["agents"])


def test_s5_02_aucune_adresse_ni_aucun_telephone_reel(donnees):
    for agent in donnees["agents"]:
        assert agent["email"].endswith("@exemple.invalid")
        assert re.fullmatch(r"06 39 98 \d\d \d\d", agent["telephone"])
        assert agent["domicile"]["adresse"].startswith("Adresse fictive")
        for coordonnee in (agent["domicile"]["latitude"], agent["domicile"]["longitude"]):
            assert coordonnee == round(coordonnee, 3)  # une centaine de mètres
    # Rien d'autre ne ressemble à une adresse e-mail ou à un téléphone dans le fichier.
    texte = FICHIER.read_text(encoding="utf-8")
    assert texte.count("@") == texte.count("@exemple.invalid") == 100
    numeros = re.findall(r"(?<!\d)(?:0|\+33 ?)[1-9](?:[ .-]?\d\d){4}(?!\d)", texte)
    assert len(numeros) == 100
    assert all(numero.startswith("06 39 98") for numero in numeros)


def test_s5_03_un_tiers_vient_seul_en_voiture_et_chaque_mode_est_represente(donnees):
    principaux = Counter(mode_principal(agent) for agent in donnees["agents"])
    assert 28 <= principaux["Voiture seule"] <= 38
    assert set(principaux) == MODES_DU_FORMULAIRE - JOURS_SANS_TRAJET
    tous = {mode for agent in donnees["agents"] for mode in agent["semaine"].values()}
    assert tous == MODES_DU_FORMULAIRE


@pytest.mark.parametrize("graine", [2026, 1, 2, 3])
def test_s5_04_les_cas_limites_sont_presents(graine):
    agents = fabriquer(graine)["agents"]

    effectifs = Counter((agent["site"], agent["administration"]) for agent in agents)
    assert 0 < min(effectifs.values()) < 5

    def collegue_le_plus_proche(agent):
        return min(
            distance_km(agent["domicile"], autre["domicile"])
            for autre in agents
            if autre is not agent and autre["site"] == agent["site"]
        )

    assert max(collegue_le_plus_proche(agent) for agent in agents) > 5
    assert any(agent["distance_estimee_km"] == 12 for agent in agents)
    assert any(not agent["transports_en_commun_possibles"] for agent in agents)


@pytest.mark.parametrize("graine", [2026, 1, 2, 3])
def test_s5_05_les_reponses_sont_coherentes(graine):
    for agent in fabriquer(graine)["agents"]:
        modes = set(agent["semaine"].values())
        assert modes - JOURS_SANS_TRAJET, "au moins un jour sur site"
        assert agent["heure_arrivee"] < agent["heure_depart"]
        if "Transports en commun" in modes:
            assert agent["transports_en_commun_possibles"]
        assert bool(agent["carburant"]) == bool(modes & {"Voiture seule", "Covoiturage", "Scooter / moto"})
        assert (agent["places"] is None) == (agent["role_covoiturage"] == "Être passager")
        if agent["role_covoiturage"] != "Être passager" or agent["deplacements_professionnels"]:
            assert modes & {"Voiture seule", "Covoiturage"}, "il faut une voiture"
        assert not any("sante" in cle or "handicap" in cle for cle in agent)
