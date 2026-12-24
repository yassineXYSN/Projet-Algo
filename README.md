G = XXXX  (graine du groupe, à calculer : somme des numéros d'inscription Esprit sans les lettres, mod 10 000)

# Smart Logistics Planner

Projet final « Problem Solving & Algorithm Engineering », classe 1C IA, Dr. Hichem Loussifi.
Un entrepôt, un robot, une journée de travail : plan de l'entrepôt (Partie 1), chemins (Partie 2),
tournée (Partie 3), rayonnage (Partie 4), bonus Branch and Bound.

**Répartition :** l'équipe suit les 4 parties du sujet.

| Partie | Questions | Qui |
| --- | --- | --- |
| Partie 1 — Le plan de l'entrepôt (14 pts) | Q1 à Q5 | Yassine, avec la visualisation 3D |
| Partie 2 — Le robot en route (24 pts) | Q6 à Q11 | reste de l'équipe |
| Partie 3 — La grande tournée (30 pts) | Q12 à Q18 | reste de l'équipe |
| Partie 4 — Le rayonnage (22 pts) | Q19 à Q23 | reste de l'équipe |
| Bonus — Branch and Bound (+5) | Q24 | à décider |

Les tâches de la Partie 1 et de la visualisation, dans l'ordre : [`docs/part1-tasks.md`](docs/part1-tasks.md).
La Partie 1 passe en premier : les Parties 2 et 3 utilisent `Pile`, `File`, `voisins` et `cout`.

## Installation

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (source .venv/bin/activate sous Linux/macOS)
pip install -r requirements.txt
pip install -r requirements-dev.txt   # Jupyter, pour le notebook uniquement
```

## Lancement

```
python -m unittest discover tests            # tous les tests
python -m unittest tests.test_structures     # les tests d'un seul module
jupyter notebook notebook/smart_logistics_planner.ipynb
python -m experiences.partie1                # tableaux et courbes d'une partie (partie1 à partie4)
python -m experiences.journal                # recopie ces résultats dans journal/journal.md
```

Visualisation 3D (hors barème, voir `viz/README.md`) :

```
python -m tools.export_world                 # écrit traces/world.json
python -m tools.record a_star 0 5            # enregistre une exécution dans traces/
cd viz && npm install && npm run dev
```

Tant qu'une fonction n'est pas écrite, elle lève `NotImplementedError` et ses tests échouent :
c'est normal. Chaque partie rend ses tests verts dans ses propres modules.

## Organisation du dépôt

| Dossier / fichier | Contenu | Partie |
| --- | --- | --- |
| `slp/config.py` | G, P, Q, les 12 points d'intérêt, k, valeurs de contrôle | commun |
| `slp/structures.py` | `Pile`, `File` | Partie 1 |
| `slp/entrepot.py` | `Entrepot` : génération, `voisins`, passages, `cout`, `afficher` | Partie 1 |
| `slp/recherche_aveugle.py` | `bfs`, `dfs` | Partie 2 |
| `slp/recherche_informee.py` | `cout_uniforme`, `a_star`, heuristiques, `glouton` | Partie 2 |
| `slp/tsp_base.py` | `matrice_couts`, `cout_tournee`, `plus_proche_voisin`, `instance_30` | Partie 3 |
| `slp/tsp_exact.py` | `held_karp`, `branch_and_bound` (bonus) | Partie 3 et bonus |
| `slp/tsp_local.py` | `descente_2opt`, voisinages, `recuit_simule` | Partie 3 |
| `slp/tsp_genetique.py` | `croisement_ox`, tournoi, mutation, `algo_genetique` | Partie 3 |
| `slp/csp.py` | `CSP`, `rayonnage`, `backtracking`, `ac3` | Partie 4 |
| `slp/trace.py` | Enregistreur d'événements pour la visualisation (inactif par défaut) | visualisation |
| `experiences/` | Un script par partie : tableaux et courbes du journal | chaque partie |
| `tests/` | Tests `unittest`, dont les jeux d'essai de l'Annexe B | chaque partie |
| `notebook/` | Le notebook exécuté (livrable officiel) | toute l'équipe |
| `journal/` | Journal d'expériences : tableaux, courbes, interprétations | toute l'équipe |
| `tools/` | Export de l'entrepôt et des traces JSON pour la visualisation | visualisation |
| `viz/` | Visualisation 3D (Three.js), ne fait pas partie du code noté | visualisation |
| `traces/` | Traces JSON générées (non versionnées) | |

## Règles communes (contrat d'interface)

1. Respecter exactement les noms et signatures du sujet. Les options en plus (`mrv`, `fc`, `toutes`) sont des arguments nommés avec une valeur par défaut.
2. Bibliothèques autorisées dans `slp/` : random, math, heapq, time, itertools, matplotlib, numpy. `collections.deque` interdit pour la Pile.
3. Tout l'aléatoire passe par un `random.Random(...)` reçu en paramètre ou créé à partir de la graine. Jamais `random.seed()`.
4. L'`Entrepot` garde son propre générateur `random.Random(graine)` pour `generer_dfs` puis `ouvrir_passages`, dans cet ordre. Le tirage des sols glissants et l'échantillon de 18 cases de l'instance à 30 points utilisent chacun un nouveau `random.Random(G)`.
5. Les fonctions de recherche n'utilisent que `entrepot.voisins(case)` et `entrepot.cout(case)`. `voisins` renvoie les cases dans l'ordre nord, sud, est, ouest.
6. Un chemin introuvable donne `([], math.inf, nb_explores)` ; départ = arrivée donne `([depart], 0, 1)`.
7. Aucune fonction ne modifie la tournée ou le chemin reçu : elle renvoie une nouvelle liste.
8. Chaque chiffre du journal vient d'un script de `experiences/`.
9. Le code des algorithmes notés (Parties 1 à 4 et bonus) est écrit par l'équipe, sans IA.

## Workflow Git

Une branche par tâche, nommée d'après la partie (`p1/pile`, `p2/a-star`), une Pull Request par tâche,
titre commençant par la question (`Q1 Pile`). Un autre membre relit avant la fusion. Personne ne pousse
directement sur `main`.
