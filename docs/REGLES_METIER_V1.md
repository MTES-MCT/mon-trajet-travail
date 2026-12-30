# Règles de calcul de la V1

*Relevé le 03/12/2026 dans le code et la base de la V1 : formules de la table Grist `DiagmobV2`, `config.py`, `analyse_matchingsV4mapbox.py`, `formulaire-diagmob-dsfr.html`. Ce sont les règles **telles qu'elles tournent**, défauts compris. Les changements déjà décidés sont signalés « Décidé ».*

**Usage.** Ce document sert de cahier des charges pour réécrire les calculs en V2. Chaque règle reprise doit avoir son test, avec les valeurs de ce document comme cas de départ.

---

## 1. Ce que l'agent saisit (V1)

Adresse du domicile et du lieu de travail (autocomplétion par la Base Adresse Nationale), service et employeur, **un seul mode de transport principal**, voiture électrique ou non, nombre moyen de jours sur site et jours de présence, une heure d'arrivée et une heure de départ, difficulté à se garer, forfait mobilités durables et prise en charge TC par l'employeur, volontaire pour être mentor vélo, accord pour être contacté (covoitureurs seulement), téléphone facultatif, consentement RGPD.

La maquette V13 remplace le mode unique par **un mode par jour** et ajoute horaires souples, contraintes, rôle conducteur ou passager, places et détour accepté.

---

## 2. Trajets calculés à la saisie

Le formulaire calcule les itinéraires dans le navigateur dès que les deux adresses sont connues.

| Mode | Service | Ce qu'on récupère | Limite connue |
|---|---|---|---|
| Adresse | API Adresse (BAN) | Coordonnées GPS | Vérifier l'adresse officielle actuelle du service (désormais opéré par l'IGN sur la Géoplateforme) |
| Voiture | OSRM, serveur de démonstration public | Distance, durée à vitesse libre, tracé | Pas de trafic : la V1 multiplie la durée par un **facteur trafic** (× 2,0 sous 10 km, × 1,7 sous 30 km, × 1,4 sous 60 km, × 1,15 au-delà). Le serveur de démonstration n'est pas fait pour la production |
| Vélo | OpenRouteService (profil vélo ou vélo électrique) | Distance, durée, dénivelé positif et négatif, types de voies, revêtements, tracé | Clé gratuite (2 000 requêtes par jour) visible dans le navigateur |
| TC | Transitous (MOTIS) | Durée, correspondances, modes, tracé ; calcul à rebours depuis l'heure d'arrivée | Échecs ponctuels (la V1 réessaie une fois après 2 s). Temps TC disponible pour 67 % des autosolistes seulement |
| Vélo + TC | Transitous (MOTIS) | Durée intermodale, correspondances | Idem |
| Lieux de covoiturage | Base nationale des lieux de covoiturage (BNLC), fichier local | Parkings proches des zones de rendez-vous | Fichier à mettre à jour à la main |

**Décidé (18/11/2026), remplacé le 30/12/2026 par l'IGN** (`DECISIONS.md`) : Google Maps (Routes) seulement pour le temps en voiture avec trafic. Coût estimé : nul pour 5 000 agents à une requête chacun (quota gratuit mensuel), environ 50 $ pour un aller et un retour. À vérifier avant : niveau de facturation du trafic, heure de départ type, envoi de coordonnées arrondies plutôt que d'adresses (RGPD).

À étudier (backlog) : Navitia pour les TC, Géovélo pour le vélo, part de pistes cyclables comme critère de « vélo crédible ».

---

## 3. Le bilan : coût, temps, CO₂

Toutes les valeurs sont **mensuelles**, calculées dans des formules Grist. Le nombre de lignes touchées par chaque défaut, et les constantes qui diffèrent d'une table à l'autre (0,19 ou 0,22 kg/km, 0,24 ou 0,30 €/km, 42 ou 48 semaines par an), sont dans `docs/v1/AUDIT_BASE_GRIST_2026-12-03.md`.

| Grandeur | Formule V1 | Défaut connu |
|---|---|---|
| Distance par mois | distance aller × 2 × jours sur site par semaine × 4 | Mois de 4 semaines (4,33 en réalité), sans congés. Distance voiture pour voiture, covoiturage, TC et intermodalité ; distance vélo pour vélo et marche |
| Coût voiture | distance par mois × 0,33 × 0,73 (≈ 0,24 €/km) ; × 0,5 si électrique | **Origine des coefficients non documentée** : à sourcer |
| Coût covoiturage | coût voiture ÷ 2 | Suppose toujours 2 personnes |
| Coût vélo / vélo électrique | renvoie 0,03 / 0,07 | **Défaut** : valeur fixe, pas multipliée par la distance (376 réponses touchées) |
| Coût TC | 41 €/mois, fixe | Pas de prise en charge employeur déduite |
| Coût intermodalité | texte « Prix de l'abonnement » | Pas de valeur ; le coût par jour qui en dépend est en erreur (121 réponses) |
| Temps par mois | durée aller × 2 × jours × 4 ÷ 60 | Marche = temps vélo × 3,5 |
| CO₂ voiture | 0,22 kg/km ; × 0,31 si électrique | **Source à documenter** (Base Empreinte de l'ADEME ?) |
| CO₂ covoiturage | 0,11 kg/km | Idem |
| CO₂ TC et intermodalité | 0,04 kg/km | Idem |
| CO₂ vélo électrique | 0,01 kg/km | Idem |
| CO₂ vélo, marche | 0 | — |

**Ce que demande la maquette V13** : euros par mois et par an, heures au volant dont temps dans les bouchons, CO₂, gain annuel de chaque option, forfait mobilités durables (100 € dès 30 jours à vélo ou en covoiturage, 200 € à 60 jours, 300 € à 100 jours ; rien pour le bus), abonnement TC déduit de la prise en charge.

**Décidé (05/11/2026, modifié le 30/12/2026)** : coût d'usage, hors achat du véhicule, au prix actuel du carburant (`METHODE_DE_CALCUL.md`).

---

## 4. Les profils attribués aux agents

Fonction `categoriser_profils()`. Seuls les autosolistes et les covoitureurs reçoivent une proposition.

| Profil | Condition V1 |
|---|---|
| `covelotaff_musculaire` / `covelotaff_vae` | Voiture seule, distance vélo ≤ 9 km, dénivelé supportable, un mentor vélo trouvé |
| `velo_musculaire` | Voiture seule, distance vélo < 6 km, dénivelé aller-retour ≤ 200 m, pas de mentor |
| `VAE` | Voiture seule, distance vélo de 6 à 9 km (ou moins mais trop pentu), dénivelé aller-retour ≤ 500 m |
| `covoit_parfait` | Voiture seule au-delà de 9 km, équipage avec mêmes jours et mêmes horaires |
| `covoit_journees` | Idem, mêmes jours seulement |
| `covoit_itineraire` | Idem, même itinéraire seulement |
| `voiture_sanssolution` | Voiture seule, aucune solution trouvée |
| `deja_covoiturage` | Covoitureur sans meilleur équipage |
| `deja_mobilite_durable` | Tous les autres modes, sans aucun filtre |
| `mentor_covelotaff` | Cycliste volontaire à qui des candidats covélotaff sont rattachés (valeur présente dans la base, d'après l'audit) |

**Incohérence à ne pas reproduire** : la formule Grist `Profil_selon_distance` coupe à 10 km (et un trajet de 10 km pile tombe dans « déjà en mobilité durable »), le script à 9 km, la documentation à 10 km.

**Décidé (18/11/2026), pas encore appliqué en V1** :
- vélo et vélo électrique jusqu'à **12 km** (au lieu de 9) ;
- **marche proposée en plus** des autres modes sous **2 km** ;
- voiture et covoiturage exclus au-delà de **90 km** (au lieu de 100) ;
- TC exclus au-delà de **2 h** ;
- **plusieurs modes proposés à la fois**.

Reste à décider : les seuils de dénivelé (200 m et 500 m aller-retour).

**Résultat mesuré** : les profils vélo débouchent sur un changement ou une intention dans 53 à 58 % des cas, contre 22 % pour `covoit_parfait` et 10 % pour `voiture_sanssolution` (143 répondants de juin, petits effectifs).

---

## 5. Le matching covoiturage

Calcul en lot, lancé à la main, sur les agents sans profil.

1. **Lieux de travail regroupés** en clusters de 600 m de rayon. On ne rapproche que des agents du même cluster.
2. **Agents éligibles** : voiture seule, ou covoitureur qui accepte d'être contacté, entre 9 et 100 km.
3. **Trajets qui se recouvrent** : tracés voiture projetés en Lambert 93 et élargis de 75 m ; une paire est retenue si le tronçon commun fait au moins 5 km, ou si les domiciles sont à moins de 3 km. Le détour (distance du domicile de B au trajet de A) doit rester sous 5 km.
4. **Score de la paire sur 100** :
   - jours de présence en commun : 45 points (rapportés aux jours de la personne la plus contrainte) ;
   - kilomètres en commun : 40 points (part moyenne du trajet de chacun) ;
   - heure d'arrivée : 10 points, dégressifs jusqu'à ± 30 min ;
   - heure de départ : 5 points, dégressifs jusqu'à ± 30 min.
5. **Équipages** : on garde les 3 meilleurs partenaires de chaque agent, on relie les agents entre eux, chaque groupe relié forme un équipage. Au-delà de 4 personnes, on le redécoupe selon le score.
6. **Zones de rendez-vous** : point du trajet du conducteur le plus proche du domicile du passager (sous 5 km), avec les parkings de la BNLC proches.

**Limites constatées** : pas de rôle conducteur ou passager, pas de nombre de places, une seule paire d'horaires pour toute la semaine, sensibilité au chemin choisi par le calcul d'itinéraire, numéros d'équipage recalculés à chaque passage.

**Pistes du backlog** : matching par **détour en minutes** (temps ajouté au conducteur) plutôt que par recouvrement de tracés ; relais par parkings de covoiturage communs si plus de 30 % des agents restent sans solution ; renvoi vers les lignes de covoiturage locales (exemple : BlaBlaCar Daily financé par l'agglomération de Laon).

La maquette V13 suppose un matching **jour par jour**, avec rôle, places, détour accepté (5, 10 ou 15 min), horaires souples, et une **notification quand un nouveau collègue compatible s'inscrit**.

---

## 6. Covélotaff (premier trajet accompagné à vélo)

- **Mentor** : agent qui a coché « mentor vélo » dans le formulaire (115 volontaires).
- **Candidat** : voiture seule ou covoitureur à 9 km ou moins à vélo.
- Paire retenue si les trajets vélo (élargis de 150 m) ont au moins 1,5 km en commun, ou 40 % du plus court ; détour sous 5 km ; priorité si le trajet du mentor passe à moins de 500 m du domicile du candidat.
- 3 candidats par mentor, jusqu'à 5 au second passage.

---

## 7. Co-TC (voisins qui viennent en transports en commun)

Pour chaque autosoliste : les agents du même cluster de travail qui viennent en TC ou en intermodalité et habitent à moins de 4 km à vol d'oiseau.

---

## 8. Diagnostic « sans solution »

Pour chaque `voiture_sanssolution`, le script donne la raison principale : distance trop courte, autre lieu de travail, recouvrement trop court, détour trop grand, équipage déjà plein, partenaire déjà en mobilité durable. Utile pour la branche « pas de solution aujourd'hui » et pour les remontées anonymes au référent.

---

## 9. Confidentialité : règles éprouvées en V1

| Règle | Pourquoi |
|---|---|
| Aucun chiffre ni aucune carte pour un groupe de moins de **5 agents** | Une synthèse sur un agent révélait son domicile |
| Aucune somme ni moyenne de coordonnées de domicile | Idem |
| Début du trajet coupé sur les cartes partagées (environ 300 m en V1 ; la maquette V13 montre une zone de 500 m) | Le domicile ne doit pas se deviner |
| Itinéraires transmis au référent regroupés, jamais individuels | Un trajet isolé révèle un domicile |
| Clics de moins de 30 s ignorés | Ce sont des robots de filtrage |

**Tranché le 15/12/2026** (voir `DECISIONS.md`) : la carte applique le seuil de 5 agents, comme la règle d'agrégat. La maquette V16 a été corrigée le 16/12 (la V13 colorait une zone dès 3 agents).

---

## 10. Séquence d'e-mails de la V1 et taux mesurés

| Étape | Délai | Contenu | Ouverture | Clic humain |
|---|---|---|---|---|
| Bilan | J0 | Km, €, heures, CO₂ par mois | 19 à 38 % | 8 à 13 % |
| Alternative | J+8 | Un seul mode proposé | 55 % (covoiturage) | 23 % (covoiturage), ≈ 40 % (vélo, VAE) |
| Mise en relation | J+18 | E-mail de groupe : prénoms, service, jours, horaires | 53 % | 40 % |
| Événement | J+22 | Rencontre organisée par le service | — | 40 inscrits sur 1 547 |
| Norme sociale | J+28 à J+34 | « 78 % des groupes comme le vôtre ont déjà testé » | 47 % | 45 % |
| Mesure | Juin | Questionnaire d'impact | — | 143 réponses d'autosolistes |

Sur 5 161 e-mails envoyés de janvier à septembre 2026 : 97 % livrés, 40 % ouverts, 3 % bloqués ou rejetés, 40 désinscriptions. Les taux d'ouverture sont peu fiables (images bloquées, robots de filtrage).
