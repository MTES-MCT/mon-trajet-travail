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

## La page affiche « Bad Request (400) » en local

**Ce qu'on voit.** `manage.py runserver` démarre, mais http://127.0.0.1:8000 n'affiche que « Bad Request (400) ».

**Cause.** Le fichier `.env` a été copié depuis `.env.example` sans régler `DJANGO_DEBUG`. Hors mode développement, Django refuse toute adresse absente de `DJANGO_ALLOWED_HOSTS`, qui est vide en local.

**Solution.** Dans `.env`, écrire `DJANGO_DEBUG=1`, ou créer le `.env` avec la commande du `README.md`, qui le fait. Relancer le serveur.

**Comment vérifier.** La page d'accueil s'affiche avec le titre « Mon Trajet Travail ».
