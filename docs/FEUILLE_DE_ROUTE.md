# Feuille de route : les tickets de la V2

*Mise à jour du 22/12/2026, à la fin du cadrage ; questions à trancher revues le 23/12. Remplace la proposition du 14/12. **Les tickets GitHub font foi** : ce fichier donne la liste des tickets par lot, leur ordre et leur état à cette date. Le produit visé est décrit dans `VISION_CIBLE_V2.md`, les décisions dans `DECISIONS.md`.*

Kanban : [projet n° 71](https://github.com/orgs/MTES-MCT/projects/71).

## Comment un ticket avance

| Colonne du kanban | Ce qui s'y passe | Qui |
|---|---|---|
| Backlog (en attente) | Le besoin tient en quelques lignes. À compléter avec `/cadrer` avant tout développement | — |
| Ready (prêt) | `/cadrer` a écrit le ticket complet (solution, critères d'acceptation, données) et un humain l'a validé | La personne qui cadre |
| In progress (en cours) | Une branche à son nom, Claude développe, tests compris | Une personne + son Claude |
| In review (en recette) | Pull Request ouverte, agent `relecteur` passé, l'autre membre essaie la fonctionnalité | L'autre membre |
| Done (terminé) | Fusionné dans `main` (définition de terminé du `CLAUDE.md`) | — |

Règles de découpage : un ticket = au plus quelques jours et 5 critères d'acceptation ; il apporte quelque chose de vérifiable seul ; ses dépendances sont terminées avant qu'il démarre.

**Zone sensible** (voir `CLAUDE.md`) : la PR attend en plus l'avis du développeur référent.

**« Prêt » ne veut pas dire « peut démarrer demain ».** Plusieurs tickets prêts portent une question ouverte, écrite dans le ticket, à lever avant de coder : voir « Ce qui reste à trancher ».

---

## Trois paliers

| Palier | Contenu | Tickets |
|---|---|---|
| 1. Lancement | Connexion, formulaire, bilan, alternatives, carte, mise en relation, mesure, tableau de bord du référent | Lots 0 à 5 sauf B1b et M3b ; U1, U5, RF0, RF2, RF3a, RF3b. **46 tickets**, dont 5 en attente |
| 2. Suivi | Journal « Mon suivi », attestation de forfait, indicateurs de l'équipe, envois groupés ; prix des carburants automatique, mise en relation sans partage d'adresse | U2, U3, U4, U6, B1b, M3b |
| 3. Autour de moi et outils du référent | « Autour de moi », messages complets, signalement, export | R1, R2, RF4, RF5 |

Soit 56 tickets : le n° 2 et les n° 5 à 60, sauf le n° 27 (une PR sans rapport avec le cadrage). 46 au lancement, 10 aux paliers 2 et 3. Ajoutés le 29/12 : F7 (n° 71) et M8 (n° 73), dans un second temps : il ne bloque pas la mise en relation ; M9 (n° 75), avant le premier agent réel.

Renvoyé à une V3, sans ticket : création d'un site par le référent (ancien RF1), carte du site, recommandation d'un mode, homologation de sécurité.

---

## Lot 0 — Socle

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| S2 | Squelette de l'application : une première page DSFR en local | [2](https://github.com/MTES-MCT/mon-trajet-travail/issues/2) | Terminé | oui |
| — | Contrôle des secrets avant commit : le rendre fiable sous Windows | [5](https://github.com/MTES-MCT/mon-trajet-travail/issues/5) | Terminé | oui |
| S3 | Mettre l'application en ligne, à jour après chaque fusion | [6](https://github.com/MTES-MCT/mon-trajet-travail/issues/6) | Prêt | oui |
| S4 | Contrôles automatiques sur chaque Pull Request | [7](https://github.com/MTES-MCT/mon-trajet-travail/issues/7) | Terminé | oui |
| S5 | Jeu de données fictives | [8](https://github.com/MTES-MCT/mon-trajet-travail/issues/8) | Terminé | non |
| S6 | Document Grist V2 : tables de base, fermé au public | [9](https://github.com/MTES-MCT/mon-trajet-travail/issues/9) | En cours | oui |
| S7 | Contrôle permanent : le Grist V2 est fermé | [10](https://github.com/MTES-MCT/mon-trajet-travail/issues/10) | Prêt | oui |
| S8 | Notes de l'équipe et page de contrôle dans le Grist V2 | [11](https://github.com/MTES-MCT/mon-trajet-travail/issues/11) | Prêt | oui |
| S9 | Socle des e-mails : envoi par Brevo, journal, désabonnement | [12](https://github.com/MTES-MCT/mon-trajet-travail/issues/12) | Prêt | oui |
| S1 | Protection de `main` | [13](https://github.com/MTES-MCT/mon-trajet-travail/issues/13) | En attente | oui |
| S3b | Version de test séparée de la version réelle | [14](https://github.com/MTES-MCT/mon-trajet-travail/issues/14) | En attente | oui |

Ordre : S2 d'abord, et le ticket n° 5 dès maintenant, avant tout commit fait depuis un poste Windows. Puis S4, S5, S6 et S9 ; S7 après S6 ; S3 dès que l'accès à Scalingo est ouvert. S3b avant le premier agent réel (décision du 16/12).

## Lot 1 — Connexion

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| C1 | Se connecter et se déconnecter avec ProConnect (environnement de test) | [15](https://github.com/MTES-MCT/mon-trajet-travail/issues/15) | Prêt | oui |
| C2 | Créer le compte de l'agent et le rattacher à son administration et à son site | [16](https://github.com/MTES-MCT/mon-trajet-travail/issues/16) | Prêt | oui |
| C1b | Passer ProConnect en production | [17](https://github.com/MTES-MCT/mon-trajet-travail/issues/17) | En attente | oui |
| C3 | Politique de confidentialité, consentement, suppression du compte et des données | [18](https://github.com/MTES-MCT/mon-trajet-travail/issues/18) | En attente | oui |

Ordre : C1, puis C2. C1b (production) et C3 (confidentialité) avant le premier agent réel.

## Lot 2 — Formulaire

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| F1 | Formulaire, étape 1 : mon adresse de départ et mon lieu de travail | [19](https://github.com/MTES-MCT/mon-trajet-travail/issues/19) | En cours : écran et Grist faits, rattachement (C2) à brancher | oui |
| F2 | Formulaire, étape 1 : ma semaine habituelle et mon carburant | [20](https://github.com/MTES-MCT/mon-trajet-travail/issues/20) | En cours : fini avec F7 | non |
| F3 | Formulaire, étape 2 : mes horaires et mes contraintes | [21](https://github.com/MTES-MCT/mon-trajet-travail/issues/21) | En cours : fini avec F7 | non |
| F4 | Formulaire, fin de l'étape 2 : accompagnement vélo, précisions et accord (covoiturage déplacé en M8 le 29/12) | [22](https://github.com/MTES-MCT/mon-trajet-travail/issues/22) | En cours : fini avec F7 | oui |
| F7 | Enregistrer les réponses du formulaire dans Grist (après S6) | [71](https://github.com/MTES-MCT/mon-trajet-travail/issues/71) | En cours | oui |
| F5a | Calculer le trajet en voiture et à vélo | [23](https://github.com/MTES-MCT/mon-trajet-travail/issues/23) | Prêt | oui |
| F5b | Calculer le trajet en transports en commun, et vélo + transports | [24](https://github.com/MTES-MCT/mon-trajet-travail/issues/24) | Prêt | oui |
| F6 | Modifier mes réponses plus tard | [25](https://github.com/MTES-MCT/mon-trajet-travail/issues/25) | Prêt | non |
| F3b | Formulaire : contrainte de santé ou handicap | [26](https://github.com/MTES-MCT/mon-trajet-travail/issues/26) | En attente | oui |

Ordre : F1, F2, F3 après C2. F4 peut démarrer (accord provisoire du 23/12, question 27) ; F5a et F5b attendent la question 28. F6 en dernier. F3b (santé ou handicap) au lancement si le délégué à la protection des données l'accepte, avant le premier agent réel.

## Lot 3 — Bilan

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| B1 | Paramètres de calcul : une seule valeur, avec sa source | [28](https://github.com/MTES-MCT/mon-trajet-travail/issues/28) | En cours | non |
| B2 | Calculer le bilan : coût, temps et CO₂ | [29](https://github.com/MTES-MCT/mon-trajet-travail/issues/29) | En cours : calcul fait, vrais trajets (#23, #24) à brancher | non |
| B3 | Écran « Mon bilan » | [30](https://github.com/MTES-MCT/mon-trajet-travail/issues/30) | En cours : écran et calcul (B2) faits, carte (B5) à brancher | non |
| B4 | Corriger mon trajet sur la carte | [31](https://github.com/MTES-MCT/mon-trajet-travail/issues/31) | Prêt | non |
| B5 | Composant de carte : mon tracé, mon site, ma zone | [32](https://github.com/MTES-MCT/mon-trajet-travail/issues/32) | Prêt | oui |
| B1b | Mettre à jour automatiquement le prix des carburants | [33](https://github.com/MTES-MCT/mon-trajet-travail/issues/33) | En attente | non |

Ordre : B1 et B5 en parallèle, puis B2, B3, B4. B1b au palier 2 (décision du 18/12 : l'automatisation est une évolution).

## Lot 4 — Alternatives

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| A1 | Dire quels modes sont réalistes pour chaque agent | [34](https://github.com/MTES-MCT/mon-trajet-travail/issues/34) | Prêt | non |
| A2 | Calculer le gain de chaque alternative | [35](https://github.com/MTES-MCT/mon-trajet-travail/issues/35) | Prêt | non |
| A3 | Écran « Mes alternatives » | [36](https://github.com/MTES-MCT/mon-trajet-travail/issues/36) | En cours : écran fait, modes (A1) et gains (A2) à brancher | non |
| A4 | Carte des alternatives : itinéraire à vélo et ligne de transports en commun | [37](https://github.com/MTES-MCT/mon-trajet-travail/issues/37) | Prêt | non |
| A5 | Calculer et afficher le trajet à pied avec l'IGN | [82](https://github.com/MTES-MCT/mon-trajet-travail/issues/82) | En attente | oui |

Ordre : A1, puis A2, puis A3 et A4.

## Lot 5 — Collègues et premier trajet

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| M1a | Dire si deux agents peuvent covoiturer, et quels jours | [38](https://github.com/MTES-MCT/mon-trajet-travail/issues/38) | Prêt | oui |
| M1b | Tenir à jour les collègues compatibles de chaque agent | [39](https://github.com/MTES-MCT/mon-trajet-travail/issues/39) | Prêt | oui |
| M2 | « Top 3 des opportunités covoiturage » : ce que je vois de mes collègues | [40](https://github.com/MTES-MCT/mon-trajet-travail/issues/40) | Prêt | oui |
| M3 | Proposer un premier trajet à un collègue, et y répondre | [41](https://github.com/MTES-MCT/mon-trajet-travail/issues/41) | Prêt | oui |
| M4 | Veille du trajet : rappel, confirmation, annulation, solution de secours | [42](https://github.com/MTES-MCT/mon-trajet-travail/issues/42) | Prêt | oui |
| M5 | Premier trajet à vélo accompagné | [43](https://github.com/MTES-MCT/mon-trajet-travail/issues/43) | Prêt | oui |
| M6 | Sans collègue compatible : opérateurs et aides au covoiturage du territoire | [44](https://github.com/MTES-MCT/mon-trajet-travail/issues/44) | Prêt | oui |
| M7 | Me prévenir quand un collègue compatible s'inscrit | [45](https://github.com/MTES-MCT/mon-trajet-travail/issues/45) | Prêt | oui |
| M3b | Mise en relation sans partage d'adresse e-mail | [46](https://github.com/MTES-MCT/mon-trajet-travail/issues/46) | En attente | oui |
| M8 | Demander à l'agent comment il peut covoiturer, dans « Mes alternatives » | [73](https://github.com/MTES-MCT/mon-trajet-travail/issues/73) | Second temps | oui |
| M9 | Refuser la mise en relation dans « Mes alternatives », et changer d'avis | [75](https://github.com/MTES-MCT/mon-trajet-travail/issues/75) | Au backlog | oui |

Ordre : M1a, M1b, puis M2, M3, M4 ; en parallèle M5, M6, M7. M3b au palier 2 (décision du 19/12 : le cas sans partage d'adresse vient dans un second temps). M8 après le démarrage de la mise en relation (décision du 29/12). M9 après A3 et avant le premier agent réel.

## Lot 6 — Mesure et suivi

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| U1 | Mesurer le changement : une question en un clic | [47](https://github.com/MTES-MCT/mon-trajet-travail/issues/47) | Prêt | oui |
| U5 | E-mails « Votre bilan est prêt » et « moment » | [48](https://github.com/MTES-MCT/mon-trajet-travail/issues/48) | Prêt | oui |
| U2 | « Mon suivi » : valider ma semaine en un clic et voir mes gains cumulés | [53](https://github.com/MTES-MCT/mon-trajet-travail/issues/53) | En attente | non |
| U3 | Jours comptés pour le forfait mobilités durables et attestation à télécharger | [54](https://github.com/MTES-MCT/mon-trajet-travail/issues/54) | En attente | oui |
| U4 | Indicateurs de l'équipe : taux de changement par segment | [55](https://github.com/MTES-MCT/mon-trajet-travail/issues/55) | En attente | oui |
| U6 | Envois groupés par l'équipe à une sélection d'agents | [56](https://github.com/MTES-MCT/mon-trajet-travail/issues/56) | En attente | oui |

Ordre : U1 et U5 au lancement, après S9. U2, U3, U4 et U6 au palier 2.

## Lot 7 — Autour de moi et messages

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| R1 | « Autour de moi » : ce que font les collègues proches, par zones d'au moins 5 agents | [57](https://github.com/MTES-MCT/mon-trajet-travail/issues/57) | En attente | oui |
| R2 | Messages « moment » complets, fréquence choisie par l'agent | [58](https://github.com/MTES-MCT/mon-trajet-travail/issues/58) | En attente | oui |

Ordre : Palier 3.

## Lot 8 — Référent

| Réf. | Ticket | N° | État | Zone sensible |
|---|---|---|---|---|
| RF0 | Essayer le widget de graphiques de la DITP avant de s'y engager | [49](https://github.com/MTES-MCT/mon-trajet-travail/issues/49) | Prêt | oui |
| RF3a | Document « indicateurs » : des totaux d'au moins 5 agents, calculés par le serveur | [50](https://github.com/MTES-MCT/mon-trajet-travail/issues/50) | Prêt | oui |
| RF3b | Tableau de bord du référent : des graphiques lisibles, pour son site seulement | [51](https://github.com/MTES-MCT/mon-trajet-travail/issues/51) | Prêt | oui |
| RF2 | Kit d'invitation : affiches et modèles d'e-mails pour le référent | [52](https://github.com/MTES-MCT/mon-trajet-travail/issues/52) | Prêt | non |
| RF4 | Signalement anonyme d'un besoin au référent | [59](https://github.com/MTES-MCT/mon-trajet-travail/issues/59) | En attente | oui |
| RF5 | Export pour le plan de mobilité employeur | [60](https://github.com/MTES-MCT/mon-trajet-travail/issues/60) | En attente | oui |

Ordre : RF0 tout de suite ; RF3a, puis RF3b ; RF2 en parallèle du développement. RF4 et RF5 au palier 3.

---

## Ordre proposé

1. **Lot 0**, avant toute fonctionnalité : sans lui, ni recette ni tests. Le ticket n° 5 (contrôle des secrets sous Windows) passe en premier, avec S2. Exception décidée le 16/12/2026 : la version de test séparée (S3b) peut venir après les premières fonctionnalités, mais avant l'inscription du premier agent réel.
2. **Lots 1 et 2**, avec RF0 en parallèle : un agent se connecte et remplit son formulaire ; on sait si le widget du tableau de bord convient.
3. **Lots 3 et 4, U1 et U5** : le premier service utile. L'agent voit son bilan, ses alternatives et sa carte, et on sait mesurer s'il change.
4. **Lot 5** : la mise en relation et le premier trajet.
5. **RF3a et RF3b** : le tableau de bord du référent. Le kit d'invitation (RF2) se prépare en parallèle, dès maintenant.
6. **Avant le premier agent réel** : S3b, C1b, C3, et F3b si le délégué à la protection des données l'accepte.

Le lancement n'a pas de date fixe (décision du 18/12) : elle s'adapte à l'avancement, et le périmètre n'est pas réduit.

## Ce qui reste à trancher

Les questions sont dans `DECISIONS.md`, partie « À trancher ». Celles qui bloquent un ticket prêt :

| Question | Ticket bloqué | Qui |
|---|---|---|
| 4. Nom et délai du développeur référent | Tous les tickets en zone sensible, à la fusion | Équipe |
| 9 et 27. Participation par défaut à la mise en relation : avis définitif (accord provisoire du délégué le 23/12) | Aucun développement ; F4 et M3 avant le premier agent réel | Délégué à la protection des données, développeur référent |
| 12. Sources des coefficients de coût et de CO₂ | B1 (avant l'ouverture aux agents), affiches de RF2 | Équipe |
| 28. Services de calcul d'itinéraires | F5a, F5b | Délégué à la protection des données, développeur référent |

Actions de l'équipe, hors développement : accès à Scalingo ; SIRET, communes et domaines e-mail des administrations de l'Aisne et de l'UGE ; domaine d'envoi Brevo (question 26) ; base des aides au covoiturage de covoiturage.beta.gouv ; adresse définitive du service avant d'imprimer les affiches.
