from django.core.management.base import BaseCommand, CommandError

from base_grist import controle
from base_grist.client import ErreurGrist


class Command(BaseCommand):
    help = "Vérifie qu'un visiteur sans clé n'obtient rien du document Grist."

    def add_arguments(self, parser):
        parser.add_argument(
            "--document-de-test",
            action="store_true",
            help="Essaie aussi d'ajouter des lignes vides. Jamais sur le vrai document.",
        )

    def handle(self, *args, **options):
        try:
            essais = controle.controler(essayer_d_ecrire=options["document_de_test"])
        except ErreurGrist as erreur:
            raise CommandError(str(erreur)) from None
        for quoi, verdict, code in essais:
            self.stdout.write(f"- {quoi} : {verdict} ({code})")
        for verdict in (controle.OUVERT, controle.NON_VERIFIE):
            concernes = [quoi for quoi, obtenu, _ in essais if obtenu == verdict]
            if concernes:
                raise CommandError(
                    f"{verdict} sans clé : {', '.join(concernes)}. Que faire : docs/FAQ_PROBLEMES.md."
                )
        self.stdout.write("Le document est fermé aux visiteurs sans clé.")
