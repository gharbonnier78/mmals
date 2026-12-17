# GCG-01 — Synthèse pédagogique, choix des méthodes et discipline de recherche

**16 décembre 2026 · Part 2 · note de cadrage, pas de nouveau résultat expérimental**

## 1. Objectif initial et état de convergence

Le [charter](../../../docs/program/GCG_01_GOAL_CONDITIONED_GEOMETRY_RESEARCH_CHARTER_2026-12-16.md) pose la question suivante : une représentation apprise peut-elle accélérer une décision conditionnée par un objectif sans perdre les distinctions nécessaires pour décider, à coût et risque maîtrisés ? INTACT/JEPA étudie l'apprentissage de représentations et d'actions ; GO-ED-POMDP formalise la décision sous information partielle, acquisition de preuves et contraintes ; MMALS-TPUT étudie le choix contextuel des ressources et méthodes. Ce ne sont pas trois algorithmes interchangeables. Aucune convergence intégrée démontrée.

Analogie : un robot veut traverser une rivière. Il doit trouver le chemin, savoir si le pont est solide, déterminer si ses informations sont encore valides et décider si une vérification vaut son coût. Trois distinctions : état du monde, état de ses connaissances, ressources consacrées au raisonnement.

Les expériences ont élargi le périmètre à l'obsolescence, à la robustesse et au coût du raisonnement. C'est un détour utile pour établir des références fortes, pas une validation des hypothèses géométriques. Risque de dispersion explicite : ne pas développer sans fin le méta-POMDP.

## 2. MPC3 expliqué simplement

MPC = Model Predictive Control (commande prédictive par modèle). Comme regarder les trois prochains virages d'une route, choisir le premier mouvement et recommencer ensuite. Ici, il s'agit d'une variante discrète, à croyances et à horizon glissant, de planification sous incertitude : résoudre la programmation dynamique à horizon min(3, horizon restant), sous garde d'admissibilité robuste ; effectuer la première action ; actualiser la croyance, son intervalle, le budget et l'horizon. Un audit peut provoquer une nouvelle décision dans la même période. Le modèle et les probabilités sont spécifiés, non appris. Le chiffre 3 est un choix de développement, non une constante universelle ni une preuve d'optimalité.

![Horizon glissant MPC3](mpc3_horizon.svg)

## 3. Avons-nous déjà fait du ML ?

Oui : [G3.3a](../g33/G33A_HISTORY_LATENT_REPORT.md) encodeur neuronal et apprentissage prédictif/value ; [G3.3b](../g33/G33B_GEOMETRY_REPORT.md) étude géométrique ; [G3.3c](../g33/G33C_TYPED_INTENT_REPORT.md) MLP tanh (525 paramètres, 5 940 lignes d'objectifs, 9 324 exemples locaux auxiliaires, 4 185 pas Adam par entraînement, trois seeds). Ces nombres décrivent le protocole synthétique, pas une reproduction officielle d'INTACT. [G3.4a](../g34/G34A_HYBRID_REPORT.md) proposeur appris et vérification exacte : sur le cost shift, 547,95 évaluations récursives pour FULL, 343,03 pour BOUND_ONLY, 320,73 pour CERTIFIED. L'apport neuronal au-delà du contrôle classique est 6,50 % en nombre d'évaluations, sans preuve de gain temporel net. En validation, l'apport correspondant est seulement 1,94 %. Les méthodes exactes ont même perte (à la tolérance près). L'apprentissage ne gagne pas par défaut.

G3.4c.5d et G3.4c.5e sont des études de planification mathématique et d'approximation, sans apprentissage. [Rapport G3.4c.5e](../g34/G34C5E_ROBUST_SCALABILITY_REPORT.md) : H8 B9, MPC3 −98,38 % d'états mémorisés vs exact ; +2,04 % de perte adverse couverte ; 0 violation de plafond en régime couvert, mais 22,59 % par période hors modèle (exact 28,59 %). Temps global exploratoire 6,125 ms vs 308,25 ms, mesure V8 unique, non contrôlée. H12 sans oracle exact. H1–H4 non confirmées.

![Résultats de scalabilité](g34c5e_results.svg)

## 4. Correction explicite du biais de confirmation

Le but n'est PAS de démontrer que l'apprentissage est supérieur, ni de le remettre au centre par principe. Le but est de découvrir dans quelles conditions il apporte une valeur supplémentaire, y compris si ces conditions n'existent pas dans notre benchmark. Les résultats négatifs sont conservés. Une méthode classique, hybride ou neuronale peut gagner ; aucune obligation d'intégrer les trois programmes.

![Configurations concurrentes](comparison_architectures.svg)

### Prochaine décision expérimentale G3.4c.5f — proposition, pas protocole confirmatoire figé

1. Reproduire et mesurer correctement les références classiques (exact pour petits cas, MPC et grille ; examiner la sensibilité à l'horizon). Vérifier que les comparateurs ont le même contrat d'information, garde de risque, horizon, budget, conditions d'arrêt et infrastructure de mesure.
2. Formuler une hypothèse nulle opérationnelle : aucun apport net de la proposition apprise après prise en compte du coût total et des contraintes. Définir marges de perte, sécurité, gain minimal utile, workloads et règles STOP/REWORK/CONTINUE AVANT l'accès aux familles de validation confirmatoire. Pas de seuil arbitraire choisi après résultats.
3. Développement : comparer modèle classique ; proposeur seul comme diagnostic simulé (même filtre d'admissibilité si comparaison de performance sous contrainte ; version sans garde étiquetée séparément) ; proposeur + vérificateur et repli ; contrôle non appris avec même vérificateur ; représentation prédictive seule vs prédictive + décisionnelle à budget comparable ; entrée brute/non compressée et croyance exacte comme référence privilégiée. Tester l'apport de la géométrie séparément de l'imitation. Ne pas donner des données de vérité cachées au modèle.
4. Comparer familles, buts, régimes et budgets tenus à l'écart de l'entraînement ; mesurer perte, violations, abstention, couverture, latence de bout en bout, coût d'inférence/vérification/repli et coût d'entraînement amorti sur un volume d'utilisation déclaré. Ne pas confondre nombre d'états et temps ; ne pas confondre absence observée de violation et sûreté universelle. Tests hors modèle séparés ; la garde robuste ne garantit que sous hypothèses de couverture.
5. Si le MPC suffit, conserver la solution classique et publier le résultat négatif. Si le ML ne gagne que dans certains régimes, circonscrire la revendication ; si un gain disparaît après comptabilisation du coût complet, rejeter l'hypothèse pratique. Un signal exploratoire justifie une étude confirmatoire G4, pas une promotion immédiate de H1–H4.

### Outil de calcul

Python/PyTorch et Google Colab ne sont pas un objectif scientifique. Garder JavaScript/CPU ou Python/CPU pour un petit modèle si cela suffit. Colab/GPU si la taille du modèle, l'entraînement ou la reproduction officielle INTACT le justifie. Ne pas changer simultanément architecture et plateforme dans une comparaison de latence ; documenter environnement, dépendances, seeds, répétitions et coûts. Le notebook INTACT a seulement des preuves d'installation/préflight, pas de reproduction validée. RL et meta-learning ne sont pas des étapes obligatoires : les considérer seulement si une question non résolue le nécessite.

## 5. Règle documentaire

Archiver explications accessibles, rapports techniques, scripts, résultats et figures ensemble. Figures statiques SVG vectorielles avec typographie lisible, palette limitée, légendes, unités et limites visibles ; source éditable versionnée. Réutiliser ces SVG directement dans les futurs documents (conversion vectorielle PDF si nécessaire), plutôt que les redessiner en ASCII ou en diagrammes automatiques médiocres. Pour un futur PDF, contrôler visuellement le rendu final, les polices, les débordements et la lisibilité à taille réelle. Les figures ici sont des sources vectorielles créées pour archivage ; pas encore un PDF ni un contrôle de rendu indépendant.

**Décision : CONTINUE avec test contradictoire et recentrage.** Ne pas ouvrir G4 ni fusionner la PR #4 sans revue. G3.4c.5f n'a pas été exécuté dans cet échange.
