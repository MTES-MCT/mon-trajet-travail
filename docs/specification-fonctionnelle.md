# Spécification fonctionnelle

Ce que fait le service, écran par écran. Ce document se remplit ticket par ticket : chaque Pull Request qui change un comportement met à jour la section concernée. Référence du parcours : maquette V13 (lien dans `docs/DECISIONS.md`).

Pour chaque écran : à quoi il sert, qui le voit, ce qu'on peut y faire, les règles qui s'appliquent (calculs, seuils, confidentialité), les cas particuliers.

## Parcours agent

### 1. Entrée
*À rédiger.*

**Page provisoire (ticket S2).** En attendant l'écran d'accueil de la maquette, l'adresse racine du service affiche une page DSFR :

- l'en-tête de l'État (bloc Marianne) et le nom du service, « Mon Trajet Travail », qui ramène à l'accueil ;
- le titre « Mon Trajet Travail » et la phrase « Le service qui aide les agents publics à changer leur façon de venir au travail. » ;
- le pied de page : rappel du ministère, liens vers les sites publics de référence (info.gouv.fr, service-public.gouv.fr, legifrance.gouv.fr, data.gouv.fr), mention « Accessibilité : non conforme » ;
- deux liens d'évitement au clavier : « Contenu » et « Pied de page ».

Elle ne demande ni connexion ni donnée, et tous ses fichiers (styles, polices, icônes) viennent du serveur du service : aucun site extérieur n'est appelé. Les pages légales (mentions légales, données personnelles, déclaration d'accessibilité) viendront avec leurs propres tickets.

### 2. Connexion (ProConnect)
*À rédiger.*

### 3. Formulaire : votre trajet, vos horaires, avec les autres
*Étape 3 à rédiger.*

**Étape 1, « Mon trajet » : ma semaine habituelle et mon carburant (ticket F2).** L'agent décrit une semaine ordinaire. Adresse de l'écran : `/mon-trajet/`.

- **Ma semaine habituelle** : un mode pour chaque jour, du lundi au vendredi, parmi voiture seule, covoiturage, vélo / trottinette, transports en commun, marche, moto, télétravail, pas de déplacement (jour non travaillé).
- **Mon carburant** : la question apparaît dès qu'un jour est en voiture seule, en covoiturage ou à moto (essence, diesel, éthanol E85, électrique, GPL, hybride). Sans voiture, covoiturage ni moto, aucun carburant n'est enregistré.
- **Je perçois le forfait mobilités durables** : oui, non, je ne sais pas.
- **Mon abonnement de transports en commun est pris en charge par mon employeur** : oui, non, je n'ai pas d'abonnement.

Règles :

- toutes les questions affichées sont obligatoires ; une réponse manquante affiche un message sous la question, et le curseur se place sur la première erreur ;
- une semaine sans aucun jour sur site (télétravail ou pas de déplacement les cinq jours) est refusée, avec un message : aucun trajet ne peut être calculé ;
- « Continuer » enregistre les réponses et mène à l'étape 2 ; un retour sur l'étape 1 retrouve les choix précédents ;
- sans JavaScript, la question du carburant reste affichée ; le serveur applique les mêmes règles.

**Étape 2, « Mes horaires et mes contraintes » (ticket F3).** L'agent indique ses horaires et ce qui l'empêche parfois de changer de mode. Adresse de l'écran : `/mes-horaires/`.

- **J'arrive au travail à**, **Je repars du travail à** : une heure chacune, puis « fixe » ou « souple (± 15 min) ». Les quatre réponses sont obligatoires.
- **Mes contraintes (facultatif)** : contrainte le matin, contrainte le soir, retour chez soi le midi, covoiturage à l'aller seulement, déplacements professionnels en journée avec sa voiture.
- Les jours concernés, du lundi au vendredi, apparaissent quand la contrainte du matin ou du soir est cochée.

Règles :

- l'heure de départ doit être après l'heure d'arrivée, sinon un message s'affiche sous l'heure de départ ;
- une contrainte du matin ou du soir cochée demande au moins un jour ; décochée, ses jours sont ignorés ;
- « Continuer » enregistre les réponses et mène à l'étape 3 ; un retour sur l'étape 2 retrouve les choix précédents ;
- « Étape précédente », en bas de l'écran, garde les réponses même s'il en manque, et ramène à l'étape 1. Une réponse effacée ou non valable est enregistrée comme manquante : l'ancienne ne revient pas. Si le départ n'est pas après l'arrivée, c'est l'heure de départ qui est à redonner. Une étape 2 enregistrée peut donc être incomplète : le bilan devra le vérifier ;
- sans JavaScript, les jours restent affichés ; le serveur applique les mêmes règles.

Absents de cet écran : la contrainte de santé ou de handicap (ticket F3b, en attente de l'avis du délégué à la protection des données) et le rappel « Déjà calculé » de la maquette (ticket B3).

**Provisoire.** Tant que la connexion (C1) et la base Grist n'existent pas, le formulaire fonctionne seulement sur un poste de développement, avec un agent fictif. Les réponses restent en mémoire et disparaissent à l'arrêt de l'application. En ligne, ces pages sont introuvables. L'étape 3 (`/mes-collegues/`) est une page d'attente. L'adresse de départ et le lieu de travail viendront avec le ticket F1.

### 4. Bilan et alternatives
*À rédiger.*

### 5. Préparer mon premier trajet
*À rédiger.*

### 6. Veille du premier trajet
*À rédiger.*

### 7. Autour de moi
*À rédiger.*

### 8. Messages
*À rédiger.*

### 9. Mon suivi
*À rédiger.*

### 10. Politique de confidentialité
*À rédiger.*

## Parcours référent

### 11. Créer un site
*À rédiger.*

### 12. Carte du site
*À rédiger.*

## Base de données (Grist V2)

Un document Grist fermé au public, lu et modifié seulement par le serveur et l'équipe. Ses tables sont décrites dans `base_grist/structure.py` et créées par une commande (ticket S6, [ADR 0003](adr/0003-decrire-la-structure-du-grist-dans-le-depot.md)). Aucun écran ne l'utilise encore.

| Table | Une ligne = | Remplie par | Colonnes |
|---|---|---|---|
| `Administrations` | une administration | Équipe | nom, sigle, structure parente (par exemple le SGCD qui en rassemble plusieurs) |
| `Sites` | un site de travail | Équipe | nom, administrations présentes |
| `Agents` | un agent inscrit | Serveur | identifiant ProConnect, prénom, e-mail, administration, site, dates de consentement et de création |
| `Referents` | un référent mobilité | Serveur | prénom, nom, e-mail, sites suivis |
| `Parametres` | une valeur de calcul | Équipe | nom, valeur, unité, source, date |

Les autres tables et colonnes arrivent avec le ticket qui en a besoin.
