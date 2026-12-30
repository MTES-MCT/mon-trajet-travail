# Mon Trajet Travail

Service public numérique qui aide les agents publics à changer leur façon de venir au travail. Chaque agent fait son bilan (coût, temps, CO₂ de son trajet), découvre des alternatives réalistes (vélo, transports en commun, covoiturage entre collègues), essaie un premier trajet accompagné, puis suit ses progrès et son forfait mobilités durables.

Anciennement Mon Diag'Mob. Incubé à la Fabrique numérique du ministère de la Transition écologique, porté par le ministère des Transports.

## Où trouver quoi

| Fichier | Contenu |
|---|---|
| `CLAUDE.md` | Règles du projet et cycle de travail (lues aussi par Claude à chaque session) |
| `docs/DECISIONS.md` | Décisions prises et questions ouvertes |
| `docs/adr/` | Décisions d'architecture détaillées (ADR) : pourquoi un choix, quelles options écartées |
| `docs/FEUILLE_DE_ROUTE.md` | Ordre des lots et découpage initial en tickets |
| `docs/specification-fonctionnelle.md` | Ce que fait le service, écran par écran |
| `docs/tests-fonctionnels.md` | Comment on vérifie chaque fonctionnalité |
| `docs/HISTORIQUE_ET_APPRENTISSAGES.md` | Résultats de la première version et leçons retenues |
| `docs/REGLES_METIER_V1.md` | Règles de calcul de la première version |
| `docs/FAQ_PROBLEMES.md` | Problèmes déjà rencontrés et leur solution |
| `docs/v1/` | Documents de la première version (audit de la base Grist) |
| `.claude/skills/cadrer/` | Commande `/cadrer` : transformer un besoin en ticket |
| `.claude/agents/relecteur.md` | Agent qui relit le code avant chaque Pull Request |
| `.claude/skills/audit-securite/` | Commande `/audit-securite` : audit de sécurité du code en trois contrôles |
| `.github/workflows/controles.yml` | Contrôles lancés par GitHub sur chaque Pull Request |
| `.githooks/pre-commit` | Contrôle automatique : pas de secret dans un commit |
| `.claude/hooks/` et `.claude/settings.json` | Bloque les commits de Claude si ce contrôle n'est pas activé |

## Installer, lancer, tester

Le projet fonctionne sur macOS et sur Windows (décision du 18/12/2026). Toutes les commandes se lancent dans le dossier du projet : dans le Terminal sur Mac, dans PowerShell sur Windows. Seul le début des chemins change : `.venv/bin/` sur Mac, `.venv\Scripts\` sur Windows.

### 1. Installer (une seule fois par poste)

Derrière le proxy du ministère (RIE), le déclarer d'abord : voir « Proxy du ministère » plus bas.

Sur Mac (avec [Homebrew](https://brew.sh)) :

```bash
brew install python@3.13 gitleaks
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/playwright install chromium
```

Sur Windows : installer Python 3.13 (`winget install Python.Python.3.13`, ou l'installateur de https://www.python.org), Git for Windows (`winget install Git.Git`, ou https://git-scm.com/downloads/win) et gitleaks (fichier `gitleaks.exe` de https://github.com/gitleaks/gitleaks/releases, à placer dans un dossier du `PATH`). Puis :

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\playwright install chromium
```

Sur les deux systèmes, activer le contrôle des secrets, qui vérifie chaque commit. **Sans cette commande, il ne tourne pas, et rien ne le signale** :

```bash
git config core.hooksPath .githooks
```

Il ne tourne pas non plus sur une branche créée avant son ajout : y intégrer `main`.

Pour travailler avec Claude : Claude Code 2.1.295 ou plus (`claude --version` ; l'application de bureau se met à jour seule). Après chaque fusion, mettre à jour le dossier principal du projet (`git pull` sur `main`) : c'est là que l'application de bureau lit les contrôles de Claude.

### 2. Créer le fichier `.env` (une seule fois)

Il contient la clé secrète de Django, tirée au hasard, et active le mode développement. Il reste sur le poste, hors git. La commande refuse de remplacer un `.env` existant.

Sur Mac :

```bash
.venv/bin/python -c "import pathlib, secrets; p = pathlib.Path('.env'); assert not p.exists(), 'Le fichier .env existe deja'; p.write_text('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50) + '\nDJANGO_DEBUG=1\n', encoding='utf-8')"
```

Sur Windows :

```powershell
.venv\Scripts\python -c "import pathlib, secrets; p = pathlib.Path('.env'); assert not p.exists(), 'Le fichier .env existe deja'; p.write_text('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50) + '\nDJANGO_DEBUG=1\n', encoding='utf-8')"
```

### 3. Lancer l'application

Puis ouvrir http://127.0.0.1:8000 dans le navigateur (arrêt : Ctrl+C).

- Mac : `.venv/bin/python manage.py runserver`
- Windows : `.venv\Scripts\python manage.py runserver`

Première étape du formulaire, avec un agent fictif : http://127.0.0.1:8000/mon-trajet/. N'écrire que des réponses inventées.

### 4. Lancer les tests

Ils ouvrent la page dans un navigateur invisible.

- Mac : `.venv/bin/pytest`
- Windows : `.venv\Scripts\pytest`

**Après un `git pull`** qui modifie `requirements.txt` ou `requirements-dev.txt`, relancer la commande `pip install` de l'étape 1.

### 5. Refaire les agents fictifs (rarement utile)

Le dépôt contient déjà 100 agents fictifs, dans `donnees_fictives/agents.json`, pour les tests et les démonstrations : 60 autour de Laon (site urbain), 40 autour de Vervins (site rural). Tout est inventé : aucune adresse réelle, e-mails en `@exemple.invalid`, téléphones dans une plage réservée à la fiction.

Ne pas modifier ce fichier à la main. Pour le changer, modifier `donnees_fictives/fabrique.py`, puis relancer :

- Mac : `.venv/bin/python manage.py fabriquer_agents_fictifs`
- Windows : `.venv\Scripts\python manage.py fabriquer_agents_fictifs`

La commande redonne toujours les mêmes agents. Pour en obtenir d'autres sans toucher au fichier du dépôt : ajouter `--graine 7 --sortie autres-agents.json`.

### 6. Travailler sur la base Grist (seulement si besoin)

Sans clé Grist, les écrans fonctionnent quand même : les réponses du formulaire restent en mémoire et s'effacent à l'arrêt. Avec la clé, elles vont dans Grist. **Sur son poste, toujours utiliser le document de test, `MTT_test`**, jamais le vrai.

1. Dans Grist, ouvrir le document de test, puis ses paramètres : on y lit son identifiant.
2. Ajouter ces trois lignes au fichier `.env` et compléter après chaque `=`. La clé est un secret : ne la coller nulle part ailleurs.

```
GRIST_URL=
GRIST_DOC_ID=
GRIST_V2_API_KEY=
```

`GRIST_URL` est l'adresse du Grist, de `https://` jusqu'à `.fr`, sans la suite.

3. Créer ou compléter les tables. La commande affiche le nom du document et attend « oui » avant d'écrire : vérifier que c'est le bon. Elle ne supprime rien, et la relancer est sans risque.

- Mac : `.venv/bin/python manage.py mettre_a_jour_grist`
- Windows : `.venv\Scripts\python manage.py mettre_a_jour_grist`

4. Dans la table `Agents` du document de test, ajouter une ligne avec `A001` dans « Identifiant ProConnect », si elle n'y est pas : c'est l'agent fictif des écrans.

**Dans Grist, on peut changer le titre d'une colonne, jamais le nom d'une table** : l'application ne la retrouverait plus, et relancer la commande en créerait une nouvelle, vide. Avant de changer un titre, avoir lancé la commande une fois sur ce document : c'est elle qui protège les colonnes.

La commande ajoute aussi dans `Parametres` les valeurs de calcul qui manquent. **On y change la valeur, la source et la date, jamais le nom** : la ligne d'origine reviendrait avec sa valeur de départ.

**Règles d'accès, une fois par document, à la main.** Accès public désactivé dans le partage. Puis, dans « Règles d'accès », activer les permissions avancées et ajouter une règle par défaut avec le « + » du tableau « Toutes » : condition `user.Access != OWNER`, « Tout refuser ». Elle passe avant les lignes grisées, qui ne se suppriment pas. Le compte de service doit être propriétaire du document.

### Proxy du ministère (RIE)

Derrière le proxy, l'installation (étape 1) doit passer par lui pour télécharger Python, les bibliothèques et le navigateur de test. Déclarer son adresse, à demander au support informatique, dans le terminal où l'on installe, avant les commandes :

- Mac : `export HTTPS_PROXY=http://adresse-du-proxy:port`
- Windows : `$env:HTTPS_PROXY = "http://adresse-du-proxy:port"`

Ce réglage ne vaut que pour la fenêtre du terminal en cours. Les tests et les écrans sans clé Grist n'appellent aucun service extérieur : ils n'ont pas besoin du proxy. La commande `mettre_a_jour_grist` et le formulaire avec une clé appellent Grist et utilisent ce réglage s'il est présent.

En cas de souci (par exemple un démarrage très lent), voir `docs/FAQ_PROBLEMES.md`.
