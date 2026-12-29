from django import forms
from django.utils import timezone
from dsfr.forms import DsfrBaseForm
from dsfr.utils import dsfr_input_class_attr
from dsfr.widgets import InlineCheckboxSelectMultiple, InlineRadioSelect

from formulaire import choix


def options(valeurs, vide=None):
    premiere = [("", vide)] if vide else []
    return premiere + [(valeur, choix.LIBELLES.get(valeur, valeur)) for valeur in valeurs]


class FormulaireEtape(DsfrBaseForm):
    """Base des trois étapes. `deja` : les réponses déjà enregistrées, toutes étapes confondues."""

    def __init__(self, *args, deja=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.deja = deja or {}

    @classmethod
    def est_complete(cls, reponses):
        """Les réponses enregistrées suffisent-elles pour valider cette étape ?"""
        return cls(cls.depuis_reponses(reponses), deja=reponses).is_valid()

    def retraits(self):
        """Les accords retirés, à enregistrer même si l'écran comporte des erreurs."""
        return {}


class FormulaireSemaine(FormulaireEtape):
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
        reponses = {
            "semaine": {jour: donnees[jour] for jour in choix.JOURS},
            "carburant": donnees["carburant"],
            "forfait_mobilites_durables": donnees["forfait_mobilites_durables"],
            "abonnement_pris_en_charge": donnees["abonnement_pris_en_charge"],
        }
        if choix.VELO not in reponses["semaine"].values():
            # L'étape 3 ne pose plus la question : l'ancienne réponse ne doit pas rester.
            reponses["accompagnement_velo"] = False
        return reponses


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


class FormulaireHoraires(FormulaireEtape):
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

    # Passage entre les champs de l'écran et les réponses enregistrées. « Étape précédente »
    # n'exige pas un écran complet : None veut dire « réponse manquante ou non valable », et
    # remplace l'ancienne. Une contrainte vaut [] si elle est décochée, None s'il manque ses jours.

    @staticmethod
    def depuis_reponses(reponses):
        champs = dict(reponses)
        for moment in ["arrivee", "depart"]:
            souple = reponses.get(f"{moment}_souple")
            if souple is not None:
                champs[moment] = choix.SOUPLE if souple else choix.FIXE
        for moment in ["matin", "soir"]:
            champs[moment] = reponses.get(f"contrainte_{moment}", []) != []
        return champs

    def reponses(self):
        reponses = {}
        for nom in self.fields:
            valeur = self.cleaned_data.get(nom)
            if nom in ["matin", "soir"]:
                continue  # déduit des jours concernés
            if nom in ["heure_arrivee", "heure_depart"]:
                reponses[nom] = valeur.strftime("%H:%M") if valeur else None
            elif nom in ["arrivee", "depart"]:
                reponses[f"{nom}_souple"] = valeur == choix.SOUPLE if valeur else None
            else:
                reponses[nom] = valeur
        return reponses


def champ_si_conduite(label, valeurs, unite, message):
    return forms.TypedChoiceField(
        label=label,
        choices=[(valeur, f"{valeur}{unite}") for valeur in valeurs],
        coerce=int,
        empty_value=None,
        widget=InlineRadioSelect,
        error_messages={"required": message},
    )


class ChampTexteLong(forms.CharField):
    """Le navigateur compte un retour à la ligne pour un caractère, mais en envoie deux."""

    def to_python(self, valeur):
        return super().to_python(valeur).replace("\r\n", "\n")


class FormulaireCollegues(FormulaireEtape):
    """Étape 3 : le covoiturage, l'accompagnement à vélo, la mise en relation et l'accord."""

    role_covoiturage = forms.ChoiceField(
        label="Pour covoiturer, je peux",
        choices=options(choix.ROLES),
        widget=InlineRadioSelect,
        error_messages={"required": "Dites si vous pouvez conduire, être passager, ou les deux."},
    )
    places = champ_si_conduite(
        "Places disponibles si je conduis", choix.PLACES, "", "Choisissez un nombre de places."
    )
    detour_minutes = champ_si_conduite(
        "Détour accepté si je conduis", choix.DETOURS, " min", "Choisissez le détour accepté."
    )
    accompagnement_velo = forms.BooleanField(
        label="Je peux accompagner un collègue pour un premier trajet à vélo", required=False
    )
    refus_mise_en_relation = forms.BooleanField(
        label="Je ne veux pas être mis en relation avec des collègues",
        help_text="Vous ne serez proposé à personne et vous ne pourrez pas proposer de trajet.",
        required=False,
    )
    precisions = ChampTexteLong(
        label="Précisions complémentaires (facultatif)",
        help_text="N'écrivez rien sur votre santé, ni sur une autre personne. 500 caractères au plus.",
        widget=forms.Textarea(attrs={"rows": 3}),
        max_length=500,
        required=False,
    )
    accord_donnees = forms.BooleanField(
        label="J'accepte le traitement de mes données (RGPD)",
        error_messages={
            "required": "Pour voir votre bilan, vous devez accepter le traitement de vos données."
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Sans jour à vélo, la question n'est pas posée.
        if choix.VELO not in self.deja.get("semaine", {}).values():
            del self.fields["accompagnement_velo"]

    def clean(self):
        donnees = super().clean()
        if donnees.get("role_covoiturage") not in choix.ROLES_QUI_CONDUISENT:
            # Les places et le détour ne sont pas demandés : on ignore leur contenu.
            for nom in ["places", "detour_minutes"]:
                donnees[nom] = None
                self.errors.pop(nom, None)
        for numero, etape in [(1, FormulaireSemaine), (2, FormulaireHoraires)]:
            if not etape.est_complete(self.deja):
                self.add_error(
                    None,
                    f"Il manque des réponses à l'étape {numero}. "
                    "Revenez-y avec le bouton «\u00a0Étape précédente\u00a0».",
                )
        return donnees

    def premier_champ_en_erreur(self):
        # None : l'erreur porte sur les étapes d'avant, le message est en haut de l'écran.
        return next((nom for nom in self.fields if nom in self.errors), None)

    # Passage entre les champs de l'écran et les réponses enregistrées.

    @staticmethod
    def depuis_reponses(reponses):
        return {**reponses, "refus_mise_en_relation": reponses.get("mise_en_relation") is False}

    def reponses(self):
        donnees = self.cleaned_data
        reponses = {
            "role_covoiturage": donnees.get("role_covoiturage"),
            "places": donnees.get("places"),
            "detour_minutes": donnees.get("detour_minutes"),
            "accompagnement_velo": donnees.get("accompagnement_velo", False),
            "mise_en_relation": not donnees["refus_mise_en_relation"],
            "precisions": donnees.get("precisions", ""),
            "accord_donnees": donnees.get("accord_donnees", False),
        }
        # Chaque choix porte la date où il a été fait ; le confirmer plus tard ne la change pas.
        for nom in ["mise_en_relation", "accord_donnees"]:
            date = self.deja.get(f"{nom}_le")
            if not date or self.deja.get(nom) != reponses[nom]:
                date = timezone.localdate().isoformat()
            reponses[f"{nom}_le"] = date
        return reponses

    def retraits(self):
        reponses = self.reponses()
        retires = {}
        for nom in ["mise_en_relation", "accord_donnees"]:
            if self.deja.get(nom) and not reponses[nom]:
                retires |= {nom: False, f"{nom}_le": reponses[f"{nom}_le"]}
        if "accord_donnees" in retires:
            retires["formulaire_termine"] = False
        return retires
