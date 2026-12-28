from django import forms
from dsfr.forms import DsfrBaseForm
from dsfr.utils import dsfr_input_class_attr

from formulaire import choix


def options(valeurs, vide=None):
    premiere = [("", vide)] if vide else []
    return premiere + [(valeur, choix.LIBELLES.get(valeur, valeur)) for valeur in valeurs]


class FormulaireSemaine(DsfrBaseForm):
    """Étape 1 : la semaine habituelle, le carburant et les aides perçues."""

    carburant = forms.ChoiceField(
        label="Mon carburant",
        help_text="À remplir si vous venez en voiture, seul ou en covoiturage, ou à moto au moins un jour.",
        choices=options(choix.CARBURANTS, vide="Choisir un carburant"),
        error_messages={"required": "Choisissez votre carburant."},
    )
    forfait_mobilites_durables = forms.ChoiceField(
        label="Je perçois le forfait mobilités durables",
        choices=options(choix.FORFAIT_MOBILITES_DURABLES),
        widget=forms.RadioSelect,
        error_messages={"required": "Dites si vous percevez le forfait mobilités durables."},
    )
    abonnement_pris_en_charge = forms.ChoiceField(
        label="Mon abonnement de transports en commun est pris en charge par mon employeur",
        choices=options(choix.ABONNEMENT_PRIS_EN_CHARGE),
        widget=forms.RadioSelect,
        error_messages={"required": "Dites si votre abonnement est pris en charge."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for jour in choix.JOURS:
            self.fields[jour] = forms.ChoiceField(
                label=jour.capitalize(),
                choices=options(choix.MODES, vide="Choisir un mode"),
                error_messages={"required": f"Choisissez un mode pour {jour}."},
            )
            dsfr_input_class_attr(self[jour])
        self.order_fields(choix.JOURS)

    def champs_des_jours(self):
        return [self[jour] for jour in choix.JOURS]

    def clean(self):
        donnees = super().clean()
        modes = [donnees.get(jour) for jour in choix.JOURS]
        if all(mode in choix.MODES_SANS_TRAJET for mode in modes):
            self.add_error(
                None,
                "Vous n'avez indiqué aucun jour sur site : aucun trajet ne peut être calculé. "
                "Choisissez un mode de déplacement pour au moins un jour.",
            )
        # Sans voiture, covoiturage ni moto, la question n'est pas posée : on ignore son contenu.
        if not any(mode in choix.MODES_AVEC_CARBURANT for mode in modes):
            donnees["carburant"] = None
            self.errors.pop("carburant", None)
        return donnees

    # Passage entre les champs de l'écran et les réponses enregistrées.

    @staticmethod
    def depuis_reponses(reponses):
        return {**reponses, **reponses.get("semaine", {})}

    def reponses(self):
        donnees = self.cleaned_data
        return {
            "semaine": {jour: donnees[jour] for jour in choix.JOURS},
            "carburant": donnees["carburant"],
            "forfait_mobilites_durables": donnees["forfait_mobilites_durables"],
            "abonnement_pris_en_charge": donnees["abonnement_pris_en_charge"],
        }
