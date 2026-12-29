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

**Étape 3, « Avec mes collègues » (ticket F4).** L'agent dit comment il peut covoiturer, choisit de participer ou non à la mise en relation et donne son accord sur ses données. Adresse de l'écran : `/mes-collegues/`.

- **Pour covoiturer, je peux** : conduire, être passager, les deux. Obligatoire.
- **Places disponibles** (1, 2, 3) et **détour accepté** (5, 10, 15 min) : demandés, et obligatoires, seulement si l'agent peut conduire.
- **Je peux accompagner un collègue pour un premier trajet à vélo** : la case n'apparaît que si un jour de la semaine est à vélo.
- **Ma mise en relation avec des collègues** : l'agent participe par défaut. L'écran dit ce que ses collègues verront (à la proposition : administration, jours, heure approximative, zone, jamais l'adresse du domicile ; à l'envoi d'une demande : prénom et adresse e-mail) et une case permet de refuser. Un agent qui refuse ne doit être proposé à personne, et son adresse e-mail ne doit jamais être transmise.
- **Précisions complémentaires (facultatif)** : texte libre, 500 caractères au plus. L'aide demande de ne rien écrire sur sa santé ni sur une autre personne.
- **J'accepte le traitement de mes données (RGPD)** : case non cochée par défaut, obligatoire pour voir son bilan.

Règles :

- « Voir mon bilan » termine le formulaire et mène à `/mon-bilan/`. Il faut que les trois étapes soient complètes : s'il manque une réponse à l'étape 1 ou 2, un message en haut de l'écran le dit ;
- l'accord sur les données et le choix sur la mise en relation portent la date où ils ont été faits. Les confirmer plus tard ne change pas cette date ; changer d'avis la change ;
- « Étape précédente » garde les réponses même s'il en manque, comme à l'étape 2. Si l'agent retire ainsi son accord ou une réponse obligatoire, le formulaire n'est plus terminé et le bilan se referme ;
- **un retrait compte tout de suite** : quand un accord ou une participation étaient déjà enregistrés, les retirer est enregistré avec les deux boutons, même si l'écran affiche une erreur ;
- **la participation n'a d'effet que si le formulaire est terminé** : avant, l'agent n'a pas donné son accord sur ses données. La mise en relation devra le vérifier ;
- retirer le vélo de sa semaine, à l'étape 1, retire aussi le volontariat pour accompagner à vélo ;
- sans JavaScript, les places et le détour restent affichés ; le serveur applique les mêmes règles.

Absent de cet écran : le lien vers la politique de confidentialité (ticket C3). Il doit être en place avant le premier agent réel.

**Provisoire.** Tant que la connexion (C1) et la base Grist n'existent pas, le formulaire fonctionne seulement sur un poste de développement, avec un agent fictif. Les réponses restent en mémoire et disparaissent à l'arrêt de l'application. En ligne, ces pages sont introuvables. Le bilan (`/mon-bilan/`) est une page d'attente, ouverte seulement quand le formulaire est terminé. L'adresse de départ et le lieu de travail viendront avec le ticket F1.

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
