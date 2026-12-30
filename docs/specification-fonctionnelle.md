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

### 3. Formulaire : mon trajet, mes horaires et mes contraintes
**Étape 1, « Mon trajet » : mon adresse de départ et mon lieu de travail (ticket F1).** Le haut de l'écran `/mon-trajet/` rappelle l'administration de l'agent, puis demande deux adresses, obligatoires.

- **Mon adresse de départ** : dès trois caractères, cinq adresses au plus sont proposées. L'agent en choisit une, à la souris ou au clavier (flèches, Entrée ; Échap ferme la liste). Entrée sans choix met la première adresse en surbrillance. Après une erreur, la liste se rouvre. L'aide précise : « Jamais affichée. Vos collègues voient une zone de 500 m. »
- **Mon lieu de travail** : déjà rempli avec l'adresse du site. Elle peut être fausse : l'agent la corrige s'il travaille ailleurs, sans limite de distance. Avec ProConnect, le site viendra du SIRET (ticket C2).

Règles :

- l'adresse doit faire partie des suggestions. Sinon, un message le dit et cite la plus proche. Une commune seule n'est pas proposée : elle est trop imprécise. Une rue sans numéro est acceptée ;
- l'adresse est enregistrée avec ses coordonnées. Elles viennent toujours du service d'adresses, jamais du navigateur ;
- si le service d'adresses ne répond pas, un message le dit et la saisie est conservée. Une adresse déjà enregistrée n'est pas vérifiée de nouveau : l'agent peut continuer ;
- sans JavaScript, il n'y a pas de suggestions : l'agent écrit l'adresse exacte, ou recopie celle que le message propose.

**Confidentialité.** Le navigateur n'interroge que notre serveur, et l'adresse tapée ne figure jamais dans une adresse web du navigateur. Notre serveur transmet seulement le texte tapé à la Base adresse nationale, service public tenu par l'IGN (Géoplateforme) : ni le nom de l'agent, ni son adresse IP. Ce texte n'est écrit dans aucun journal de l'application.

**Étape 1, suite : ma semaine habituelle et mon carburant (ticket F2).** L'agent décrit une semaine ordinaire. Adresse de l'écran : `/mon-trajet/`.

- **Ma semaine habituelle** : un mode pour chaque jour, du lundi au vendredi, parmi voiture seule, covoiturage, vélo / trottinette, transports en commun, marche, scooter / moto, télétravail, pas de déplacement (jour non travaillé).
- **Mon carburant** : la question apparaît dès qu'un jour est en voiture seule, en covoiturage, en scooter ou à moto (essence, diesel, éthanol E85, électrique, GPL, hybride). Sans voiture, covoiturage, scooter ni moto, aucun carburant n'est enregistré.
- **Je perçois le forfait mobilités durables** : oui ou non.
- **Mon abonnement de transports en commun est pris en charge par mon employeur** : oui, non, je n'ai pas d'abonnement.

Règles :

- toutes les questions affichées sont obligatoires ; une réponse manquante affiche un message sous la question, et le curseur se place sur la première erreur ;
- une semaine sans aucun jour sur site (télétravail ou pas de déplacement les cinq jours) est refusée, avec un message : aucun trajet ne peut être calculé ;
- « Continuer » enregistre les réponses et mène à l'étape 2 ; un retour sur l'étape 1 retrouve les choix précédents ;
- sans JavaScript, la question du carburant reste affichée ; le serveur applique les mêmes règles.

**Étape 2, « Mes horaires et mes contraintes » (ticket F3).** L'agent indique ses horaires et ce qui l'empêche parfois de changer de mode. Adresse de l'écran : `/mes-horaires/`.

- **J'arrive au travail à**, **Je repars du travail à** : une heure chacune, puis « fixe » ou « souple (± 15 min) ». Les quatre réponses sont obligatoires.
- **Mes contraintes (facultatif)** : contrainte le matin, contrainte le soir, repas de midi chez soi (une seule case, qui vaut pour tous les jours de travail sur site), covoiturage à l'aller seulement, déplacements professionnels en journée avec sa voiture.
- **Sans jour en voiture seule ni en covoiturage**, seul le repas de midi est demandé : les autres contraintes ne servent qu'au covoiturage et aux trajets en voiture. Retirer ces jours de sa semaine, à l'étape 1, efface aussi ces réponses.
- Les jours concernés, du lundi au vendredi, apparaissent quand la contrainte du matin ou du soir est cochée.

Règles :

- l'heure de départ doit être après l'heure d'arrivée, sinon un message s'affiche sous l'heure de départ ;
- une contrainte du matin ou du soir cochée demande au moins un jour ; décochée, ses jours sont ignorés ;
- « Voir mon bilan » enregistre les réponses ; un retour sur l'étape 2 retrouve les choix précédents ;
- « Étape précédente », en bas de l'écran, garde les réponses même s'il en manque, et ramène à l'étape 1. Une réponse effacée ou non valable est enregistrée comme manquante : l'ancienne ne revient pas. Si le départ n'est pas après l'arrivée, c'est l'heure de départ qui est à redonner. Une étape 2 enregistrée peut donc être incomplète : le bilan ne s'ouvre que si le formulaire est terminé ;
- sans JavaScript, les jours restent affichés ; le serveur applique les mêmes règles.

Absents de cet écran : la contrainte de santé ou de handicap (ticket F3b, en attente de l'avis du délégué à la protection des données) et le rappel « Déjà calculé » de la maquette (ticket B3).

**Fin de l'étape 2 : accompagnement à vélo, précisions et accord (ticket F4).**

- **Je peux accompagner un collègue pour un premier trajet à vélo** : la case n'apparaît que si un jour de la semaine est à vélo. Retirer le vélo de sa semaine, à l'étape 1, retire aussi ce volontariat.
- **Précisions complémentaires (facultatif)** : texte libre, 500 caractères au plus. L'aide demande de ne rien écrire sur sa santé ni sur une autre personne.
- **J'accepte le traitement de mes données (RGPD) et une éventuelle mise en relation avec des collègues, dans le cadre d'alternatives avantageuses** : case non cochée par défaut, obligatoire pour voir son bilan. L'agent participe donc à la mise en relation ; il pourra la refuser en décochant une case dans « Mes alternatives » (à développer, ticket M9).

Règles :

- « Voir mon bilan » termine le formulaire et mène à `/mon-bilan/`. S'il manque une réponse à l'étape 1, un message en haut de l'écran le dit et le formulaire n'est pas terminé ;
- l'accord porte la date où il a été donné ou retiré ; le confirmer plus tard ne la change pas ;
- **un accord retiré compte tout de suite**, avec les deux boutons, même si l'écran affiche une erreur : le formulaire n'est plus terminé et le bilan se referme ;
- revenir en arrière en laissant une réponse obligatoire vide referme aussi le bilan ;
- **rien ne doit être proposé à un collègue tant que le formulaire n'est pas terminé** : la mise en relation devra le vérifier.

Absents de cet écran : le lien vers la politique de confidentialité (ticket C3, avant le premier agent réel) ; le rôle en covoiturage, les places et le détour, demandés dans un second temps dans « Mes alternatives » (ticket M8), pour classer les collègues proposés.

**Enregistrement (ticket F7).** Le serveur enregistre les réponses dans Grist, tables `Semaine_type` et `Reponses`, à chaque clic sur « Continuer », « Étape précédente » ou « Voir mon bilan ». L'agent les retrouve d'un jour à l'autre. Valider deux fois remplace les réponses, sans doublon. Chaque adresse est enregistrée avec sa latitude et sa longitude, dans `Reponses`.

Si Grist ne répond pas, une page dit à l'agent que ses réponses ne sont pas enregistrées. Il ne passe pas à l'étape suivante ; « Réessayer » renvoie ses réponses sans rien ressaisir.

**Provisoire.** Tant que la connexion (C1) n'existe pas, le formulaire fonctionne seulement sur un poste de développement, avec un agent fictif. Sur un poste sans clé Grist, les réponses restent en mémoire et disparaissent à l'arrêt de l'application. En ligne, ces pages sont introuvables. Le bilan (`/mon-bilan/`) ne s'ouvre que si le formulaire est terminé. L'administration et le site viennent de l'agent fictif, en attendant le rattachement (C2).

### 4. Bilan et alternatives

**« Mon bilan » (ticket B3).** Adresse : `/mon-bilan/`. C'est le premier onglet de l'espace de l'agent ; le second est « Mes alternatives » (`/mes-alternatives/`). Sur mobile, les onglets sont dans le menu. L'espace ne s'ouvre que si le formulaire est terminé.

L'agent y lit :

- sa dépense par an et par mois ;
- s'il vient en voiture seule : le coût mensuel de sa voiture, une barre et une légende écrite en trois parts (carburant, usure et entretien, assurance), et « Dont … € invisibles à la pompe » (usure, entretien et assurance), ou « Dont … € en plus de la recharge » pour une voiture électrique. Ses autres trajets sont donnés à part, avec leurs modes entre parenthèses, s'ils coûtent quelque chose ;
- une phrase qui dit que les montants sont des estimations, tirées de moyennes nationales ;
- ses heures de trajet par mois, dont les heures au volant, et son CO₂ par mois ;
- dans « Détail du calcul », replié : son rythme par mode, ses kilomètres, ses totaux par an, ce qui n'est pas compté, et un lien vers « Méthode et sources » (`/methode-et-sources/`), qui résume [METHODE_DE_CALCUL.md](METHODE_DE_CALCUL.md).

**Sans jour en voiture seule**, l'écran ne parle ni de pompe, ni de volant, ni de voiture : dépense, « … h de trajet par mois », CO₂ et détail.

**Bilan en attente** : un message dit que les trajets sont en cours de calcul et que les réponses sont enregistrées. Aucun montant n'est affiché.

Deux boutons : « Voir mes alternatives » et « Modifier mes réponses ». Un agent ne voit que son bilan : l'écran ne lit aucun identifiant dans l'adresse web.

**Le calcul (ticket B2).** Il part de la semaine de l'agent, de ses trajets et des valeurs de `Parametres`. Formules : [METHODE_DE_CALCUL.md](METHODE_DE_CALCUL.md).

- Chaque mode de la semaine a son coût, son temps et son CO₂. Le télétravail et les jours sans déplacement ne comptent pas.
- Un mois vaut 4 semaines, une année 10 mois. « Je rentre manger chez moi le midi » ajoute un aller-retour par jour sur site.
- Le bilan est calculé à chaque ouverture de l'écran et n'est enregistré nulle part : il suit aussitôt une réponse ou un paramètre modifié.
- S'il manque le trajet d'un des modes de l'agent, le bilan est « en attente », sans montant.
- Si une valeur de calcul ou une réponse est inutilisable, l'écran « Service momentanément indisponible » s'affiche, sans montant ; le journal du serveur nomme ce qu'il faut corriger.

**Provisoire.** Les itinéraires ne sont pas encore calculés (#23, #24) : tous les agents ont le même trajet fictif de 10 km (`donnees_fictives/trajets.json`), et l'écran le dit en haut de page. La carte du trajet viendra avec le ticket B5. En ligne, ces pages sont introuvables.

**« Mes alternatives » (ticket A3).** Adresse : `/mes-alternatives/`. Titre : « Mes alternatives de trajets domicile-travail » ; l'onglet garde le nom court « Mes alternatives ». L'écran rappelle la dépense par an, puis compare les solutions pour remplacer un ou plusieurs jours en voiture seule.

- **Curseur « Jours d'alternatives par semaine »** : de 1 au nombre de jours en voiture seule, réglable au clavier. Les montants changent sans recharger la page, et le changement est annoncé aux lecteurs d'écran. Avec un seul jour en voiture, il n'y a pas de curseur. Sans JavaScript, les gains de chaque nombre de jours restent affichés.
- **Une carte par mode réaliste**, dans un ordre fixe : covoiturage, vélo, vélo électrique, marche, transports en commun, vélo + transports en commun. Aucun mode n'est recommandé.
- **Sur chaque carte** : l'économie par an, la part du forfait mobilités durables, puis les euros par mois (sans le forfait, compté seulement dans l'année), les minutes par trajet, le CO₂ par mois et l'activité physique par semaine.
- **Gain négatif** : « … € par an de dépenses en plus », sans le mot « économies ». Gain nul : « Même dépense qu'aujourd'hui ».
- **Covoiturage** : le gain est donné, et l'écran annonce que les collègues compatibles arriveront bientôt (lot 5).
- **« Comment c'est calculé ? »** se déplie : paliers du forfait, participation aux frais du conducteur, arrondis.

| Cas | Ce que lit l'agent |
|---|---|
| Aucun mode réaliste | « Pas encore d'alternative adaptée à votre trajet » : cela tient à la distance, à la durée ou au relief, « pas à vous » ; puis ce qui peut changer (un collègue s'inscrit, ses réponses changent) |
| Aucun jour en voiture seule | Il n'a rien à changer |
| Bilan en attente | Le même message que sur « Mon bilan », sans montant |

**Pour l'instant, les gains sont un exemple fictif**, et l'écran le dit ; la dépense par an, elle, est celle du bilan calculé : les modes réalistes viendront avec A1, les gains avec A2. L'exemple a sa propre semaine : quatre jours en voiture et un à vélo. Le curseur va donc toujours jusqu'à 4, quel que soit le nombre de jours en voiture saisi. Ce jour à vélo donne déjà 100 € de forfait : à 3 ou 4 jours de plus, l'agent atteint 300 €, soit 200 € de plus qu'aujourd'hui.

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

Un document Grist fermé au public, lu et modifié seulement par le serveur et l'équipe. Ses tables sont décrites dans `base_grist/structure.py` et créées par une commande (ticket S6, [ADR 0003](adr/0003-decrire-la-structure-du-grist-dans-le-depot.md)). Le formulaire y enregistre les réponses (ticket F7).

| Table | Une ligne = | Remplie par | Colonnes |
|---|---|---|---|
| `Administrations` | une administration | Équipe | nom, sigle, structure parente (par exemple le SGCD qui en rassemble plusieurs) |
| `Sites` | un site de travail | Équipe | nom, administrations présentes |
| `Agents` | un agent inscrit | Serveur | identifiant ProConnect, prénom, e-mail, administration, site, dates de consentement et de création |
| `Semaine_type` | un jour de la semaine d'un agent | Serveur | agent, jour, mode |
| `Reponses` | les réponses d'un agent | Serveur | agent, adresse de départ et lieu de travail avec leurs coordonnées, carburant, aides perçues, horaires et souplesse, contraintes et jours concernés, accompagnement à vélo, précisions, accord et sa date, formulaire terminé |
| `Referents` | un référent mobilité | Serveur | prénom, nom, e-mail, sites suivis |
| `Parametres` | une valeur de calcul | Équipe | nom, valeur, unité, source, date |

**Valeurs de calcul (ticket B1).** La commande `mettre_a_jour_grist` ajoute dans `Parametres` les valeurs de départ qui manquent, sans jamais modifier une ligne existante. L'équipe les corrige dans Grist (valeur, source, date, jamais le nom), sans nouvelle mise en ligne. Une valeur absente, en double, vide, nulle ou qui n'est pas un nombre fait refuser le calcul, avec un message qui la nomme. Liste, formules et sources : [METHODE_DE_CALCUL.md](METHODE_DE_CALCUL.md).

Les autres tables et colonnes arrivent avec le ticket qui en a besoin.
