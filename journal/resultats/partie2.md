# Partie 2 : résultats

Fichier généré par `python -m experiences.partie2` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

## Question 6 : le chemin de BFS est-il aussi le moins coûteux ?

Contre-exemples : 41 trajets sur 132 entre points d'intérêt.

| Trajet | BFS : pas | BFS : coût | Optimal : pas | Optimal : coût |
| --- | --- | --- | --- | --- |
| 0 → 6 | 44 | 68 | 48 | 57 |
| 5 → 4 | 22 | 36 | 22 | 25 |
| 6 → 10 | 27 | 41 | 31 | 31 |

## Question 7 (et comparaison de la Question 4) : longueur des chemins de BFS et DFS

| Plan | Trajet | BFS : pas | DFS : pas |
| --- | --- | --- | --- |
| labyrinthe parfait (k = 0) | T1 | 97 | 97 |
| labyrinthe parfait (k = 0) | T2 | 63 | 63 |
| notre entrepôt (k > 0) | T1 | 37 | 69 |
| notre entrepôt (k > 0) | T2 | 41 | 135 |

## Question 8 : coût uniforme contre BFS, sur les 132 trajets entre points d'intérêt

| Méthode | Trajets au coût minimal | Trajets trop chers | Pire surcoût |
| --- | --- | --- | --- |
| BFS | 91 | 41 | 11 |
| Coût uniforme | 132 | 0 | 0 |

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
| BFS | 37 | 47 | 248 | 41 | 49 | 376 | non |
| DFS | 69 | 87 | 290 | 135 | 142 | 320 | non |
| Coût uniforme | 37 | 44 | 228 | 47 | 47 | 371 | oui |
| Glouton (Manhattan) | 37 | 44 | 54 | 47 | 59 | 56 | non |
| A* (h nulle) | 37 | 44 | 228 | 47 | 47 | 371 | oui |
| A* (Tchebychev) | 37 | 44 | 102 | 47 | 47 | 342 | oui |
| A* (Euclide) | 37 | 44 | 87 | 47 | 47 | 333 | oui |
| A* (Manhattan) | 37 | 44 | 74 | 47 | 47 | 312 | oui |
| A* pondéré (Manhattan, w = 2) | 37 | 44 | 55 | 41 | 49 | 85 | non |

Temps d'une requête (meilleur de 20 essais, dépend de la machine) :

| Méthode | T1 (ms) | T2 (ms) |
| --- | --- | --- |
| BFS | 0,52 | 0,79 |
| DFS | 0,5 | 0,52 |
| Coût uniforme | 0,55 | 0,91 |
| Glouton (Manhattan) | 0,16 | 0,19 |
| A* (h nulle) | 0,71 | 1,21 |
| A* (Tchebychev) | 0,47 | 2,23 |
| A* (Euclide) | 0,51 | 3,04 |
| A* (Manhattan) | 0,35 | 2,08 |
| A* pondéré (Manhattan, w = 2) | 0,23 | 0,46 |

![q11_bfs_T1.png](../figures/q11_bfs_T1.png)

![q11_bfs_T2.png](../figures/q11_bfs_T2.png)

![q11_a_star_T1.png](../figures/q11_a_star_T1.png)

![q11_a_star_T2.png](../figures/q11_a_star_T2.png)
