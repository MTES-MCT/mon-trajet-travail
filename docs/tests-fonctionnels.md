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
| F1-01 | #19 | Un agent rattaché | Il tape le début de son adresse, choisit une suggestion à la souris ou au clavier, et continue | Son adresse et ses coordonnées sont enregistrées ; son lieu de travail était déjà rempli | Oui, avec un faux service ; à vérifier aussi à la main avec le vrai |
| F1-02 | #19 | Une adresse vide, ou absente des suggestions | L'agent continue | Un message lié au champ s'affiche, cite l'adresse la plus proche, et rien n'est enregistré ; la liste se rouvre ; les coordonnées envoyées par le navigateur sont ignorées | Oui |
| F1-03 | #19 | Le service d'adresses en panne | L'agent tape, puis continue | Un message le dit, sa saisie est conservée | Oui |
| F1-04 | #19 | Un lieu de travail prérempli mais faux | L'agent le corrige, même loin du site | Une adresse choisie dans la liste est acceptée et enregistrée ; une adresse hors de la liste est refusée | Oui |
| F1-05 | #19 | L'étape 1 de bout en bout | On observe le navigateur | Il n'appelle que notre serveur, et aucune adresse ne figure dans une adresse web | Oui |
| F1-06 | #19 | Le service d'adresses | Notre serveur l'appelle | Seul le texte tapé part ; ni redirection suivie, ni texte dans les journaux ; une réponse anormale est traitée comme une panne | Oui, avec un faux serveur |
| F1-07 | #19 | Un écran de 390 px ou de 1 280 px, liste ouverte ou erreurs affichées | L'écran s'affiche | Aucun défilement horizontal, aucune erreur d'accessibilité | Oui ; le lecteur d'écran se vérifie à la main |
| F1-08 | #19 | Les réponses dans Grist | L'agent enregistre ses adresses, revient, puis en change | Il les retrouve, coordonnées comprises ; la nouvelle remplace l'ancienne, sans doublon ; sans adresse enregistrée, le lieu de travail reste prérempli | Oui, avec un faux Grist ; à vérifier aussi à la main avec `MTT_test` |
| F2-01 | #20 | L'étape 1 du formulaire | L'agent choisit un mode pour chacun des cinq jours et continue ; ou il oublie un jour | Ses cinq jours et son carburant sont enregistrés ; ou un message lié au jour oublié s'affiche et rien n'est enregistré | Oui, avec les réponses en mémoire ; dans Grist : F7-01 à F7-04 |
| F2-02 | #20 | Une semaine sans voiture, covoiturage, scooter ni moto | Un jour passe en voiture seule, en covoiturage, en scooter ou à moto, puis revient à un autre mode | La question du carburant apparaît et devient obligatoire, puis disparaît, et aucun carburant n'est enregistré | Oui |
| F2-03 | #20 | Une semaine en télétravail ou sans déplacement les cinq jours | L'agent continue | Un message explique qu'aucun trajet ne peut être calculé ; le curseur revient sur la semaine | Oui |
| F2-04 | #20 | Un agent qui a rempli l'étape 1 | Il revient dessus depuis l'étape 2 | Il retrouve ses choix, réponses sur le forfait et l'abonnement comprises | Oui |
| F2-05 | #20 | L'étape 1, avec et sans erreurs | Le contrôle d'accessibilité passe, puis on remplit tout au clavier | Aucune erreur ; chaque liste porte le nom de son jour ; le formulaire s'envoie sans souris | Oui ; l'écoute avec un lecteur d'écran se fait à la main |
| F2-06 | #20 | Les questions sur le forfait et l'abonnement | L'agent y répond et continue ; ou il les laisse vides | Ses deux réponses sont enregistrées ; ou un message lié à chaque question s'affiche | Oui |
| F2-07 | #20 | Un écran de 390 px ou de 1 280 px de large | L'étape 1 s'affiche | Aucun défilement horizontal | Oui ; l'aspect visuel se regarde à la main |
| F2-08 | #20 | L'application en ligne, hors mode développement | On ouvre une étape du formulaire | La page est introuvable : aucun écran sans connexion | Oui |
| F2-09 | #20 | Un envoi fabriqué, avec une réponse hors liste | Le serveur le reçoit | Il le refuse, avec une erreur sur ce champ, et n'enregistre rien | Oui |
| F2-10 | #20 | Un navigateur sans JavaScript et une semaine sans voiture, covoiturage, scooter ni moto | L'agent remplit quand même le carburant et continue | La question était visible ; le serveur ignore le carburant | Oui |
| F3-01 | #21 | L'étape 2 du formulaire | L'agent saisit ses deux heures et leur souplesse et continue ; ou il les laisse vides | Ses réponses sont enregistrées, avec celles de l'étape 1 ; ou un message lié à chaque question s'affiche | Oui, avec les réponses en mémoire ; dans Grist : F7-01 à F7-04 |
| F3-02 | #21 | Une heure de départ avant ou égale à l'heure d'arrivée | L'agent continue | Un message lié à l'heure de départ s'affiche ; rien n'est enregistré | Oui |
| F3-03 | #21 | La case d'une contrainte du matin ou du soir | L'agent la coche, choisit ses jours, ou la décoche | Les jours apparaissent et sont enregistrés ; sans jour choisi, un message s'affiche ; décochée, aucun jour n'est enregistré | Oui |
| F3-04 | #21 | Aucune contrainte cochée | L'agent clique sur « Voir mon bilan » | Il arrive sur son bilan | Oui |
| F3-05 | #21 | Un agent qui a rempli l'étape 2 | Il revient dessus depuis son bilan | Il retrouve toutes ses réponses | Oui |
| F3-06 | #21 | L'étape 2, avec et sans erreurs | Le contrôle d'accessibilité passe, puis on fait les choix au clavier | Aucune erreur ; les cases et les jours s'utilisent sans souris | Oui ; la saisie de l'heure au clavier et le lecteur d'écran se vérifient à la main |
| F3-07 | #21 | Un écran de 390 px ou de 1 280 px de large | L'étape 2 s'affiche | Aucun défilement horizontal | Oui ; l'aspect visuel se regarde à la main |
| F3-08 | #21 | Un envoi fabriqué, avec une heure, une souplesse ou un jour impossible | Le serveur le reçoit | Il le refuse, avec une erreur sur ce champ, et n'enregistre rien | Oui |
| F3-09 | #21 | Un navigateur sans JavaScript | L'agent choisit un jour sans cocher la contrainte, puis continue | Les jours étaient visibles ; le serveur les ignore | Oui |
| F3-10 | #21 | L'étape 2 modifiée, complète ou non, sans avoir cliqué sur « Voir mon bilan » | L'agent clique sur « Étape précédente », puis revient | Il retrouve ses réponses, contraintes et jours compris ; une réponse retirée ou non valable est vide, l'ancienne ne revient pas ; « Voir mon bilan » exige toujours celles qui manquent | Oui |
| F3-11 | #21 | Une semaine avec ou sans jour en voiture seule ou en covoiturage | L'étape 2 s'affiche ; ou l'agent retire ces jours de sa semaine | Sans ces jours, seul le repas de midi est demandé ; les contraintes déjà données sont effacées | Oui |
| F4-01 | #22 | L'étape 2, avec ou sans jour à vélo dans la semaine | Elle s'affiche ; ou l'agent retire le vélo de sa semaine | La case d'accompagnement à vélo n'apparaît qu'avec un jour à vélo ; sans vélo, le volontariat est retiré | Oui, avec les réponses en mémoire ; dans Grist : F7-01 à F7-04 |
| F4-02 | #22 | L'accord non coché | L'agent clique sur « Voir mon bilan » | Un message lié à la case s'affiche, rien n'est enregistré, le bilan reste fermé | Oui |
| F4-03 | #22 | L'accord | L'agent le lit | Il annonce une éventuelle mise en relation, et le refus possible plus tard dans « Mes alternatives » | Oui ; la case de refus reste à développer (M9) |
| F4-04 | #22 | Une étape 2 complète, accord coché | L'agent clique sur « Voir mon bilan », puis modifie une réponse, retire ou redonne son accord | Le formulaire est terminé, l'agent arrive sur son bilan ; la date de l'accord ne change que si l'accord change | Oui ; le bilan est une page d'attente |
| F4-05 | #22 | Une étape 1 incomplète | L'agent clique sur « Voir mon bilan » | Un message le dit ; le formulaire n'est pas terminé | Oui |
| F4-06 | #22 | La fin de l'étape 2 remplie | L'agent clique sur « Étape précédente », puis revient | Il retrouve ses réponses ; s'il n'a rien changé, le bilan reste ouvert | Oui |
| F4-07 | #22 | Un formulaire terminé | L'agent décoche son accord, puis clique sur l'un des deux boutons | L'accord est retiré tout de suite et le bilan se referme | Oui |
| F4-08 | #22 | Le champ « Précisions complémentaires » | L'agent écrit un texte long, avec des retours à la ligne | 500 caractères sont acceptés, 501 refusés ; l'aide demande de ne rien écrire sur sa santé | Oui |
| F4-09 | #22 | Le formulaire | L'agent le parcourt | Il compte deux étapes et ne pose aucune question sur le rôle, les places ou le détour en covoiturage | Oui |
| F4-10 | #22 | L'étape 2, avec et sans erreurs | Le contrôle d'accessibilité passe, puis on remplit la fin de l'étape au clavier | Aucune erreur ; tout se fait sans souris | Oui ; le lecteur d'écran se vérifie à la main |
| F7-01 | #71 | Les étapes 1 et 2 remplies, réponses dans Grist | L'agent revient sur les deux écrans, sans rien en mémoire | Toutes ses réponses sont retrouvées, le bilan est ouvert | Oui, avec un faux Grist ; relance de l'application vérifiée à la main sur `MTT_test` |
| F7-02 | #71 | Un agent qui valide deux fois l'étape 1 | On lit Grist | Cinq lignes dans `Semaine_type`, une dans `Reponses`, avec ses dernières réponses ; celles des autres agents n'ont pas bougé | Oui, avec un faux Grist |
| F7-03 | #71 | Une contrainte cochée sans jour | L'agent clique sur « Étape précédente », puis revient | Elle est encore cochée ; une contrainte décochée reste décochée | Oui, avec un faux Grist |
| F7-04 | #71 | Un formulaire terminé | L'agent efface des réponses, ou retire son accord avec un écran en erreur | Les réponses effacées sont vides dans Grist, l'accord est retiré, le bilan se referme | Oui, avec un faux Grist |
| F7-05 | #71 | Grist injoignable | L'agent ouvre un écran, ou clique sur « Continuer » | Une page accessible le prévient et il reste sur place ; « Réessayer » renvoie toutes ses réponses | Oui |
| F7-06 | #71 | Un agent absent de la table `Agents` | Il envoie ses réponses | Rien n'est écrit ; le journal ne cite pas l'agent | Oui |
| F7-07 | #71 | Un poste de développement, avec ou sans clé Grist | L'application démarre | Les réponses ne restent en mémoire que sans clé | Oui |
| F7-09 | #71 | Un formulaire terminé, et Grist qui tombe en panne pendant l'enregistrement de l'étape 1 | L'agent clique sur « Continuer » | Des réponses mélangées ne restent jamais « terminées » ; « Réessayer » répare tout | Oui, avec un faux Grist |
| F7-10 | #71 | Une colonne prévue absente de Grist | L'agent ouvre un écran | La page d'indisponibilité s'affiche ; le journal nomme la colonne | Oui, avec un faux Grist |
| F7-08 | #71 | Les deux tables | Un visiteur non identifié essaie de les lire ou d'y écrire | C'est refusé | Non : à la main, puis en permanence avec le ticket n° 10 |
| B1-01 | #28 | Une base neuve | On lance `mettre_a_jour_grist` | Chaque valeur de `Parametres` a un nom, une unité, une source ou « À sourcer », et une date | Oui, avec un faux Grist |
| B1-02 | #28 | Une valeur modifiée ou supprimée par l'équipe dans Grist | On la relit, ou on relance la commande | La nouvelle valeur est utilisée et jamais écrasée ; une ligne supprimée revient | Oui, avec un faux Grist ; l'usage dans un bilan viendra avec B2 |
| B1-03 | #28 | Une valeur absente, en double, vide, nulle ou qui n'est pas un nombre | Un calcul la demande | Il est refusé, et le message la nomme | Oui, avec un faux Grist |
| B1-04 | #28 | Un paramètre hors de la liste de départ | Le code le demande | C'est refusé, donc les tests échouent | Oui |
| B1-05 | #28 | Le document de méthode | On le compare à la liste de départ | Il cite chaque valeur | Oui |
| B2-01 | #29 | Un agent dont la semaine et le trajet sont connus, avec ou sans retour le midi | Son bilan est calculé | Le coût, le temps et le CO₂, par mois et par an, sont ceux calculés à la main | Oui, avec un trajet fictif |
| B2-02 | #29 | Un agent qui vient en voiture seule, pour chaque carburant | Son bilan est calculé | Les trois parts (énergie, entretien, assurance) font le total | Oui |
| B2-03 | #29 | Un agent sans voiture seule, pour chaque mode | Son bilan est calculé | Il porte sur ses modes actuels, avec des nombres ; l'abonnement se paie au mois, moins la part remboursée ; sans abonnement, des tickets, au plus le prix de l'abonnement | Oui |
| B2-04 | #29 | Il manque le trajet d'un des modes de l'agent | Le bilan est demandé | Il est « en attente », sans montant | Oui |
| B2-05 | #29 | Une semaine ou un paramètre modifié | L'agent rouvre son bilan | Il est à jour ; rien n'est enregistré dans Grist | Oui, avec un faux Grist |
| B2-06 | #29 | Une valeur de calcul ou une réponse inutilisable dans Grist | L'agent ouvre son bilan | « Service momentanément indisponible », sans montant ; une valeur dont il ne dépend pas ne bloque rien | Oui, avec un faux Grist |
| B3-01 | #30 | Un bilan calculé, avec ou sans jour en voiture seule | L'agent ouvre « Mon bilan » | Il lit sa dépense par an et par mois, son temps et son CO₂ ; en voiture, les trois parts du coût ; sinon, ni pompe ni volant | Oui, avec un trajet fictif ; l'aspect se regarde à la main |
| B3-02 | #30 | L'écran du bilan | L'agent déplie « Détail du calcul » | Il lit son rythme, ses kilomètres, ce qui n'est pas compté, et un lien vers la méthode et les sources ; l'écran dit que ce sont des estimations | Oui |
| B3-03 | #30 | Un écran de 390 px ou de 1 280 px | L'écran s'affiche, avec ou sans voiture, ou en attente | Aucun défilement horizontal, aucune erreur d'accessibilité | Oui ; l'aspect et le lecteur d'écran se vérifient à la main |
| B3-04 | #30 | Un bilan « en attente » | L'agent ouvre l'écran | Un message l'explique, sans montant | Oui |
| B3-05 | #30 | Deux agents | L'un tente d'ouvrir le bilan de l'autre par l'adresse | Il ne voit que le sien | En partie : à refaire avec la connexion (C1) |
| B3-06 | #30 | L'espace de l'agent | Il passe d'un onglet à l'autre, sur ordinateur ou mobile ; ou son formulaire n'est pas terminé | L'onglet ouvert est signalé ; sans formulaire terminé, il revient à l'étape 1 | Oui |
| B3-07 | #30 | Les bilans avec et sans voiture | On additionne leurs montants | Les parts font le total, et l'année fait dix mois | Oui |
| A3-01 | #36 | Un agent qui a trois modes réalistes | Il ouvre « Mes alternatives » | Trois cartes dans l'ordre covoiturage, vélo, transports en commun, avec l'économie par an et les repères ; aucun mode recommandé | Oui, avec un exemple fictif ; à refaire avec A1 et A2 |
| A3-02 | #36 | Le curseur sur 1 jour | L'agent le déplace au clavier | Les montants de chaque carte changent sans recharger la page, sont ceux enregistrés, et le changement est annoncé ; sans JavaScript, tout reste lisible | Oui ; la lecture par un lecteur d'écran se vérifie à la main ; « un seul jour en voiture, pas de curseur » ne s'obtient pas encore à la main |
| A3-03 | #36 | Un agent sans mode réaliste, ou sans jour en voiture seule | Il ouvre l'écran | Un message l'explique sans le culpabiliser, et dit ce qui peut changer | Oui ; « sans mode réaliste » ne s'obtient pas encore à la main |
| A3-04 | #36 | Un écran de 390 px ou de 1 280 px | L'écran s'affiche | Aucun défilement horizontal, aucune erreur d'accessibilité | Oui ; l'aspect se vérifie à la main |
| A3-05 | #36 | Une alternative au gain négatif ou nul | Elle s'affiche | Le montant est donné tel quel, sans parler d'économies | Oui |
| A3-06 | #36 | Un bilan « en attente » | L'agent ouvre « Mes alternatives » | Le message d'attente, sans montant | Oui |
| A3-07 | #36 | Les gains fictifs | On les recalcule | L'année fait douze mois plus le forfait ; pas de forfait en transports en commun | Oui |
| S6-01 | #9 | Un document Grist vide | On lance la commande de mise à jour, puis on la relance | Les tables de `structure.py` existent avec les bons types ; la seconde fois, rien n'est modifié | Oui, avec un faux Grist ; à vérifier aussi à la main sur le document de test |
| S6-02 | #9 | Une table et une colonne ajoutées par l'équipe, et une colonne prévue qui manque | On relance la commande | La colonne manquante est ajoutée ; le reste est conservé | Oui, avec un faux Grist |
| S6-03 | #9 | Une colonne d'un autre type que prévu, ou devenue une formule | On relance la commande | Elle s'arrête en nommant la colonne, sans rien modifier | Oui, avec un faux Grist |
| S6-04 | #9 | Une liste de choix qui évolue | On relance la commande | Les nouveaux choix sont ajoutés ; ceux de l'équipe et les autres réglages de la colonne sont gardés | Oui, avec un faux Grist |
| S6-05 | #9 | La clé du compte de service | Le serveur ajoute puis relit une administration | La ligne est retrouvée | Oui, avec un faux Grist ; à vérifier aussi à la main sur le document de test |
| S6-06 | #9 | L'adresse, l'identifiant du document ou la clé manque, en ligne | L'application démarre | Elle refuse, avec un message qui nomme la variable | Oui |
| S6-07 | #9 | Le même oubli, en mode développement | L'application démarre, puis on lance la commande | L'application démarre ; la commande refuse, en nommant la variable | Oui |
| S6-08 | #9 | Un poste réglé sur un vrai document | On lance les tests | Ils n'appellent jamais ce document | Oui |
| S6-09 | #9 | Une clé refusée par Grist | L'erreur s'affiche | Elle ne contient ni la clé, ni l'identifiant du document | Oui |
| S6-10 | #9 | Une adresse sans https, ou un serveur qui redirige ailleurs | Le serveur appelle Grist | L'appel est abandonné : la clé ne part pas | Oui |
| S6-11 | #9 | Le modèle `.env.example` | On le lit | Les trois réglages y sont, sans valeur | Oui |
| S6-13 | #9 | Un document affiché par la commande | On ne répond pas « oui » | Elle s'arrête sans rien modifier | Oui |
| S6-14 | #9 | Grist qui coupe la connexion | Le serveur l'appelle | L'erreur dit que Grist ne répond pas | Oui |
| S6-15 | #9 | Les tables créées, puis des titres de colonnes changés par l'équipe dans Grist | On relance la commande | Les colonnes gardent leur identifiant et le titre de l'équipe ; rien n'est créé en double | Oui, avec un faux Grist ; comportement du vrai Grist vérifié sur le document de test le 29/12 |
| S6-16 | #9 | Une table ou une colonne écrite avec d'autres majuscules que prévu | On relance la commande | Elle s'arrête en la nommant, sans rien modifier | Oui, avec un faux Grist ; comportement du vrai Grist vérifié sur le document de test le 29/12 |
| S6-12 | #9 | Le document créé et ses règles posées | Un visiteur non identifié demande une table, en lecture puis en écriture | C'est refusé | Non : à la main, puis en permanence avec le ticket n° 10 |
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
