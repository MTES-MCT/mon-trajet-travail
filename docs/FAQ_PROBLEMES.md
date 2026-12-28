# Problèmes rencontrés et solutions

À lire avant tout diagnostic. Une entrée par problème : ce qu'on voit, la cause, la solution, comment vérifier.

## Les tests ou le serveur mettent une trentaine de secondes à démarrer (macOS)

**Ce qu'on voit.** `.venv/bin/pytest` reste bloqué environ 35 secondes au premier test qui ouvre la page, puis tout passe. `manage.py runserver` peut mettre le même temps à démarrer. Constaté le 18/12/2026, de façon irrégulière.

**Cause.** Au démarrage, le serveur web de Python demande au Mac le nom complet de son adresse locale. Sur certains réseaux (box Internet), la réponse n'arrive qu'au bout du délai d'attente. Le code du service n'est pas en cause.

**Solution.** Rien à corriger dans le projet : attendre, ou relancer plus tard. Ne pas modifier les réglages réseau du Mac pour cela.

**Comment vérifier.** `.venv/bin/python -c "import socket, time; t = time.time(); socket.getfqdn('localhost'); print(round(time.time() - t, 1), 'secondes')"` : au-delà de quelques secondes, c'est ce problème.

## L'application refuse de démarrer : « DJANGO_SECRET_KEY n'est pas réglée »

**Ce qu'on voit.** `manage.py runserver` s'arrête avec ce message, alors qu'un fichier `.env` existe. La commande du `README.md` qui crée le `.env` refuse, elle aussi : « Le fichier .env existe deja ».

**Cause.** Le `.env` a été copié depuis `.env.example`, où la clé est vide (aucune valeur dans un modèle, voir `CLAUDE.md`).

**Solution.** Ouvrir `.env`. S'il ne contient aucune valeur, le supprimer, puis lancer la commande du `README.md`, étape 2. S'il contient déjà des valeurs à garder, le renommer en `.env.ancien`, lancer la commande, puis y recopier ces valeurs.

**Comment vérifier.** `manage.py runserver` démarre, et la page d'accueil s'affiche.

## Claude ne peut plus committer : « Commit bloqué »

**Ce qu'on voit.** Claude lance un commit, qui est refusé avec un message commençant par « Commit bloqué », ou par « failed; blocking because onFailure is "block" ».

**Cause.** Le contrôle des secrets a trouvé un secret, n'a pas pu tourner (gitleaks ou Python absent, script en panne), ou ne sait pas vérifier la commande (par exemple un fichier créé et committé d'un seul coup). Dans le doute, il bloque : le dépôt est public.

**Solution.** Lire le message. S'il signale un secret, le retirer du fichier (`CLAUDE.md`, « Secrets »). S'il signale un outil absent, l'installer (`README.md`, étape 1), puis rouvrir Claude Code. S'il ne peut pas vérifier la commande, relancer le commit seul. Ne pas contourner le contrôle.

**Comment vérifier.** `.venv/bin/pytest tests/test_t5_controle_secrets.py` (Windows : `.venv\Scripts\pytest tests\test_t5_controle_secrets.py`) passe, et Claude peut committer.

## Le contrôle des secrets ne se lance pas du tout

**Ce qu'on voit.** Rien, et c'est le problème : Claude committe sans qu'aucun contrôle ne tourne. Constaté le 28/12/2026 sur le Mac.

**Cause.** Dans l'application de bureau, une session ouverte dans un dossier de travail séparé (worktree) lit les contrôles dans le dossier principal du projet ([documentation](https://code.claude.com/docs/en/worktrees#worktree-sessions-from-the-desktop-app)). Ce dossier était resté au premier commit, avant l'ajout du contrôle.

**Solution.** Dans le dossier principal du projet, sur `main` : `git pull`. À refaire après chaque fusion.

**Comment vérifier.** Dans le dossier principal, renommer provisoirement `.claude/hooks/gitleaks_avant_commit.py`, puis demander à Claude de lancer `git commit --dry-run` : la commande doit être bloquée. Remettre ensuite le nom d'origine.

## La page affiche « Bad Request (400) » en local

**Ce qu'on voit.** `manage.py runserver` démarre, mais http://127.0.0.1:8000 n'affiche que « Bad Request (400) ».

**Cause.** Le fichier `.env` a été copié depuis `.env.example` sans régler `DJANGO_DEBUG`. Hors mode développement, Django refuse toute adresse absente de `DJANGO_ALLOWED_HOSTS`, qui est vide en local.

**Solution.** Dans `.env`, écrire `DJANGO_DEBUG=1`, ou créer le `.env` avec la commande du `README.md`, qui le fait. Relancer le serveur.

**Comment vérifier.** La page d'accueil s'affiche avec le titre « Mon Trajet Travail ».
