# GCG-01 — Utilité, application et contrôle de nouveauté
16 décembre 2026 — note de décision après G3.4c.5f.1b. État de l'art ciblé, non exhaustif.

## Verdict
Problème industriel crédible, contribution scientifique originale non démontrée. Le pilote de rafraîchissement sous budget partagé est un problème classique d'optimisation combinatoire. Ne pas confondre code nouveau pour nous et découverte scientifique. Ne pas inventer une complexité pour justifier ML ou intégration MMALS.

## Application candidate : revalidation de preuves de qualification
Exemple synthétique, sans données client : après changement logiciel/infrastructure, décisions d'autoriser un déploiement ou une bascule DR dépendent de preuves de capacité, réplication, intégrité, reprise. Plusieurs décisions utilisent les mêmes preuves. Un budget de banc et d'ingénieurs limite les vérifications. Sélectionner des activités qui réduisent une incertitude décisionnelle ou produisent des preuves nécessaires, sans supprimer les vérifications obligatoires. Mesurer coût, délai, erreurs de décision, abstention et couverture des claims. Le pilote actuel n'est pas encore ce système : actualiser une connaissance n'est pas réparer le système ; un test peut révéler un défaut, il ne rend pas la proposition vraie. Modéliser observations, validité/provenance, causes communes, mitigation et décisions séparément. Probabilités/efficacité à calibrer ; éviter toute automatisation de GO/NO GO réel. Utilité professionnelle à vérifier par un cas de changement reproductible et retour d'expert.

Autres domaines candidats : inspection/maintenance, robotique, cybersécurité, ingénierie, choix de modèle/outils/mémoire en IA. Ne pas généraliser des résultats synthétiques à ces domaines.

## Antériorités repérées
- Value-Directed Compression of POMDPs, 2002, https://papers.nips.cc/paper_files/paper/2002/hash/14ea0d5b0cf49525d1866cb1e95ada5d-Abstract.html : compression orientée qualité décisionnelle.
- Resource-constrained management of heterogeneous assets with stochastic deterioration, 2009, https://www.sciencedirect.com/science/article/pii/S0377221708009831 : POMDP, budget partagé inspection/maintenance, 50 infrastructures routières.
- Memarzadeh & Pozzi, 2016, Value of information in sequential decision making: Component inspection, permanent monitoring and system-level scheduling, https://doi.org/10.1016/j.ress.2016.05.014 : valeur de l'information, allocation des inspections.
- Welfare Maximization Algorithm for Solving Budget-Constrained Multi-Component POMDPs, 2022, https://experts.illinois.edu/en/publications/welfare-maximization-algorithm-for-solving-budget-constrained-mul/ : optimisation multicomposants sous budget.
- Condition-based maintenance policies for systems with multiple dependent components: A review, 2017, https://www.sciencedirect.com/science/article/pii/S0377221717301881 : interdépendances économiques, structurelles, stochastiques, ressources.
- Dependency-aware maintenance optimization of multi-component multi-asset systems, 2025, https://doi.org/10.1016/j.cie.2025.111192 : optimisation avec dépendances.
- Yoo & Harman, Regression testing minimization, selection and prioritization: a survey, https://doi.org/10.1002/stvr.430 ; Multi-objective regression test selection in practice: An empirical study in the defense software industry, https://www.sciencedirect.com/science/article/pii/S0950584918301186 : sélection/priorisation multicritère déjà étudiée et appliquée.
- The price of decentralization in managing engineering systems through multi-agent reinforcement learning, 2026, https://www.sciencedirect.com/science/article/abs/pii/S0951832026013396 : limites de scalabilité et méthodes apprenantes déjà étudiées.

Ces sources suffisent pour rejeter les revendications larges de nouveauté, pas pour établir une lacune précise.

## Contribution candidate à évaluer, pas revendication
Une représentation apprise conditionnée par un contrat de décision peut-elle préserver simultanément les distinctions de dynamique du monde, de fiabilité/provenance/fraîcheur des preuves et d'admissibilité de l'action, puis amortir le choix de vérifications ou de décisions sous changements de but et de régime ? Comparer à compression orientée valeur, politiques classiques fortes et apprentissage sans cette structure, avec coût de cycle de vie, calibration et contrainte explicite. INTACT officiel et TPUT non intégrés ; ne pas prétendre avoir une méthode nouvelle par assemblage.

## Gate de pertinence avant 5f.2
1. Définir un cas appliqué et son contrat décisionnel réaliste ; faire challenger son utilité.
2. Formuler le modèle statique actuel en MILP exact (voir rapport 5f.1b), comparer à greedy/beam avec bornes, puis arrêter ce sous-problème s'il est déjà résolu à coût acceptable.
3. Revenir aux hypothèses centrales H1-H3 et rechercher les antériorités plus précisément ; si aucune lacune falsifiable crédible, STOP ou REWORK. Ne pas multiplier les pilotes.
4. Si signal et utilité justifiés, figer avant évaluation un protocole comparatif sur familles/buts/régimes nouveaux avec marges et coût complet. Un résultat négatif est acceptable.
H4 différée. Pas de G4, pas de merge, pas de nouveau ML exécuté dans ce checkpoint.
