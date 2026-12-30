"""Adresses inventées et faux service d'adresses, pour les tests du formulaire."""

import pytest

from formulaire import adresses, rattachement

DOMICILE = {"adresse": "8 Rue des Exemples 02000 Laon", "latitude": 49.553, "longitude": 3.747}
RUE = {"adresse": "Rue des Exemples 02000 Laon", "latitude": 49.552, "longitude": 3.746}
# À environ 500 m du site, puis à environ 9 km.
ANNEXE = {"adresse": "3 Rue de l'Annexe 02000 Laon", "latitude": 49.5685, "longitude": 3.62}
LOIN = {"adresse": "3 Rue du Lointain 02000 Laon", "latitude": 49.645, "longitude": 3.62}

SITE = {
    cle: valeur
    for cle, valeur in rattachement.lire("A001")["site"].items()
    if cle in ["adresse", "latitude", "longitude"]
}


@pytest.fixture
def faux_service(monkeypatch):
    """Rend les adresses inventées qui contiennent le texte. Garde la liste des textes reçus."""
    recus = []

    def chercher(texte):
        recus.append(texte)
        connues = [DOMICILE, RUE, ANNEXE, LOIN]
        return [a for a in connues if texte.strip().casefold() in a["adresse"].casefold()]

    monkeypatch.setattr(adresses, "chercher", chercher)
    return recus
