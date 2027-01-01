G = 5332  (**provisoire** : il manque un numéro d'inscription dans `slp/config.py`)

# Smart Logistics Planner

**Un entrepôt, un robot, une journée de travail.** Ce projet génère le plan d'un entrepôt, y guide un robot par le meilleur chemin, organise sa tournée de ramassage, puis range des palettes en respectant des règles de sécurité.

Projet final « Problem Solving & Algorithm Engineering », classe 1C IA, Dr. Hichem Loussifi.
Équipe : Yassine, Ghaith, Akrem, Ikram, Asma, Rayen et Saif.

![Notre entrepôt](journal/figures/q5_entrepot.png)

*Notre entrepôt : 16 × 24 cases, les murs en noir, les 12 points d'intérêt en rouge. Entrer dans une case blanche coûte 1, bleue 2, orange 3.*

## Par où commencer

| Pour... | Ouvrir |
| --- | --- |
| voir tout le projet, code et résultats, dans un seul fichier | [`notebook/smart_logistics_planner.ipynb`](notebook/smart_logistics_planner.ipynb) |
| lire les réponses aux questions du sujet, avec les tableaux et les courbes | [`journal/journal.md`](journal/journal.md) |
| lire le code | [`slp/`](slp) |
| voir l'entrepôt en 3D (hors barème) | [`docs/visualizer.md`](docs/visualizer.md) |

## Installation

Il faut Python 3.11 ou plus récent. Depuis la racine du dépôt :

```
python -m venv .venv
.venv\Scripts\activate                 # Windows
source .venv/bin/activate              # Linux ou macOS
pip install -r requirements.txt        # matplotlib et numpy
pip install -r requirements-dev.txt    # seulement pour ouvrir le notebook
```

## Lancement

Toutes les commandes se lancent depuis la racine du dépôt.

**Vérifier que tout marche**

```
python -m unittest discover tests
```

Tous les tests passent, y compris ceux du bonus et de la Version 2.

**Refaire les résultats**

```
python -m experiences.partie1     # labyrinthe, contrôles, dessins de l'entrepôt
python -m experiences.partie2     # recherches de chemin
python -m experiences.partie3     # tournées (environ 40 secondes)
python -m experiences.partie4     # rayonnage
python -m experiences.bonus       # force brute, Branch and Bound, Held-Karp (environ 3 minutes)
python -m experiences.version2    # le robot qui apprend (environ 7 minutes)
python -m experiences.journal     # recopie ces résultats dans le journal
```

**Ouvrir ou refaire le notebook**

```
jupyter notebook notebook/smart_logistics_planner.ipynb
python notebook/construire.py                 # le régénère à partir du code, sans ses sorties
python -m jupyter nbconvert --to notebook --execute --inplace notebook/smart_logistics_planner.ipynb
python notebook/construire.py --verifier      # vérifie que les copies sont identiques au code
```

**Voir l'entrepôt en 3D** (il faut aussi Node.js)

```
python tools/export_runs.py
cd viz
npm install
npm run dev
```

## Les parties

| Partie | Question | Fichier | Fonctions |
| --- | --- | --- | --- |
| **1. Le plan** (14 pts) | Q1, Q2 | `slp/structures.py` | `Pile`, `File` |
| | Q3, Q4, Q5 | `slp/entrepot.py` | `Entrepot` : `generer_dfs`, `voisins`, `ouvrir_passages`, `cout`, `afficher` |
| **2. Le chemin** (24 pts) | Q6, Q7 | `slp/recherche_aveugle.py` | `bfs`, `dfs` |
| | Q8, Q9, Q10 | `slp/recherche_informee.py` | `cout_uniforme`, `a_star`, 4 heuristiques, `glouton` |
| | Q11 | `experiences/partie2.py` | comparaison des 9 méthodes |
| **3. La tournée** (30 pts) | Q12, Q13 | `slp/tsp_base.py` | `matrice_couts`, `cout_tournee`, `plus_proche_voisin` |
| | Q14 | `slp/tsp_exact.py` | `held_karp` |
| | Q15, Q16 | `slp/tsp_local.py` | `descente_2opt`, `recuit_simule`, 2 voisinages |
| | Q17 | `slp/tsp_genetique.py` | `algo_genetique`, `croisement_ox` |
| | Q18 | `slp/tsp_base.py`, `experiences/partie3.py` | `instance_30`, comparaison finale |
| **4. Le rayonnage** (22 pts) | Q19 à Q23 | `slp/csp.py` | `CSP`, `backtracking`, `ac3`, `rayonnage`, `rayonnage_camera` |
| **Bonus** (+5) | Q24 | `slp/tsp_exact.py` | `force_brute`, `branch_and_bound` |
| **Version 2** (hors barème) | | `slp/version2.py` | `Monde`, `RobotQ`, `RobotAStar`, `RobotHasard`, `jouer` |

**La Version 2** est une extension que le sujet ne demande pas. Le robot refait le même trajet sans connaître les prix des cases, et le sol peut le faire glisser. On compare un robot qui apprend (Q-learning) à A\* sur une carte incomplète, à un oracle qui sait tout et à une marche au hasard.

## Comment les parties s'utilisent

Chaque partie réutilise les précédentes. Une flèche veut dire « est utilisé par ».

```mermaid
flowchart LR
    Pile --> File
    Pile --> gen["generer_dfs"]
    Pile --> DFS
    File --> BFS
    File --> AC3["AC-3 (Partie 4)"]
    gen --> E["Entrepot : voisins, cout"]
    E --> BFS
    E --> DFS
    E --> UCS["Coût uniforme"]
    E --> GL["Glouton"]
    E --> A["A*"]
    A --> M["Matrice des coûts"]
    M --> T["Tournées : plus proche voisin, Held-Karp, 2-opt, recuit, génétique, Branch and Bound"]
    E --> V2["Version 2 : Monde, Q-learning"]
    A --> V2
```

## Résultats principaux

Avec G = 5332, donc **provisoires**, sauf pour la Partie 4. Le détail et les analyses sont dans le [journal](journal/journal.md).

- **Le plan :** 383 passages dans le labyrinthe parfait, 423 après l'ouverture de k = 40 passages.
- **Du quai à la zone A :** le meilleur chemin coûte 44. A\* avec Manhattan le trouve en explorant 74 cases, contre 228 pour le coût uniforme. BFS fait autant de pas, mais son chemin coûte 47.
- **La tournée des 12 points :** l'optimum est 214 (Held-Karp). Le recuit simulé l'atteint avec les 10 graines ; le plus proche voisin s'arrête à 238.
- **Le rayonnage :** 239 rangements possibles. MRV, degré et forward checking réduisent la recherche de 573 à 422 nœuds. Ce résultat ne dépend pas de G.
- **Bonus :** sur la tournée réelle, la force brute essaie les 39 916 800 ordres, Branch and Bound visite 22 millions de nœuds et Held-Karp garde 11 264 états. Les trois trouvent 214.
- **Version 2 :** A\* qui corrige sa carte rejoint l'oracle dès le deuxième trajet, sans glissade. Le Q-learning apprend aussi le meilleur chemin, de coût 57, mais il lui faut 1 000 trajets ou plus, et seulement avec γ = 1.

## Organisation du dépôt

```
slp/            le code du projet : une seule version de chaque algorithme
experiences/    un script par partie : tableaux et courbes (bonus et version2 écrivent aussi leurs chiffres en JSON)
journal/        journal.md (réponses et analyses), figures/, resultats/
notebook/       le projet dans un seul fichier, et le script qui le construit
tests/          tests automatiques, dont les jeux d'essai de l'Annexe B
tools/, viz/    visualisation 3D, hors barème
docs/           mode d'emploi de la visualisation, plan de travail de la Partie 1
part4_csp.py    autre version de la Partie 4, écrite par Saif, non utilisée
```

## Règles communes

1. Les noms et les signatures sont ceux du sujet. Les options en plus (`mrv`, `fc`, `toutes`) sont des arguments nommés.
2. Dans `slp/` et `experiences/`, seules les bibliothèques autorisées servent : random, math, heapq, time, itertools, matplotlib, numpy.
3. Tout l'aléatoire vient de G, par un `random.Random(...)`. Jamais de `random.seed()`.
4. Une recherche renvoie `(chemin, cout, nb_explores)`. Sans chemin : `([], math.inf, nb_explores)`. Départ = arrivée : `([depart], 0, 1)`.
5. Aucune fonction ne modifie la tournée ou le chemin qu'elle reçoit.
6. Chaque chiffre du journal vient d'un script de `experiences/`.
7. Une fonction se modifie dans `slp/`, jamais dans le notebook, qui est ensuite régénéré.

**Aide d'une IA.** Une IA a écrit le bonus (`force_brute`, `branch_and_bound`) et la Version 2 (`slp/version2.py`). Elle a aussi aidé à écrire `cout`, `afficher`, des corrections de `generer_dfs`, les tests, les scripts d'expériences, les analyses du journal, le notebook, ce README et la visualisation 3D. Chaque membre doit savoir expliquer et modifier l'ensemble du code.
