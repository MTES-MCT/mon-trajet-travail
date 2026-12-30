from django import forms
from django.utils import timezone
from dsfr.forms import DsfrBaseForm
from dsfr.utils import dsfr_input_class_attr
from dsfr.widgets import InlineCheckboxSelectMultiple, InlineRadioSelect

from formulaire import adresses, choix


def options(valeurs, vide=None):
    premiere = [("", vide)] if vide else []
    return premiere + [(valeur, choix.LIBELLES.get(valeur, valeur)) for valeur in valeurs]


# Réponses d'un agent à qui l'étape 2 ne demande pas ses contraintes.
SANS_CONTRAINTE = {
    "contrainte_matin": [],
    "contrainte_soir": [],
    "covoiturage_aller_seulement": False,
    "deplacements_professionnels": False,
}


def demande_les_contraintes(reponses):
    """Elles servent au covoiturage : sans jour en voiture, on ne les demande pas."""
    modes = reponses.get("semaine", {}).values()
    return any(mode in choix.MODES_AVEC_CONTRAINTES for mode in modes)


class FormulaireEtape(DsfrBaseForm):
    """Base des étapes. `deja` : les réponses déjà enregistrées, toutes étapes confondues."""

    def __init__(self, *args, deja=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.deja = deja or {}

    @classmethod
    def est_complete(cls, reponses):
        """Les réponses enregistrées suffisent-elles pour valider cette étape ?"""
        return cls(cls.depuis_reponses(reponses), deja=reponses).is_valid()

    def retrait(self):
        """L'accord retiré, s'il y en a un : seule l'étape 2 le demande."""
        return {}


def champ_adresse(label, aide, message):
    # Pas de remplissage par le navigateur : sa liste cacherait nos suggestions.
    return forms.CharField(
        label=label,
        help_text=aide,
        max_length=adresses.LONGUEUR_MAX,
        widget=forms.TextInput(attrs={"autocomplete": "off", "data-adresse": ""}),
        error_messages={"required": message},
    )


class FormulaireSemaine(FormulaireEtape):
    """Étape 1 : les adresses, la semaine habituelle, le carburant et les aides perçues."""

    ADRESSES = ["adresse_depart", "lieu_travail"]

    adresse_depart = champ_adresse(
        "Mon adresse de départ",
        "Jamais affichée. Vos collègues voient une zone de 500\u00a0m. "
        "Tapez le début, puis choisissez dans la liste.",
        "Indiquez votre adresse de départ.",
    )
    lieu_travail = champ_adresse(
        "Mon lieu de travail",
        "L'adresse connue pour votre site. Si vous travaillez ailleurs, corrigez-la.",
        "Indiquez l'adresse de votre lieu de travail.",
    )
    carburant = forms.ChoiceField(
        label="Mon carburant",
        help_text="À remplir si vous venez en voiture, seul ou en covoiturage, ou en scooter ou à moto au moins un jour.",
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

    def __init__(self, *args, site=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.site = site
        if site and not self.initial.get("lieu_travail"):
            self.initial["lieu_travail"] = site["adresse"]
        for jour in choix.JOURS:
            self.fields[jour] = forms.ChoiceField(
                label=jour.capitalize(),
                choices=options(choix.MODES, vide="Choisir un mode"),
                error_messages={"required": f"Choisissez un mode pour {jour}."},
            )
            dsfr_input_class_attr(self[jour])
        self.order_fields([*self.ADRESSES, *choix.JOURS])

    def champs_des_jours(self):
        return [self[jour] for jour in choix.JOURS]

    def adresse_choisie(self, nom, *connues):
        """L'adresse et ses coordonnées, seulement si elle fait partie des suggestions.

        Les coordonnées viennent toujours du service d'adresses, jamais du navigateur.
        """
        texte = self.cleaned_data[nom]
        for connue in connues:  # déjà vérifiée : pas de nouvel appel
            if connue and adresses.meme_adresse(texte, connue["adresse"]):
                return {cle: connue[cle] for cle in ["adresse", "latitude", "longitude"]}
        try:
            trouvees = adresses.chercher(texte)
        except adresses.ServiceIndisponible:
            raise forms.ValidationError(
                "Le service d'adresses ne répond pas. Votre saisie est conservée : "
                "réessayez dans quelques minutes."
            ) from None
        for trouvee in trouvees:
            if adresses.meme_adresse(texte, trouvee["adresse"]):
                return trouvee
        message = "Choisissez une adresse dans la liste proposée pendant la saisie."
        if trouvees:
            message += f" La plus proche\u00a0: «\u00a0{trouvees[0]['adresse']}\u00a0»."
        raise forms.ValidationError(message)

    def clean_adresse_depart(self):
        return self.adresse_choisie("adresse_depart", self.deja.get("adresse_depart"))

    def clean_lieu_travail(self):
        return self.adresse_choisie("lieu_travail", self.site, self.deja.get("lieu_travail"))

    def clean(self):
        donnees = super().clean()
        modes = [donnees.get(jour) for jour in choix.JOURS]
        if all(mode in choix.MODES_SANS_TRAJET for mode in modes):
            self.add_error(
                None,
                "Vous n'avez indiqué aucun jour sur site : aucun trajet ne peut être calculé. "
                "Choisissez un mode de déplacement pour au moins un jour.",
            )
        # Sans voiture, covoiturage, scooter ni moto, la question n'est pas posée : on ignore son contenu.
        if not any(mode in choix.MODES_AVEC_CARBURANT for mode in modes):
            donnees["carburant"] = None
            self.errors.pop("carburant", None)
        return donnees

    def premier_champ_en_erreur(self):
        # Une erreur sur toute la semaine ramène au premier jour.
        semaine = [choix.JOURS[0]] if self.non_field_errors() else []
        return next(nom for nom in self.fields if nom in self.errors or nom in semaine)

    # Passage entre les champs de l'écran et les réponses enregistrées.

    @staticmethod
    def depuis_reponses(reponses):
        champs = {**reponses, **reponses.get("semaine", {})}
        for nom in FormulaireSemaine.ADRESSES:
            if reponses.get(nom):
                champs[nom] = reponses[nom]["adresse"]
        return champs

    def reponses(self):
        donnees = self.cleaned_data
        reponses = {
            "adresse_depart": donnees["adresse_depart"],
            "lieu_travail": donnees["lieu_travail"],
            "semaine": {jour: donnees[jour] for jour in choix.JOURS},
            "carburant": donnees["carburant"],
            "forfait_mobilites_durables": donnees["forfait_mobilites_durables"],
            "abonnement_pris_en_charge": donnees["abonnement_pris_en_charge"],
        }
        if choix.VELO not in reponses["semaine"].values():
            # L'étape 2 ne pose plus la question : l'ancienne réponse ne doit pas rester.
            reponses["accompagnement_velo"] = False
        if not demande_les_contraintes(reponses):
            reponses |= SANS_CONTRAINTE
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


class ChampTexteLong(forms.CharField):
    """Le navigateur compte un retour à la ligne pour un caractère, mais en envoie deux."""

    def to_python(self, valeur):
        return super().to_python(valeur).replace("\r\n", "\n")


class FormulaireHoraires(FormulaireEtape):
    """Étape 2 : les horaires, les contraintes (facultatives) et l'accord sur les données."""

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
        label="Je rentre manger chez moi le midi",
        help_text="Compté pour tous vos jours de travail sur site.",
        required=False,
    )
    covoiturage_aller_seulement = forms.BooleanField(
        label="Covoiturer à l'aller seulement me conviendrait",
        help_text="Retour par mes propres moyens.",
        required=False,
    )
    deplacements_professionnels = forms.BooleanField(
        label="J'ai des déplacements professionnels en journée avec ma voiture", required=False
    )
    accompagnement_velo = forms.BooleanField(
        label="Je peux accompagner un collègue pour un premier trajet à vélo", required=False
    )
    precisions = ChampTexteLong(
        label="Précisions complémentaires (facultatif)",
        help_text="N'écrivez rien sur votre santé, ni sur une autre personne. 500 caractères au plus.",
        widget=forms.Textarea(attrs={"rows": 3}),
        max_length=500,
        required=False,
    )
    accord_donnees = forms.BooleanField(
        label="J'accepte le traitement de mes données (RGPD) et une éventuelle mise en relation "
        "avec des collègues, dans le cadre d'alternatives avantageuses",
        help_text=(
            "Vous pourrez refuser la mise en relation à tout moment dans « Mes alternatives »."
        ),
        error_messages={"required": "Pour voir votre bilan, vous devez donner votre accord."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Sans jour à vélo, la question n'est pas posée.
        if choix.VELO not in self.deja.get("semaine", {}).values():
            del self.fields["accompagnement_velo"]
        if not demande_les_contraintes(self.deja):
            for nom in ["matin", "soir", *SANS_CONTRAINTE]:
                del self.fields[nom]

    def clean(self):
        donnees = super().clean()
        arrivee, depart = donnees.get("heure_arrivee"), donnees.get("heure_depart")
        if arrivee and depart and depart <= arrivee:
            self.add_error("heure_depart", "L'heure de départ doit être après l'heure d'arrivée.")
        for moment in ["matin", "soir"]:
            jours = f"contrainte_{moment}"
            if not donnees.get(moment):
                # Case décochée ou absente : les jours ne sont pas demandés, on ignore leur contenu.
                donnees[jours] = []
                self.errors.pop(jours, None)
            elif not donnees.get(jours) and jours not in self.errors:
                self.add_error(jours, "Choisissez au moins un jour, ou décochez la contrainte.")
        if not FormulaireSemaine.est_complete(self.deja):
            self.add_error(
                None,
                "Il manque des réponses à l'étape 1. "
                "Revenez-y avec le bouton «\u00a0Étape précédente\u00a0».",
            )
        return donnees

    def premier_champ_en_erreur(self):
        # None : l'erreur porte sur l'étape 1, le message est en haut de l'écran.
        return next((nom for nom in self.fields if nom in self.errors), None)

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
        accord = bool(reponses["accord_donnees"])
        # La date est celle du choix ; le confirmer plus tard ne la change pas.
        date = self.deja.get("accord_donnees_le")
        if accord != self.deja.get("accord_donnees", False):
            date = timezone.localdate().isoformat()
        return reponses | {"accord_donnees": accord, "accord_donnees_le": date}

    def retrait(self):
        """L'accord retiré, à enregistrer même si l'écran comporte des erreurs."""
        reponses = self.reponses()
        if not self.deja.get("accord_donnees") or reponses["accord_donnees"]:
            return {}
        return {
            "accord_donnees": False,
            "accord_donnees_le": reponses["accord_donnees_le"],
            "formulaire_termine": False,
        }
