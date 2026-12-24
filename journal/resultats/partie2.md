# Partie 2 : résultats

Fichier généré par `python -m experiences.partie2` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

## Question 6 : le chemin de BFS est-il aussi le moins coûteux ?

`bfs` : en attente.

## Question 7 : longueur des chemins de BFS et DFS

| Plan | Trajet | BFS : pas | DFS : pas |
| --- | --- | --- | --- |
| labyrinthe parfait (k = 0) | T1 | en attente | en attente |
| labyrinthe parfait (k = 0) | T2 | en attente | en attente |
| notre entrepôt (k > 0) | T1 | en attente | en attente |
| notre entrepôt (k > 0) | T2 | en attente | en attente |

## Question 8 : coût uniforme contre BFS, sur les 132 trajets entre points d'intérêt

`cout_uniforme` ou `bfs` : en attente.

## Question 9 : cases explorées par A* selon l'heuristique

| Heuristique | T1 coût | T1 explorées | T2 coût | T2 explorées | Explorées en moyenne (132 trajets) |
| --- | --- | --- | --- | --- | --- |
| h_nulle | 44 | 228 | 47 | 371 | 214,7 |
| h_tchebychev | 44 | 102 | 47 | 342 | 140,1 |
| h_euclide | 44 | 87 | 47 | 333 | 129,7 |
| h_manhattan | 44 | 74 | 47 | 312 | 113,5 |

## Question 10 : glouton et A* pondéré (w = 2), rapport coût trouvé / coût optimal

| Méthode | T1 | T2 | Pire rapport (132 trajets) | Borne théorique |
| --- | --- | --- | --- | --- |
| Glouton (Manhattan) | 1 | 1,26 | 2,48 | aucune garantie |
| A* pondéré (Manhattan, w = 2) | 1 | 1,04 | 1,33 | ≤ 2 |

## Question 11 : comparaison des méthodes

| Méthode | T1 pas | T1 coût | T1 explorées | T2 pas | T2 coût | T2 explorées | Optimal en coût ? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BFS | en attente | en attente | en attente | en attente | en attente | en attente | en attente |
| DFS | en attente | en attente | en attente | en attente | en attente | en attente | en attente |
| Coût uniforme | en attente | en attente | en attente | en attente | en attente | en attente | en attente |
| Glouton (Manhattan) | 37 | 44 | 54 | 47 | 59 | 56 | non |
| A* (h nulle) | 37 | 44 | 228 | 47 | 47 | 371 | oui |
| A* (Tchebychev) | 37 | 44 | 102 | 47 | 47 | 342 | oui |
| A* (Euclide) | 37 | 44 | 87 | 47 | 47 | 333 | oui |
| A* (Manhattan) | 37 | 44 | 74 | 47 | 47 | 312 | oui |
| A* pondéré (Manhattan, w = 2) | 37 | 44 | 55 | 41 | 49 | 85 | non |

Temps d'une requête (meilleur de 20 essais, dépend de la machine) :

| Méthode | T1 (ms) | T2 (ms) |
| --- | --- | --- |
| BFS | en attente | en attente |
| DFS | en attente | en attente |
| Coût uniforme | en attente | en attente |
| Glouton (Manhattan) | 0,12 | 0,14 |
| A* (h nulle) | 0,58 | 0,99 |
| A* (Tchebychev) | 0,29 | 1,43 |
| A* (Euclide) | 0,31 | 1,84 |
| A* (Manhattan) | 0,22 | 1,37 |
| A* pondéré (Manhattan, w = 2) | 0,16 | 0,31 |

Figure BFS, T1 : en attente.

Figure BFS, T2 : en attente.

![q11_a_star_T1.png](../figures/q11_a_star_T1.png)

![q11_a_star_T2.png](../figures/q11_a_star_T2.png)
