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

<!-- tableaux partie2 6 -->

Contre-exemples : 41 trajets sur 132 entre points d'intérêt.

| Trajet | BFS : pas | BFS : coût | Optimal : pas | Optimal : coût |
| --- | --- | --- | --- | --- |
| 0 → 6 | 44 | 68 | 48 | 57 |
| 5 → 4 | 22 | 36 | 22 | 25 |
| 6 → 10 | 27 | 41 | 31 | 31 |

<!-- fin des tableaux -->

**a. Pourquoi une File garantit le moins de pas.** La File traite les cases dans l'ordre où elles ont été découvertes : d'abord le départ, puis toutes les cases à 1 pas, puis toutes celles à 2 pas, etc. Une case à d + 1 pas n'est traitée qu'après toutes les cases à d pas. La première fois qu'on atteint une case, c'est donc par un chemin qui a le moins de pas possible. Une Pile fait l'inverse : elle repart de la dernière case découverte et s'enfonce dans un couloir, sans savoir s'il existe un chemin plus court ailleurs.

**b. Ce chemin n'est pas toujours le moins coûteux.** BFS compte les pas et ignore les coûts.

- Sur l'Annexe B1, il va tout droit : 4 pas, coût 10. Le détour par la ligne 0 fait 6 pas mais ne coûte que 6.
- Sur notre entrepôt, pour aller de 0 à 6, BFS fait 44 pas pour un coût de 68. Le meilleur chemin fait 48 pas et ne coûte que 57. BFS entre dans 12 cases encombrées ; l'autre chemin n'entre que dans 3.
- Ce n'est pas un cas rare : BFS est trop cher sur 41 des 132 trajets entre points d'intérêt.

### Question 7 : DFS (2 pts)

<!-- tableaux partie2 7 -->

| Plan | Trajet | BFS : pas | DFS : pas |
| --- | --- | --- | --- |
| labyrinthe parfait (k = 0) | T1 | 97 | 97 |
| labyrinthe parfait (k = 0) | T2 | 63 | 63 |
| notre entrepôt (k > 0) | T1 | 37 | 69 |
| notre entrepôt (k > 0) | T2 | 41 | 135 |

<!-- fin des tableaux -->

**Analyse.** Dans le labyrinthe parfait, les deux méthodes trouvent exactement le même chemin, car il n'en existe qu'un. Dans l'entrepôt, BFS garde le chemin le plus court en pas, alors que DFS prend le premier chemin qui aboutit : 69 pas au lieu de 37 sur T1, et 135 au lieu de 41 sur T2.

Sur T2, DFS fait même pire que dans le labyrinthe parfait (135 pas contre 63), alors que des raccourcis ont été ajoutés. Les nouveaux passages lui offrent aussi de nouvelles façons de s'éloigner. DFS ne garantit donc rien sur la longueur ; il garantit seulement de trouver un chemin s'il en existe un.

### Question 8 : Coût uniforme (Dijkstra) (3 pts)

<!-- tableaux partie2 8 -->

| Méthode | Trajets au coût minimal | Trajets trop chers | Pire surcoût |
| --- | --- | --- | --- |
| BFS | 91 | 41 | 11 |
| Coût uniforme | 132 | 0 | 0 |

<!-- fin des tableaux -->

**Analyse : pourquoi il trouve toujours le coût minimal.** La file de priorité donne toujours la case dont le coût depuis le départ, g, est le plus petit. Quand une case est retirée, tout autre chemin vers elle devrait passer par une case encore en attente, dont le coût est déjà au moins aussi grand. Comme chaque pas coûte au moins 1, ce chemin ne peut que coûter plus cher. Le premier retrait est donc définitif et optimal, y compris pour l'arrivée.

On le vérifie sur les 132 trajets : le coût uniforme atteint le coût minimal 132 fois, contre 91 fois pour BFS, qui dépense jusqu'à 11 de trop. Le coût minimal de référence est celui d'A* avec h nulle. Les tests vérifient aussi l'Annexe B1 : 6 pas, coût 6.

### Question 9 : A* et le duel des heuristiques (7 pts)

<!-- tableaux partie2 9 -->

| Heuristique | T1 coût | T1 explorées | T2 coût | T2 explorées | Explorées en moyenne (132 trajets) |
| --- | --- | --- | --- | --- | --- |
| h_nulle | 44 | 228 | 47 | 371 | 214,7 |
| h_tchebychev | 44 | 102 | 47 | 342 | 140,1 |
| h_euclide | 44 | 87 | 47 | 333 | 129,7 |
| h_manhattan | 44 | 74 | 47 | 312 | 113,5 |

<!-- fin des tableaux -->

**a et b.** `a_star` et les quatre heuristiques sont dans `slp/recherche_informee.py`. Si une case en attente est retrouvée par un chemin moins cher, son g et son parent sont mis à jour, sans créer de doublon.

**c. h_manhattan est admissible.** Il faut montrer que h(n) ne dépasse jamais le vrai coût restant.

1. Un pas change soit la ligne, soit la colonne, d'une seule unité. Il réduit donc la distance de Manhattan de 1 au maximum. Il faut au moins h = |l − l\*| + |c − c\*| pas pour atteindre l'arrivée, et les murs ne peuvent qu'en ajouter.
2. Chaque pas coûte au moins 1, puisque les coûts valent 1, 2 ou 3.
3. Le coût restant est donc au moins h × 1 = h. L'heuristique ne surestime jamais : elle est admissible.

**d. h_euclide et h_tchebychev le sont aussi.** Posons a = |l − l\*| et b = |c − c\*|. On a max(a, b) ≤ √(a² + b²) ≤ a + b :

- à gauche, car a² + b² est plus grand que a² et que b² ;
- à droite, car (a + b)² = a² + b² + 2ab ≥ a² + b².

Les deux restent sous Manhattan, qui est elle-même sous le vrai coût : elles sont admissibles. De la moins à la plus informée, on obtient : **h_nulle ≤ h_tchebychev ≤ h_euclide ≤ h_manhattan**.

Avec h_nulle, f = g : A\* devient exactement le coût uniforme. Dans la Question 11, les deux lignes sont identiques (mêmes pas, même coût, mêmes cases explorées).

**e. Vérification.** Plus l'heuristique est informée, moins A\* explore de cases : en moyenne 214,7, puis 140,1, puis 129,7, puis 113,5 sur les 132 trajets. L'ordre est le même sur T1 (228, 102, 87, 74) et sur T2 (371, 342, 333, 312). Sur T2 le gain est faible : les murs obligent à de longs détours, que l'heuristique ne voit pas.

*Pourquoi moins de cases :* A\* développe les cases dont f = g + h est inférieur au coût optimal C\* (et quelques-unes à égalité). Quand h augmente, f augmente, et moins de cases restent sous C\*.

*Pourquoi le coût ne change pas :* tant que l'arrivée n'est pas retirée, il reste en attente une case du chemin optimal, atteinte au meilleur coût g, avec f = g + h ≤ C\* puisque h ne surestime pas. Une arrivée atteinte par un chemin trop cher aurait f = g > C\* : elle passerait après cette case. A\* ne peut donc renvoyer que le coût optimal (44 sur T1 et 47 sur T2 pour les quatre heuristiques).

### Question 10 : Aller plus vite, au prix de l'optimalité (3 pts)

<!-- tableaux partie2 10 -->

| Méthode | T1 | T2 | Pire rapport (132 trajets) | Borne théorique |
| --- | --- | --- | --- | --- |
| Glouton (Manhattan) | 1 | 1,26 | 2,48 | aucune garantie |
| A* pondéré (Manhattan, w = 2) | 1 | 1,04 | 1,33 | ≤ 2 |

<!-- fin des tableaux -->

**Analyse.**

- **Le glouton ne garantit rien.** Il suit h seule et oublie ce qu'il a déjà dépensé. Il trouve l'optimum sur T1, mais coûte 26 % de trop sur T2 (59 contre 47), et jusqu'à 2,48 fois l'optimum sur les 132 trajets.
- **A\* avec w = 2 ne garantit plus l'optimum, mais il garantit une borne :** le coût reste ≤ 2 × C\*. Quand l'arrivée est retirée, son f = g est inférieur ou égal à celui de toute case en attente. Or une case du chemin optimal, atteinte au meilleur coût g, attend avec f = g + 2h ≤ 2(g + h) ≤ 2C\*.
- **La borne est vérifiée :** le rapport vaut 1 sur T1, 1,04 sur T2 (49 contre 47) et 1,33 dans le pire des 132 trajets, donc bien moins que 2.
- **Le gain :** sur T2, w = 2 explore 85 cases au lieu de 312, pour 4 % de coût en plus.

**Quand accepter ce compromis ?** Quand répondre vite compte plus que quelques pas de trop : un très grand entrepôt, beaucoup de robots à guider en même temps, ou un trajet à recalculer souvent parce qu'une allée vient d'être bloquée. On le refuserait si chaque unité de coût compte, par exemple pour un robot presque déchargé ou un trajet répété des centaines de fois par jour.

### Question 11 : Comparaison des méthodes (6 pts)

<!-- tableaux partie2 11 -->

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

![q11_bfs_T1.png](figures/q11_bfs_T1.png)

![q11_bfs_T2.png](figures/q11_bfs_T2.png)

![q11_a_star_T1.png](figures/q11_a_star_T1.png)

![q11_a_star_T2.png](figures/q11_a_star_T2.png)

<!-- fin des tableaux -->

**Lecture des dessins.** BFS explore presque tout l'entrepôt, dans toutes les directions (248 cases sur T1, 376 sur T2). A\* (Manhattan) se concentre vers l'arrivée sur T1 (74 cases) ; sur T2, il doit quand même en explorer 312. Sur T2, BFS traverse la zone de tri et ses cases de coût 3 (41 pas, coût 49), alors qu'A\* la contourne (47 pas, coût 47).

**Quelle méthode recommander ?** Nous choisissons **A\* avec Manhattan**.

- La limite d'une seconde n'élimine personne : toutes les méthodes répondent en quelques millisecondes sur notre entrepôt. On peut donc exiger l'optimum.
- Parmi les méthodes toujours optimales (coût uniforme et A\*), c'est elle qui explore le moins de cases.
- BFS et DFS ne sont pas optimaux en coût. Le glouton et w = 2 explorent moins, mais se trompent sur T2.
- Si l'entrepôt devenait assez grand pour approcher la seconde, nous passerions à A\* avec w = 2, dont l'erreur est bornée.

**Et avec des déplacements en diagonale, au même coût ?**

- **Manhattan ne serait plus admissible.** De (0, 0) à (1, 1), un seul pas suffirait, pour un coût de 1 dans une allée ordinaire, alors que Manhattan annonce 2. Elle surestime, et A\* pourrait renvoyer un chemin trop cher.
- **Tchebychev resterait admissible.** Un pas, même en diagonale, change la ligne et la colonne d'une unité au plus. Il faut donc au moins max(a, b) pas, et chacun coûte au moins 1.
- Euclide ne serait plus admissible non plus : elle annonce √2 ≈ 1,41 pour ce même pas de coût 1.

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
