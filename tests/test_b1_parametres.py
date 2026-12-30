"""Tests du ticket B1 (n° 28) : les valeurs de calcul vivent dans Grist, avec leur source."""

from datetime import date
from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command

from base_grist import parametres

METHODE = Path(__file__).resolve().parent.parent / "docs/METHODE_DE_CALCUL.md"


@pytest.fixture
def base(grist):
    """La base prête, avec les valeurs de départ."""
    mettre_a_jour()
    return grist


def mettre_a_jour():
    sortie = StringIO()
    call_command("mettre_a_jour_grist", oui=True, stdout=sortie)
    return sortie.getvalue()


def ligne(grist, nom):
    return next(x["fields"] for x in grist.lignes["Parametres"] if x["fields"]["Nom"] == nom)


def test_b1_01_chaque_valeur_a_un_nom_une_unite_une_source_et_une_date(base):
    lignes = [x["fields"] for x in base.lignes["Parametres"]]
    assert len(lignes) == len(parametres.DEPART) == len(parametres.NOMS)
    for valeurs in lignes:
        assert all(valeurs[colonne] for colonne in ["Nom", "Valeur", "Unite", "Source", "Date_valeur"])
    for *_, jour in parametres.DEPART:
        assert date.fromisoformat(jour)


def test_b1_02_une_valeur_modifiee_dans_grist_est_utilisee_et_jamais_ecrasee(base):
    assert parametres.lire(["Prix diesel"]) == {"Prix diesel": 1.943}
    ligne(base, "Prix diesel")["Valeur"] = 2.1
    assert parametres.lire(["Prix diesel"]) == {"Prix diesel": 2.1}

    base.ecritures.clear()
    assert "Déjà à jour" in mettre_a_jour()
    assert base.ecritures == []
    assert parametres.lire(["Prix diesel"]) == {"Prix diesel": 2.1}


def test_b1_02_un_parametre_supprime_revient_seul(base):
    ligne(base, "Prix diesel")["Valeur"] = 2.1
    base.lignes["Parametres"] = [
        x for x in base.lignes["Parametres"] if x["fields"]["Nom"] != "Coût vélo"
    ]
    assert "paramètres ajoutés (Coût vélo)" in mettre_a_jour()
    assert parametres.lire(["Prix diesel", "Coût vélo"]) == {"Prix diesel": 2.1, "Coût vélo": 0.03}


@pytest.mark.parametrize(
    "valeur",
    [None, 0, "", "deux euros", True, -1, float("nan")],
    ids=["vide", "zéro", "texte vide", "texte", "case cochée", "négatif", "pas un nombre"],
)
def test_b1_03_une_valeur_inutilisable_est_refusee_et_nommee(base, valeur):
    ligne(base, "Prix diesel")["Valeur"] = valeur
    with pytest.raises(parametres.ParametreInvalide, match="Prix diesel") as refus:
        parametres.lire(["Prix essence", "Prix diesel"])
    assert "Prix essence" not in str(refus.value)


def test_b1_03_un_parametre_absent_ou_en_double_est_refuse_et_nomme(base):
    lignes = base.lignes["Parametres"]
    lignes.append({"id": 999, "fields": dict(ligne(base, "Coût vélo"))})
    lignes.remove(next(x for x in lignes if x["fields"]["Nom"] == "Prix diesel"))
    with pytest.raises(parametres.ParametreInvalide, match="Coût vélo, Prix diesel"):
        parametres.lire(["Coût vélo", "Prix diesel"])


def test_b1_04_le_code_ne_peut_pas_utiliser_un_parametre_hors_de_la_liste(base):
    base.lignes["Parametres"].append({"id": 999, "fields": {"Nom": "Prix fioul", "Valeur": 1}})
    with pytest.raises(parametres.ParametreInvalide, match="Prix fioul"):
        parametres.lire(["Prix fioul"])


def test_b1_05_le_document_de_methode_cite_chaque_valeur():
    texte = METHODE.read_text(encoding="utf-8")
    for nom, valeur, unite, *_ in parametres.DEPART:
        assert f"| {nom} | {f'{valeur:g}'.replace('.', ',')} {unite} |" in texte, nom
