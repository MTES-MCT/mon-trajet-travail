# Feuille de route : découpage en tickets

*Proposition du 14/12/2026, à discuter en équipe. Dès que le dépôt existe, chaque ligne devient un ticket GitHub « à cadrer » dans le kanban. Ensuite, **les tickets GitHub font foi** : ce fichier ne garde que l'ordre des lots.*

## Comment un ticket avance

| Colonne du kanban | Ce qui s'y passe | Qui |
|---|---|---|
| À cadrer | Le besoin tient en une ligne (ce fichier) | — |
| Prêt | `/cadrer` a écrit le ticket complet (solution, critères d'acceptation, données) et un humain l'a validé | La personne qui cadre |
| En cours | Une branche à son nom, Claude développe, tests compris | Une personne + son Claude |
| En recette | Pull Request ouverte, agent `relecteur` passé, l'autre membre essaie sur la version de test | L'autre membre |
| Terminé | Fusionné dans `main` (définition de terminé du `CLAUDE.md`) | — |

Règles de découpage : un ticket = au plus quelques jours et 5 critères d'acceptation ; il apporte quelque chose de vérifiable seul ; ses dépendances sont terminées avant qu'il démarre.

**Zone sensible** (voir `CLAUDE.md`) : la PR attend en plus l'avis du développeur référent. **Question** : le ticket ne peut pas être cadré tant que la question indiquée de `DECISIONS.md` n'est pas tranchée.

**Taille** (indicative) : P = un à deux jours, M = trois à cinq jours, G = à redécouper au cadrage.

---

## Lot 0 — Socle (avant toute fonctionnalité)

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| S1 | Dépôt, protection de `main`, kanban, étiquettes (composant : `interface`, `grist`, `algo`, `socle` ; lot : `lot-0` à `lot-8` ; `zone-sensible`), modèles de ticket et de PR | — | oui | 16, 18 | P |
| S2 | Squelette de l'application : une page DSFR « Mon Trajet Travail » qui s'affiche en local ; commandes d'installation, de lancement et de test écrites dans `CLAUDE.md` | S1 | oui (dépendances) | 1, 15 | M |
| S3 | Version de test mise en ligne automatiquement à chaque fusion (pour la recette), version de production séparée | S2 | oui | 1 | M |
| S4 | CI : tests, accessibilité, détection de secrets, dépendances | S2 | oui | 17 | M |
| S5 | Jeu de données fictives : une centaine d'agents fictifs sur deux sites (urbain et rural), pour les tests et les démonstrations | S2 | non | — | P |
| S6 | Document Grist V2 : tables propres (agents, administrations, sites, trajets par jour, paramètres…), règles d'accès, accès réservé au serveur | S2 | oui | 1 | M |
| S7 | Test permanent : sans identification, aucune table du Grist V2 n'est lisible et aucune table n'est sans règle | S6 | oui | — | P |

## Lot 1 — Connexion

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| C1 | Connexion par ProConnect (environnement d'intégration d'abord, production après l'habilitation DataPass) ; déconnexion | S3 | oui | 11 | M |
| C2 | Rattacher l'agent à son administration et à son site de travail | C1, S6 | oui | 11 | P |
| C3 | Politique de confidentialité, consentement, suppression du compte et des données | C1 | oui | 9, 10 | M |

## Lot 2 — Formulaire

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| F1 | Étape 1 : adresses de départ et d'arrivée (Base Adresse Nationale) | C2 | oui | — | P |
| F2 | Étape 1 : mode de transport jour par jour, carburant | F1 | non | — | P |
| F3 | Étape 2 : horaires fixes ou souples, contraintes (matin, soir, midi, aller seulement, santé) | F2 | oui (santé) | — | P |
| F4 | Étape 3 : covoiturage (rôle, places, détour accepté), accompagnement vélo, accords | F3 | oui | 9 | P |
| F5 | Calcul des trajets par le serveur : voiture, vélo (avec dénivelé et types de voies), TC, vélo + TC ; clés côté serveur ; absence de réponse signalée comme telle | F1 | oui | — | M |
| F6 | Modifier ses réponses plus tard (« Mes contraintes ») | F4 | non | — | P |

## Lot 3 — Bilan

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| B1 | Paramètres de calcul sourcés, à un seul endroit (coût au km, CO₂, forfait mobilités durables, semaines par an) | S6 | non | 12 | P |
| B2 | Calcul du bilan : coût, temps, CO₂ par mois et par an, sans les défauts de la V1 | B1, F5 | non | — | M |
| B3 | Écran « Mon bilan » | B2 | non | — | P |
| B4 | « Corriger mon trajet » : déplacer le point sur la carte, recalcul | B3 | non | — | P |

## Lot 4 — Alternatives

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| A1 | Règles d'éligibilité par mode (seuils du 18/11 : marche, vélo, vélo électrique, TC, covoiturage) | F5, B1 | non | 7 | M |
| A2 | Gain de chaque alternative (€, temps, CO₂, forfait) et curseur « jours autrement par semaine » | A1, B2 | non | — | M |
| A3 | Écran des alternatives, classées ; branche « rien de réaliste pour l'instant » | A2 | non | 5 | M |

## Lot 5 — Collègues et premier trajet

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| M1 | Matching covoiturage jour par jour (rôle, places, détour, horaires souples), recalculé à chaque inscription | A1, F4 | oui | 5, 8 | G |
| M2 | « Top 3 des opportunités covoiturage » : ce que l'agent voit des collègues (administration, zone de 500 m, horaires à la demi-heure) | M1 | oui | 6, 9 | M |
| M3 | Proposer un premier trajet daté (rendez-vous, message pré-rempli) ; réponse du collègue | M2 | oui | 9 | M |
| M4 | Veille du trajet : rappel la veille, confirmation ou annulation, solution de secours au retour | M3 | oui (e-mails) | — | M |
| M5 | Premier trajet à vélo accompagné : mise en relation avec un volontaire | A1, F4 | oui | 9 | M |
| M6 | Sans collègue compatible : renvoi vers la plateforme de covoiturage du territoire | A3 | non | 5 | P |
| M7 | « Prévenez-moi dès qu'un collègue compatible s'inscrit » | M1 | oui (e-mails) | — | P |

## Lot 6 — Suivi et mesure

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| U1 | Mesure en un clic à J+7 et J+14 après un engagement, puis M+1, M+3, M+6 (indispensable à l'objectif de 6 %) | A3 | oui (e-mails) | — | M |
| U2 | « Mon suivi » : valider sa semaine en un clic, gains cumulés | U1 | non | — | M |
| U3 | Jours comptés pour le forfait mobilités durables, attestation à télécharger | U2 | oui | 10 | M |
| U4 | Indicateurs de l'équipe : taux de changement par segment, sans donnée individuelle | U1 | oui | — | P |

## Lot 7 — Autour de moi et messages

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| R1 | « Autour de moi » : corridor, inscrits par jour (agrégats d'au moins 5) ; inviter un collègue | M1 | oui | 6 | M |
| R2 | Messages « moment » (gabarits), fréquence choisie, désabonnement | U2 | oui (e-mails) | — | M |

## Lot 8 — Référent

| Réf. | Ticket | Dépend de | Zone sensible | Question | Taille |
|---|---|---|---|---|---|
| RF1 | Créer un site : administrations du site, correspondants | C1 | oui | — | M |
| RF2 | Kit d'invitation des agents | RF1 | non | — | P |
| RF3 | Tableaux de bord : document Grist d'agrégats (au moins 5 agents), alimenté par le serveur, graphiques avec le widget DITP | U4 | oui | 20 | M |
| RF4 | Signalement anonyme d'un besoin au référent | A3 | oui | — | P |
| RF5 | Export pour le plan de mobilité employeur (PDME) | RF3 | oui | — | P |

---

## Ordre proposé

1. **Lot 0**, avant toute fonctionnalité : sans lui, ni recette ni tests. Exception décidée le 16/12/2026 : la version de test (S3) peut venir après les premières fonctionnalités, mais avant l'inscription du premier agent réel ; en attendant, la recette se fait sur la version réelle.
2. **Lots 1 à 4 et U1** : le premier service utile. L'agent se connecte, fait son bilan, voit ses alternatives, et on sait mesurer s'il change.
3. **Lot 5**, puis **le reste du lot 6** : la mise en relation et le suivi.
4. **Lots 7 et 8**.

**Pour janvier** (Aisne, UGE) : les points 1 et 2 représentent 24 tickets, sans compter l'habilitation ProConnect. C'est très court pour une équipe de deux sans développeur. Décidé le 16/12/2026 : ces expérimentations démarrent sur la V2, sans passer par une V1 améliorée. Leur date de démarrage dépend donc de ces 24 tickets et de l'habilitation ProConnect.
