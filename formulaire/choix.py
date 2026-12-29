"""Listes de choix du formulaire (maquette V16). Une seule liste par question, ici."""

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi"]

VOITURE, COVOITURAGE, VELO = "Voiture seule", "Covoiturage", "Vélo / trottinette"
TRANSPORTS, MARCHE, MOTO = "Transports en commun", "Marche", "Moto"
TELETRAVAIL, PAS_DE_DEPLACEMENT = "Télétravail", "Pas de déplacement"

MODES = [
    VOITURE,
    COVOITURAGE,
    VELO,
    TRANSPORTS,
    MARCHE,
    MOTO,
    TELETRAVAIL,
    PAS_DE_DEPLACEMENT,
]

FIXE, SOUPLE = "Fixe", "Souple"

# Texte affiché, quand il est plus long que la valeur enregistrée.
LIBELLES = {
    PAS_DE_DEPLACEMENT: "Pas de déplacement (jour non travaillé)",
    SOUPLE: "Souple (± 15 min)",
}
MODES_SANS_TRAJET = [TELETRAVAIL, PAS_DE_DEPLACEMENT]
# Modes qui font apparaître la question du carburant.
MODES_AVEC_CARBURANT = [VOITURE, COVOITURAGE, MOTO]

CARBURANTS = ["Essence", "Diesel", "Éthanol E85", "Électrique", "GPL", "Hybride"]

FORFAIT_MOBILITES_DURABLES = ["Oui", "Non", "Je ne sais pas"]
ABONNEMENT_PRIS_EN_CHARGE = ["Oui", "Non", "Je n'ai pas d'abonnement"]

CONDUIRE, ETRE_PASSAGER, LES_DEUX = "Conduire", "Être passager", "Les deux"
ROLES = [CONDUIRE, ETRE_PASSAGER, LES_DEUX]
# Rôles qui font apparaître les places et le détour.
ROLES_QUI_CONDUISENT = [CONDUIRE, LES_DEUX]
PLACES = [1, 2, 3]
DETOURS = [5, 10, 15]  # minutes
