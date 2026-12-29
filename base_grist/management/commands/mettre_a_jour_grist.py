from django.core.management.base import BaseCommand, CommandError

from base_grist import client
from base_grist.mise_a_jour import mettre_a_jour
from base_grist.structure import TABLES


class Command(BaseCommand):
    help = "Crée dans Grist les tables et colonnes de base_grist/structure.py qui manquent."

    def add_arguments(self, parser):
        parser.add_argument("--oui", action="store_true", help="Ne pas demander de confirmation.")

    def handle(self, *args, **options):
        try:
            self.stdout.write(f"Document : {client.nom_du_document()}")
            if not options["oui"]:
                self.confirmer()
            changements = mettre_a_jour(TABLES)
        except client.ErreurGrist as erreur:
            raise CommandError(str(erreur)) from None
        for changement in changements:
            self.stdout.write(f"- {changement}")
        self.stdout.write("Mise à jour terminée." if changements else "Déjà à jour : rien à modifier.")

    def confirmer(self):
        """Laisse vérifier le nom du document avant d'y écrire."""
        try:
            reponse = input("Est-ce le bon document ? (oui/non) ")
        except EOFError:
            reponse = ""
        if reponse.strip().lower() != "oui":
            raise CommandError("Arrêt demandé : rien n'a été modifié.")
