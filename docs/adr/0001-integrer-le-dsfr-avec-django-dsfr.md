# 0001. Intégrer le DSFR avec Django et django-dsfr

Date : 2026-12-18
Statut : accepté

## Contexte et problème

Le service doit appliquer le Système de design de l'État (DSFR) sur tous ses écrans, et être accessible (RGAA). La décision du 16/12/2026 (`docs/DECISIONS.md`) prévoit un petit serveur Python, « par exemple Django », pour la connexion ProConnect, les écrans et les échanges avec Grist. Il faut choisir le cadre et la manière d'y intégrer le DSFR avant d'écrire la première page (ticket S2).

L'équipe compte deux personnes, sans développeur ; le code est écrit avec Claude Code. Le service comportera beaucoup de formulaires (formulaire en trois étapes, création d'un site par le référent).

## Facteurs de décision

* Quantité de HTML à écrire et à maintenir, accessibilité comprise
* Nombre de dépendances à surveiller
* Suivi des nouvelles versions du DSFR
* Protections de sécurité fournies d'office (sessions, formulaires, CSRF)

## Options envisagées

* Django 5.2 et django-dsfr (numerique-gouv, licence MIT) : composants et champs de formulaire DSFR prêts à l'emploi
* Django 5.2 et le paquet officiel du DSFR seul — rejetée : le HTML de chaque composant, ses messages d'erreur et son accessibilité seraient écrits et corrigés par l'équipe
* Flask — rejetée : sessions, formulaires et protections de sécurité à assembler soi-même
* Pages statiques — rejetée : incompatibles avec ProConnect, qui exige un serveur pour garder le secret du service

## Décision

Django 5.2 (version à support long, jusqu'en avril 2028) et django-dsfr, sous Python 3.13. Avis favorable du CTO le 17/12/2026.

Quand un composant de django-dsfr manque ou ne convient pas, on le remplace par un gabarit local dans `templates/`, qui passe avant ceux de la bibliothèque. On ne forke pas django-dsfr : une amélioration ou une montée de version du DSFR se propose à ses mainteneurs par une Pull Request.

django-dsfr peut lire ses réglages (titre du site, pied de page) dans une base de données. Nous ne l'utilisons pas : ces textes sont écrits dans nos gabarits locaux, et l'application n'a pas de base de données.

## Conséquences

* Bon : en-tête, pied de page, champs de formulaire et messages d'erreur conformes au DSFR sans les réécrire
* Bon : les fichiers du DSFR (styles, polices, icônes) sont servis par notre serveur, aucun site extérieur n'est appelé
* Mauvais : une dépendance de plus, maintenue surtout par une personne ; à surveiller avec les alertes de dépendances (S4)
* Mauvais : la version du DSFR suit celle de django-dsfr (1.14.4 en décembre 2026, quand la version officielle est la 1.15.4)
* Mauvais : le gabarit de base de django-dsfr attend une base de données pour certains réglages ; nos gabarits locaux doivent remplir ces blocs (titre, marque, pied de page)
