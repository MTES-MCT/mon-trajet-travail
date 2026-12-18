# Vision cible de la V2

*Proposition du 17/12/2026, rédigée par Nicolas avec Claude, **à valider avec Baptiste**. Une fois validée, elle intègre le backlog de la V1 partagé par Baptiste (ajout du 18/12, voir la partie 12) et sert de base au cadrage de tous les tickets (`/cadrer`), avant tout développement. Elle ne remplace ni `DECISIONS.md` (qui fait foi sur les décisions) ni `FEUILLE_DE_ROUTE.md` (qui sera mise à jour à partir de la partie 10).*

**Comment relire ce document.** Les parties 1 à 9 décrivent la cible. La partie 10 propose le découpage en tickets, son ordre et sa charge. La partie 12 montre ce que devient chaque élément du backlog de Baptiste. La partie 11 liste ce que Baptiste doit trancher ou compléter : c'est par elle qu'il faut commencer si le temps manque.

---

## 1. En une page

**Ce que la V2 doit permettre au lancement** (SGCD de l'Aisne et personnels de l'Université Gustave Eiffel, prévu en janvier 2027) :

1. Un agent se connecte par **ProConnect**, remplit le **formulaire**, voit son **bilan** et ses **alternatives** avec une **carte**, est **mis en relation** avec des collègues compatibles, et retrouve tout cela dans un espace permanent.
2. L'équipe gère les données dans un **Grist V2 propre**, qui rend les mêmes services que la base V1, sans ses défauts.
3. Les **référents mobilité** consultent des **indicateurs** de leur site.
4. Les **e-mails** partent automatiquement par **Brevo**, et l'agent peut répondre à l'équipe.

**Les quatre principes qui tiennent l'ensemble** (tous déjà décidés, rappelés ici car ils expliquent les choix) :

| Principe | Conséquence |
|---|---|
| Le navigateur parle à notre serveur, jamais à la base | Grist V2 est fermé au public ; les clés restent sur le serveur |
| Une règle de calcul vit à un seul endroit, testée | Les calculs sont dans le code ; Grist stocke les données et les paramètres |
| Rien n'est montré sur moins de 5 agents ; jamais de point sur un domicile | Le référent ne lit que des totaux ; un collègue est une zone de 500 m |
| Rien ne part vers un agent par accident | Les e-mails partent du serveur, avec un journal ; plus de colonne qui déclenche un envoi |

**Schéma d'ensemble**

```mermaid
flowchart LR
  Agent[Agent] -->|ProConnect| Serveur
  Referent[Référent] -->|lecture| GristAgr
  Equipe[Équipe] -->|comptes Grist| GristV2
  Equipe --> GristAgr
  Serveur[Serveur Python<br/>écrans DSFR, calculs, envois] <-->|API, clé serveur| GristV2[(Grist V2<br/>données personnelles<br/>fermé au public)]
  Serveur -->|totaux d'au moins 5 agents| GristAgr[(Grist indicateurs<br/>tableaux de bord)]
  Serveur --> Itin[Services d'itinéraires<br/>et Base adresse]
  Serveur --> Brevo[Brevo<br/>e-mails]
  Brevo -->|rebonds, désinscriptions| Serveur
```

---

## 2. « Iso V1 » : ce que cela veut dire

La V1 est archivée et n'est pas reprise (décision du 16/12). « Iso V1 » signifie donc : **la V2 rend les mêmes services, pas qu'elle reprend les mêmes tables**.

| Service rendu par la V1 | En V2 | Au lancement ? |
|---|---|---|
| Formulaire et calcul des trajets (voiture, vélo, TC) | Formulaire en 3 étapes, calcul par le serveur | Oui |
| Bilan : coût, temps, CO₂ | Écran « Mon bilan », formules corrigées, paramètres sourcés | Oui |
| Une alternative proposée (profil) | Plusieurs alternatives classées, avec gain | Oui |
| Carte individuelle du trajet | Carte sur l'écran du bilan et des alternatives | Oui |
| Équipages de covoiturage, covélotaff, co-TC | Top 3 des collègues, trajet d'essai | Oui (décidé le 17/12) |
| Carte d'équipage | Carte des alternatives (collègues en zones, tronçon commun) | Oui |
| E-mails : bilan, alternative, mise en relation, norme sociale | E-mails « Rendez-vous », « Ma semaine », « Moment » de la maquette | En partie (partie 7) |
| Questionnaire d'impact, suivis à 6 mois | Mesure en un clic à J+7, J+14, M+1, M+3, M+6 | Oui (indispensable aux 6 %) |
| Base consultable et enrichie par l'équipe | Grist V2 : vues de l'équipe, table d'enrichissement | Oui |
| Tableaux de bord | Document Grist d'indicateurs, widget de la DITP | Oui, version simple |
| Désistement traité à la main dans 5 tables | Suppression du compte par l'agent, en une fois | Oui |

---

## 3. Grist V2

### 3.1 Deux documents, deux rôles

| Document | Contenu | Qui y accède |
|---|---|---|
| **Grist V2 « données »** | Tout ce qui est personnel : agents, adresses, trajets, suivi, e-mails envoyés | Le serveur (clé) et l'équipe (comptes Grist nominatifs). Aucun accès anonyme, règle par défaut : tout refuser |
| **Grist « indicateurs »** | Uniquement des totaux portant sur au moins 5 agents, par site et par mois | L'équipe, et les référents en lecture |

Pourquoi deux documents : le widget de tableaux de bord demande l'« accès complet au document » et agit avec les droits de la personne qui consulte. Dans un document qui ne contient que des totaux, cet accès ne peut rien révéler.

Deux règles reprises du backlog de Baptiste :

- **Le serveur accède à Grist par un compte de service, propriétaire des documents**, jamais par la clé personnelle d'un membre de l'équipe. S'il n'est pas propriétaire, les règles d'accès le bloquent comme un visiteur.
- **Un jeu de documents par version** : la version de test a ses propres documents Grist, remplis de données fictives. L'identifiant du document est un réglage du serveur, pas une valeur écrite dans le code.

### 3.2 Tables du document « données »

Une table = un sujet. C'est la réponse au principal défaut de la V1 (une table de 87 colonnes pour quatre usages, pas d'entité « agent », liens par adresse e-mail).

| Table | Une ligne = | Écrite par | Remplace en V1 |
|---|---|---|---|
| `Agents` | un agent (identifiant ProConnect, prénom, e-mail, administration, site, consentement, dates) | Serveur | les lignes en double de `DiagmobV2` |
| `Administrations` | une administration, avec sa **structure parente** (un SGCD rassemble plusieurs entités) | **Équipe** | `Liste_services` |
| `Sites` | un site de travail, avec ses administrations | **Équipe** (décidé le 18/12) | — (nouveau) |
| `Referents` | un référent et ses sites | Serveur | `Table_referents_mobilite_grist` |
| `Reponses` | les réponses de l'agent au formulaire (adresses, horaires, contraintes, covoiturage) | Serveur | colonnes de saisie de `DiagmobV2` |
| `Semaine_type` | un jour de la semaine d'un agent, avec son mode | Serveur | `Mode_Transport` (un seul mode) |
| `Trajets` | un trajet calculé pour un agent et un mode (distance, durée, dénivelé, tracé) | Serveur | `GPS_*`, `Distance_*`, `Temps_*`, tracés |
| `Bilans` | le bilan d'un agent et le gain de chaque alternative | Serveur | formules de coût, temps, CO₂ |
| `Mises_en_relation` | une proposition entre deux agents et son état | Serveur | `Equipage_*`, `Brevo` |
| `Suivi_semaines` | une semaine validée par un agent | Serveur | `SuiviAdoptants`, `SuiviIntentionnistes` |
| `Mesures` | une réponse à la question de mesure (J+7… M+6). L'adresse e-mail en est retirée après rapprochement, pour pouvoir garder les résultats plus longtemps que le compte | Serveur | `QuestionnairesImpact` |
| `Messages` | un e-mail envoyé ou prévu, et ce qu'il est devenu | Serveur | colonnes « e-mail envoyé », `BrevoKPI_*` |
| `Parametres` | une valeur de calcul : nom, valeur, unité, source, date | **Équipe** | constantes écrites dans les formules |
| `Suivi_equipe` | une note de l'équipe sur un agent (entretien, relance) | **Équipe** | colonnes de suivi de `DiagmobV2` |

Règles de construction :

- **Liens par colonnes de référence**, jamais par adresse e-mail ou numéro de ligne.
- **Catégories en type « Choix »** (modes, états), jamais en texte libre.
- **Pas de formule de règle métier dans Grist.** Le serveur calcule et écrit le résultat. Grist garde des formules d'affichage seulement.
- **Une donnée personnelle n'existe qu'à un endroit.** Pas de copie de l'adresse ou du téléphone.
- **Identifiants stables**, jamais réutilisés.
- La case « contrainte de santé ou handicap » est une donnée sensible : elle attend l'avis du délégué à la protection des données avant d'être créée.

### 3.3 Gestion de la base et enrichissement

« Enrichir » recouvre deux choses, qu'on sépare :

- **Enrichissement automatique** : le serveur complète la saisie (coordonnées, département, trajets par mode, bilan). L'équipe le lit, ne le modifie pas.
- **Enrichissement par l'équipe** : notes d'entretien, qualification, relances. Il va dans `Suivi_equipe`, liée à l'agent. L'équipe peut y ajouter des colonnes sans risque pour l'application.

`Parametres` est la seule table que l'équipe modifie et que les calculs lisent : changer le coût au kilomètre s'y fait en une ligne, avec sa source. Une modification y est une décision : elle se note dans `DECISIONS.md`.

Pages prévues pour l'équipe dans le document : agents par site, bilans, mises en relation en attente, e-mails en échec, paramètres.

### 3.4 Tableau de bord des référents

- Le serveur calcule chaque nuit les indicateurs et les écrit dans le document « indicateurs ». **Le seuil de 5 est appliqué par le serveur avant l'écriture** : un groupe plus petit n'est pas écrit du tout.
- Les graphiques sont faits avec le widget **Advanced Charts DSFR** de la DITP (licence MIT, style de l'État, export PDF). Le widget sait aussi afficher des cartes, mais le tableau de bord de la V2 n'en contient pas. Sa configuration vit dans le document.
- **Lisibilité d'abord.** En V1, deux référents sur six ignoraient l'existence du tableau de bord, et quatre graphiques sur huit étaient illisibles sur un portable. Règles reprises du backlog : 4 à 6 indicateurs clés par page, un graphique par question, des libellés courts (« Voiture seule », « TC », « Vélo »), au plus 3 graphiques par page, pensé d'abord pour un petit écran. Toujours afficher les effectifs, pas seulement des pourcentages.
- **Deux niveaux de lecture** : par administration, et par structure parente (le SGCD dans son ensemble).

Indicateurs proposés. Tous sont des totaux, masqués sous 5 agents.

| Page | Indicateur | Origine | Quand |
|---|---|---|---|
| Participation | Nombre d'inscrits, taux de participation | Maquette | Lancement |
| Modes | Parts modales actuelles (voiture seule, covoiturage, TC, vélo, marche) | Backlog, demande du 18/11 | Lancement |
| Modes | Répartition des agents par tranche de distance (0 à 5 km, 5 à 10 km, plus de 10 km) | Backlog, demande du 18/11 | Lancement |
| Coûts | Distance, coût et émissions moyens | V1 | Lancement |
| Potentiel | Parts modales potentielles : une seule catégorie par agent, le vélo passant avant les TC | Backlog, demande du 18/11 | Lancement |
| Potentiel | Nombre d'autosolistes ayant 0, 1, 2 ou 3 alternatives pertinentes | Backlog, demande des référents | Lancement |
| Potentiel | Temps moyen en voiture comparé aux autres modes ; agents sans alternative | Backlog | Lancement |
| Potentiel | Voyageurs-kilomètres par mode, et part reportable (décision du 18/11) | Backlog, demande du 18/11 | Lancement |
| Changement | Taux de changement déclaré, par mode adopté ou envisagé (objectif 6 %) | Objectif | Après U4 |
| Changement | Mode identifié des bénéficiaires du forfait (objectif 40 %) | Objectif | Après U3 |

C'est beaucoup pour un premier tableau de bord : la question E (partie 11) demande à Baptiste d'en retenir 4 à 6 pour le lancement.

**Accès par site.** Le backlog décrit le mécanisme : une table des référents autorisés (adresse e-mail et site), utilisée par les règles d'accès de Grist pour ne montrer à chacun que les lignes de son site. C'est ce que l'essai RF0 doit valider, avec deux autres points : le widget fonctionne-t-il pour un compte en lecture seule, non propriétaire (en V1, les graphiques étaient vides pour un invité, cause jamais établie) ; les référents peuvent-ils se connecter au Grist de l'incubateur.

---

## 4. Interface agent

Pile décidée : un serveur Python qui affiche les écrans DSFR, hébergé sur Scalingo. La maquette V16 fait référence pour le parcours et les textes ; son code n'est pas repris.

| Écran | Ce que l'agent y fait | Données dynamiques | Carte |
|---|---|---|---|
| Accueil (public) | Comprend le service, clique « Faire mon bilan » | Chiffres du site, si au moins 10 agents | Non |
| Connexion | Se connecte par ProConnect ; est rattaché à son administration et à son site | Identité ProConnect | Non |
| Formulaire, 3 étapes | Trajet et semaine type ; horaires et contraintes ; covoiturage et accords | Adresses (Base adresse nationale) | Non |
| Mon bilan | Voit coût, temps, CO₂ ; corrige son tracé | Bilan calculé | Son tracé seul |
| Mes alternatives | Compare covoiturage, vélo, bus ; règle le curseur « jours autrement » | Gains recalculés, Top 3 | Collègues en zones, itinéraire vélo, ligne de bus |
| Trajet d'essai | Propose un premier trajet daté à un collègue | État de la proposition | Rendez-vous |
| Autour de moi | Voit qui fait sa route, par jour et par mode | Zones d'au moins 5 agents | Carte persistante |
| Mon suivi | Valide sa semaine, voit ses gains, télécharge son attestation | Semaines, forfait | Non |
| Confidentialité | Lit la politique, arrête les e-mails, supprime son compte | — | Non |

Exigences communes : composants DSFR officiels, mobile et bureau, RGAA dès l'écriture, textes issus du catalogue de la maquette, aucune donnée personnelle dans une adresse web.

**ProConnect.** Développement sur l'environnement d'intégration ; la mise en production attend l'habilitation DataPass (demande déposée par Baptiste). Deux vérifications restent à faire : comment se connectent les personnels de l'UGE, et si l'organisation fournie par ProConnect suffit à rattacher l'agent à son administration.

---

## 5. Calculs et règles

Cette partie reprend les lots 2 à 6 de la feuille de route. Règle commune : chaque calcul est dans le code, lit ses valeurs dans `Parametres`, et a son test, avec les valeurs de `REGLES_METIER_V1.md` comme cas de départ.

| Calcul | Ce qu'il fait en V2 | Ce qui change par rapport à la V1 | Tickets | Reste à trancher |
|---|---|---|---|---|
| **Trajets** | Le serveur calcule voiture, vélo (dénivelé, types de voies), TC et vélo + TC | Plus de calcul dans le navigateur ni de clé visible. Temps en voiture avec trafic réel (décidé le 18/11) au lieu d'un facteur multiplicateur. Une absence de réponse TC est dite comme telle, pas comme « pas de TC » | F5 | Choix des services d'itinéraires : zone sensible, car ils reçoivent des coordonnées |
| **Bilan** | Coût, temps et CO₂ par mois et par an, en coût complet au prix actuel du carburant | Défauts corrigés : coût du vélo, intermodalité, mois de 4 semaines. Une seule valeur par constante | B1, B2 | Sources des coefficients (question 12) |
| **Éligibilité des modes** | Plusieurs modes proposés à la fois : vélo et vélo électrique jusqu'à 12 km, marche en plus sous 2 km, covoiturage jusqu'à 90 km, TC jusqu'à 2 h | Un seul seuil par mode, à un seul endroit (la V1 en avait trois pour le vélo) | A1 | Seuils de dénivelé (question 7) ; « vélo crédible » (question J) |
| **Gains** | Gain de chaque alternative en euros, temps et CO₂ ; curseur « jours autrement par semaine » ; forfait mobilités durables | Nouveau | A2 | Paliers du forfait à vérifier ; règle de partage des frais de covoiturage |
| **Mise en relation** | Collègues compatibles jour par jour, selon le rôle, les places, le détour accepté et les horaires souples ; recalcul à chaque inscription | Plus de traitement lancé à la main ; identifiants stables | M1, M2 | Algorithme (question 8) ; ce que voit le collègue (question 9) |
| **Premier trajet** | Proposition datée à un collègue, réponse dans le service, rappel la veille, solution de secours au retour ; premier trajet à vélo accompagné | Remplace l'e-mail de groupe, qui ne déclenchait pas de contact | M3, M4, M5 | Question 9 |
| **Sans collègue compatible** | Renvoi vers la plateforme de covoiturage du territoire ; alerte quand un collègue compatible s'inscrit | Remplace « voiture sans solution » | M6, M7 | Question 5 |
| **Mesure** | Une question en un clic à J+7 et J+14 après un engagement, puis M+1, M+3, M+6 | Remplace le questionnaire de juin ; on mesure le comportement déclaré, pas les clics | U1 | Qui reçoit la mesure (question N) |

**Apports du backlog aux calculs**, à confirmer avec Baptiste avant le cadrage :

- **Vélo « crédible »** (A1). Un trajet à vélo n'est proposé comme réaliste que si une part suffisante se fait sur piste cyclable (plus de 50 % dans l'étude reçue le 18/11), et jamais sur chemin non revêtu. Effet : un agent à 8 km sans piste n'est plus compté dans le potentiel vélo.
- **Nombre d'alternatives pertinentes** (A1, RF3a). Pour chaque autosoliste, combien de modes sont réalistes, avec une tolérance de temps par rapport à la voiture. Premiers chiffres de la V1 (506 autosolistes) : 32 % ont une alternative au moins aussi rapide, 58 % en acceptant 10 minutes de plus.
- **Coordonnées arrondies** (F5). Si un service d'itinéraires commercial est retenu pour le trafic, on lui envoie des coordonnées arrondies, pas des adresses.
- **Robots de filtrage** (S9). Les clics faits moins de 30 secondes après la livraison d'un e-mail sont ignorés.
- **Indicateurs d'impact fixés à l'avance** (U4). Taux de maintien : adoptants qui continuent, sur adoptants répondants. Taux de passage à l'acte : intentionnistes passés au nouveau mode, sur intentionnistes répondants. Effectifs toujours affichés.

---

## 6. Cartographie

**Un seul composant de carte**, réutilisé sur tous les écrans, qui remplace les trois pages de carte de la V1. La maquette prévoit MapLibre avec un fond IGN.

Ce qu'on reprend de la V1 : le rendu des tracés, la coupure du début du trajet près du domicile, la barre des types de voies cyclables. Ce qu'on abandonne : les données dans l'adresse web, les numéros d'équipage recalculés.

| Ce qu'on affiche | À l'agent lui-même | À un collègue |
|---|---|---|
| Tracé du trajet | Entier | Tronçon commun seulement |
| Domicile | Zone « Chez vous » de 500 m | Zone de 500 m, repère au centre |
| Collègues | Repères numérotés du Top 3, au centre de leur zone | — |
| Densité | Zones d'au moins 5 agents | Idem |
| Lieu de travail, rendez-vous | Oui (lieu public) | Oui |

**Le référent ne voit aucune carte en V2** (décidé le 18/12) : ni carte du site, ni carte des zones. Il a uniquement son tableau de bord dans Grist. Une carte pour le référent sera étudiée en V3 si le besoin se confirme.

**Point d'attention sur « voir les points et les tracés comme en V1 ».** La V1 montrait des points et des tracés de collègues. La V2 ne peut pas montrer un point sur un domicile ni un tracé individuel à quelqu'un d'autre : c'est la règle de confidentialité du projet. Les cartes de la V2 montrent donc **le tracé de l'agent en entier, et les autres en zones**. Si Baptiste attend autre chose (par exemple une carte de travail pour l'équipe), il faut le dire : ce serait un besoin différent, à cadrer à part.

Chaque carte a un équivalent texte (la liste voisine dit la même chose), et chaque repère est un bouton nommé.

---

## 7. Notifications et échanges avec les usagers

### 7.1 Fonctionnement

- Le **serveur** décide quoi envoyer et quand ; **Brevo** envoie. n8n et le webhook Grist de la V1 ne sont pas repris : la logique est dans le dépôt, avec des tests.
- Une **tâche planifiée** sur le serveur prépare chaque jour les envois dus (veille d'un trajet, vendredi, J+7…).
- Chaque envoi est inscrit dans `Messages` **avant** de partir : un même message ne part jamais deux fois, et l'équipe voit ce qui a été envoyé à qui.
- Brevo renvoie au serveur les **rebonds et désinscriptions**, qui sont notés sur l'agent.
- Tout e-mail contient un lien de désabonnement ; l'agent choisit sa fréquence sur la page Confidentialité.
- Les liens des e-mails ne contiennent aucune donnée personnelle. Un **lien signé à durée limitée** permet seulement à l'agent de valider son propre suivi en un clic. Tout ce qui engage un collègue demande une connexion.

### 7.2 Séquence

| Famille | E-mail | Déclencheur | Au lancement ? |
|---|---|---|---|
| Bilan | « Votre bilan est prêt », lien vers l'espace | Formulaire terminé | Oui |
| Moment | Jamais pratiqué ; remotivation | Pas de trajet autrement après X jours ; semaine blanche | Oui (version simple) |
| Mesure | Question en un clic | J+7 et J+14 après un engagement, puis M+1, M+3, M+6 | Oui |
| Ma semaine | Lendemain d'un trajet ; vendredi | Trajet prévu ; chaque vendredi | Avec « Mon suivi » |
| Rendez-vous | Proposition reçue ; sans réponse ; veille | Proposition d'un collègue | Oui |
| Moment | Nouveau collègue compatible | Inscription d'un collègue | Oui |

### 7.3 « Échanger avec les usagers »

Trois besoins possibles, du plus simple au plus coûteux. Proposition : **1 et 2 au lancement, 3 non**.

1. **L'agent répond à un e-mail** : la réponse arrive dans la boîte de l'équipe (adresse de réponse). Rien à développer.
2. **L'équipe écrit à un groupe d'agents** (par site, par profil) : envoi depuis le serveur à partir d'une sélection, avec journal dans `Messages`. Chaque envoi groupé est confirmé par un humain.
3. **Une messagerie dans le service** (fil de discussion entre l'agent et l'équipe, ou entre agents) : non prévue par la maquette. À écarter sauf besoin exprimé.

Entre agents, la maquette prévoit une **proposition de trajet relayée par le service**, pas une messagerie libre (voir la question 9 de `DECISIONS.md`).

---

## 8. Socle : ce qui garantit que ça marche et que c'est sûr

Cette partie reprend le lot 0 de la feuille de route. L'équipe ne compte pas de développeur : ce socle est ce qui remplace la relecture de code par un humain.

| Élément | Ce que c'est | Ticket |
|---|---|---|
| Deux versions en ligne | Une version réelle et une version de test, mises à jour automatiquement. La version de test peut venir après les premières fonctionnalités, mais **doit exister avant l'inscription du premier agent** | S3 |
| Données fictives | Une centaine d'agents fictifs sur deux sites, l'un urbain, l'autre rural. Aucune donnée réelle sur les postes ni dans le dépôt | S5 |
| Contrôles automatiques | À chaque Pull Request : tests des parcours, accessibilité, secrets, dépendances, analyse du code | S4 |
| Test permanent du Grist | Sans identification, aucune table n'est lisible et aucune n'est sans règle | S7 |
| Tests de confidentialité | Un test par règle : seuil de 5, zone de 500 m, aucune donnée dans les adresses web | Avec chaque ticket concerné |

**Avant la première mise en production**, quatre conditions ne dépendent pas du développement et doivent être lancées dès maintenant, car leurs délais ne sont pas entre nos mains :

- l'**habilitation ProConnect** (demande déposée, réponse attendue) ;
- le **cadre RGPD** : responsable de traitement, délégué à la protection des données, durées de conservation, analyse d'impact (question 10) ;
- l'**audit RGAA**, dont le moment reste à fixer (question 10) ;
- la désignation du **développeur référent**, sans qui aucune PR en zone sensible ne peut être fusionnée (question 4).

**L'homologation de sécurité est renvoyée à la V3** (décidé le 18/12, Nicolas) : la V2 ouvre sans elle. Point à confirmer auprès du responsable sécurité du ministère, car une homologation est en principe attendue avant la mise en service d'un service de l'État ; une forme allégée ou provisoire existe peut-être pour une expérimentation. Ce qui reste en V2 et ne change pas : le développeur référent sur les zones sensibles, `/audit-securite` avant chaque mise en production, les contrôles automatiques, le Grist fermé au public.

**À demander à la DNUM avant de s'engager sur Scalingo** (liste du backlog) : conditions de l'accès (durée, quotas, ce qui se passe si l'offre s'arrête), niveau de qualification attendu pour héberger des données d'agents, sauvegardes, personne référente. À ajouter à l'échange prévu avec le CTO (question 4).

---

## 9. Ce qui n'est pas dans la V2 au lancement

- La reprise des données de la V1 : les agents V1 rejoignent la V2 en s'inscrivant.
- **La création d'un site par le référent lui-même** (écran « Créer un site » de la maquette, ticket RF1) : elle ne fait pas partie de la V2, elle est renvoyée à une V3 (décidé le 18/12). L'équipe crée les sites des trois expérimentations à venir, directement dans Grist.
- **La carte du site dans l'application** (second écran de l'espace référent de la maquette) : renvoyée elle aussi à une V3 (décidé le 18/12). En V2, le référent n'a donc pas d'espace dans l'application : il consulte ses indicateurs dans Grist. Il n'a pas non plus de carte des zones dans Grist : ce sera un développement de V3 si nécessaire.
- L'export pour le plan de mobilité employeur, le signalement anonyme au référent.
- Une messagerie dans le service.
- Du backlog de Baptiste, renvoyés après la V2 :
  - la **carte des corridors pour les autorités organisatrices** (itinéraires regroupés des autosolistes, demande du 02/11) : c'est une carte pour le référent, donc en V3 comme les autres ;
  - la **densité urbaine** (grille de l'INSEE), jugée non prioritaire dans le backlog ;
  - le **réseau d'ambassadeurs** au-delà du vélo accompagné ;
  - les questions d'**appétence** et de **freins**, prévues dans un questionnaire de suivi plutôt que dans le formulaire.
- PostgreSQL : seulement si le volume ou les droits l'exigent.

---

## 10. Découpage en tickets proposé

La feuille de route du 14/12 reste la base. Cette vision y **ajoute 7 tickets** (marqués « nouveau ») et **en découpe un** (RF3). Le détail de chaque ticket existant (dépendances, taille, question bloquante) reste dans `FEUILLE_DE_ROUTE.md` ; les écarts sont listés plus bas. Les références et les lots existants sont gardés, pour que les étiquettes du kanban restent valables.

### Palier 1 — Lancement : du bilan au premier trajet avec un collègue

| Lot | Tickets | Remarque |
|---|---|---|
| 0 Socle | S1 à S7 | S2 est déjà cadré (ticket n° 2) |
| 0 Socle | **S8 (nouveau)** Pages de l'équipe dans le Grist V2 : gestion de la base, table `Suivi_equipe` | Répond à « gestion de la BDD, enrichissement » |
| 0 Socle | **S9 (nouveau)** Socle e-mails : envoi par Brevo depuis le serveur, table `Messages`, désabonnement, retours de Brevo | Zone sensible. Nécessaire avant U1 |
| 1 Connexion | C1, C2, C3 | Zone sensible |
| 2 Formulaire | F1 à F6 | |
| 3 Bilan | B1 à B4 | |
| 3 Bilan | **B5 (nouveau)** Composant de carte : fond IGN, tracé de l'agent, zone « Chez vous » | Avant B3 et B4 |
| 4 Alternatives | A1, A2, A3 | |
| 4 Alternatives | **A4 (nouveau)** Carte des alternatives : itinéraire vélo, ligne de bus | Après B5 |
| 5 Collègues et premier trajet | M1 à M7 | Dans le lancement (décidé le 17/12). M1 (matching) est à redécouper au cadrage. Attend les questions 5, 8 et 9 |
| 6 Mesure | U1 | |
| 6 Mesure | **U5 (nouveau)** E-mails « bilan prêt » et « moment » (version simple) | Après S9 |
| 8 Référent | **RF0 (nouveau)** Essai du widget de la DITP sur un compte non propriétaire | Court ; lève la question 20 avant RF3 |
| 8 Référent | **RF3a** Document Grist « indicateurs » alimenté par le serveur, seuil de 5 | Découpe RF3. Zone sensible |
| 8 Référent | **RF3b** Tableau de bord du référent avec le widget, accès par site | Découpe RF3. Zone sensible |
| 8 Référent | RF2 Kit d'invitation : affiches avec QR code vers le service, modèles d'e-mails de présentation et de relance | Contenu précisé le 18/12 (Nicolas). Se prépare en parallèle du développement, sans dépendance technique. Pour les sites créés par l'équipe (RF1 est hors V2) |

Soit une quarantaine de tickets (40 avant redécoupage de M1), dont plus de la moitié en zone sensible.

### Ordre de réalisation du palier 1

L'ordre suit les dépendances de la feuille de route. Deux personnes peuvent avancer en parallèle à partir de l'étape 2.

| Étape | Tickets | Ce qu'on obtient |
|---|---|---|
| 1 | S1, S2, puis S4, S5, S6, S7 | Une première page, contrôlée automatiquement, et un Grist V2 fermé |
| 2 | C1, C2, C3 · en parallèle S8, S9, RF0 | Un agent se connecte ; l'équipe a ses pages Grist ; les e-mails peuvent partir |
| 3 | F1 à F5 · en parallèle B1, B5 | Le formulaire est rempli et les trajets sont calculés |
| 4 | B2, B3, A1, A2, A3, A4 · en parallèle U1, U5 | **Premier service utile** : bilan, alternatives, carte, mesure |
| 5 | M1, puis M2, M3, M4 · en parallèle M5, M6, M7 | Mise en relation et premier trajet |
| 6 | RF3a, RF3b · puis S3, B4, F6 | Tableau de bord du référent ; version de test avant le premier agent |

L'étape 4 correspond au « premier service utile » de la feuille de route (lots 1 à 4 et U1). Si la date presse, c'est le point où l'on peut ouvrir à un premier site, la mise en relation arrivant quelques semaines après.

**Hors de cet ordre : le kit d'invitation (RF2).** C'est un travail de communication, pas de développement : il se prépare en parallèle, dès maintenant. Il contient :

- des **affiches** qui présentent Mon Trajet Travail, avec un **QR code** vers l'interface. Messages mis en avant : d'abord le gain de budget, ensuite la santé et l'économie de CO₂ ;
- des **modèles d'e-mails** que le référent envoie à ses agents : présentation du service, puis relance, pour les inviter à se connecter et à remplir le formulaire.

Le QR code pointe vers l'adresse publique du service, sans aucune donnée personnelle. Il ne peut être imprimé qu'une fois cette adresse fixée.

### Charge du palier 1

Tailles de la feuille de route : P = un à deux jours, M = trois à cinq jours, G = à redécouper. Les tailles des tickets nouveaux sont des estimations de cette vision.

| Lot | Tickets | Dont zone sensible | Tailles | Jours de développement |
|---|---|---|---|---|
| 0 Socle | 9 | 6 | 4 P, 5 M | 19 à 33 |
| 1 Connexion | 3 | 3 | 1 P, 2 M | 7 à 12 |
| 2 Formulaire | 6 | 4 | 5 P, 1 M | 8 à 15 |
| 3 Bilan | 5 | 0 | 3 P, 2 M | 9 à 16 |
| 4 Alternatives | 4 | 0 | 4 M | 12 à 20 |
| 5 Collègues et premier trajet | 7 | 6 | 2 P, 4 M, 1 G | 14 à 24, **sans M1** |
| 6 Mesure | 2 | 2 | 1 P, 1 M | 4 à 7 |
| 8 Référent | 4 | 2 | 2 P, 2 M | 8 à 14 |
| **Total** | **40** | **23** | | **81 à 141, sans M1** |

À deux en parallèle, cela représente **8 à 14 semaines de développement**, sans compter le matching (M1), le cadrage des 40 tickets, la recette, ni l'attente de l'avis du développeur référent sur 23 tickets. La feuille de route jugeait déjà « très court » un périmètre de 24 tickets pour janvier.

### Écarts avec la feuille de route du 14/12

| Sujet | Feuille de route | Cette vision | Pourquoi |
|---|---|---|---|
| Périmètre de janvier | Lots 0 à 4 et U1 : 24 tickets | 40 tickets | Mise en relation (décision du 17/12), tableau de bord du référent, tickets nouveaux |
| Lot 5 | Après le premier service utile | Dans le lancement | Décision du 17/12 |
| Tableau de bord (RF3) | Un ticket, après U4 | Deux tickets (RF3a, RF3b) et un essai (RF0), avant U4 | Demandé pour le lancement. Le taux de changement s'ajoute quand U4 est livré |
| Créer un site (RF1) | Lot 8 | Hors V2, renvoyé à une V3 | Décision du 18/12 : l'équipe crée les sites des trois expérimentations à venir |
| Kit d'invitation (RF2) | Après « Créer un site » (RF1) | Au lancement, sans RF1 | Le kit est préparé pour les sites créés par l'équipe |
| E-mails | Pas de ticket de socle ; gabarits « moment » dans R2 (lot 7) | S9 (socle) et U5 (bilan et « moment », version simple) au lancement ; R2 garde la fréquence choisie et les gabarits complets | U1 envoie des e-mails : il lui faut un socle avant |
| Carte | Pas de ticket propre | B5 (composant), A4 (alternatives) | La carte sert à quatre écrans de l'agent : un composant commun évite de la refaire |
| Espace référent dans l'application | « Créer un site » (RF1) ; la carte du site n'avait pas de ticket | Hors V2, renvoyé à une V3 | Décisions du 18/12. En V2, le référent a son tableau de bord dans Grist |
| Gestion de la base | Dans S6 | S8 en plus | S6 crée les tables ; S8 crée les pages dont l'équipe se sert |

### Palier 2 — Suivi

Reste du lot 6 (U2 à U4), **U6 (nouveau)** envois groupés par l'équipe, e-mails « Ma semaine ».

### Palier 3 — Autour de moi et outils du référent

Lot 7 (R1, R2), RF4, RF5.

### Méthode

1. Baptiste valide ou corrige cette vision ; les réponses de la partie 11 sont inscrites dans `DECISIONS.md`.
2. `FEUILLE_DE_ROUTE.md` est mise à jour avec les tickets nouveaux, les paliers et les écarts ci-dessus.
3. Chaque ticket du palier 1 est cadré avec `/cadrer`, validé par un humain, puis créé dans le kanban. Un ticket dont la question n'est pas tranchée reste « à cadrer ».
4. Le développement commence quand le palier 1 est entièrement cadré.

---

## 11. À trancher ou à compléter avec Baptiste

**A. Décidé le 17/12 (Nicolas) : la mise en relation fait partie du lancement.** Le lot 5 entre dans le palier 1. Trois conséquences, à voir avec Baptiste :

- les questions 5 (place du covoiturage et du vélo), 8 (algorithme de matching) et 9 (ce que voit le collègue proposé) de `DECISIONS.md` deviennent **bloquantes pour le lancement** : le lot 5 ne peut pas être cadré sans elles ;
- le matching (M1) est le plus gros ticket du projet. La maquette prévoit une première version simple (départ et horaires), la précision (tronçon commun, détour) venant ensuite : à confirmer ;
- la date de lancement (question I) est plus tendue encore.

**B. Le backlog couvre-t-il toutes « les améliorations prévues par Baptiste » pour Grist ?** La partie 3 intègre maintenant l'audit du 03/12 et le backlog (compte de service, structure parente, indicateurs). Reste-t-il des améliorations qui ne sont dans aucun des deux ?

**C. De quelles vues de la V1 l'équipe se sert-elle tous les jours ?** Pour que S8 reproduise les bonnes pages, et pas toutes.

**D. Comment les référents accèdent-ils au tableau de bord ?** Compte Grist nominatif (plus sûr, un référent ne voit que son site) ou lien de consultation. Dépend de l'essai RF0.

**E. Quels indicateurs pour le référent au lancement ?** La partie 3.4 en liste dix, dont huit possibles au lancement. Lesquels retenir pour rester à 4 à 6 ? Et pour les alternatives pertinentes : tolérance de 0 ou de 10 minutes, covoiturage compté ou non ?

**F. Où sont écrits les textes des e-mails ?** Dans le dépôt (testés, relus, versionnés ; une modification passe par une PR) ou dans des modèles Brevo (Baptiste les modifie seul, mais hors tests). Proposition : dans le dépôt.

**G. Que veut dire « échanger avec les usagers » ?** Confirmer la proposition de la partie 7.3.

**H. Que doit montrer la carte ?** Confirmer le tableau de la partie 6, en particulier qu'aucun point ni tracé individuel n'est montré à un tiers.

**I. La date de janvier.** 40 tickets, soit 8 à 14 semaines de développement à deux sans compter le matching (partie 10), dont 23 attendent l'avis d'un développeur référent qui n'est pas encore désigné (question 4), plus l'habilitation ProConnect et le cadre RGPD (question 10). Avec la mise en relation dans le lancement, janvier ne paraît pas tenable à deux sans développeur : il faut soit réduire le palier 1, soit décaler le lancement. Réductions possibles : ouvrir un premier site à l'étape 4 du palier 1 (bilan et alternatives), la mise en relation arrivant ensuite ; un matching simple au départ (question A), les TC en « absence de réponse » au départ, « Corriger mon trajet » (B4) et « Modifier mes réponses » (F6) après le lancement.

**J. Vélo « crédible » : quel seuil de piste cyclable ?** 50 % comme dans l'étude, ou autre. Ce choix réduit le potentiel vélo affiché aux référents et proposé aux agents.

**K. Quel mode met-on en avant ?** Le backlog recommande le vélo : les profils vélo débouchent sur un changement ou une intention dans 53 à 58 % des cas, contre 22 % pour le covoiturage « parfait ». La maquette V16 recommande au contraire le covoiturage dès qu'un collègue est compatible, parce qu'il tient mieux dans la durée. Les deux arguments sont fondés : à trancher avant de cadrer l'écran des alternatives (A3). Rejoint la question 5 de `DECISIONS.md`.

**L. Trois questions du backlog absentes du formulaire de la maquette. Les ajoute-t-on ?**
- un **arrêt régulier sur le trajet** (école, crèche, courses), qui rend le vélo et les TC difficiles. La maquette ne demande que des contraintes de matin et de soir ;
- des **jours de télétravail flottants**, alors que la maquette suppose une semaine habituelle fixe ;
- le **temps de trajet réel** estimé par l'agent, pour le comparer au temps calculé.
Chaque question allonge un formulaire que la maquette a déjà fait passer de 2 à 3 étapes.

**M. Itinéraires regroupés pour les autorités organisatrices** (demande du 02/11). Renvoyés en V3 avec les cartes du référent. Un tableau sans carte (communes d'origine, nombre d'agents, mode réaliste) suffirait-il en V2 ?

**N. Qui reçoit la question de mesure à M+1, M+3 et M+6 ?** La décision du 06/11 la déclenche après un engagement. Le backlog demande d'interroger aussi ceux qui n'ont rien prévu, pour savoir ce qui aurait changé sans le service. Proposition : l'envoyer à tous les autosolistes inscrits, puisque l'objectif de 6 % se calcule sur eux tous.

Questions déjà ouvertes dans `DECISIONS.md` qui bloquent le cadrage du palier 1 : 4 (développeur référent), 5, 8 et 9 (mise en relation), 10 (RGPD), 11 (ProConnect), 12 (sources des coefficients), 15 et 17 (langue du code, CI), 20 (tableaux de bord).


---

## 12. Ce que devient chaque élément du backlog de Baptiste

Le backlog a été écrit pour la V1. Ce tableau dit où chaque sujet se retrouve, pour vérifier que rien n'est perdu. Le fichier lui-même n'est pas dans le dépôt.

| Section du backlog | Sujet | Dans la vision | Ticket |
|---|---|---|---|
| 0 Sécurité | Règles d'accès, clés dans les fichiers, déclencheur par `Profil_Mobilite` | Réglé par l'architecture : Grist fermé, secrets en variables d'environnement, e-mails envoyés par le serveur | S6, S7, S9 |
| 0 Sécurité | Compte de service propriétaire du document | Partie 3.1 | S6 |
| 0 Sécurité | Environnement de test avec données fictives, tests après chaque changement | Parties 3.1 et 8 | S3, S4, S5 |
| 1 Fil de l'eau | Matching à chaque inscription, bilan immédiat, espace ProConnect | Parties 4 et 5 | C1, B3, M1, U5 |
| 2 Solutions | TC et intermodalité, TC de secours au retour, lignes de covoiturage locales | Partie 5 | F5, M4, M6 |
| 2 Solutions | Trafic dans le temps en voiture, coordonnées arrondies | Partie 5 | F5 |
| 2 Solutions | Vélo « crédible » : part de piste et revêtement | Partie 5, question J | A1 |
| 2 Solutions | Arrêt régulier sur le trajet | Question L | F3, si retenu |
| 2 Solutions | Navitia, Géovélo | Choix des services d'itinéraires, au cadrage | F5 |
| 2 Solutions | Seuils par mode (décisions du 18/11), dénivelé | Partie 5, question 7 de `DECISIONS.md` | A1 |
| 3 Matching | Détour plutôt que recouvrement, relais par parkings | Question 8 de `DECISIONS.md` | M1 |
| 4 Cartographie | Liens de carte stables | Sans objet : la carte se lit après connexion | B5 |
| 4 Cartographie | Carte anonyme des voisins | « Autour de moi », palier 3 | R1 |
| 4 Cartographie | Réseau d'ambassadeurs | Vélo accompagné en V2 ; le reste après la V2 | M5 |
| 5 Pilotage | Tableaux de bord lisibles, agrégats seuls, moins de 5 masqués | Partie 3.4 | RF3a, RF3b |
| 5 Pilotage | Alternatives pertinentes, parts modales, voyageurs-kilomètres, comparaison des temps | Partie 3.4, question E | RF3a |
| 5 Pilotage | Vue par structure parente | Parties 3.2 et 3.4 | S6, RF3a |
| 5 Pilotage | Accès réservé aux référents autorisés | Partie 3.4 | RF0, RF3b |
| 5 Pilotage | Résultats du changement de mobilité | Partie 3.4, après le lancement | U4 |
| 5 Pilotage | Suivi des e-mails, robots de filtrage | Parties 5 et 7 (table `Messages`) | S9 |
| 5 Pilotage | Contrôle de l'adresse e-mail | Sans objet : adresse vérifiée par ProConnect | C1 |
| 5 Pilotage | Itinéraires regroupés pour les autorités organisatrices | Partie 9, question M | V3 |
| 5 Pilotage | Densité urbaine | Partie 9 | Après la V2 |
| 6 Mesure | Interroger aussi ceux qui n'ont rien prévu | Question N | U1 |
| 6 Mesure | Indicateurs fixés à l'avance, effectifs affichés | Partie 5 | U4 |
| 6 Mesure | Calendrier des mesures, conservation, pseudonymisation | Partie 3.2 ; durées : question 10 de `DECISIONS.md` | U1, C3 |
| 6 Mesure | Demandes de forfait par service, avant et après | Hors du service : à demander aux administrations | — |
| 7 Enseignements | Vélo plus efficace que le covoiturage, plusieurs solutions à la fois | Question K ; plusieurs modes déjà décidés | A3 |
| 8 Plateforme | Serveur, Grist conservé, Scalingo | Déjà décidé le 16/12 | — |
| 8 Plateforme | Questions à la DNUM, obligations RGPD et sécurité | Partie 8 | — |
| 9 Questionnaire | Jours flottants, temps de trajet réel | Question L | F2, si retenu |
| 9 Questionnaire | Freins, appétence | Partie 9 | Après la V2 |
