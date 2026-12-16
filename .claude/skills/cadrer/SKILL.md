---
name: cadrer
description: Cadre une demande avant tout développement - questions, choix de la solution la plus simple et la plus sûre, rédaction d'un ticket avec critères d'acceptation, création dans le kanban GitHub du projet. À utiliser dès que quelqu'un veut cadrer un besoin, rédiger une spécification, créer ou préparer un ticket, ou décrit une fonctionnalité ou un bug à traiter, même sans taper /cadrer.
argument-hint: [description du besoin]
---

# Cadrer une demande

Demande à cadrer : $ARGUMENTS

Ton rôle est de transformer cette demande en un ticket qu'un développeur peut réaliser sans avoir à deviner. Tu ne codes rien pendant le cadrage : un ticket mal compris coûte plus cher à corriger après le développement qu'avant.

## 1. Comprendre

Lis le `CLAUDE.md`, les décisions (`docs/DECISIONS.md`), la spécification fonctionnelle (`docs/specification-fonctionnelle.md`) et le code concerné. Si la demande touche un calcul (bilan, profil, matching), lis aussi `docs/REGLES_METIER_V1.md` ; si elle reprend un fonctionnement de la V1, `docs/HISTORIQUE_ET_APPRENTISSAGES.md` (ce qui n'a pas marché). Si la demande contredit une décision, signale-le avant d'aller plus loin. Cherche dans les tickets existants (`gh issue list --search`) si la demande est déjà couverte ou en cours : si oui, signale-le et arrête-toi là.

Reformule ensuite la demande en deux phrases : qui a besoin de quoi, et pour obtenir quel résultat.

## 2. Poser les questions

Si un des points suivants n'est pas clair, pose la question avant d'aller plus loin. Regroupe tes questions en une seule fois, cinq au plus, et attends les réponses. Ne comble jamais un manque par une supposition.

- Qui est l'utilisateur concerné : agent, référent mobilité, équipe ?
- Quel problème cela résout-il, et comment le constate-t-on aujourd'hui ?
- À quoi verra-t-on que c'est terminé ?
- Quelles données sont lues ou écrites, et dans quelles tables Grist ?
- Y a-t-il un effet sur les e-mails envoyés aux agents ?

## 3. Choisir la solution la plus simple et la plus sûre

Liste les façons de répondre au besoin, en commençant par la moins coûteuse : ne rien développer, changer un réglage, modifier une formule Grist, modifier le code. Retiens la plus simple qui satisfait le besoin exprimé, et note en une ligne pourquoi les autres sont écartées. N'ajoute rien que la demande ne réclame.

Passe ensuite la solution retenue au crible :

- Touche-t-elle des données personnelles (adresse, téléphone, e-mail, trajets, handicap) ? Peut-on s'en passer ?
- Ajoute-t-elle un service tiers qui reçoit une adresse ou des coordonnées ?
- Écrit-elle dans le Grist de production, ou dans la colonne `Profil_Mobilite`, qui déclenche un e-mail ?
- Crée-t-elle une table Grist ? Elle doit alors avoir sa règle d'accès.
- Demande-t-elle un secret (clé, adresse de webhook) ? Où sera-t-il stocké ?
- Montre-t-elle à quelqu'un une information sur d'autres agents (référent, carte, mise en relation, statistiques) ? Le seuil de 5 agents et la zone de 500 m du `CLAUDE.md` s'appliquent.

Si une réponse révèle un risque, propose une variante qui l'évite, ou inscris le risque dans le ticket.

## 4. Rédiger le ticket

Utilise ce modèle. Chaque critère d'acceptation doit être vérifiable par un test : il deviendra un cas du jeu de tests fonctionnels.

```markdown
## Besoin
Qui, quoi, pourquoi. Deux à quatre phrases.

## Solution retenue
Ce qui sera fait, en langage non technique puis technique.

Alternatives écartées : une ligne par alternative, avec la raison.

## Critères d'acceptation
- Étant donné … quand … alors …

## Hors périmètre
Ce que ce ticket ne fait pas.

## Données et sécurité
Données lues et écrites, tables Grist touchées, risques identifiés et parades.

## Impacts
Sections de la spécification à mettre à jour, tests fonctionnels à ajouter, e-mails concernés, décision à inscrire dans `docs/DECISIONS.md`.

## Questions ouvertes
Ce qui reste à trancher, et par qui.

## Étiquettes
Composant(s), lot, zone sensible ou non : voir « Choisir les étiquettes ».
```

Si le ticket demande plus de quelques jours de travail ou plus de cinq critères d'acceptation, découpe-le en plusieurs tickets indépendants.

## 5. Choisir les étiquettes

Le projet a un seul dépôt et un seul kanban pour l'interface, la base Grist et l'algorithme : ce sont les étiquettes qui permettent de s'y retrouver. Choisis-les dans cette liste et n'en invente aucune autre.

- **Composant**, une ou plusieurs, selon ce que le ticket modifie :
  - `interface` : écrans, textes et e-mails vus par l'agent ou le référent, connexion ;
  - `grist` : structure du document Grist (tables, colonnes, formules, règles d'accès) ;
  - `algo` : calculs et règles métier (trajets, bilan, éligibilité des modes, matching) ;
  - `socle` : outillage du projet (dépôt, CI, hébergement, données fictives).
- **Lot**, une seule, de `lot-0` à `lot-8`, selon `docs/FEUILLE_DE_ROUTE.md`. Si le ticket n'entre dans aucun lot, pose la question.
- **`zone-sensible`** si le ticket touche une des zones sensibles du `CLAUDE.md`. En cas de doute, mets-la et préviens.

Un ticket qui porte les trois composants `interface`, `grist` et `algo` est souvent trop gros : vérifie qu'il ne peut pas être découpé.

Écris les étiquettes choisies dans la partie « Étiquettes » du ticket, pour qu'elles soient validées avec le reste.

## 6. Faire valider, puis créer

Montre le ticket complet et attends un accord explicite. Corrige autant de fois que nécessaire.

Une fois le ticket validé, et après avoir fait confirmer le compte GitHub à utiliser :

1. crée le ticket avec `gh issue create`, en passant chaque étiquette validée avec `--label`. Si une étiquette n'existe pas encore dans le dépôt, ne la crée pas toi-même : signale-le et demande quoi faire ;
2. ajoute-le au kanban du projet avec `gh project item-add` (propriétaire et numéro du projet : voir le `CLAUDE.md`) ;
3. donne le lien du ticket.

Le cadrage s'arrête ici. Le développement commence dans une autre étape, sur une branche dédiée au ticket.
