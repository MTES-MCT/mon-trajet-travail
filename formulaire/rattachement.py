"""L'administration et le site de l'agent.

PROVISOIRE : le rattachement arrive avec le ticket C2. En attendant, cette fonction lit les
agents fictifs. Pour brancher le vrai rattachement, seule cette fonction change.
"""

import json
from pathlib import Path

import donnees_fictives

FICHIER = Path(donnees_fictives.__file__).parent / "agents.json"


def lire(agent):
    """{"administration": nom, "site": {"nom", "adresse", "latitude", "longitude", …}}."""
    donnees = json.loads(FICHIER.read_text(encoding="utf-8"))
    fiche = next(a for a in donnees["agents"] if a["id"] == agent)
    site = next(s for s in donnees["sites"] if s["nom"] == fiche["site"])
    return {"administration": fiche["administration"], "site": site}
