"""Met le document Grist en accord avec `structure.py`.

Ajoute ce qui manque, ne supprime rien. Un type différent n'est jamais converti : Grist
pourrait perdre des valeurs. La mise à jour s'arrête alors avant toute écriture.
"""

import json

from base_grist import client


def _type_et_choix(description):
    return (description, None) if isinstance(description, str) else description


def _colonne(nom, description):
    type_, choix = _type_et_choix(description)
    reglages = {"label": nom.replace("_", " "), "type": type_, "isFormula": False}
    if choix is not None:
        reglages["widgetOptions"] = json.dumps({"choices": choix})
    return {"id": nom, "fields": reglages}


def _est_un_lien(description):
    return _type_et_choix(description)[0].startswith(("Ref:", "RefList:"))


def _options(reglages):
    return json.loads(reglages.get("widgetOptions") or "{}")


def mettre_a_jour(structure):
    """Applique la structure et renvoie la liste de ce qui a changé."""
    existantes = set(client.lire_tables())
    actuelles = {table: client.lire_colonnes(table) for table in structure if table in existantes}

    ecarts = [
        f"{table}.{nom}"
        for table, colonnes in actuelles.items()
        for nom, description in structure[table].items()
        if nom in colonnes
        and (
            colonnes[nom]["type"] != _type_et_choix(description)[0]
            or colonnes[nom].get("isFormula")
        )
    ]
    if ecarts:
        raise client.ErreurGrist(
            f"Type différent de celui du fichier de structure : {', '.join(ecarts)}. "
            "Rien n'a été modifié. À corriger dans Grist ou dans base_grist/structure.py."
        )

    changements = []
    # Les liens viennent dans un second temps : la table visée doit déjà exister.
    for table, colonnes in structure.items():
        if table not in actuelles:
            simples = {nom: d for nom, d in colonnes.items() if not _est_un_lien(d)}
            client.creer_table(table, [_colonne(nom, d) for nom, d in simples.items()])
            actuelles[table] = {nom: _colonne(nom, d)["fields"] for nom, d in simples.items()}
            changements.append(f"table {table} créée")

    for table, colonnes in structure.items():
        manquantes = [nom for nom in colonnes if nom not in actuelles[table]]
        if manquantes:
            client.creer_colonnes(table, [_colonne(nom, colonnes[nom]) for nom in manquantes])
            changements.append(f"{table} : colonnes ajoutées ({', '.join(manquantes)})")

        for nom, description in colonnes.items():
            choix = _type_et_choix(description)[1]
            if choix is None or nom in manquantes:
                continue
            options = _options(actuelles[table][nom])
            presents = options.get("choices") or []
            absents = [c for c in choix if c not in presents]
            if absents:
                # Les choix de l'équipe et les autres options (couleurs…) sont gardés.
                texte = json.dumps({**options, "choices": presents + absents})
                client.modifier_colonnes(table, [{"id": nom, "fields": {"widgetOptions": texte}}])
                changements.append(f"{table}.{nom} : choix ajoutés ({', '.join(absents)})")
    return changements
