# Mon Diag'Mob — Audit de la base Grist

> **Photo de la V1 au 03/12/2026**, conservée telle quelle. Elle sert à ne pas reproduire ces défauts dans la base V2 et à corriger la V1 si on la fait encore tourner. Les règles de calcul elles-mêmes sont décrites dans `docs/REGLES_METIER_V1.md`.
>
> **Attention à la proposition « inverser la règle par défaut » (partie 7).** Sur ce document V1, c'est ce qui a vidé tous les graphiques des tableaux de bord du 09 au 14/10/2026 : les graphiques avancés doivent lire la structure du document. Sur la V1, garder la règle par défaut à `-S` et protéger chaque table par sa propre règle. Sur une base V2 que seul notre serveur interroge, tout refuser par défaut redevient la bonne règle.

**Date :** 3 décembre 2026 · **Document audité :** « Formulaire Diag'Mob » (organisation `diagmob`)

La base fonctionne, mais le coût du trajet est faux ou en erreur pour 497 réponses sur 1 569 (32 %), à cause de deux formules. Deux autres formules contiennent une erreur qui ne touche encore aucune ligne. S'y ajoutent des constantes dont la valeur change d'une table à l'autre, et des fragilités : types non respectés, liens entre tables par adresse e-mail, données personnelles recopiées dans plusieurs tables.

## Périmètre

- **Lu** : la liste des 25 tables, leurs colonnes, les types et le texte complet des formules de `DiagmobV2`, `QuestionnairesImpact`, `Brevo`, `SuiviAdoptants` et `SuiviIntentionnistes`.
- **Lu aussi** : le README et le formulaire du prototype, dépôt public `bapteis/diagmob-widget`.
- **Compté** : le nombre de lignes touchées par chaque erreur, par requêtes de totaux, le 3 décembre 2026. `DiagmobV2` compte 1 569 réponses, doublons d'un même agent inclus ; `QuestionnairesImpact` en compte 143.
- **Testé** : la lecture sans identification de chaque table (code de réponse et comptages seuls), et lu les règles d'accès du document. L'écriture anonyme n'a pas été testée, pour ne rien créer dans la base.
- **Non lu** : le contenu des lignes, les automatisations, la configuration des pages, et le code du traitement par lot qui écrit dans la base.
- **Non mesuré** : le nombre d'agents distincts. La requête a été refusée par le pare-feu du Grist et n'a pas été retentée.

## 1. Erreurs de calcul

| Colonne | Constat | Effet | Lignes touchées | Correction proposée |
|---|---|---|---|---|
| `DiagmobV2.Cout_par_mois_avec_mode_actuel` | Vélo musculaire renvoie `0.03`, vélo électrique `0.07`, sans multiplication par la distance. | Le coût mensuel d'un cycliste vaut 3 ou 7 centimes. Ces valeurs ressemblent à un coût au km. | **376** (24 %) | Multiplier par `$Distance_par_mois`, après confirmation du sens des deux valeurs. |
| `DiagmobV2.Cout_par_mois_avec_mode_actuel` | Pour « Intermodalité », la formule renvoie le texte « Prix de l'abonnement » dans une colonne numérique. | `cout_du_deplacement_quotidien` divise ce texte par 4 : la cellule est en erreur pour ces agents. | **121** (8 %) | Renvoyer un montant, ou une cellule vide. |
| `DiagmobV2.Profil_selon_distance` | La formule teste `< 10` puis `> 10`. | Un autosoliste à 10 km exactement est classé « Déjà en mobilité durable », donc sans gain potentiel. | 0 aujourd'hui | Remplacer `> 10` par `>= 10`. |
| `QuestionnairesImpact.newFE_intention_de_changer_x_jours` | La troisième branche teste `'Intermodalité' in $QI_Mode_Adopte` au lieu de `$QI_Mode_Envisage`. | Un intentionniste qui envisage l'intermodalité n'a aucun gain de CO2 calculé. | 0 aujourd'hui (sur 27 intentionnistes) | Remplacer `QI_Mode_Adopte` par `QI_Mode_Envisage`. |

Autres constats issus des comptages :

- **126 cellules en erreur** dans `cout_du_deplacement_quotidien` (8 %) : les 121 réponses en intermodalité, plus 5 autres dont la cause reste à examiner.
- **71 cellules contiennent le texte « X »** dans `Temps_en_heures_par_mois_du_mode_actuel` (5 %), colonne numérique.
- **5 réponses n'ont pas de mode de transport** : toutes leurs formules renvoient 0. 5 réponses ont un département « Inconnu ».
- **1 autosoliste sans distance calculée** est classé « vers vélo », parce qu'une distance vide vaut 0, donc moins de 10 km.
- **13 autosolistes sont entre 9,5 et 10,5 km** : le classement vélo ou covoiturage de ces agents dépend de quelques centaines de mètres.
- La valeur « bug » de `Emission_minimum_de_CO2_si_report_modal_maximum` n'apparaît dans aucune ligne.

## 2. Constantes incohérentes entre tables

| Grandeur | `DiagmobV2` et `QuestionnairesImpact` | `Brevo` |
|---|---|---|
| Émissions voiture seule (kg CO2e/km) | 0,22 | 0,19 |
| Coût voiture (€/km) | 0,33 × 0,73, soit 0,24 | 0,30 |
| Durée d'une année | 4 semaines par mois, soit 48 semaines | 42 semaines |

Deux autres écarts, plus petits :

- **Vélo** : `DiagmobV2` compte 0 pour le vélo musculaire et 0,01 pour le vélo électrique. `QuestionnairesImpact` applique 0,01 aux deux (« Vélo / VAE »).
- **Départements** : la correspondance code postal → département est recopiée dans deux formules (`DiagmobV2.Departement_de_travail`, `Brevo.Departement_sur_la_base_du_code_postal`). Les deux listes contiennent des codes à trois chiffres (971, 978…) alors que la formule ne garde que les deux premiers caractères du code postal : ces entrées ne sont jamais trouvées.

**Proposition** : une table `Parametres` (nom, valeur, unité, source, date) lue par toutes les formules, et une table `Departements` de référence.

## 3. Hypothèses de calcul à documenter

Ce ne sont pas des erreurs, mais des choix qui pèsent sur les chiffres d'impact et ne sont écrits nulle part ailleurs que dans les formules :

- Un intentionniste est supposé changer de mode la moitié de ses jours sur site (coefficient 0,5).
- Le gain de CO2 d'un répondant est toujours calculé par rapport à la voiture seule (0,22), quel que soit son mode de départ.
- Le coût des transports en commun est fixé à 41 € par mois, sans tenir compte de `Employeur_Prise_En_Charge_TC`.
- La voiture électrique divise le coût par 2 et multiplie les émissions par 0,31.
- La distance en transports en commun est prise égale à la distance en voiture.
- Le temps de marche vaut 3,5 fois le temps à vélo.
- Le coefficient 0,73 du coût au km n'est pas expliqué.

## 4. Fragilités de structure

- **Types non respectés.** `Verification_profil_post_analyse_algo` est booléenne et renvoie « Incohérence ». Trois colonnes numériques renvoient du texte : « X », « bug », « Prix de l'abonnement ». Treize colonnes calculées de `DiagmobV2` sont de type `Any`.
- **Catégories stockées en texte libre.** `Mode_Transport` et `Profil_Mobilite` sont de type Texte, et les formules comparent des libellés exacts (`'Voiture (sans passagers)'`). Si un libellé change dans le formulaire, les formules renvoient 0 sans signaler d'erreur. Les libellés diffèrent déjà entre questionnaires : « Transports en commun » dans `DiagmobV2`, « Transport en commun » dans `QuestionnairesImpact`.
- **Liens entre tables sans colonne de référence.** `QuestionnairesImpact` retrouve l'agent par `Grist_ID` = numéro de ligne de `DiagmobV2`. Les deux tables de suivi le retrouvent par adresse e-mail, en parcourant toute la table à chaque ligne. Sept colonnes de `QuestionnairesImpact` refont la même recherche.
- **Pas d'entité « agent ».** Un agent qui répond deux fois a deux lignes dans `DiagmobV2`. Les doublons sont signalés par deux colonnes (`Est_Doublon_Email`, `Soumission_la_plus_recente`) que chaque vue doit penser à filtrer.
- **`DiagmobV2` mélange quatre usages** dans 87 colonnes : saisie de l'agent, résultats du traitement par lot, règles de calcul, suivi opérationnel (e-mails envoyés, entretiens).
- **Trois listes de profils différentes.** La base contient 11 valeurs de `Profil_Mobilite`, le README du prototype en annonce 8 et la formule `Verification_profil_post_analyse_algo` en connaît 7. Le profil `covoit_itineraire` (2 lignes) est donc signalé « Incohérence » à tort. Une ligne porte la valeur `désinscrit_brevo`, qui est un statut et non un profil ; 36 lignes n'ont pas de profil.
- **Valeur par défaut suspecte.** `Adresse_Domicile` a pour formule par défaut `$Email_Pro` : une ligne créée sans adresse reçoit l'adresse e-mail à la place.

## 5. Données personnelles

Constats de structure, à examiner avec votre délégué à la protection des données :

- **Copies multiples.** L'adresse du domicile, ses coordonnées GPS et le téléphone existent dans `DiagmobV2` et dans `Brevo`. Le téléphone est aussi recopié par formule dans les deux tables de suivi.
- **Colonne `Handicap`.** Une information sur le handicap peut relever des données de santé, catégorie protégée par le RGPD.
- **Adresses de collègues en texte.** `Equipage_Membres` et `Co_TC_Contacts` contiennent des adresses e-mail d'autres agents.
- **Liens vers des services tiers.** `Carte_Mapbox_URL`, `Carte_Individuel_URL` et `Liens_Google_Maps` : à vérifier que ces adresses ne transmettent pas les coordonnées du domicile.
- **Désistement manuel.** `Personnes_desistees` suit la suppression par une case à cocher (`Nettoyage_dans_la_BDD_fait_`). L'effacement doit être fait à la main, dans jusqu'à cinq tables (`DiagmobV2`, `Brevo`, `QuestionnairesImpact`, `SuiviAdoptants`, `SuiviIntentionnistes`).
- **Tables annexes.** `Participation_Evenement_Foix` contient des noms et prénoms. Le rôle de `Fiche` n'est pas identifiable.

## 6. Lisibilité

- **Table mal nommée** : `Brevo` contient des réponses et des équipages, pas des statistiques d'e-mails.
- **Colonnes sans nom** : `A`, `B`, `C` dans `Brevo`, `Liste_services`, `Personnes_desistees`, `Fiche`, `Participation_Evenement_Foix`. Dans `Personnes_desistees`, la colonne `B` porte le type de désistement.
- **Fautes de frappe** : `entetien_fait` dans `SuiviAdoptants` (`entretien_fait` dans `SuiviIntentionnistes`), `intreviews_des_opportunites`.
- **Même donnée, noms différents** : le téléphone s'appelle `tel_indique_lors_de_la_1ere_reponse_a_MDM` dans une table de suivi et `telephone` dans l'autre.
- **Conventions mélangées** : majuscules, minuscules, tirets bas en fin de nom.

## 7. Accès et exposition (d'après le prototype)

### Accès anonyme : les tables personnelles sont fermées

Le formulaire écrit dans la base sans clé, et l'identifiant du document est en clair dans un dépôt public. Test du 3 décembre 2026, sans identification :

| Tables | Ce qu'un anonyme peut faire |
|---|---|
| `DiagmobV2`, `QuestionnairesImpact`, `SuiviAdoptants`, `SuiviIntentionnistes`, `Table_referents_mobilite_grist`, `Participation_Evenement_Foix` | Ajouter une ligne. Lecture refusée (constaté), modification et suppression interdites par les règles. |
| `Brevo`, `BrevoKPI_*`, `Personnes_desistees` | Rien. Lecture refusée (constaté). |
| `Liste_services` et les 10 tables de synthèse | Lire, par choix : elles alimentent les tableaux de bord. Les coordonnées du domicile y sont masquées. |
| `Fiche` | Lire (constaté). Aucune règle ne la protège : d'après les règles, elle est aussi modifiable. |

Trois points restent à traiter :

- **Les tables de synthèse publiques exposent des agents isolés.** Dans la synthèse par service, 17 groupes sur 62 ne comptent qu'un répondant, et 28 en comptent moins de 5. Pour ces groupes, la distance domicile-travail, le coût, le mode de transport, le FMD et la difficulté de stationnement publiés sont ceux d'une personne. Proposition : ne publier un groupe qu'au-dessus d'un nombre minimal de répondants, par exemple 5.
- **Une table sans règle est ouverte par défaut.** C'est le cas de `Fiche` aujourd'hui, et ce sera le cas de toute table créée demain. Proposition : inverser la règle par défaut, pour tout refuser aux non-propriétaires sauf ouverture explicite.
- **Règles résiduelles.** Une règle vise la table `QuestionnaireSuivi`, qui n'existe plus ; `QuestionnairesImpact` a deux règles dont une redondante.

L'ajout anonyme de lignes dans `DiagmobV2` est inhérent au formulaire. Il permet aussi à n'importe qui d'y inscrire une adresse e-mail, qui recevra un e-mail du service après le passage du script.

### Autres expositions

- **Un e-mail part à chaque écriture de `Profil_Mobilite`.** Un webhook Grist appelle n8n, qui envoie l'e-mail Brevo. Toute correction touchant cette colonne sur le document de production peut déclencher des envois.
- **Adresse de webhook n8n en clair** dans le formulaire (voie de secours si Grist ne répond pas) : n'importe qui peut y envoyer des données.
- **Clé OpenRouteService en clair** dans le dépôt public.
- **Coordonnées du domicile envoyées à des tiers** depuis le navigateur de l'agent : OSRM (serveur public de démonstration, sans garantie de disponibilité), OpenRouteService, Transitous. `Liens_Google_Maps` construit un lien Google Maps à partir de l'adresse.
- **Une règle de calcul vit hors de Grist.** La durée en voiture est multipliée par un facteur de trafic dans le formulaire : × 2 sous 10 km, × 1,7 sous 30 km, × 1,4 sous 60 km, × 1,15 au-delà.
- **Dépôt sans licence**, hébergé sur un compte personnel.

## Ordre de traitement proposé

1. **Travailler sur une copie du document**, après avoir vérifié qu'aucun webhook n'y est actif. Toute correction de formule modifie des chiffres déjà diffusés (tableaux de bord, bilan d'impact de juin 2026) : comparer avant et après.
2. **Corriger les erreurs de calcul** de la section 1 : d'abord les deux qui touchent des lignes (coût du vélo, coût en intermodalité), puis les deux qui n'en touchent pas encore.
3. **Créer la table `Parametres`**, trancher les valeurs de la section 2 et écrire les hypothèses de la section 3.
4. **Passer les catégories en type Choix** et les liens en colonnes de référence.
5. **Traiter les données personnelles** : supprimer les copies inutiles, décider du sort de `Brevo` et des tables annexes.
6. **Renommer** tables et colonnes, en dernier, une fois le code qui appelle l'API identifié.
