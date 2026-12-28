import json
from pathlib import Path

from django.core.management.base import BaseCommand

from donnees_fictives.fabrique import fabriquer

FICHIER = Path(__file__).resolve().parents[2] / "agents.json"


class Command(BaseCommand):
    help = "Fabrique 100 agents fictifs sur deux sites, pour les tests et les démonstrations."

    def add_arguments(self, parser):
        parser.add_argument("--graine", type=int, default=2026, help="Même graine, mêmes agents.")
        parser.add_argument("--sortie", type=Path, default=FICHIER, help="Fichier à écrire.")

    def handle(self, *args, graine, sortie, **options):
        donnees = fabriquer(graine)
        texte = json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"
        sortie.write_text(texte, encoding="utf-8", newline="\n")
        self.stdout.write(f"{len(donnees['agents'])} agents fictifs écrits dans {sortie}")
