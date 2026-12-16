---
name: audit-securite
description: Audit de sécurité du code en trois contrôles (routes et API, authentification et autorisation, OWASP Top 10), repris des prompts du ministère (MTES-MCT/cybersec-prompts). À utiliser quand quelqu'un demande un audit ou une vérification de sécurité, avant d'ouvrir une Pull Request en zone sensible, et avant chaque mise en production. Ne modifie aucun fichier.
argument-hint: [api | auth | owasp | tout] [dossier ou fichiers à examiner]
---

# Audit de sécurité

Demande : $ARGUMENTS

Tu fais un audit de sécurité du code du dépôt. Tu ne corriges rien pendant l'audit : ton produit est un rapport. Les corrections se font ensuite, à la demande de la personne, chacune avec son test.

Les trois contrôles ci-dessous reprennent les prompts conseillés par le ministère : https://github.com/MTES-MCT/cybersec-prompts (licence Apache 2.0). Si ce dépôt a évolué, le signaler pour que cette commande soit mise à jour.

## Ce que tu examines

- Sans précision dans la demande : les trois contrôles, sur le changement en cours (`git diff main...HEAD`) et sur les fichiers qu'il touche, lus en entier.
- « tout » ou une mise en production : les trois contrôles sur tout le code du dépôt.
- « api », « auth » ou « owasp » : ce seul contrôle.

Lis d'abord le `CLAUDE.md` (parties « Sécurité », « Données personnelles » et « Zones sensibles ») et `docs/DECISIONS.md` : l'architecture décidée dit où chercher (serveur Python, connexion ProConnect, Grist par l'API).

Si le dépôt ne contient pas encore de code à examiner pour un contrôle, dis-le en une ligne et passe au suivant : n'invente pas de constat.

## Contrôle 1 — Routes et API

En tant qu'expert en sécurité, examine tous les fichiers de routage (routes, vues, contrôleurs), en te concentrant sur :

- les points de terminaison sans contrôle d'authentification ;
- la validation et l'assainissement des entrées ;
- les risques d'assignation de masse (mass assignment) ;
- la configuration de la limitation de débit (rate limiting) ;
- les réponses d'erreur qui divulguent des informations internes.

Sortie : un tableau « Chemin du point de terminaison | Problème | Niveau de gravité | Correction ».

## Contrôle 2 — Authentification et autorisation

En tant qu'expert en sécurité, examine le code lié à l'authentification et à l'autorisation :

1. La vérification des jetons (JWT) est-elle complète : expiration, signature, altération ?
2. Le stockage des mots de passe utilise-t-il un hachage sûr (bcrypt, argon2) ?
3. La gestion des sessions présente-t-elle un risque de fixation de session ?
4. La configuration CORS est-elle trop permissive ?
5. Le retour de connexion (OAuth, OpenID Connect) vérifie-t-il le paramètre `state` ?

Ne rapporte que les problèmes de niveau critique et élevé, avec un exemple de code de correction.

## Contrôle 3 — OWASP Top 10

En tant qu'ingénieur en audit de sécurité, examine tous les fichiers du code, point par point :

1. Injection (SQL, NoSQL, commande)
2. Défauts d'authentification
3. Exposition de données sensibles
4. XXE
5. Défauts de contrôle d'accès
6. Erreurs de configuration de sécurité
7. XSS
8. Désérialisation
9. Utilisation de composants vulnérables
10. Journalisation et surveillance insuffisantes

Sortie : une liste numérotée ; pour chaque point, [fichier:ligne] [niveau de gravité] [description du problème] [correction proposée]. Ne signale que les problèmes réels, pas les risques théoriques.

## Ton rapport

Le rapport est lu par une équipe sans développeur. Commence donc par un résumé en langage simple :

- le verdict en une ligne : « Rien de critique ni d'élevé » ou « N problèmes à corriger avant fusion » ;
- pour chaque problème critique ou élevé, une phrase qui dit ce qui pourrait mal tourner pour un agent ou pour le service, sans jargon.

Viennent ensuite les trois sorties ci-dessus, puis :

- ce que tu n'as pas pu vérifier (code absent, configuration de l'hébergeur que tu ne vois pas, service tiers) ;
- les questions à poser au développeur référent, si un problème touche une zone sensible.

Un problème critique ou élevé est un constat bloquant : ne propose pas la fusion tant qu'il n'est pas corrigé ou que le développeur référent n'a pas donné son avis. Ne recopie dans le rapport aucun secret ni aucune donnée personnelle rencontrés pendant l'audit : cite le fichier et la ligne.
