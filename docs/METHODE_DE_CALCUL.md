# Méthode de calcul du bilan et des économies

*Valeurs du 30/12/2026 (ticket B1). Ce document explique les hypothèses à l'équipe et à toute personne qui veut les vérifier. La page « Méthode et sources » du service en est le résumé pour les agents.*

**Où sont les valeurs ?** Dans la table `Parametres` de Grist, que l'équipe modifie : c'est elle qui fait foi. On y change la valeur, la source et la date, **jamais le nom** : la mise à jour recréerait la ligne d'origine avec sa valeur de départ. Les tableaux ci-dessous donnent les valeurs de départ. Le bilan est calculé dans `bilan/calcul.py` (ticket B2) ; les économies arrivent avec A2.

**Ce sont des estimations.** Elles reposent sur des moyennes nationales. Elles donnent un bon ordre de grandeur, pas la dépense exacte d'un agent.

## 1. Le principe : le coût d'usage

On compte ce que coûte un trajet, pas l'achat du véhicule. La règle est la même pour tous :

| Compté | Non compté |
|---|---|
| Carburant ou électricité | Achat et perte de valeur du véhicule |
| Entretien et pièces | Remplacement de la batterie du vélo électrique |
| Assurance de la voiture, dans le bilan seulement | Stationnement, péages, carte grise, temps pour se garer |

Pourquoi : un agent qui change de mode un ou deux jours par semaine garde sa voiture. Son achat ne lui est pas remboursé.

## 2. Les formules

- **Kilomètres par mois** = distance d'un aller × 2 × jours par semaine × 4 semaines. **Par an** : 10 mois travaillés, soit 40 semaines. Un agent qui rentre manger chez lui fait deux allers-retours par jour : × 4 au lieu de × 2.
- **Énergie par km** = consommation ÷ 100 × prix.
- **Voiture, dans le bilan** = énergie + entretien + assurance.
- **Voiture, dans les économies** = énergie + entretien. L'assurance est surtout annuelle : elle ne baisse presque pas quand on roule un peu moins.
- **Covoiturage** : le passager verse au conducteur la moitié du coût d'usage de la voiture (énergie + entretien) sur le trajet partagé. Le formulaire ne dit ni qui conduit, ni combien ils sont : le bilan compte deux personnes, qui paient donc autant l'une que l'autre, sans l'assurance. Ce n'est vrai qu'avec une part de 0,5 : avant de la changer, revoir le calcul.
- **Vélo et trottinette** : une seule réponse dans le formulaire, donc les valeurs du vélo classique pour tous.
- **Scooter et moto** : énergie + entretien, toujours au prix de l'essence. L'assurance n'est pas comptée.
- **Transports en commun** : un abonnement mensuel moyen, quel que soit le nombre de jours. 25 % restent à payer si l'employeur le rembourse. Un agent sans abonnement paie un ticket par trajet, sans dépasser le prix de l'abonnement : à partir de trois jours par semaine, s'abonner revient moins cher.
- **Arrondis** : chaque montant du mois est arrondi à l'euro, puis multiplié par 10 pour l'année. L'agent peut ainsi refaire l'addition. Le temps et le CO₂ de l'année sont arrondis à la fin seulement.
- **CO₂** = kilomètres × émissions du mode. En covoiturage, on divise par le nombre de personnes. En transports en commun, on additionne les tronçons : 3 km de bus et 20 km de TER font 3 × 0,1224 + 20 × 0,0277 = 0,92 kg.
- **Marche** : durée à vélo × 3,5. Ni coût, ni CO₂.

### Ce que cela donne pour la voiture

| Par km | Diesel | Essence | Électrique |
|---|---|---|---|
| Énergie | 0,115 € | 0,126 € | 0,036 € |
| Entretien | 0,11 € | 0,11 € | 0,07 € |
| **Économie** | **0,22 €** | **0,24 €** | **0,11 €** |
| Assurance | 0,025 € | 0,025 € | 0,025 € |
| **Bilan** | **0,25 €** | **0,26 €** | **0,13 €** |

## 3. D'où viennent les valeurs calculées

- **Entretien de la voiture, 0,11 €/km.** L'étude ADETEC donne 10 centimes par km en 2022 (entretien et réparations 8,6 ; pièces 1,4). Le SDES relève ensuite des hausses de dépenses de 8,7 % en 2023 et 4,0 % en 2024, pour des kilomètres presque stables : 10 × 1,087 × 1,04 = 11,3. Limite : la hausse du SDES porte sur toutes les dépenses hors carburant, péages et stationnement compris.
- **Assurance, 0,025 €/km.** SDES 2024 : 11,2 milliards d'euros payés par les ménages, pour 440 milliards de kilomètres parcourus par les voitures françaises.
- **Carburant.** Moyenne des relevés hebdomadaires de décembre 2026. À mettre à jour chaque mois : le diesel a perdu 16 centimes entre novembre et décembre.
- **0,24 €/km en V1.** C'était 73 % des 0,33 €/km d'ADETEC, sans doute carburant, entretien, pièces, assurance et stationnement.

## 4. Les valeurs de départ

### Prix de l'énergie

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Prix essence | 1,888 €/L | Ministère de la Transition écologique, moyenne de décembre 2026, TTC (SP95-E10) | 01/12/2026 |
| Prix diesel | 1,943 €/L | Ministère de la Transition écologique, moyenne de décembre 2026, TTC | 01/12/2026 |
| Prix E85 | 0,87 €/L | Ministère de la Transition écologique, moyenne de décembre 2026, TTC | 01/12/2026 |
| Prix GPL | 1,055 €/L | Ministère de la Transition écologique, moyenne de décembre 2026, TTC | 01/12/2026 |
| Prix électricité | 0,2001 €/kWh | À sourcer : tarif réglementé, option base | 01/08/2026 |

### Consommation

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Consommation essence | 6,7 L/100 km | CCFA, 2025, d'après le SDES | 31/12/2024 |
| Consommation diesel | 5,9 L/100 km | CCFA, 2025, d'après le SDES | 31/12/2024 |
| Consommation E85 | 8,4 L/100 km | À sourcer : essence + 25 % (maquette) | 30/12/2026 |
| Consommation GPL | 8 L/100 km | À sourcer : essence + 20 % | 30/12/2026 |
| Consommation hybride | 5,2 L/100 km | À sourcer : essence - 22 %, écart de CO₂ ADEME | 30/12/2026 |
| Consommation électrique | 18 kWh/100 km | À sourcer : milieu de la plage ADEME, 12 à 24 | 30/12/2026 |

### Coût d'usage par kilomètre

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Consommation moto | 3 L/100 km | À sourcer : entre 125 cm³ (2,1) et moyenne cylindrée (3,7) | 30/12/2026 |
| Entretien voiture | 0,11 €/km | ADETEC 2022, actualisé avec le SDES (2023 et 2024) | 31/12/2024 |
| Entretien voiture électrique | 0,07 €/km | À sourcer : 40 % de moins, attribué à l'ADEME | 30/12/2026 |
| Entretien moto | 0,05 €/km | À sourcer : 300 à 650 € pour 9 000 km | 30/12/2026 |
| Assurance voiture | 0,025 €/km | SDES, Bilan annuel des transports 2024 : dépenses ÷ kilomètres | 31/12/2024 |
| Coût vélo | 0,03 €/km | FUB, 2024 : 0,029 à 0,036 €/km | 13/11/2024 |
| Coût vélo électrique | 0,04 €/km | À sourcer : estimation de l'équipe, hors batterie | 30/12/2026 |
| Coût trottinette | 0,03 €/km | À sourcer : estimation de l'équipe, comme le vélo | 30/12/2026 |

### Transports et covoiturage

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Abonnement transports | 41 €/mois | À sourcer : valeur de la V1 | 30/12/2026 |
| Ticket transports | 2 €/trajet | À sourcer : ordre de grandeur, bus et tramway | 30/12/2026 |
| Part abonnement remboursée | 0,75 part | Décret n° 2023-812 du 21 août 2023 | 01/09/2023 |
| Part passager covoiturage | 0,5 part | Décision de l'équipe : moitié du coût d'usage | 30/12/2026 |

### CO₂, fabrication comprise

| Nom | Valeur | Source | Date |
|---|---|---|---|
| CO₂ voiture essence | 0,2977 kg/km | Impact CO₂ (ADEME), fabrication comprise, voiture moyenne | 30/12/2026 |
| CO₂ voiture diesel | 0,2557 kg/km | Impact CO₂ (ADEME), fabrication comprise, voiture moyenne | 30/12/2026 |
| CO₂ voiture hybride | 0,2437 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ voiture électrique | 0,1172 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ voiture E85 | 0,179 kg/km | À sourcer : essence × 0,6 (maquette) | 30/12/2026 |
| CO₂ voiture GPL | 0,257 kg/km | À sourcer : essence - 16 % hors fabrication | 30/12/2026 |
| CO₂ moto | 0,0872 kg/km | Impact CO₂ (ADEME), fabrication comprise, jusqu'à 250 cm³ | 30/12/2026 |
| CO₂ bus | 0,1224 kg/km | Impact CO₂ (ADEME), fabrication comprise, bus thermique | 30/12/2026 |
| CO₂ autocar | 0,0376 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ TER | 0,0277 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ Intercités | 0,009 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ TGV | 0,0029 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ RER | 0,0098 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ métro | 0,0044 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ tramway | 0,0043 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ vélo | 0,0002 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ vélo électrique | 0,011 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |
| CO₂ trottinette | 0,0249 kg/km | Impact CO₂ (ADEME), fabrication comprise | 30/12/2026 |

### Temps de travail et marche

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Semaines par mois travaillé | 4 semaines | Décision de l'équipe | 30/12/2026 |
| Mois travaillés par an | 10 mois | Décision de l'équipe | 30/12/2026 |
| Durée marche par rapport au vélo | 3,5 fois | Décision de l'équipe : règle de la V1 | 30/12/2026 |

### Forfait mobilités durables

| Nom | Valeur | Source | Date |
|---|---|---|---|
| Forfait dès 30 jours | 100 €/an | Arrêté du 13 décembre 2022 (forfait mobilités durables) | 19/12/2026 |
| Forfait dès 60 jours | 200 €/an | Arrêté du 13 décembre 2022 (forfait mobilités durables) | 19/12/2026 |
| Forfait dès 100 jours | 300 €/an | Arrêté du 13 décembre 2022 (forfait mobilités durables) | 19/12/2026 |

## 5. Ce qui reste à vérifier

- Toutes les lignes « À sourcer » du tableau, **avant le premier agent réel** (`DECISIONS.md`, question 12).
- **Scooter et moto** : une seule valeur pour les deux, entre un 125 cm³ et une moyenne cylindrée. 3 L/100 km et 0,05 €/km d'entretien, soit environ 0,11 €/km. Les chiffres viennent d'une recherche faite avec une IA, sans source officielle. Le CO₂ est celui de l'ADEME jusqu'à 250 cm³ ; au-delà, elle donne 0,2147. L'assurance n'est pas connue, donc pas comptée.
- **CO₂ de l'E85** : 60 % de celui de l'essence, règle reprise de la maquette, sans source.
- **CO₂ du GPL** : estimation. Par litre, 1,86 kg pour le GPL et 2,69 pour l'essence, d'après une recherche faite avec une IA ; en roulant, cela fait environ 16 % de moins que l'essence, malgré la surconsommation. Calcul : essence hors fabrication 0,2562 × 0,84, plus 0,0415 de fabrication = 0,257.
- **Voiture hybride** : « hybride » couvre des voitures rechargeables ou non, très différentes.
- **Trottinette** : le formulaire la réunit avec le vélo. Leurs coûts sont proches, pas leur CO₂.

- **Ticket et abonnement de transports** : seule moyenne nationale trouvée, celle du GART et de l'UTP, date de janvier 2013 (179 réseaux). Ticket : 1,15 € ; abonnement mensuel : 29,08 €. Dans les villes à métro ou tramway : 1,43 € et 43,35 €. Nos 2 € et 41 € restent plausibles après treize ans de hausse des prix, sans être sourcés. À demander : les prix récents de l'enquête annuelle sur les transports urbains (DGITM, Cerema, GART, UTPF).
- **Train** : son abonnement coûte souvent plus cher que celui du bus, mais le bilan compte le même prix. À traiter avec #24 : Transitous donne le mode et la distance de chaque tronçon, donc aucune question à ajouter au formulaire.
- **Scooter électrique** : compté à l'essence, même si l'agent a répondu « Électrique », donc trop cher et trop de CO₂. L'écran le dit. Il faudrait une consommation et des émissions sourcées.
- **Trajets très courts** : moins d'une demi-heure par mois s'affiche « 0 h ». À revoir avec les vrais trajets (#23).

## 6. Sources

- SDES, [Bilan annuel des transports 2024](https://www.statistiques.developpement-durable.gouv.fr/media/8868/download?inline=), novembre 2025.
- CCFA, [consommation des voitures](https://ccfa.fr/wp-content/uploads/2026/05/CCFA-2025-FR-53-54.pdf), 2025, d'après le SDES.
- Ministère de la Transition écologique, [prix des produits pétroliers](https://www.ecologie.gouv.fr/politiques-publiques/prix-produits-petroliers).
- ADETEC, [Le coût réel de la voiture en 2022](https://www.adetec-deplacements.com/cout-reel-voiture-ADETEC.pdf).
- GART et UTP, [Tarification des réseaux de transports urbains](https://www.gart.org/wp-content/uploads/2016/06/GART_UTP_2014_Tarification-des-r%C3%A9seaux-de-transports-urbains.pdf), 2014 (pour comparaison).
- FUB, [Marche et vélo : des solutions pour le pouvoir d'achat](https://www.fub.fr/sites/fub/files/fub/Actualites/241113_etude_modes_actifs_2024.pdf), 2024.
- ADEME, [Impact CO₂](https://impactco2.fr/).
- Ministère de la Transition écologique, [forfait mobilités durables](https://www.ecologie.gouv.fr/politiques-publiques/faq-forfait-mobilites-durables-fmd) : 100 € de 30 à 59 jours, 200 € de 60 à 99, 300 € à partir de 100. Arrêté du 13 décembre 2022, qui modifie celui du 9 mai 2020.
- Fonction publique, [abonnement remboursé à 75 %](https://www.fonction-publique.gouv.fr/toutes-les-actualites/la-prise-en-charge-des-titres-de-transport-des-agents-passe-de-50-75) : décret n° 2023-812 du 21 août 2023.
