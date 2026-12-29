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

## Un commit est refusé : « Commit bloqué »

**Ce qu'on voit.** Un commit, fait à la main ou par Claude, est refusé avec un message commençant par « Commit bloqué ».

**Cause.** Le contrôle des secrets a trouvé un secret, ou ne peut pas tourner. Dans le doute, il bloque : le dépôt est public.

**Solution.** Lire le message, qui dit quoi faire :
- un secret est signalé : le retirer du fichier (`CLAUDE.md`, « Secrets ») ;
- gitleaks n'est pas installé : l'installer (`README.md`, étape 1), puis rouvrir l'application ;
- le contrôle n'est pas activé : lancer `git config core.hooksPath .githooks` dans le dossier du projet ;
- le contrôle est absent de la branche : y intégrer `main` ;
- le fichier est en UTF-16 : l'enregistrer en UTF-8.

Ne pas utiliser `--no-verify`.

**Comment vérifier.** `.venv/bin/pytest tests/test_t5_controle_secrets.py` (Windows : `.venv\Scripts\pytest tests\test_t5_controle_secrets.py`) passe, et le commit aussi.

## Le contrôle des secrets ne se lance pas du tout

**Ce qu'on voit.** Rien, et c'est le problème : les commits passent sans contrôle. Constaté le 28/12/2026 sur le Mac, pour les commits de Claude.

**Cause.** Le contrôle n'est pas activé sur le poste, ou la branche date d'avant son ajout. Pour Claude, autre cause possible : dans l'application de bureau, une session ouverte dans un dossier de travail séparé (worktree) lit ses contrôles dans le dossier principal du projet ([documentation](https://code.claude.com/docs/en/worktrees#worktree-sessions-from-the-desktop-app)). Le 28/12, ce dossier était resté au premier commit.

**Solution.** Dans le dossier principal du projet : `git config core.hooksPath .githooks` (une fois), et `git pull` sur `main` (après chaque fusion). Intégrer `main` dans les branches plus anciennes.

**Comment vérifier.** `git config core.hooksPath` répond `.githooks`.

## La page affiche « Bad Request (400) » en local

**Ce qu'on voit.** `manage.py runserver` démarre, mais http://127.0.0.1:8000 n'affiche que « Bad Request (400) ».

**Cause.** Le fichier `.env` a été copié depuis `.env.example` sans régler `DJANGO_DEBUG`. Hors mode développement, Django refuse toute adresse absente de `DJANGO_ALLOWED_HOSTS`, qui est vide en local.

**Solution.** Dans `.env`, écrire `DJANGO_DEBUG=1`, ou créer le `.env` avec la commande du `README.md`, qui le fait. Relancer le serveur.

**Comment vérifier.** La page d'accueil s'affiche avec le titre « Mon Trajet Travail ».

## Les réponses d'une étape disparaissent après « Étape précédente »

**Ce qu'on voit.** À l'étape 2 du formulaire, on coche des contraintes et leurs jours, on clique sur « Étape précédente », puis on revient : les jours ont disparu. Constaté le 28/12/2026, en recette du ticket n° 21.

**Cause.** « Étape précédente » était un simple lien : seul « Continuer » enregistrait. Les heures semblaient gardées parce qu'elles venaient d'un enregistrement précédent.

**Solution.** « Étape précédente » est un bouton du formulaire, qui enregistre les réponses avant de revenir. Une réponse vide ou non valable remplace l'ancienne. Faire de même sur tout nouvel écran du formulaire.

**Comment vérifier.** `.venv/bin/pytest tests/test_f3_horaires_contraintes.py -k f3_10` (Windows : `.venv\Scripts\pytest tests\test_f3_horaires_contraintes.py -k f3_10`) passe.
