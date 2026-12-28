# Tests fonctionnels

Un test par critère d'acceptation de chaque ticket. Ce document les décrit en langage simple ; le code des tests automatiques porte le même identifiant, pour retrouver l'un depuis l'autre. Une ligne s'ajoute dans la même Pull Request que la fonctionnalité.

| Identifiant | Ticket | Étant donné… | Quand… | Alors… | Automatique ? |
|---|---|---|---|---|---|
| S2-01 | #2 | Un Mac et un PC Windows, avec Python 3.13 | On suit, sur chacun, les commandes d'installation du `README.md` et on lance l'application | Elle démarre sans erreur, et ses tests passent, sur les deux postes | En partie : le test vérifie que l'application démarre sans erreur ; l'installation se vérifie à la main sur chaque poste (dont un PC derrière le proxy du ministère) |
| S2-02 | #2 | L'application lancée | On ouvre la page d'accueil | L'en-tête, le titre « Mon Trajet Travail », la phrase et le pied de page DSFR s'affichent, avec le style du DSFR ; aucun site extérieur n'est appelé | Oui |
| S2-03 | #2 | Un écran de 390 px (mobile) ou de 1 280 px (ordinateur) de large | La page d'accueil s'affiche | Le titre et la phrase sont visibles, sans défilement horizontal | Oui ; l'aspect visuel se regarde à la main |
| S2-04 | #2 | La page d'accueil | Le contrôle d'accessibilité passe, puis on appuie sur Tab puis Entrée | Aucune erreur d'accessibilité ; le premier élément atteint est le lien « Contenu », qui mène au contenu | Oui ; la navigation complète au clavier se vérifie à la main |
| S2-05 | #2 | La clé secrète `DJANGO_SECRET_KEY` n'est pas réglée | On lance l'application | Elle refuse de démarrer, avec un message qui nomme la variable manquante | Oui |
| S2-06 | #2 | L'application avec ses réglages normaux, donc sans base de données | On ouvre la page d'accueil | Elle s'affiche sans erreur | Oui |
| T5-01 | #5 | Une clé d'apparence réelle, tirée au hasard par le test, dans ce qui va être committé | On committe, ou on termine une fusion après un conflit | Le commit est bloqué, et le message n'affiche pas la clé. Un fichier en UTF-16, que gitleaks ne sait pas lire, bloque aussi. Sans clé, le commit passe | Oui |
| T5-02 | #5 | gitleaks n'est pas installé | On committe | Le commit est bloqué, et le message dit quoi installer | Oui, sauf sous Windows |
| T5-03 | #5 | Le `pre-commit` n'est pas activé, ou est absent de la branche | Claude lance un `git commit`, puis `ls` | Le commit est bloqué, avec la commande d'activation ; `ls` s'exécute | Oui ; à vérifier aussi à la main dans Claude Code, sur le Mac et sur le PC |
| T5-04 | #5 | Le PC Windows, avec Git for Windows et gitleaks | On committe un fichier sans secret, puis avec, à la main et par Claude | Le premier passe, le second est bloqué | Non : à la main sur le PC (T5-01 lancé sur ce PC en couvre une partie) |
| T5-05 | #5 | Un nouveau poste | On lit `CLAUDE.md` et le `README.md` | On y trouve Git for Windows, gitleaks, la commande d'activation et la version minimale de Claude Code | Non : relecture |
| T5-06 | #5 | Le PC Windows | Claude committe avec l'outil PowerShell | Les contrôles s'appliquent comme avec Bash | En partie : le test vérifie le réglage ; le comportement se vérifie à la main sur le PC |
| T5-07 | #5 | Une commande de Claude qui saute le contrôle (`--no-verify`, `-n`, autre `core.hooksPath`) | Claude la lance | Elle est bloquée | Oui |
| T5-08 | #5 | Une commande courante de Claude, sans secret, y compris un texte qui cite « git commit » | Claude la lance | Elle n'est pas bloquée | Oui |
| S5-01 | #8 | La commande des agents fictifs | On la lance deux fois avec la même graine | Les deux fichiers sont identiques, égaux à celui du dépôt, avec 100 agents sur 2 sites | Oui |
| S5-02 | #8 | Le fichier des agents fictifs | On contrôle les coordonnées | Tous les e-mails sont en `@exemple.invalid`, tous les téléphones dans la plage 06 39 98 réservée à la fiction, aucune adresse postale réelle | Oui |
| S5-03 | #8 | Le fichier des agents fictifs | On compte les modes | Environ un tiers des agents viennent surtout seuls en voiture ; chaque mode du formulaire apparaît | Oui |
| S5-04 | #8 | Le fichier des agents fictifs | On cherche les cas limites | On trouve une administration de moins de 5 agents, un agent sans collègue du même site à moins de 5 km, un trajet estimé à 12 km exactement, un agent sans transports en commun | Oui |
| S5-05 | #8 | Le fichier des agents fictifs | On relit chaque fiche | Les réponses se tiennent : au moins un jour sur site, départ après l'arrivée, carburant seulement si l'agent roule ; aucune donnée de santé ou de handicap | Oui |
| S4-01 | #7 | Une Pull Request ouverte ou mise à jour | GitHub la reçoit | Cinq contrôles se lancent et leur résultat s'affiche en bas de la PR | Non : se regarde sur la PR |
| S4-02 | #7 | Une PR avec un test qui échoue | La CI tourne | « Tests fonctionnels » est rouge et nomme le test | Non : vérifié une fois sur une PR d'essai |
| S4-03 | #7 | Une page avec une erreur d'accessibilité détectable | La CI tourne | « Accessibilité » est rouge | En partie : le test vérifie que l'erreur est détectée ; le rouge est vérifié une fois sur une PR d'essai |
| S4-04 | #7 | Une bibliothèque avec une vulnérabilité connue | La CI tourne | « Dépendances » est rouge et nomme la bibliothèque | Non : vérifié une fois sur une PR d'essai |
| S4-05 | #7 | Le `CLAUDE.md` et le fichier de la CI | On compare leurs commandes | Ce sont les mêmes | Oui |
| S4-06 | #7 | Le fichier de la CI | On contrôle ses droits | Lecture seule, aucun secret, actions épinglées par empreinte | Oui |

## Tests permanents de confidentialité et d'accès

À écrire dès que la pile est choisie, avant la première fonctionnalité. Ils viennent des incidents de la V1.

| Identifiant | Ce qu'on vérifie |
|---|---|
| CONF-01 | Aucun chiffre, carte ou liste sur d'autres agents n'est affiché pour un groupe de moins de 5 agents |
| CONF-02 | Le domicile d'un agent n'apparaît jamais plus précisément qu'une zone de 500 m pour un autre agent |
| CONF-03 | Aucune donnée personnelle dans une adresse web |
| CONF-04 | Le référent ne voit aucun suivi individuel |
| ACC-01 | Sans connexion ProConnect, aucune page personnelle n'est accessible |
| ACC-02 | Sans identification, aucune table de données personnelles du Grist n'est lisible, et aucune table n'est sans règle |
| SEC-01 | Aucun secret dans le code ni dans l'historique git |
