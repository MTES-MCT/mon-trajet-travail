# 0003. Décrire la structure de la base Grist dans le dépôt

Date : 2026-12-29
Statut : proposé (avis du CTO attendu)

## Contexte et problème

La V2 a besoin d'une nouvelle base Grist, dont les tables arriveront ticket par ticket. En V1, les tables et colonnes étaient créées à la main : aucune trace des changements, et aucun moyen de refaire la même base ailleurs. Il faut aussi un document de test identique au vrai (ticket n° 9).

## Facteurs de décision

* Pouvoir recréer la même base dans un document de test
* Relire chaque changement de structure dans une Pull Request
* Ne jamais perdre une donnée ni une colonne ajoutée par l'équipe
* Aucune bibliothèque de plus

## Options envisagées

* Un fichier de structure dans le dépôt, appliqué par une commande qui utilise l'API de Grist
* Créer les tables à la main dans Grist — rejetée : aucune trace, pas reproductible
* Dupliquer un document modèle — rejetée : ne fait pas évoluer un document qui contient déjà des données
* La bibliothèque `grist_api` — rejetée : une dépendance de plus pour quelques appels

## Décision

La structure est dans `base_grist/structure.py`. La commande `manage.py mettre_a_jour_grist` l'applique :

* elle ajoute les tables, colonnes et choix qui manquent ; la relancer ne change rien ;
* elle ne supprime rien et garde ce que l'équipe a ajouté ;
* si le type d'une colonne diffère, elle s'arrête avant d'écrire : une conversion pourrait perdre des valeurs ;
* si un nom existe avec d'autres majuscules, elle s'arrête aussi : Grist créerait un doublon (`Site2`) ;
* elle fixe l'identifiant des colonnes : l'équipe peut changer un titre dans Grist sans casser le lien avec l'application.

L'accès à Grist passe par la bibliothèque standard de Python (`base_grist/client.py`), en `https` seulement, sans suivre de redirection.

**Les règles d'accès sont posées à la main**, une fois par document (`README.md`, étape 6). Une erreur automatisée pourrait fermer le document à l'équipe ou l'ouvrir à tous. Le contrôle permanent (ticket n° 10) vérifiera qu'elles tiennent.

## Conséquences

* Bon : la même commande crée la base de test et la vraie
* Bon : un changement de structure se relit comme du code
* Mauvais : renommer, supprimer ou convertir une colonne se fait à la main dans Grist, et dans le fichier
* Mauvais : renommer une table dans Grist casse le lien avec l'application ; Grist n'a pas de réglage pour l'éviter
* Mauvais : une règle d'accès oubliée ne se voit pas tant que le ticket n° 10 n'est pas fait
* Mauvais : si la connexion coupe en cours de route, la mise à jour est partielle ; relancer la commande la termine
