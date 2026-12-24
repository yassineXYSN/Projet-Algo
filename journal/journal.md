# Journal d'expériences — Smart Logistics Planner

**G provisoire = 5332** : un numéro d'inscription manque encore dans `slp/config.py`. Les tableaux, les courbes et les chiffres des Parties 1 à 3 seront refaits quand G sera définitif. La Partie 4 ne dépend pas de G.

- Chaque tableau et chaque courbe vient d'un script de `experiences/`, relancé avec la graine du groupe. Les temps dépendent de la machine ; tout le reste est reproductible.
- Les analyses ont été rédigées avec l'aide d'une IA à partir de nos propres résultats. Chaque membre les relit et doit savoir les expliquer.

## Partie 1 — L'entrepôt (14 pts)

### Question 1 : La mémoire du robot (la Pile) (1 pt)

`Pile` utilise une liste Python : on empile et on dépile à la fin de la liste. `depiler()` et `sommet()` lèvent `IndexError` si la pile est vide. Sept tests le vérifient dans `tests/test_structures.py` : ordre LIFO, pile vide, `sommet()` qui ne retire rien, cases sous forme de tuples, réutilisation après vidage et 1 000 éléments.

### Question 2 : La File construite avec deux Piles (2 pts)

<!-- tableaux partie1 2 -->

| Éléments enfilés puis défilés | Pire appel | Appels sans aucun déplacement | Déplacements par appel, en moyenne |
| --- | --- | --- | --- |
| 10 | 10 | 9 | 1 |
| 100 | 100 | 99 | 1 |
| 1000 | 1000 | 999 | 1 |

<!-- fin des tableaux -->

**Analyse : pourquoi `defiler()` est en O(1) amorti.** `enfiler(x)` empile toujours dans la pile d'entrée. `defiler()` dépile la pile de sortie ; si elle est vide, il y transvase d'abord toute la pile d'entrée, ce qui remet les éléments dans l'ordre d'arrivée.

- Un appel isolé peut coûter O(n) : si la sortie est vide et que l'entrée contient n éléments, il faut les déplacer tous.
- Mais chaque élément n'est transvasé qu'une seule fois. Dans toute sa vie, il est empilé deux fois et dépilé deux fois au plus. Donc n `enfiler` suivis de n `defiler` coûtent au plus 4n opérations élémentaires, soit un nombre constant par appel en moyenne.

Le tableau le montre : pour 1 000 éléments, un seul appel en déplace 1 000 et les 999 autres n'en déplacent aucun. La moyenne est de 1 déplacement par appel, quelle que soit la taille.

### Question 3 : Génération par DFS (4 pts)

<!-- tableaux partie1 3 -->

| Contrôle | Attendu | Obtenu |
| --- | --- | --- |
| Passages ouverts | 383 | 383 |
| Cases atteignables depuis (0, 0) | 384 | 384 |
| voisins() symétrique | oui | oui |

<!-- fin des tableaux -->

**Analyse : pourquoi les deux premiers tests prouvent qu'il n'y a aucune boucle.** On voit le labyrinthe comme un graphe : 384 sommets (les cases) et 383 arêtes (les passages).

1. Pour relier 384 cases, il faut au moins 383 passages : au départ il y a 384 morceaux séparés, et un passage réunit au plus deux morceaux.
2. Supposons qu'il y ait une boucle. On pourrait refermer un passage de cette boucle sans isoler aucune case, puisqu'on peut faire le tour par l'autre côté. Il resterait 382 passages et toutes les cases seraient encore reliées.
3. C'est impossible d'après le point 1. Il n'y a donc aucune boucle.

Un graphe connexe à n sommets et n − 1 arêtes est un arbre : c'est la définition de l'arbre couvrant. Un seul des deux tests ne suffit pas : avec 383 passages seulement, on pourrait avoir une boucle d'un côté et une case isolée de l'autre.

### Question 4 : Un vrai entrepôt : ouvrir des passages (3 pts)

<!-- tableaux partie1 4 -->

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

<!-- fin des tableaux -->

**Analyse.**

- **Dans le labyrinthe parfait**, il existe exactement un chemin sans détour entre deux cases. S'il y en avait deux, ils formeraient une boucle, et un arbre n'en a pas.
- **Après l'ouverture des k passages**, chaque passage ajouté relie deux cases qui étaient déjà reliées et ferme donc une boucle. Il existe alors plusieurs chemins entre presque toutes les cases ; seules quelques cases voisines, au fond d'un cul-de-sac, n'en ont encore qu'un.
- **Pourquoi c'est indispensable pour la Partie 2 :** avec un seul chemin possible, tous les algorithmes renvoient le même, et on ne peut comparer ni leur longueur ni leur coût. C'est ce qu'on observe : à k = 0, BFS et DFS trouvent le même chemin (97 pas sur T1, 63 sur T2). Avec k = 40, BFS descend à 37 et 41 pas, alors que DFS en fait 69 et 135. Le choix de l'algorithme devient utile.

### Question 5 : Coûts et affichage (4 pts)

<!-- tableaux partie1 5 -->

| Cases | Attendu | Obtenu |
| --- | --- | --- |
| Encombrées (coût 3) | 22 | 22 |
| Glissantes (coût 2) | 18 | 18 |
| Ordinaires (coût 1) | 344 | 344 |

![q5_labyrinthe.png](figures/q5_labyrinthe.png)

![q5_entrepot.png](figures/q5_entrepot.png)

<!-- fin des tableaux -->

Les valeurs de contrôle du sujet sont retrouvées : 22 cases de coût 3 et 18 cases de coût 2. Les cases encombrées forment deux losanges, autour du quai (0) et de la zone de tri (7) ; celui du quai est coupé par le bord est. Les cases glissantes sont tirées parmi 352 cases ordinaires qui ne sont pas des points d'intérêt : 5 % de 352 = 17,6, arrondi à 18. Les murs changent entre les deux dessins, pas les coûts.

## Partie 2 — Le robot en route (24 pts)

### Question 6 : BFS, le plus court chemin en nombre de pas (3 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 7 : DFS (2 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 8 : Coût uniforme (Dijkstra) (3 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 9 : A* et le duel des heuristiques (7 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 10 : Aller plus vite, au prix de l'optimalité (3 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 11 : Comparaison des méthodes (6 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

## Partie 3 — La grande tournée (30 pts)

### Question 12 : La matrice des coûts (4 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 13 : Une première solution, gloutonne (2 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 14 : Held-Karp (programmation dynamique) (4 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 15 : La descente 2-opt (3 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 16 : Le recuit simulé (Simulated Annealing) (6 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 17 : L'algorithme génétique (6 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 18 : Comparaison finale sur deux instances (5 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

## Partie 4 — Le rayonnage (22 pts)

### Question 19 : Modéliser (4 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 20 : Retour arrière simple (4 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 21 : Choisir intelligemment (5 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 22 : AC-3 (5 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

### Question 23 : La contrainte de trop (4 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :

## Bonus — Branch and Bound (+5 pts)

### Question 24 : Branch and Bound contre Held-Karp (+5 pts)

- Résultats (tableau ou figure dans `journal/figures/`) :
- Valeurs de contrôle vérifiées :
- Analyse :
