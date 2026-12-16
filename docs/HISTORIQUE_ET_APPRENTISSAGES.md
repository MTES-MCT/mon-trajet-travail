# Mon Diag'Mob V1 : historique et apprentissages

*État au 03/12/2026. Sources : bilan des retours usagers (05/11/2026), priorisation de la phase 2 (06/11/2026), backlog V1, FAQ des problèmes, code et base Grist de la V1. Aucune donnée personnelle.*

**En une phrase.** La V1 a touché 1 547 agents sur 3 territoires en 2026. Le bilan chiffré a fait réfléchir, mais seuls 1,4 à 2,4 % des 510 autosolistes ont changé durablement de mode, pour un objectif de 6 %. La V2 « Mon Trajet Travail » (maquette V13 du 08/12/2026) répond aux principales causes identifiées.

---

## 1. Chronologie

| Date | Étape |
|---|---|
| 2025 | 15 entretiens avec des référents mobilité, SGAR, RH et RSE. Parcours « passage à l'action » (03/09/2025) |
| Janv. 2026 | Formulaire DSFR, base Grist, envoi des e-mails par n8n et Brevo. Premier dépôt GitHub (formulaire) le 06/01/2026 |
| Févr. 2026 | Cartes individuelles et d'équipage (dépôt des « viewers »), script de matching V4 |
| Janv. à sept. 2026 | Déploiement en Loire-Atlantique (Nantes), Mayenne (Laval) et Ariège (Foix) : 1 547 agents |
| Juin 2026 | Questionnaire d'impact (143 autosolistes répondent). Comité de fin d'expérimentation le 29/06 : objectif de 6 % |
| 01/10/2026 | Feuille de route octobre 2026 à mars 2027. Budget obtenu : 30 000 € (44 % de la demande) |
| 09 au 14/10/2026 | Incidents de sécurité (clé d'API publique, règles d'accès Grist), création des tests fonctionnels |
| 15/10/2026 | Questionnaires de suivi des adoptants et des intentionnistes (30 réponses) |
| 05 et 06/11/2026 | Bilan des retours usagers, priorisation de la phase 2 |
| 18/11/2026 | Nouveaux seuils de distance par mode (voir `DECISIONS.md`) |
| 30/11/2026 | Maquette cliquable V12 « Mon Trajet » (10 écrans agent et référent) |
| 03/12/2026 | Audit de la base Grist V1 : coût faux ou en erreur pour 497 réponses sur 1 569 (`docs/v1/AUDIT_BASE_GRIST_2026-12-03.md`) |
| 08/12/2026 | Maquette V13 après retours de testeurs. Le service devient « Mon Trajet Travail » (14/12) |
| Déc. 2026 | Passage sur le dépôt du ministère, à deux développeurs |
| À venir | Lancements en janvier 2027 : SGCD de l'Aisne et Université Gustave Eiffel (personnels seulement) ; redéploiement à Foix ; fin de l'expérimentation (mars 2027) |

---

## 2. Résultats

```
1 547 agents ont répondu au formulaire (participation : Nantes 26 %, Laval 38 %, Foix 31 %)
  └─ 510 autosolistes (33 %)
       ├─ 357 placés dans un équipage de covoiturage (70 %)
       ├─  83 « voiture sans solution » (16 %)
       └─ 143 répondent au questionnaire de juin (28 %)
            ├─ C a changé ...... 18   → en octobre : 7 continuent, 3 moins souvent, 2 ont arrêté (12 répondants)
            ├─ B envisage ...... 27   → en octobre : 1 régulier, 1 ponctuel, 13 pas encore, 3 renoncent (18 répondants)
            └─ A rien prévu .... 98
```

- **Changement durable observé : 7 à 12 agents, soit 1,4 à 2,4 % des 510 autosolistes.** L'objectif de 6 % représente 31 agents : il faut environ tripler l'effet.
- Hypothèse retenue : les non-répondants de juin n'ont pas changé.
- Les profils vélo débouchent plus souvent sur un changement ou une intention (53 à 58 %) que le covoiturage « parfait » (22 %) ou « sans solution » (10 %).
- **La plupart des adoptants ont changé sans le binôme proposé** (7 covoitureurs sur 8 répondent « non, de mon côté »).
- Effectifs faibles : ce sont des signaux, pas des taux.

---

## 3. Ce qui a marché (à garder)

| Levier | Preuve |
|---|---|
| **Le bilan chiffré** (€, km, heures) | 71 % disent qu'il les a fait réfléchir (102 sur 143) |
| **Découvrir des collègues proches**, y compris d'autres administrations | 22 verbatims au comité ; « on était au même étage et on ne savait pas qu'on habitait à côté » |
| **La carte** | Citée 8 fois sur 18 par les intentionnistes ; mieux retenue que les e-mails |
| **Les messages qui montrent des personnes** (mise en relation, norme sociale) | Cliqués 2 à 4 fois plus que l'e-mail de bilan (40 à 45 % contre 8 à 13 %) |
| **Une démarche publique gratuite et clé en main** | Les 6 référents interrogés notent 8 à 10 sur 10 |
| **Le regroupement de plusieurs administrations d'un même site** | Atteint le volume critique (entretiens 2025, cités administratives) |

---

## 4. Ce qui n'a pas marché, et la réponse de la maquette V13

| Problème en V1 | Preuve | Réponse de la maquette V13 | Reste à faire |
|---|---|---|---|
| **Alternative proposée inadaptée** | 58 % des répondants (83 sur 143), 72 sur 98 chez les A | Bilan suivi de 3 options (covoiturage, vélo, bus) avec gain annuel | Calculer les 3 options pour tous, dont TC et intermodalité |
| **Une seule alternative proposée** | Retour des présentations de Laval et Nantes | Plusieurs options, une ligne chacune | — |
| **Formulaire à un seul mode** (pas de moto, de train, d'intermodalité) | 25 verbatims « modes manquants » | Mode choisi jour par jour, moto et télétravail ajoutés | Le matching doit raisonner jour par jour |
| **Horaires figés, contraintes familiales** (frein n°1) | 48 A sur 98, 7 B sur 18 | Horaires « fixe » ou « souple ± 15 », contraintes matin et soir, retour le midi, aller seulement | — |
| **Handicap non saisissable** | 0 réponse « vrai » sur 1 547 (question retirée) | Case « contrainte de santé ou handicap » | — |
| **Le bilan s'oublie** | 15 sur 143 ne s'en souviennent pas | Espace permanent, suivi hebdomadaire, messages « moment » | — |
| **Pas de premier contact** : l'e-mail de groupe ne suffit pas | Comité, entretiens d'octobre, suivis | Premier trajet daté (jour, heure, point de rendez-vous), message pré-rempli, rappel la veille, bus de secours au retour | — |
| **Équipage incompatible** (horaires, détour, télétravail) | 18 A « pas de covoitureur compatible » | Rôle conducteur ou passager, places, détour accepté (5, 10 ou 15 min) | Nouvel algorithme de matching |
| **Rien de crédible en zone rurale** | 14 verbatims au comité ; 16 % « sans solution » | Variantes « agent rural » et « sans option » (alerte quand un collègue s'inscrit, signalement anonyme au référent) | Contenu de la branche « pas de solution aujourd'hui » |
| **Le maintien n'est pas suivi** (silence de juillet à octobre) | 2 arrêts et 3 baisses sur 12 adoptants | Validation de la semaine en un clic, gains cumulés, attestation pour le forfait mobilités durables | — |
| **Le référent ne connaît pas le tableau de bord** | 2 référents sur 6 ne savaient pas qu'il existait | Espace référent : création du cluster en 10 min, carte du cluster, actions suggérées | Écrans référent inchangés depuis la V7 : à revoir |
| **E-mails non reçus, adresses erronées** | 15 envois vers des domaines inexistants | Connexion ProConnect (adresse vérifiée) | Habilitation ProConnect (DataPass) |
| **Vie privée** | 6 verbatims au comité (Nantes) | Adresse jamais affichée, zone de 500 m, hiérarchie exclue du suivi | Rédiger la politique (responsable de traitement, DPO et hébergeur à compléter) |

---

## 5. Pièges techniques à ne pas reproduire

| Ce qui s'est passé en V1 | Conséquence | Règle pour la V2 |
|---|---|---|
| Une clé d'API collée dans une page HTML publiée | Clé publique pendant 8 mois, encore visible dans l'historique Git | Aucun secret dans le code. Supprimer un fichier ne l'efface pas de l'historique |
| Le formulaire écrit directement dans la base, ouverte en écriture au public | Une table sans règle est lisible par tous ; une règle trop stricte a cassé tous les graphiques pendant 5 jours | Le navigateur parle à notre serveur, jamais directement à la base. Les droits se vérifient côté serveur |
| Une synthèse par service additionne les coordonnées GPS | Pour un groupe d'un seul agent, la somme donne son domicile | Ne jamais publier d'agrégat sous 5 agents ; ne jamais agréger de coordonnées |
| Les données de la carte voyagent dans l'adresse web (jusqu'à 7 900 caractères) | Liens trop longs, raccourcisseur maison dans n8n | Une page lit les données par identifiant, après connexion |
| Les numéros d'équipage sont recalculés à chaque passage du matching | Un ancien lien peut afficher la carte d'un autre équipage | Identifiants stables, jamais réutilisés |
| Matching lancé à la main sur tout le monde | Délais, renumérotation, déclencheur fragile (changement d'une colonne) | Matching au fil de l'eau, à chaque inscription ou modification |
| n8n sans accès API | Claude ne peut ni lire ni tester les workflows : chaque essai passe par un import manuel | La logique métier vit dans le code du dépôt, avec des tests |
| Tâches planifiées sur le PC de Baptiste | Elles ne tournent pas quand le PC est éteint | Tâches sur le serveur ou dans GitHub Actions |
| Mêmes seuils écrits à plusieurs endroits (formule Grist à 10 km, script à 9 km, documentation à 10 km) | Profils incohérents ; un trajet de 10 km pile tombe dans « déjà en mobilité durable » | Une seule source pour chaque seuil, testée |
| 5 versions du script de matching, 3 pages de carte, des guides périmés | On ne sait plus laquelle fait foi | Git fait l'historique : pas de copies `_old`, `_V3`, `backup` |
| Prénom déduit de l'adresse e-mail | Faux pour les adresses génériques ou composées | Prénom fourni par ProConnect ou saisi |
| Pas de contrôle de l'adresse e-mail | Rebonds, agents qui ne reçoivent rien | Adresse vérifiée par la connexion |
| 19 % des clics sont faits par des robots de filtrage (54 % chez `francetravail.fr`) | Statistiques de clic gonflées | Ignorer les clics de moins de 30 s ; ne pas mesurer l'impact par les clics |
| Ouverture et clic ne distinguent pas ceux qui changent (60 % contre 57 %) | Mauvais indicateur d'impact | Mesurer le comportement déclaré (validation de la semaine), pas l'engagement |
| Les boîtes préfectorales ouvrent très peu (10 à 19 %, contre 64 % à la DGFiP) | Messages perdus | Ne pas dépendre de l'e-mail seul ; l'espace connecté prend le relais |
| Le calcul TC (Transitous) échoue parfois et n'existe que pour 67 % des autosolistes | Options TC manquantes | Prévoir l'absence de réponse et la signaler comme telle, pas comme « pas de TC » |
| Données d'agents réelles lues sur le poste du développeur | Risque doublé avec deux développeurs | Développer avec des données fictives |

---

## 6. Inventaire de l'ancien dossier : ce qu'on reprend

On reprend **la logique et les textes, pas les fichiers**. Le code V1 est un bon cahier des charges, pas une base de départ.

| Élément V1 | Ce qu'on en garde | Ce qu'on laisse |
|---|---|---|
| Script de matching (`analyse_matchingsV4mapbox.py`, 4 400 lignes) | Les règles décrites dans `REGLES_METIER_V1.md` : clusters de lieux de travail, intersections de trajets, score, covélotaff, co-TC, diagnostic « sans solution » | Le fichier lui-même, les versions `_old`, `V3`, `backup` |
| Formulaire DSFR (`formulaire-diagmob-dsfr.html`) | Les questions, les affichages conditionnels, les appels aux services de calcul d'itinéraire | L'écriture directe dans Grist, la clé ORS dans le navigateur |
| Cartes (`diagmob-viewer`) | Le rendu Leaflet des tracés, la coupure du début du trajet près du domicile, la barre des types de voies cyclables | Les données dans l'adresse web, les 3 pages séparées |
| Formules Grist (coût, temps, CO₂) | Les coefficients, à sourcer (voir `REGLES_METIER_V1.md`) | Les défauts connus (vélo, mois de 4 semaines) |
| Séquence d'e-mails n8n et Brevo | Les textes, l'ordre des messages, les taux mesurés | Les workflows (identifiants de webhooks, déclencheurs fragiles) |
| `analyse_brevo.py` | La séparation des clics humains et automatiques | — |
| `tests_fonctionnels.py` et la FAQ | La liste des contrôles d'accès et de confidentialité à refaire en tests automatiques | Les contrôles propres à Grist |
| Questionnaires d'impact et de suivi | Les questions de mesure (A, B, C, freins, maintien) pour la validation en un clic | Les pages génériques où l'agent ressaisit son e-mail |
| Kit de communication, affiche, guides d'entretien, présentations | Contenus réutilisables pour les nouveaux territoires | Les fichiers avec des noms d'agents |
| Données Grist (agents, réponses) | Rien dans le dépôt. Agrégats seulement, dans la documentation | Toute donnée personnelle. Les agents V1 rejoignent la V2 en s'inscrivant eux-mêmes |
| Fichier d'accessibilité à pied des arrêts TC (CSV de 200 Mo) | La source, si on en a besoin | Le fichier |
