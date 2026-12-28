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
| T5-01 | #5 | Un fichier contenant une clé d'apparence réelle, tirée au hasard par le test | Claude lance un `git commit`, ou termine une fusion (`--continue`) | Le commit est bloqué, et le message n'affiche pas la clé ; sans clé, le commit passe. Un fichier en UTF-16, que gitleaks ne sait pas lire, bloque aussi | Oui |
| T5-02 | #5 | Le contrôle ne peut pas se lancer (script absent, Python introuvable) | Claude lance un `git commit` | Le commit est bloqué | Oui ; à vérifier aussi à la main dans Claude Code, sur le Mac et sur le PC |
| T5-03 | #5 | La même panne | Claude lance une autre commande (`ls`) | Elle s'exécute normalement | Oui |
| T5-04 | #5 | Le PC Windows, avec Git for Windows et gitleaks | Claude committe un fichier sans secret, puis avec | Le premier passe, le second est bloqué | Non : à la main sur le PC (T5-01 lancé sur ce PC en couvre une partie) |
| T5-05 | #5 | Un nouveau poste | On lit `CLAUDE.md` et le `README.md` | On y trouve Git for Windows, gitleaks et la version minimale de Claude Code | Non : relecture |
| T5-06 | #5 | Le PC Windows | Claude committe avec l'outil PowerShell | Le contrôle s'applique comme avec Bash | En partie : le test vérifie le réglage ; le comportement se vérifie à la main sur le PC |
| T5-07 | #5 | Une commande avec des accents, des guillemets typographiques, sur plusieurs lignes, ou illisible | Elle lance un commit | Le secret est détecté, ou le commit est bloqué | Oui |
| T5-08 | #5 | Claude travaille dans un dossier, et la commande committe dans un autre (`cd dossier && git commit`, `git -C dossier commit`) | Elle lance un commit | Le contrôle examine le dossier où le commit a lieu ; s'il ne le trouve pas, il bloque | Oui |
| T5-09 | #5 | Une commande que le contrôle ne peut pas vérifier : elle crée un fichier avant de le committer, force l'ajout d'un fichier ignoré, vise un autre dépôt par un détour, ou fait deux commits | Claude la lance | Le commit est bloqué, et le message dit comment faire | Oui |
| T5-10 | #5 | Une commande courante, sans secret : ajout puis commit, recherche ou texte de PR qui cite « git commit » | Claude la lance | Elle n'est pas bloquée | Oui |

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
