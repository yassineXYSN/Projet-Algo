# Partie 1 : résultats

Fichier généré par `python -m experiences.partie1` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

## Question 2 : éléments déplacés entre les deux piles par defiler()

| Éléments enfilés puis défilés | Pire appel | Appels sans aucun déplacement | Déplacements par appel, en moyenne |
| --- | --- | --- | --- |
| 10 | 10 | 9 | 1 |
| 100 | 100 | 99 | 1 |
| 1000 | 1000 | 999 | 1 |

## Question 3 : contrôles du labyrinthe parfait

| Contrôle | Attendu | Obtenu |
| --- | --- | --- |
| Passages ouverts | 383 | 383 |
| Cases atteignables depuis (0, 0) | 384 | 384 |
| voisins() symétrique | oui | oui |

## Question 4 : ouverture des passages

| Contrôle | Attendu | Obtenu |
| --- | --- | --- |
| Passages après ouverture | 383 + 40 = 423 | 423 |

BFS et DFS sur les deux versions :

| Plan | Trajet | BFS : pas | DFS : pas | Même chemin ? |
| --- | --- | --- | --- | --- |
| labyrinthe parfait (k = 0) | T1 | 97 | 97 | oui |
| labyrinthe parfait (k = 0) | T2 | 63 | 63 | oui |
| entrepôt (k = 40) | T1 | 37 | 69 | non |
| entrepôt (k = 40) | T2 | 41 | 135 | non |

## Question 5 : coûts et affichage

| Cases | Attendu | Obtenu |
| --- | --- | --- |
| Encombrées (coût 3) | 22 | 22 |
| Glissantes (coût 2) | 18 | 18 |
| Ordinaires (coût 1) | 344 | 344 |

![q5_labyrinthe.png](../figures/q5_labyrinthe.png)

![q5_entrepot.png](../figures/q5_entrepot.png)
