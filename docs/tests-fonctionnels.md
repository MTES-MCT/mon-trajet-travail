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
| S5-01 | #8 | La commande des agents fictifs | On la lance deux fois avec la même graine | Les deux fichiers sont identiques, égaux à celui du dépôt, avec 100 agents sur 2 sites | Oui |
| S5-02 | #8 | Le fichier des agents fictifs | On contrôle les coordonnées | Tous les e-mails sont en `@exemple.invalid`, tous les téléphones dans la plage 06 39 98 réservée à la fiction, aucune adresse postale réelle | Oui |
| S5-03 | #8 | Le fichier des agents fictifs | On compte les modes | Environ un tiers des agents viennent surtout seuls en voiture ; chaque mode du formulaire apparaît | Oui |
| S5-04 | #8 | Le fichier des agents fictifs | On cherche les cas limites | On trouve une administration de moins de 5 agents, un agent sans collègue du même site à moins de 5 km, un trajet estimé à 12 km exactement, un agent sans transports en commun | Oui |
| S5-05 | #8 | Le fichier des agents fictifs | On relit chaque fiche | Les réponses se tiennent : au moins un jour sur site, départ après l'arrivée, carburant seulement si l'agent roule ; aucune donnée de santé ou de handicap | Oui |
| F2-01 | #20 | L'étape 1 du formulaire | L'agent choisit un mode pour chacun des cinq jours et continue ; ou il oublie un jour | Ses cinq jours et son carburant sont enregistrés ; ou un message lié au jour oublié s'affiche et rien n'est enregistré | Oui, avec l'enregistrement provisoire en mémoire ; à refaire avec Grist |
| F2-02 | #20 | Une semaine sans voiture ni moto | Un jour passe en voiture seule ou à moto, puis revient à un autre mode | La question du carburant apparaît et devient obligatoire, puis disparaît, et aucun carburant n'est enregistré | Oui |
| F2-03 | #20 | Une semaine en télétravail ou sans déplacement les cinq jours | L'agent continue | Un message explique qu'aucun trajet ne peut être calculé ; le curseur revient sur la semaine | Oui |
| F2-04 | #20 | Un agent qui a rempli l'étape 1 | Il revient dessus depuis l'étape 2 | Il retrouve ses choix, réponses sur le forfait et l'abonnement comprises | Oui |
| F2-05 | #20 | L'étape 1, avec et sans erreurs, et la page d'attente | Le contrôle d'accessibilité passe, puis on remplit tout au clavier | Aucune erreur ; chaque liste porte le nom de son jour ; le formulaire s'envoie sans souris | Oui ; l'écoute avec un lecteur d'écran se fait à la main |
| F2-06 | #20 | Les questions sur le forfait et l'abonnement | L'agent y répond et continue ; ou il les laisse vides | Ses deux réponses sont enregistrées ; ou un message lié à chaque question s'affiche | Oui |
| F2-07 | #20 | Un écran de 390 px ou de 1 280 px de large | L'étape 1 s'affiche | Aucun défilement horizontal | Oui ; l'aspect visuel se regarde à la main |
| F2-08 | #20 | L'application en ligne, hors mode développement | On ouvre l'étape 1 ou l'étape 2 | La page est introuvable : aucun écran sans connexion | Oui |
| F2-09 | #20 | Un envoi fabriqué, avec une réponse hors liste | Le serveur le reçoit | Il le refuse, avec une erreur sur ce champ, et n'enregistre rien | Oui |
| F2-10 | #20 | Un navigateur sans JavaScript et une semaine sans voiture ni moto | L'agent remplit quand même le carburant et continue | La question était visible ; le serveur ignore le carburant | Oui |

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
