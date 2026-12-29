# 0002. Lancer les contrôles automatiques avec GitHub Actions

Date : 2026-12-28
Statut : accepté (accord du CTO le 28/12/2026)

## Contexte et problème

L'équipe ne compte pas de développeur : les contrôles automatiques remplacent une partie de la relecture du code. Jusqu'ici, les tests et la recherche de secrets étaient lancés à la main, donc pouvaient être oubliés. Il faut choisir où les lancer et avec quels outils (ticket n° 7, ancienne question 17).

## Facteurs de décision

* Aucun service tiers de plus, aucun secret à confier
* Mêmes commandes sur nos postes et dans GitHub
* Peu de choses à surveiller et à mettre à jour

## Options envisagées

* GitHub Actions, avec les outils ci-dessous
* Un outil de CI externe — rejetée : un service tiers de plus, sans besoin
* Continuer à la main — rejetée : un oubli suffit

## Décision

GitHub Actions, dans `.github/workflows/controles.yml`, à chaque Pull Request. Cinq contrôles :

* **Tests fonctionnels** : `pytest` ;
* **Accessibilité** : les tests marqués `accessibilite` (axe), à part pour que leur échec se voie d'un coup d'œil ;
* **Secrets** : gitleaks, sur tout l'historique de la branche ;
* **Dépendances** : pip-audit, sur `requirements.txt` et `requirements-dev.txt` ;
* **Analyse du code** : ruff, limité aux vraies erreurs. CodeQL, déjà actif, cherche les failles.

Protections :

* droits en lecture seule, aucun secret (exception du 29/12 : le contrôle du Grist, sans clé, voir `DECISIONS.md`) ;
* seulement des actions publiées par GitHub (`actions/*`), épinglées par empreinte ;
* gitleaks est téléchargé à version figée et son empreinte vérifiée. Son action officielle est écartée : elle demande une licence pour une organisation.

## Conséquences

* Bon : le résultat s'affiche sur chaque Pull Request, sans rien lancer
* Mauvais : les versions des actions, de gitleaks et de pip-audit se mettent à jour à la main
* Mauvais : les bibliothèques installées par pip-audit ne sont pas figées. Risque limité : ce contrôle n'a ni secret ni droit d'écriture
* Mauvais : une Pull Request peut modifier ses propres contrôles. Toute PR qui touche `.github/` se relit de près
* Mauvais : les deux bibliothèques propres à Windows (`tzdata`, `colorama`) ne passent pas dans pip-audit ; les alertes Dependabot du dépôt les couvrent
* Neutre : les contrôles tournent sous Linux. Windows et Mac se vérifient toujours sur nos postes
* Reste à faire : rendre ces contrôles obligatoires pour fusionner (question 18) et décider des empreintes des bibliothèques (`--require-hashes`, question 32)
