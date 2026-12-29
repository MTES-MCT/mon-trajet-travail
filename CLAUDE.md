# Mon Trajet Travail

## Le projet

Mon Trajet Travail (anciennement Mon Diag'Mob, abrégé MDM) est un service public numérique incubé à la Fabrique numérique du ministère de la Transition écologique et porté par le ministère des Transports. Il vise à réduire l'impact environnemental des trajets domicile-travail des agents publics en proposant à chacun des alternatives personnalisées à la voiture individuelle : vélo, covoiturage, transports en commun. Objectif : **au moins 6 % des autosolistes participants ont changé de mode durablement, mesuré à 6 mois**.

Un premier prototype (V1) est en service (voir « Existant »). Deux chantiers sont en cours :

1. **Interface agent** : interface web, mobile et bureau, à développer à partir de la maquette V16 (https://claude.ai/artifact/PsAgbhJ688WHV9UjpiAEse). La maquette contient aussi deux écrans pour le référent mobilité (créer un site, carte du site) et des modèles d'e-mails. Connexion des agents par ProConnect.
2. **Base Grist** : amélioration de la base qui porte les données et les règles du service.

## À lire avant de travailler

- `docs/DECISIONS.md` : décisions prises et questions ouvertes. **Ne pas revenir sur une décision sans le dire.**
- `docs/HISTORIQUE_ET_APPRENTISSAGES.md` : résultats de la V1, ce qui a marché ou non, pièges techniques à ne pas reproduire.
- `docs/REGLES_METIER_V1.md` : règles de calcul de la V1 (bilan, profils, matching), valeurs exactes et défauts connus.
- `docs/v1/AUDIT_BASE_GRIST_2026-12-03.md` : erreurs et fragilités de la base Grist V1, chiffrées.
- `docs/specification-fonctionnelle.md` et `docs/tests-fonctionnels.md` : ce que fait le service et comment on le vérifie.
- `docs/FAQ_PROBLEMES.md` (créé au premier bug) : à lire avant tout diagnostic.

**Mémoire commune.** Toute décision va dans `docs/DECISIONS.md`. Une décision d'architecture (cadre, bibliothèque, hébergement, stockage, sécurité) donne en plus lieu à un ADR dans `docs/adr/` : contexte, facteurs de décision, options envisagées, décision, conséquences ; la ligne de `DECISIONS.md` renvoie vers lui. Pour revenir sur une décision d'architecture, écrire un nouvel ADR et passer l'ancien au statut « remplacé par ». Ce que Claude retient d'une session reste sur le poste de la personne : l'autre membre de l'équipe et son Claude ne le voient pas.

## Existant : le premier prototype

Dépôt `bapteis/diagmob-widget` : pages HTML statiques servies par GitHub Pages.

1. Le formulaire (`formulaire-diagmob-dsfr.html`) géocode les adresses (API BAN) et calcule les trajets dans le navigateur : voiture (OSRM), vélo (OpenRouteService), transports en commun (Transitous).
2. Il écrit une ligne dans la table Grist `DiagmobV2` par l'API REST, sans clé : l'accès anonyme est ouvert par les règles d'accès du document.
3. Un script Python lancé à la main (`analyse_matchingsV4mapbox.py`, hors dépôt, sur le poste de Baptiste) forme les équipages et écrit la colonne `Profil_Mobilite`.
4. Chaque écriture de `Profil_Mobilite` déclenche un webhook Grist vers n8n, qui choisit le modèle d'e-mail Brevo selon le profil.
5. Les e-mails renvoient vers des cartes Leaflet (dépôt `bapteis/diagmob-viewer`).

Le dépôt contient aussi les questionnaires d'impact, de suivi (adoptants, intentionnistes) et des référents.

**Écrire dans `Profil_Mobilite` envoie un e-mail à l'agent.** Ne jamais modifier cette colonne sur le document de production, même pour un test, sans confirmation explicite.

## Grist

Deux bases à ne pas confondre :

- **V2**, en construction : documents `MTT_V2` (le vrai) et `MTT_test` (essais), organisation `diagmob`. Tables décrites dans `base_grist/structure.py`, appliquées par `manage.py mettre_a_jour_grist` (ADR 0003) : ne jamais créer à la main une table ou une colonne que l'application utilise. Fermée au public : la règle par défaut y refuse tout, sauf aux propriétaires. En local, `GRIST_DOC_ID` désigne toujours `MTT_test`.
- **V1**, en service : tout le reste de cette partie.

Document « Formulaire Diag'Mob », organisation `diagmob`, sur le Grist de l'incubateur du ministère.

### Tables

- `DiagmobV2` : table centrale, une ligne par réponse au questionnaire. Elle mêle quatre types de colonnes : saisie de l'agent (adresses, `Mode_Transport`, `Jours_Site_Moyenne`, horaires, `Consentement_RGPD`), résultats écrits par le traitement par lot (`GPS_*`, `Distance_*`, `Temps_*`, tracés, `Profil_Mobilite`, `Equipage_*`), formules de règles, suivi opérationnel (e-mails envoyés, entretiens).
- `QuestionnairesImpact` : réponses à la mesure d'impact. Lien vers l'agent : `Grist_ID` = `DiagmobV2.ID_saisie`.
- `SuiviAdoptants` (colonnes `SA_*`) et `SuiviIntentionnistes` (colonnes `SB_*`) : suivi à 6 mois. Lien vers l'agent par l'adresse e-mail.
- `Table_referents_mobilite_grist` : réponses au questionnaire des référents mobilité.
- `Liste_services` : référentiel des services (type, sigle, libellé).
- `BrevoKPI_*` : indicateurs d'ouverture et de clic des e-mails.
- `Personnes_desistees` : agents ayant demandé leur retrait.
- `DiagmobV2_summary_*` : tables de synthèse générées par Grist pour les tableaux de bord. Ne pas les modifier à la main.

Les pages du document (tableaux de bord, vues MDM, vues Brevo) sont des vues sur ces tables.

### Où vivent les règles

Les règles de la V1 sont réparties en quatre endroits : le formulaire (calcul des trajets, facteur de trafic), le script de matching (équipages et `Profil_Mobilite`), n8n (choix du modèle d'e-mail selon le profil) et les formules Grist de `DiagmobV2` (bilan mensuel, constantes écrites en dur). Le détail et les valeurs sont dans `docs/REGLES_METIER_V1.md`.

Une même constante est répétée dans plusieurs formules et plusieurs tables (`DiagmobV2`, `QuestionnairesImpact`, `Brevo`), parfois avec des valeurs différentes. Avant d'en modifier une, chercher toutes ses occurrences.

### Règles de travail

- Ne jamais écrire, modifier ni supprimer dans le document de production sans confirmation explicite. Travailler sur une copie du document.
- Avant de renommer ou supprimer une table ou une colonne, chercher tous ses usages : formules, pages, automatisations, et code qui appelle l'API.
- Toute modification de structure (table, colonne, formule, automatisation) est décrite dans la PR qui l'accompagne.
- Le document est ouvert aux visiteurs anonymes, et ce sont les règles d'accès qui les limitent : ajout de lignes dans les tables de questionnaires, lecture des tables de synthèse. Une table sans règle est lisible et modifiable par tous : créer sa règle d'accès en même temps que la table.
- **Sur le document V1, ne jamais durcir la règle par défaut en `-CRUDS`.** Les graphiques des tableaux de bord doivent lire la structure du document : cette règle les a tous vidés du 09 au 14/10/2026. Protéger chaque table par sa propre règle.
- Toute règle d'accès doit garder l'exception du compte de service, sinon il est bloqué comme un visiteur anonyme.
- Les tables de synthèse `DiagmobV2_summary_*` sont publiques. Ne pas y ajouter de colonne qui révèle une donnée individuelle.

## Données personnelles

Le Grist contient des adresses de domicile, des numéros de téléphone, des adresses e-mail et des habitudes de déplacement d'agents. Le dépôt est public.

- Aucune donnée réelle dans le dépôt : ni export Grist, ni capture d'écran, ni transcription d'entretien, ni verbatim nominatif.
- Jeux de test et exemples : données fictives uniquement.
- Ne pas recopier de lignes réelles dans un commit, une issue, une PR ou des logs.
- Secrets (clés d'API, adresses de webhook) : voir « Sécurité ».
- Le formulaire envoie déjà les coordonnées du domicile à des services tiers (OSRM, OpenRouteService, Transitous). Ne pas ajouter de service tiers recevant une adresse ou des coordonnées sans validation.

### Ce que voient les autres

- **Seuil de 5 agents.** Tout chiffre, carte, itinéraire ou liste montré à quelqu'un d'autre que l'agent concerné (référent, tableau de bord, autres agents, statistiques) porte sur au moins 5 agents. Sinon, on ne l'affiche pas. Ne sont pas concernées : les données de l'agent lui-même, et une mise en relation qu'il a acceptée. Pourquoi : en V1, une synthèse portant sur un seul agent révélait la position de son domicile, et 28 groupes sur 62 des synthèses publiques comptaient moins de 5 répondants. La règle figure dans la politique de confidentialité de la maquette.
- L'adresse du domicile n'est jamais affichée à un autre agent : on montre une zone de 500 m, jamais un point.
- Le référent et la hiérarchie ne voient jamais le suivi individuel d'un agent.
- Aucune donnée personnelle dans une adresse web (lien, paramètre d'URL).

## Sécurité

Ces règles valent pour les deux membres de l'équipe et pour Claude. Claude les applique sans attendre qu'on le lui demande et, quand une demande les contredit, il le dit et propose la manière conforme avant de continuer.

### Secrets

Un secret est toute valeur qui donne un accès : clé d'API (Grist, Brevo, services d'itinéraires), identifiants ProConnect, mot de passe, jeton, adresse de webhook.

- **Jamais de secret dans le code ni dans le dépôt.** Le code lit ses secrets dans des variables d'environnement (principe https://12factor.net ; pour aller plus loin : https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html). En ligne, elles se règlent chez l'hébergeur ; en local, dans un fichier `.env` qui reste hors git (voir `.gitignore`).
- **Aucun secret dans le code livré au navigateur** : les appels qui demandent une clé partent du serveur.
- **Jamais de valeur, même fausse, dans un modèle ou un exemple.** Dans `.env.example`, dans les tests et dans la documentation, écrire `MA_CLE=` et non `MA_CLE=fauxsecret`, y compris pour le développement et la version de test. Pourquoi : les outils de détection (secret scanning de GitHub et GitGuardian) tournent à chaque push sur les dépôts de MTES-MCT, et une fausse valeur déclenche une fausse alerte.
- **Chaque commit est contrôlé par git** (`.githooks/pre-commit`), qu'il soit fait par Claude ou à la main : gitleaks cherche un secret dans ce qui va être committé, et le commit est bloqué s'il en trouve un, ou si gitleaks manque. S'il signale quelque chose, corriger d'abord. **Ce contrôle s'active une fois par poste** : `git config core.hooksPath .githooks` (`README.md`, étape 1). Sans cette commande, il ne tourne pas, et rien ne le signale. Pour les commits de Claude, un second contrôle (`.claude/hooks/verifier_pre_commit.sh`, déclaré dans `.claude/settings.json`, outils Bash et PowerShell) bloque si le premier n'est pas activé ou si la commande le saute. Dans l'application de bureau, il est lu dans le dossier principal du projet, même quand la session travaille dans un dossier séparé (worktree) : tenir ce dossier à jour (`git pull` sur `main` après chaque fusion). Ne pas utiliser `--no-verify`, ne pas désactiver ni contourner ces contrôles sans accord explicite. Limites : il ne tourne pas sur une branche qui ne contient pas encore `.githooks` (y intégrer `main`), à la fin d'un `git rebase` (préférer une fusion), ni pour un `git cherry-pick` sans conflit ; il ne lit pas les fichiers binaires.
- **Une clé poussée par erreur reste dans l'historique git** : la révoquer aussitôt chez le service concerné, puis prévenir l'autre membre. La supprimer du fichier ne suffit pas.

Ce que fait Claude :

- quand le code a besoin d'un secret, il ajoute le nom de la variable (sans valeur) à `.env.example` et demande à la personne de régler la valeur elle-même. Il n'écrit jamais la valeur dans un fichier suivi par git, un commit, une PR ou un ticket ;
- si quelqu'un colle un secret dans la conversation, il le signale et ne le recopie nulle part ;
- il lance `gitleaks git --staged` avant chaque commit et en rapporte le résultat, en plus du contrôle automatique ;
- s'il voit un secret déjà présent dans le dépôt ou son historique, il s'arrête et le dit tout de suite.

### Audit de sécurité

La commande `/audit-securite` passe le code au crible de trois contrôles conseillés par le ministère (https://github.com/MTES-MCT/cybersec-prompts) : routes et API, authentification et autorisation, OWASP Top 10. Elle ne corrige rien : elle rend un rapport, avec un résumé en langage simple.

- La lancer avant d'ouvrir toute PR en zone sensible, et sur tout le code (`/audit-securite tout`) avant chaque mise en production.
- Un problème critique ou élevé est bloquant : il est corrigé avant la fusion, ou soumis au développeur référent.
- Cet audit ne remplace ni l'avis du développeur référent en zone sensible, ni l'homologation de sécurité.

## Interface

- Le service applique le Système de design de l'État (DSFR). Utiliser les composants officiels ; ne pas recréer leurs styles.
- La maquette V16 fait référence pour le parcours et les contenus. Son HTML/CSS est un prototype : ne pas le reprendre tel quel.
- Accessibilité : viser la conformité RGAA dès l'écriture de chaque écran (structure des titres, libellés de formulaire, navigation au clavier, contrastes).
- Chaque écran doit fonctionner sur mobile et sur bureau.
- Textes de l'interface en français.

## Principes

- Choisir la solution la plus simple qui répond au ticket. Ne rien ajouter qui n'est pas demandé.
- Quand le besoin n'est pas clair, poser la question plutôt que supposer.
- Entre deux solutions, préférer celle qui manipule le moins de données personnelles.
- Expliquer chaque changement en termes simples : les deux membres de l'équipe doivent pouvoir présenter le produit.
- Ne jamais annoncer qu'une fonctionnalité marche sans l'avoir vérifiée.

## Cycle de travail

1. **Cadrer** : la commande `/cadrer` produit un ticket dans le kanban GitHub (projet n° 71, propriétaire `MTES-MCT` : https://github.com/orgs/MTES-MCT/projects/71). Un humain le valide avant tout développement.
2. **Développer** : un ticket, une branche, une Pull Request. `git pull` avant de commencer ; commits fréquents ; aucun commit direct sur `main`.
3. **Relire** : lancer l'agent `relecteur` avec le numéro du ticket avant d'ouvrir la PR, puis corriger ses constats bloquants. En zone sensible, lancer aussi `/audit-securite`.
4. **Recetter** : l'autre membre de l'équipe essaie la fonctionnalité sur la version de test (au démarrage, sur la version réelle tant qu'elle ne contient aucune donnée réelle : décision du 16/12/2026), critère d'acceptation par critère, puis lance une relecture par Claude depuis sa propre session (`/code-review`).
5. **Fusionner** : la recette est validée et la CI est verte. Une PR qui touche une zone sensible attend en plus l'avis d'un développeur (sauf au démarrage, voir plus bas).

L'équipe ne compte pas de développeur. La recette porte donc sur le comportement, pas sur le code : le contrôle technique repose sur les contrôles automatiques, sur les relectures par Claude et, pour les zones sensibles, sur un développeur extérieur à l'équipe.

Après chaque bug résolu : une entrée dans `docs/FAQ_PROBLEMES.md` (ce qu'on voit, cause, solution, comment vérifier) et un test qui empêche son retour.

### Au démarrage, avant les données réelles

Décision du 16/12/2026. Tant que la version réelle ne contient aucune donnée réelle (aucun agent inscrit), l'auteur peut valider et fusionner sa propre PR, sans recette croisée, si toutes ces conditions sont réunies :

- la PR est hors zone sensible ;
- la CI est verte et le relecteur ne signale aucun constat bloquant ;
- l'auteur a fait la recette lui-même, critère par critère, et l'a noté dans la PR.

**En zone sensible** (décision du 29/12/2026, valable dès que Baptiste l'a confirmée dans `docs/DECISIONS.md`) : pendant cette période, une PR peut être fusionnée sans l'avis du développeur référent si toutes ces conditions sont réunies :

- l'autre membre de l'équipe a fait la recette ;
- `/audit-securite` ne signale rien de critique ni d'élevé ;
- la CI est verte et le relecteur ne signale aucun constat bloquant ;
- la PR est inscrite dans la liste « À relire par le CTO » de `docs/DECISIONS.md`.

Le développeur référent relit toute la liste avant le premier agent réel. Sans cette relecture, le service n'ouvre pas.

Dès le premier agent inscrit, la recette croisée redevient la règle pour toutes les PR. Comme pour l'exception d'absence, la décision et la fusion reviennent à l'auteur : ne jamais fusionner à sa place.

### En l'absence de l'autre membre

L'auteur peut fusionner sa propre PR si toutes ces conditions sont réunies :

- la PR est hors zone sensible ;
- elle ne peut pas attendre son retour (congés, correction urgente) ;
- la CI est verte, le relecteur ne signale aucun constat bloquant et `/code-review` a été lancé dans une nouvelle session ;
- l'auteur a fait la recette lui-même, critère par critère, et l'a noté dans la PR ;
- la PR porte la mention « Fusionnée sans recette croisée », et l'autre membre fait la recette à son retour.

La décision et la fusion reviennent à l'auteur : ne jamais fusionner à sa place, ni proposer cette exception en zone sensible.

### Description de la PR

Elle est écrite pour un lecteur non technique et contient :

- ce qui change pour l'utilisateur, en deux ou trois phrases ;
- comment le vérifier : les étapes à suivre pour chaque critère d'acceptation ;
- ce qui n'a pas pu être testé ;
- en première ligne, « Zone sensible : oui » ou « Zone sensible : non », avec la zone concernée.

### Zones sensibles

- Authentification (ProConnect) et contrôle d'accès.
- Règles d'accès du Grist, création ou suppression de table.
- Collecte, stockage ou envoi à un tiers d'une donnée personnelle.
- Ce qu'un agent voit d'un autre agent : mise en relation, carte, seuil de 5 agents.
- Envoi d'e-mails : colonne `Profil_Mobilite`, webhook, n8n, Brevo.
- Secrets, et ajout d'une dépendance ou d'un service tiers.

Prévenir l'équipe dès qu'une demande ou un changement semble toucher une de ces zones, sans attendre la PR : au cadrage, en cours de développement ou à la relecture. Dire en langage simple quelle zone est concernée, ce qui pourrait mal tourner, et quelle question poser à un développeur. Cette alerte peut donner lieu à un échange avec le développeur référent : l'équipe décide de l'organiser, et le travail sur ce point attend sa réponse.

Pendant le démarrage (aucun agent inscrit), une question au développeur référent qui ne bloque ni le ticket ni la fusion ne lui est pas envoyée : l'ajouter à la question 32 de `docs/DECISIONS.md`. Toutes sont posées avant le premier agent réel. Son avis sur chaque PR en zone sensible suit la règle de la partie « Au démarrage ». En cas de doute, considérer que la question bloque.

Ne jamais proposer la fusion d'une PR en zone sensible sans l'avis du développeur référent, sauf si toutes les conditions de la partie « Au démarrage » sont réunies. En cas de doute sur le classement, répondre « oui » et prévenir.

`CLAUDE.local.md` et `.claude/settings.local.json` sont personnels et restent hors git (voir `.gitignore`). Les préférences de chacun vont là, pas dans ce fichier.

## Définition de terminé

Un ticket est terminé quand :

- chaque critère d'acceptation est satisfait et couvert par un test ;
- `docs/specification-fonctionnelle.md` et `docs/tests-fonctionnels.md` sont mis à jour dans la même PR ;
- une décision prise pendant le ticket est inscrite dans `docs/DECISIONS.md` ;
- tous les contrôles automatiques passent ;
- le relecteur ne signale plus de constat bloquant ;
- l'autre membre de l'équipe a validé la recette (ou l'exception de démarrage ou d'absence s'applique) ;
- en zone sensible, `/audit-securite` ne signale aucun problème critique ou élevé et le développeur référent a donné son avis (ou la PR est dans la liste « À relire par le CTO », au démarrage) ;
- la PR ne contient ni donnée réelle ni secret.

## Commandes

Pile : Django 5.2 et django-dsfr, Python 3.13 (ADR 0001). Code : noms métier en français (ceux du glossaire), termes imposés par Django en anglais. Détail de l'installation pour un nouveau poste : `README.md`.

Le projet fonctionne sur macOS et sur Windows : les chemins commencent par `.venv/bin/` sur Mac, `.venv\Scripts\` sur Windows (PowerShell). Ci-dessous, la forme Mac.

- Première installation : `python3.13 -m venv .venv` (Windows : `py -3.13 -m venv .venv`), puis la commande suivante, puis `.venv/bin/playwright install chromium` (navigateur des tests), puis `git config core.hooksPath .githooks` (contrôle des secrets avant chaque commit)
- Installer ou mettre à jour les bibliothèques : `.venv/bin/python -m pip install -r requirements-dev.txt`
- Créer le fichier `.env` (une fois par poste, nécessaire pour lancer l'application, pas pour les tests) : commande du `README.md`, étape 2. Ne pas copier `.env.example`
- Lancer l'application : `.venv/bin/python manage.py runserver`, puis http://127.0.0.1:8000
- Refaire les agents fictifs (`donnees_fictives/agents.json`, jamais modifié à la main) : `.venv/bin/python manage.py fabriquer_agents_fictifs`
- Mettre à jour les tables du Grist V2 (document désigné par `.env`) : `.venv/bin/python manage.py mettre_a_jour_grist`
- **Lancer les tests** (le relecteur les lance aussi) : `.venv/bin/pytest`
- Lancer seulement les tests d'accessibilité : `.venv/bin/pytest -m accessibilite`
- Chercher les erreurs dans le code : `.venv/bin/ruff check .`
- Chercher un secret dans l'historique de la branche : `gitleaks git --redact --verbose --log-opts="-m HEAD"`
- Chercher les vulnérabilités connues des bibliothèques (lancé par la CI ; `pip-audit` n'est pas installé sur nos postes) : `pip-audit --no-deps --disable-pip -r requirements.txt -r requirements-dev.txt`

La CI (`.github/workflows/controles.yml`) lance ces cinq dernières commandes. En changer une ici, c'est la changer là-bas : un test le vérifie.

Derrière le proxy du ministère (RIE), l'installation demande la variable `HTTPS_PROXY` : voir `README.md`.

Les tests vivent dans `tests/`, un fichier par ticket, chaque test portant l'identifiant de sa ligne dans `docs/tests-fonctionnels.md`. Ceux qui ouvrent la page utilisent Playwright (navigateur) et axe (accessibilité).

Une bibliothèque ajoutée est une zone sensible : elle va dans `requirements.txt` (application) ou `requirements-dev.txt` (tests), à version figée, avec les bibliothèques qu'elle installe, y compris celles propres à Windows (marquées `; sys_platform == "win32"`), que `pip freeze` ne montre pas sur un Mac.

## Contrôles automatiques

La CI (GitHub Actions, ADR 0002) lance les cinq premiers contrôles sur chaque Pull Request ; leur résultat s'affiche en bas de la PR. Ne pas fusionner tant qu'ils ne sont pas tous verts : GitHub ne le bloque pas encore (`docs/DECISIONS.md`, question 18). Les deux derniers arrivent avec leurs tickets.

- **Tests fonctionnels** : ils rejouent les parcours dans un navigateur. Chaque critère d'acceptation d'un ticket y a son test.
- **Accessibilité** : contrôle automatique de chaque écran. Tout nouvel écran a son test, marqué `@pytest.mark.accessibilite`.
- **Secrets** : détection dans le code et dans l'historique git.
- **Dépendances** : alertes de vulnérabilité.
- **Analyse statique** du code.
- **Règles d'accès du Grist** : un script vérifie, sans identification, qu'aucune table de données personnelles n'est lisible et qu'aucune table n'est sans règle.
- **Confidentialité** : un test par règle de la partie « Ce que voient les autres » (seuil de 5, zone de 500 m, aucune donnée dans les adresses web).

Règles associées :

- Un contrôle en échec se corrige à la cause. Ne jamais désactiver ou assouplir un contrôle, ni modifier ou supprimer un test pour le faire passer, sans accord explicite.
- Un test qui passait et qui échoue après un changement signale une régression : corriger le code, pas le test, sauf si le ticket change volontairement le comportement.
- Les contrôles automatiques ne couvrent qu'une partie du RGAA. Pour chaque écran nouveau ou modifié, vérifier aussi à la main la navigation au clavier, l'ordre de lecture et la clarté des libellés.
- Pas de test automatique pour ce qui demande un geste humain ou un jugement visuel (mise en page, aspect d'un graphique) : dire précisément ce qu'il faut regarder à la main.

## Glossaire

- **MDM** : Mon Diag'Mob, ancien nom du service.
- **Agent** : agent de la fonction publique, utilisateur final du service.
- **Référent mobilité** (ou responsable mobilité) : personne qui suit la mobilité des agents de son service ou de son site.
- **Site** : lieu de travail commun à plusieurs administrations (par exemple une cité administrative), créé par le référent avec la liste de ses administrations. Appelé « cluster » jusqu'à la maquette V13.
- **FMD** : forfait mobilités durables.
- **SGCD** : secrétariat général commun départemental.
- **ATE** : administration territoriale de l'État.
- **SPE** : services publics écoresponsables.
- **TC** : transports en commun. **VAE** : vélo à assistance électrique.
- **Autosoliste** : agent qui vient seul en voiture.
- **Équipage** : groupe d'agents mis en relation pour un trajet commun.
- **Covélo** (ou covélotaf) : trajet domicile-travail à vélo à plusieurs.
- **Profil A** : agent qui n'a rien prévu de changer (code A dans `QI_Intention_Changement`).
- **Adoptant** : agent qui a changé de mode de déplacement après son bilan (code C). En entretien, A1 : pratique maintenue ; A2 : pratique réduite ou abandonnée.
- **Intentionniste** : agent qui a déclaré vouloir changer sans l'avoir encore fait (code B). En entretien, I2 : intention non concrétisée.
- **Brevo** : outil d'envoi des e-mails du service.
- **Expé#2** : deuxième expérimentation, de septembre 2026 à mars 2027.
