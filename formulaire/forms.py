from django import forms
from dsfr.forms import DsfrBaseForm
from dsfr.utils import dsfr_input_class_attr
from dsfr.widgets import InlineCheckboxSelectMultiple, InlineRadioSelect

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

    def premier_champ_en_erreur(self):
        # Une erreur sur toute la semaine ramène au premier jour.
        if self.non_field_errors():
            return choix.JOURS[0]
        return next(nom for nom in self.fields if nom in self.errors)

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


def champ_heure(label, message):
    return forms.TimeField(
        label=label,
        widget=forms.TimeInput(format="%H:%M", attrs={"type": "time"}),
        error_messages={"required": message, "invalid": message},
    )


def champ_souplesse(label, message):
    return forms.ChoiceField(
        label=label,
        choices=options([choix.FIXE, choix.SOUPLE]),
        widget=InlineRadioSelect,
        error_messages={"required": message},
    )


def champ_jours(label):
    return forms.MultipleChoiceField(
        label=label,
        choices=[(jour, jour.capitalize()) for jour in choix.JOURS],
        widget=InlineCheckboxSelectMultiple,
        required=False,
    )


class FormulaireHoraires(DsfrBaseForm):
    """Étape 2 : les horaires et les contraintes. Les contraintes sont facultatives."""

    heure_arrivee = champ_heure("J'arrive au travail à", "Indiquez votre heure d'arrivée.")
    arrivee = champ_souplesse(
        "Mon heure d'arrivée est", "Dites si votre heure d'arrivée est fixe ou souple."
    )
    heure_depart = champ_heure("Je repars du travail à", "Indiquez votre heure de départ.")
    depart = champ_souplesse(
        "Mon heure de départ est", "Dites si votre heure de départ est fixe ou souple."
    )
    matin = forms.BooleanField(
        label="J'ai parfois une contrainte le matin (ex. : enfants)", required=False
    )
    contrainte_matin = champ_jours("Jours concernés le matin")
    soir = forms.BooleanField(
        label="J'ai parfois une contrainte le soir (ex. : activité)", required=False
    )
    contrainte_soir = champ_jours("Jours concernés le soir")
    retour_le_midi = forms.BooleanField(
        label="Je rentre parfois chez moi le midi", required=False
    )
    covoiturage_aller_seulement = forms.BooleanField(
        label="Covoiturer à l'aller seulement me conviendrait",
        help_text="Retour par mes propres moyens.",
        required=False,
    )
    deplacements_professionnels = forms.BooleanField(
        label="J'ai des déplacements professionnels en journée avec ma voiture", required=False
    )

    def clean(self):
        donnees = super().clean()
        arrivee, depart = donnees.get("heure_arrivee"), donnees.get("heure_depart")
        if arrivee and depart and depart <= arrivee:
            self.add_error("heure_depart", "L'heure de départ doit être après l'heure d'arrivée.")
        for moment in ["matin", "soir"]:
            jours = f"contrainte_{moment}"
            if not donnees[moment]:
                # Case décochée : les jours ne sont pas demandés, on ignore leur contenu.
                donnees[jours] = []
                self.errors.pop(jours, None)
            elif not donnees.get(jours) and jours not in self.errors:
                self.add_error(jours, "Choisissez au moins un jour, ou décochez la contrainte.")
        return donnees

    def premier_champ_en_erreur(self):
        return next(nom for nom in self.fields if nom in self.errors)

    # Passage entre les champs de l'écran et les réponses enregistrées.

    @staticmethod
    def depuis_reponses(reponses):
        if "heure_arrivee" not in reponses:
            return {}
        return {
            **reponses,
            "arrivee": choix.SOUPLE if reponses["arrivee_souple"] else choix.FIXE,
            "depart": choix.SOUPLE if reponses["depart_souple"] else choix.FIXE,
            "matin": bool(reponses["contrainte_matin"]),
            "soir": bool(reponses["contrainte_soir"]),
        }

    def reponses(self):
        donnees = self.cleaned_data
        return {
            "heure_arrivee": donnees["heure_arrivee"].strftime("%H:%M"),
            "arrivee_souple": donnees["arrivee"] == choix.SOUPLE,
            "heure_depart": donnees["heure_depart"].strftime("%H:%M"),
            "depart_souple": donnees["depart"] == choix.SOUPLE,
            "contrainte_matin": donnees["contrainte_matin"],
            "contrainte_soir": donnees["contrainte_soir"],
            "retour_le_midi": donnees["retour_le_midi"],
            "covoiturage_aller_seulement": donnees["covoiturage_aller_seulement"],
            "deplacements_professionnels": donnees["deplacements_professionnels"],
        }
