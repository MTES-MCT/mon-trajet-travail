"""Listes de choix du formulaire (maquette V16). Une seule liste par question, ici."""

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi"]

VOITURE, COVOITURAGE, VELO = "Voiture seule", "Covoiturage", "Vélo / trottinette"
TRANSPORTS, MARCHE, MOTO = "Transports en commun", "Marche", "Scooter / moto"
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
# Modes qui font apparaître les contraintes utiles au covoiturage.
MODES_AVEC_CONTRAINTES = [VOITURE, COVOITURAGE]

CARBURANTS = ["Essence", "Diesel", "Éthanol E85", "Électrique", "GPL", "Hybride"]

FORFAIT_MOBILITES_DURABLES = ["Oui", "Non"]
ABONNEMENT_PRIS_EN_CHARGE = ["Oui", "Non", "Je n'ai pas d'abonnement"]
