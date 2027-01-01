# Journal d'expériences — Smart Logistics Planner

**G provisoire = 5332** : un numéro d'inscription manque encore dans `slp/config.py`. Les tableaux, les courbes et les chiffres des Parties 1 à 3, du bonus et de la Version 2 seront refaits quand G sera définitif. La Partie 4 ne dépend pas de G.

- Chaque tableau et chaque courbe vient d'un script de `experiences/`, relancé avec la graine du groupe. Les temps dépendent de la machine ; tout le reste est reproductible.
- Les analyses ont été rédigées avec l'aide d'une IA à partir de nos propres résultats. Le code du bonus et de la Version 2 a été écrit par une IA. Chaque membre relit l'ensemble et doit savoir l'expliquer et le modifier.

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

**Lecture des dessins.** BFS explore dans toutes les directions : 248 des 384 cases sur T1 et 376 sur T2. A\* (Manhattan) se concentre vers l'arrivée sur T1 (74 cases) ; sur T2, il doit quand même en explorer 312. Sur T2, BFS traverse la zone de tri et ses cases de coût 3 (41 pas, coût 49), alors qu'A\* la contourne (47 pas, coût 47).

**Quelle méthode recommander ?** Nous choisissons **A\* avec Manhattan**.

- La limite d'une seconde n'élimine personne : toutes les méthodes répondent en quelques millisecondes sur notre entrepôt. On peut donc exiger l'optimum.
- Parmi les méthodes toujours optimales (coût uniforme et A\*), c'est elle qui explore le moins de cases : 74 sur T1 et 312 sur T2, contre 228 et 371 pour le coût uniforme.
- BFS et DFS ne sont pas optimaux en coût. Le glouton et w = 2 explorent moins, mais se trompent sur T2.
- Si l'entrepôt devenait assez grand pour approcher la seconde, nous passerions à A\* avec w = 2, dont l'erreur est bornée.

**Et avec des déplacements en diagonale, au même coût ?**

- **Manhattan ne serait plus admissible.** De (0, 0) à (1, 1), un seul pas suffirait, pour un coût de 1 dans une allée ordinaire, alors que Manhattan annonce 2. Elle surestime, et A\* pourrait renvoyer un chemin trop cher.
- **Tchebychev resterait admissible.** Un pas, même en diagonale, change la ligne et la colonne d'une unité au plus. Il faut donc au moins max(a, b) pas, et chacun coûte au moins 1.
- Euclide ne serait plus admissible non plus : elle annonce √2 ≈ 1,41 pour ce même pas de coût 1.

## Partie 3 — La grande tournée (30 pts)

### Question 12 : La matrice des coûts (4 pts)

<!-- tableaux partie3 12 -->

| M[i][j] | j = 0 | j = 1 | j = 2 | j = 3 | j = 4 | j = 5 | j = 6 | j = 7 | j = 8 | j = 9 | j = 10 | j = 11 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| i = 0 | 0 | 44 | 37 | 33 | 51 | 29 | 57 | 50 | 37 | 57 | 40 | 40 |
| i = 1 | 46 | 0 | 13 | 23 | 17 | 21 | 23 | 32 | 31 | 33 | 31 | 34 |
| i = 2 | 39 | 13 | 0 | 16 | 20 | 13 | 26 | 32 | 22 | 36 | 22 | 27 |
| i = 3 | 35 | 23 | 16 | 0 | 30 | 12 | 36 | 33 | 23 | 40 | 23 | 13 |
| i = 4 | 53 | 17 | 20 | 30 | 0 | 25 | 8 | 17 | 34 | 18 | 34 | 41 |
| i = 5 | 31 | 21 | 13 | 12 | 25 | 0 | 31 | 21 | 11 | 28 | 11 | 19 |
| i = 6 | 59 | 23 | 26 | 36 | 8 | 31 | 0 | 17 | 40 | 14 | 31 | 47 |
| i = 7 | 50 | 30 | 30 | 31 | 15 | 19 | 15 | 0 | 24 | 21 | 24 | 38 |
| i = 8 | 39 | 31 | 22 | 23 | 34 | 11 | 40 | 26 | 0 | 27 | 10 | 30 |
| i = 9 | 59 | 33 | 36 | 40 | 18 | 28 | 14 | 23 | 27 | 0 | 17 | 47 |
| i = 10 | 42 | 31 | 22 | 23 | 34 | 11 | 31 | 26 | 10 | 17 | 0 | 30 |
| i = 11 | 42 | 34 | 27 | 13 | 41 | 19 | 47 | 40 | 30 | 47 | 30 | 0 |

- Appels à A* : 132
- Couples (i, j), i < j, avec M[i][j] ≠ M[j][i] : 20 sur 66
- Relation M[i][j] − M[j][i] = cout(j) − cout(i) vérifiée partout : oui

Couples concernés : (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 8), (0, 9), (0, 10), (0, 11), (1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (7, 8), (7, 9), (7, 10), (7, 11)

<!-- fin des tableaux -->

**a. Nombre d'appels.** On appelle A\* une fois par couple (i, j) avec i ≠ j, soit 12 × 11 = 132 appels. La diagonale vaut 0 sans calcul.

**b. La matrice n'est pas symétrique :** 20 couples sur 66 sont différents.

*Pourquoi exactement :* prenons un chemin de i à j et parcourons-le à l'envers. Les cases sont les mêmes, mais à l'aller on paie j et pas i, et au retour on paie i et pas j. Si S est la somme des coûts de toutes les cases du chemin, extrémités comprises, l'aller coûte S − cout(i) et le retour S − cout(j). L'écart ne dépend pas du chemin choisi, donc le meilleur chemin aller, pris à l'envers, est aussi le meilleur retour. On obtient :

**M[i][j] − M[j][i] = cout(j) − cout(i)**

Par exemple, M[0][1] = 44 et M[1][0] = 46 : l'écart vaut cout(1) − cout(0) = 1 − 3 = −2.

*Pourquoi 20 :* seuls les points 0 et 7 sont en zone encombrée (coût 3) ; les dix autres coûtent 1. La différence n'est pas nulle quand un seul des deux points est 0 ou 7, soit 2 × 10 = 20 couples. Le couple (0, 7) est symétrique, car les deux points coûtent 3.

*Conséquence :* inverser un segment change le coût de ses arcs. Notre descente 2-opt et notre recuit recalculent donc le coût complet de la tournée après chaque inversion.

### Question 13 : Une première solution, gloutonne (2 pts)

<!-- tableaux partie3 13 -->

Tournée : 0 → 5 → 8 → 10 → 9 → 6 → 4 → 1 → 2 → 3 → 11 → 7 → 0, coût 238

<!-- fin des tableaux -->

La tournée coûte 238, soit 11,2 % de plus que l'optimum de la Question 14 (214). Le glouton choisit toujours l'étape la moins chère sans prévoir la fin : la zone 7 est laissée pour la fin, ce qui coûte 40 pour y aller depuis 11, puis 50 pour rentrer au quai.

### Question 14 : Held-Karp (programmation dynamique) (4 pts)

<!-- tableaux partie3 14 -->

- Optimum : 214, tournée 0 → 11 → 3 → 2 → 1 → 4 → 7 → 6 → 9 → 10 → 8 → 5 → 0
- États dans le dictionnaire : 11264, formule (n − 1) · 2^(n − 2) = 11264
- Temps : 31,4 ms

<!-- fin des tableaux -->

**Nombre d'états.** Un état est un couple (S, j) : les zones déjà visitées et la dernière d'entre elles. Il y a n − 1 choix pour la dernière zone j (toutes sauf le quai). Chacune des n − 2 autres zones est, ou n'est pas, dans S : 2ⁿ⁻² possibilités. On trouve (n − 1) · 2ⁿ⁻² états, soit 11 × 2¹⁰ = 11 264 pour n = 12. C'est exactement la taille de notre dictionnaire, et c'est très peu à côté des 11! = 39 916 800 ordres possibles.

**Pourquoi 60 zones est impossible.** Le nombre d'états fait plus que doubler à chaque zone ajoutée. Avec le quai et 60 zones, n = 61 et il faudrait 60 × 2⁵⁹ ≈ 3,5 × 10¹⁹ états. Même avec un seul octet par état, cela ferait environ 35 milliards de gigaoctets. C'est la mémoire qui bloque en premier, et le temps suit.

### Question 15 : La descente 2-opt (3 pts)

<!-- tableaux partie3 15 -->

| Essai | Coût de départ | Coût final | Optimum atteint ? |
| --- | --- | --- | --- |
| 1 | 371 | 214 | oui |
| 2 | 389 | 220 | non |
| 3 | 333 | 220 | non |
| 4 | 304 | 214 | oui |
| 5 | 344 | 214 | oui |
| 6 | 381 | 220 | non |
| 7 | 366 | 214 | oui |
| 8 | 305 | 220 | non |
| 9 | 333 | 214 | oui |
| 10 | 389 | 214 | oui |

Optimum atteint 6 fois sur 10.

<!-- fin des tableaux -->

**Analyse.** Non, on n'atteint pas toujours l'optimum : 6 départs sur 10 arrivent à 214, les 4 autres s'arrêtent à 220.

Une tournée de 12 points a 55 voisines 2-opt (on choisit les deux bouts du segment parmi 11 positions). La descente s'arrête quand aucune des 55 n'est strictement meilleure. Elle est alors dans un **optimum local** : la meilleure tournée de son voisinage, mais pas forcément la meilleure de toutes. Pour quitter 220 et rejoindre 214, il faudrait faire plusieurs inversions, dont la première n'améliore rien, et la descente la refuse. Le résultat dépend donc du départ. Relancer depuis plusieurs départs et garder le meilleur aide beaucoup : ici, 10 essais suffisent.

### Question 16 : Le recuit simulé (Simulated Annealing) (6 pts)

<!-- tableaux partie3 16 -->

a. Température initiale : Échange T0 = 178,5, 2-opt T0 = 116

c. Coût moyen sur 10 graines (G à G+9), n_palier = 20 :

| Voisinage | α = 0,8 | α = 0,95 | α = 0,995 |
| --- | --- | --- | --- |
| Échange | 226,4 | 221,9 | 215,2 |
| 2-opt | 219,2 | 214 | 214 |

d. Coût courant au fil des itérations (voisin_2opt, graine G) :

![q16_recuit.png](figures/q16_recuit.png)

Probabilité d'accepter ΔE = 5 : T = 100 → 0,9512, T = 10 → 0,6065, T = 1 → 0,0067

<!-- fin des tableaux -->

**a. Température initiale.** T0 = −Δ̄ / ln(0,8), où Δ̄ est la dégradation moyenne des voisins plus mauvais, parmi 1 000 tirés à partir de la tournée du plus proche voisin. On obtient 178,5 pour l'échange et 116 pour le 2-opt. T0 est plus grand pour l'échange, car échanger deux zones remplace en général quatre arcs de la tournée, alors qu'inverser un segment n'en remplace que deux : la dégradation moyenne est plus forte.

**b et c. Lecture du tableau.** Le 2-opt fait mieux que l'échange pour les trois refroidissements. Refroidir plus lentement donne un coût moyen meilleur, ou égal quand l'optimum est déjà atteint. Avec le 2-opt, l'optimum 214 est atteint avec les 10 graines dès α = 0,95 ; avec l'échange, même α = 0,995 n'y arrive pas toujours (moyenne 215,2). La lenteur a un prix : environ 500 itérations pour α = 0,8, 2 100 pour 0,95 et 21 700 pour 0,995.

**d. Lecture des courbes.** Au début, presque tout est accepté : le coût monte et oscille bien au-dessus du départ (238), jusqu'à dépasser 400. Quand T baisse, les hausses sont refusées et le coût descend puis se fige. Avec α = 0,8, il se fige trop tôt, à 220 ; les deux autres courbes finissent à 214.

**Analyse.** Accepter parfois une solution plus mauvaise permet de sortir d'un optimum local, ce que la descente de la Question 15 ne sait pas faire. Pour ΔE = 5, la probabilité e^(−5/T) vaut :

- T = 100 : 0,951, on accepte presque toujours ;
- T = 10 : 0,607, on accepte un peu plus d'une fois sur deux ;
- T = 1 : 0,0067, on refuse presque toujours.

Le recuit explore donc d'abord librement, puis se comporte de plus en plus comme une descente.

### Question 17 : L'algorithme génétique (6 pts)

<!-- tableaux partie3 17 -->

| p_mut | Meilleur coût | Atteint à la génération | Diversité au départ | Diversité à la fin | Diversité moyenne |
| --- | --- | --- | --- | --- | --- |
| 0,01 | 214 | 10 | 60 | 2 | 3,9 |
| 0,1 | 218 | 14 | 60 | 8 | 9,2 |
| 0,3 | 214 | 19 | 60 | 16 | 21,3 |
| 0,8 | 218 | 28 | 60 | 60 | 57,5 |

![q17_genetique.png](figures/q17_genetique.png)

Rôle de l'élitisme avec p_mut = 0,8 (moyenne sur 10 graines, G à G+9) :

| Élite | Meilleur coût de la dernière génération | Meilleur coût rencontré | Générations où le meilleur coût remonte |
| --- | --- | --- | --- |
| 2 | 219,3 | 219,3 | 0 |
| 0 | 251,4 | 217,3 | 128,3 |

<!-- fin des tableaux -->

**Quand la diversité s'effondre.** Avec p_mut = 0,01, on passe de 60 tournées distinctes à une ou deux en une quinzaine de générations. La population n'est plus faite que de copies. Croiser deux parents identiques redonne le même enfant : seule la mutation, très rare ici, peut encore créer du nouveau. L'algorithme est bloqué là où il se trouve, bon ou mauvais : c'est la convergence prématurée.

Avec la graine G, il a eu de la chance : p_mut = 0,01 atteint 214 dès la génération 10. Mais une seule graine ne prouve rien. Sur 10 graines, l'écart moyen est de 3 % à 12 points et de 44 % à 30 points, le plus mauvais des quatre réglages (tableaux de la Question 18).

**Avec p_mut = 0,8.** Presque chaque enfant est modifié au hasard, donc il garde mal ce que ses parents avaient de bon. La diversité reste autour de 58 sur 60. L'algorithme se rapproche d'une recherche aléatoire : il explore beaucoup mais affine peu.

**Rôle de l'élitisme dans ce cas.** Les deux meilleurs passent tels quels à la génération suivante : ils sont la mémoire de l'algorithme. Sans eux, le meilleur coût remonte environ 128 fois en 300 générations, et la dernière population ne vaut que 251,4 en moyenne, contre 219,3 avec élite. Notre fonction garde à part la meilleure tournée rencontrée : le résultat renvoyé n'est donc pas perdu sans élite (217,3 en moyenne). L'élitisme empêche surtout la population de reculer.

### Question 18 : Comparaison finale sur deux instances (5 pts)

<!-- tableaux partie3 18 -->

Les temps dépendent de la machine ; les écarts sont reproductibles.

**Instance de 12 points**

Référence : optimum de Held-Karp, coût 214.

Choix des configurations (écart moyen en % sur les 10 graines) :

| Configuration | Écart moyen (%) |
| --- | --- |
| Échange, α = 0,8 | 5,79 |
| Échange, α = 0,95 | 3,69 |
| Échange, α = 0,995 | 0,56 |
| 2-opt, α = 0,8 | 2,43 |
| 2-opt, α = 0,95 | 0 |
| 2-opt, α = 0,995 | 0 |
| p_mut = 0,01 | 2,99 |
| p_mut = 0,1 | 2,8 |
| p_mut = 0,3 | 2,85 |
| p_mut = 0,8 | 2,48 |

| Méthode | Écart moyen (%) | Meilleur écart (%) | Pire écart (%) | Temps moyen (ms) |
| --- | --- | --- | --- | --- |
| Plus proche voisin | 11,21 | 11,21 | 11,21 | 0,01 |
| Descente 2-opt (départ aléatoire) | 0,65 | 0 | 2,8 | 0,37 |
| Recuit simulé (2-opt, α = 0,95) | 0 | 0 | 0 | 7,12 |
| Algorithme génétique (p_mut = 0,8) | 2,48 | 1,87 | 7,94 | 205,34 |
| Held-Karp | 0 | 0 | 0 | 30,59 |

**Instance de 30 points**

Référence : meilleure tournée connue (toutes méthodes et configurations), coût 257.

Choix des configurations (écart moyen en % sur les 10 graines) :

| Configuration | Écart moyen (%) |
| --- | --- |
| Échange, α = 0,8 | 25,29 |
| Échange, α = 0,95 | 25,02 |
| Échange, α = 0,995 | 15,95 |
| 2-opt, α = 0,8 | 24,75 |
| 2-opt, α = 0,95 | 9,84 |
| 2-opt, α = 0,995 | 1,87 |
| p_mut = 0,01 | 44,28 |
| p_mut = 0,1 | 19,81 |
| p_mut = 0,3 | 24,05 |
| p_mut = 0,8 | 21,83 |

| Méthode | Écart moyen (%) | Meilleur écart (%) | Pire écart (%) | Temps moyen (ms) |
| --- | --- | --- | --- | --- |
| Plus proche voisin | 25,29 | 25,29 | 25,29 | 0,05 |
| Descente 2-opt (départ aléatoire) | 6,3 | 0 | 11,67 | 16,67 |
| Recuit simulé (2-opt, α = 0,995) | 1,87 | 0 | 4,67 | 95,56 |
| Algorithme génétique (p_mut = 0,1) | 19,81 | 4,28 | 33,46 | 177,77 |

**Essai à 60 zones, pour l'analyse (10 lancements par méthode, graines G à G+9)**

Matrice 61 × 61 : 1,9 s, à calculer une seule fois.

| Méthode | Coût moyen | Meilleur coût | Pire coût | Temps des 10 lancements (s) |
| --- | --- | --- | --- | --- |
| Plus proche voisin | 414 | 414 | 414 | 0 |
| Descente 2-opt (départ aléatoire) | 346,5 | 331 | 365 | 2,84 |
| Recuit simulé (2-opt, α = 0,995) | 345,7 | 340 | 354 | 1,18 |
| Recuit simulé (2-opt, α = 0,999) | 331,5 | 325 | 338 | 5,38 |
| Algorithme génétique (p_mut = 0,1) | 584,2 | 514 | 729 | 2,6 |

<!-- fin des tableaux -->

**Quelle méthode pour 60 zones en moins de 10 secondes ?** Nous choisissons le **recuit simulé avec le 2-opt et un refroidissement lent**, lancé plusieurs fois en gardant la meilleure tournée. Nous l'avons essayé avec le quai et 60 zones : 10 lancements avec α = 0,999 prennent un peu plus de 5 secondes, plus environ 2 secondes pour la matrice. Le coût moyen est de 331,5 et le meilleur de 325, contre 346,5 et 331 pour la descente 2-opt. Held-Karp est impossible (Question 14), le plus proche voisin est immédiat mais bien plus cher (414), et l'algorithme génétique, avec les réglages du sujet, est le plus mauvais (584,2 en moyenne). Si le temps manquait, la descente 2-opt relancée depuis plusieurs départs serait un bon second choix.

**Les classements sont-ils les mêmes ?** Oui, l'ordre des quatre méthodes approchées est le même : recuit, descente 2-opt, algorithme génétique, plus proche voisin. Mais les écarts changent beaucoup : l'algorithme génétique passe de 2,48 % à 19,81 %, la descente de 0,65 % à 6,3 %, et le recuit de 0 % à 1,87 %. La meilleure configuration change aussi : à 30 points, il faut refroidir plus lentement (α = 0,995).

**Pourquoi une instance plus grande départage-t-elle mieux ?** Avec 12 points, il y a 11! ≈ 4 × 10⁷ tournées et peu d'optimums locaux : presque toutes les méthodes tombent sur l'optimum ou tout près. Avec 30 points, il y a 29! ≈ 9 × 10³⁰ tournées et beaucoup plus d'optimums locaux où se bloquer. Seules les méthodes qui savent en sortir restent proches de la référence.

**Limite :** à 30 points, la référence (257) est la meilleure tournée connue, pas un optimum prouvé. Les vrais écarts peuvent être un peu plus grands.

## Partie 4 — Le rayonnage (22 pts)

### Question 19 : Modéliser (4 pts)

<!-- tableaux partie4 19 -->

7 variables, 9 emplacements, 26 contraintes binaires (21 « tous différents » et 5 règles de distance).

| Force brute | Affectations à tester |
| --- | --- |
| (a) sans la règle 1 | 9^7 = 4782969 |
| (b) avec la règle 1 seulement | 9! / 2! = 181440 |

<!-- fin des tableaux -->

**Modèle.** Une variable par palette, un domaine de 1 à 9. Les règles sur une seule palette (2, 3, 4, 6 et 7) réduisent directement les domaines. Les règles sur deux palettes (5, 8, 9, 10 et 11) sont des triplets (X, Y, fonction). La règle 1, « tous différents », devient une contrainte par paire de palettes : 7 × 6 / 2 = 21.

**Analyse : la force brute.**

- (a) Sans la règle 1, chaque palette a 9 choix indépendants : 9⁷ = **4 782 969** affectations.
- (b) Avec la règle 1 seulement, la première palette a 9 choix, la deuxième 8, et ainsi de suite : 9 × 8 × 7 × 6 × 5 × 4 × 3 = **181 440** affectations.

### Question 20 : Retour arrière simple (4 pts)

<!-- tableaux partie4 20 -->

| Recherche | Nœuds visités | Retours arrière | Solutions |
| --- | --- | --- | --- |
| Première solution | 9 | 1 | 1 |
| Toutes les solutions | 573 | 46 | 239 |

Première solution : FR = 1, UR = 2, CH = 6, LO = 3, FG = 7, EL = 4, VR = 8 (11 règles vérifiées : oui)

<!-- fin des tableaux -->

**Analyse.** La première solution demande 9 nœuds et un seul retour arrière. Après FR = 1, UR = 2, CH = 6 et LO = 3, on essaie FG = 5. EL est alors bloquée : elle doit être à 2 au plus de UR, donc entre 1 et 4, mais 1, 2 et 3 sont pris et 4 est trop près de FG. On revient en arrière, FG passe à 7 (6 est pris par CH), et la suite aboutit.

Le problème a **239 solutions**. Un test le confirme en essayant les 181 440 rangements sans doublon.

*Ce que nous comptons :* un nœud est un appel récursif. Un retour arrière est compté quand une palette n'a plus aucune valeur compatible.

### Question 21 : Choisir intelligemment (5 pts)

<!-- tableaux partie4 21 -->

| Variante | Nœuds visités | Retours arrière | Temps (ms) | Solutions |
| --- | --- | --- | --- | --- |
| Backtracking simple | 573 | 46 | 3,97 | 239 |
| + MRV et degré | 567 | 46 | 5,03 | 239 |
| + forward checking | 522 | 0 | 3,14 | 239 |
| + MRV, degré et forward checking | 422 | 0 | 3,02 | 239 |
| AC-3 puis MRV, degré et forward checking | 422 | 0 | 4,2 | 239 |

Temps : meilleur de 20 essais, AC-3 compris ; il dépend de la machine.

<!-- fin des tableaux -->

Les cinq variantes trouvent les mêmes 239 solutions, comme le demande la valeur de contrôle.

**Analyse.** La variante la plus efficace est **MRV + degré + forward checking** : 422 nœuds au lieu de 573, soit 26 % de moins, et c'est aussi l'une des plus rapides.

- **Le forward checking** voit les impasses avant d'y entrer. Dès qu'un placement vide le domaine d'une autre palette, la valeur est abandonnée. C'est pourquoi il n'y a plus aucun retour arrière : les échecs sont détectés un niveau plus haut.
- **MRV seul n'apporte presque rien** (567 nœuds). Sans forward checking, les domaines ne changent pas pendant la recherche. MRV suit donc toujours le même ordre, simplement un peu différent de celui du sujet.
- **Les deux ensemble se renforcent :** le forward checking tient les domaines à jour, et MRV s'en sert pour placer d'abord la palette la plus contrainte.
- **AC-3 en plus ne change pas le nombre de nœuds** (422) : les valeurs qu'il retire auraient été retirées par le forward checking. Son temps de calcul s'ajoute sans rien rapporter ici.

Le gain reste modeste parce que le problème est peu contraint : il a beaucoup de solutions, et il faut toutes les parcourir.

### Question 22 : AC-3 (5 pts)

<!-- tableaux partie4 22 -->

| Palette | Avant | Après | Valeurs retirées |
| --- | --- | --- | --- |
| FR | {1, 2, 3} | {1, 2, 3} | 0 |
| UR | {1, 2, 3} | {1, 2, 3} | 0 |
| CH | {5, 6, 7, 8, 9} | {6, 7, 8, 9} | 1 |
| LO | {1, 2, 3, 4} | {1, 2, 3, 4} | 0 |
| FG | {2, 3, 4, 5, 6, 7, 8, 9} | {2, 3, 4, 5, 6, 7, 8, 9} | 0 |
| EL | {1, 2, 3, 4, 5, 6, 7, 8, 9} | {1, 2, 3, 4, 5} | 4 |
| VR | {1, 2, 3, 4, 5, 6, 7, 8, 9} | {1, 2, 3, 4, 5, 6, 7, 8, 9} | 0 |

ac3() renvoie True.

<!-- fin des tableaux -->

**Analyse.** Deux domaines ont rétréci : CH perd 1 valeur et EL en perd 4. Les autres ne changent pas.

- **Pourquoi 5 disparaît de CH :** la règle 5 impose |CH − FR| ≥ 5. Avec CH = 5, il faudrait FR ≤ 0 ou FR ≥ 10. Or FR est dans {1, 2, 3}. La valeur 5 n'a aucun support : elle est retirée.
- **Pourquoi 6, 7, 8 et 9 disparaissent de EL :** la règle 9 impose |EL − UR| ≤ 2. Comme UR vaut au plus 3, EL vaut au plus 5. Les valeurs de 6 à 9 n'ont aucun support dans UR.

### Question 23 : La contrainte de trop (4 pts)

<!-- tableaux partie4 23 -->

a. AC-3 seul renvoie True. Domaines après AC-3 : FR {1, 2}, UR {1, 2}, CH {6, 7, 8, 9}, LO {1, 2, 3, 4}, FG {3, 4, 5, 6, 7, 8, 9}, EL {1, 2}, VR {1, 2, 3, 4, 5, 6, 7, 8, 9}

b. Backtracking :

| Variante | Solutions | Nœuds visités | Retours arrière |
| --- | --- | --- | --- |
| Backtracking simple | 0 | 75 | 49 |
| + MRV et degré | 0 | 5 | 2 |
| + forward checking | 0 | 3 | 2 |
| + MRV, degré et forward checking | 0 | 3 | 2 |
| AC-3 puis MRV, degré et forward checking | 0 | 3 | 2 |

<!-- fin des tableaux -->

**a.** Non. AC-3 renvoie True et aucun domaine n'est vide : il ne détecte pas l'impossibilité.

**b.** Le backtracking conclut qu'il n'y a **aucune solution**, après 75 nœuds en version simple. Avec le forward checking, 3 nœuds suffisent.

**Analyse : arc-cohérent mais sans solution.** AC-3 regarde les palettes deux par deux. FR, UR et EL ont chacune le domaine {1, 2} :

- pour FR et UR : si FR = 1, UR peut valoir 2 ; si FR = 2, UR peut valoir 1 ;
- c'est pareil pour FR et EL, et pour UR et EL.

Chaque valeur a un support dans chaque paire, donc AC-3 ne retire rien. Mais ces supports se contredisent dès qu'on prend les trois palettes ensemble. La cohérence d'arc est une condition nécessaire, pas suffisante.

**Le raisonnement de bon sens** est le principe des tiroirs : 3 palettes doivent aller dans 2 emplacements, un par palette. Deux palettes au moins partageraient le même, ce que la règle 1 interdit. On voit l'impossibilité tout de suite, sans aucune recherche.

## Bonus — Branch and Bound (+5 pts)

### Question 24 : Branch and Bound contre Held-Karp (+5 pts)

Le code est dans `slp/tsp_exact.py` : `force_brute(M)` et `branch_and_bound(M)`. Les mesures viennent de `experiences/bonus.py`.

<!-- tableaux bonus 24 -->

Les temps dépendent de la machine ; les coûts, les nœuds et les états sont reproductibles.

**La tournée réelle : les 12 points de l'entrepôt**

Départ : plus proche voisin, coût 238.

| Méthode | Coût | Tournée | Taille de la recherche | Temps |
| --- | --- | --- | --- | --- |
| Force brute | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 39 916 800 ordres | 35,7 s |
| Branch and Bound | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 22 004 132 nœuds | 10,2 s |
| Branch and Bound, sans le plus proche voisin | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 22 010 646 nœuds | 10,1 s |
| Branch and Bound, borne plus fine | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 1 479 128 nœuds | 638,7 ms |
| Held-Karp | 214 | 0 → 11 → 3 → 2 → 1 → 4 → 7 → 6 → 9 → 10 → 8 → 5 → 0 | 11 264 états | 29,7 ms |

**Benchmark : matrices aléatoires symétriques (5 par taille, coûts de 1 à 100)**

| n | Force brute : ordres | Force brute : temps | B&B : nœuds | B&B : temps | B&B : pire temps | Held-Karp : temps |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 6 | 0,01 ms | 15 | 0,017 ms | 0,032 ms | 0,015 ms |
| 6 | 120 | 0,069 ms | 226 | 0,136 ms | 0,184 ms | 0,091 ms |
| 8 | 5 040 | 3,7 ms | 4 122 | 2,2 ms | 3,1 ms | 0,571 ms |
| 10 | 362 880 | 281,1 ms | 77 735 | 41 ms | 92,1 ms | 4,1 ms |
| 12 | 39 916 800 | non lancée | 442 120 | 221 ms | 485,6 ms | 26 ms |
| 14 | 6 227 020 800 | non lancée | 3 685 971 | 1,8 s | 3,2 s | 170,2 ms |

Branch and Bound et Held-Karp (et la force brute quand elle est lancée) donnent le même coût optimal : oui, partout.

Nœuds visités en moyenne, selon le départ et la borne :

| n | Sans le plus proche voisin | Avec (version du sujet) | Avec, et borne plus fine |
| --- | --- | --- | --- |
| 4 | 15 | 15 | 12 |
| 6 | 239 | 226 | 138 |
| 8 | 4 890 | 4 122 | 1 297 |
| 10 | 84 517 | 77 735 | 19 972 |
| 12 | 499 188 | 442 120 | 91 890 |
| 14 | 4 271 707 | 3 685 971 | 390 117 |

Mémoire de Held-Karp :

| n | États dans le dictionnaire | Formule (n − 1) · 2^(n − 2) | Temps |
| --- | --- | --- | --- |
| 4 | 12 | 12 | 0,015 ms |
| 6 | 80 | 80 | 0,091 ms |
| 8 | 448 | 448 | 0,571 ms |
| 10 | 2 304 | 2 304 | 4,1 ms |
| 12 | 11 264 | 11 264 | 26 ms |
| 14 | 53 248 | 53 248 | 170,2 ms |
| 15 | 114 688 | 114 688 | 518,6 ms |
| 16 | 245 760 | 245 760 | 1,2 s |
| 17 | 524 288 | 524 288 | 3,3 s |
| 18 | 1 114 112 | 1 114 112 | 8,3 s |

**Les mêmes tailles avec les coûts de l'entrepôt (n premiers points de l'instance de 30)**

| n | Coût optimal | B&B : nœuds | B&B : temps | B&B borne fine : nœuds | B&B borne fine : temps | Held-Karp : temps |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | 154 | 11 030 | 6,3 ms | 4 523 | 2,4 ms | 0,601 ms |
| 10 | 190 | 518 835 | 315,1 ms | 107 280 | 61,7 ms | 4 ms |
| 12 | 214 | 22 004 132 | 13,6 s | 1 479 128 | 829,3 ms | 26 ms |
| 14 | 219 | — | > 60 s | 19 582 265 | 10,5 s | 155,5 ms |

![q24_temps.png](figures/q24_temps.png)

<!-- fin des tableaux -->

**a. Branch and Bound.** On construit la tournée point par point, en partant du quai. Avant d'aller plus loin, on regarde le coût déjà payé : s'il atteint ou dépasse le meilleur coût connu, on abandonne la branche. C'est permis parce que tous les coûts sont positifs : ajouter des points ne peut que faire monter le total. Un nœud est une tournée partielle visitée.

**La tournée réelle de la Version 1.** Les trois méthodes trouvent le même optimum, 214. La force brute a bien essayé les 11! = 39 916 800 ordres : rien n'est estimé ici. Branch and Bound visite 22 millions de nœuds et va environ 3,5 fois plus vite. Attention, un nœud n'est pas un ordre complet : sans aucune coupe, l'arbre de toutes les tournées partielles aurait 108 505 112 nœuds. On en évite donc 80 %. Held-Karp n'a besoin que de 11 264 états et répond en quelques centièmes de seconde. Sa tournée est celle des deux autres, parcourue à l'envers. Elle coûte pareil, même si M n'est pas symétrique : sur un circuit fermé, on entre une fois dans chaque point dans les deux sens, donc les écarts cout(j) − cout(i) de la Question 12 s'annulent.

**b. Lecture du benchmark.** Sur les matrices aléatoires, Branch and Bound ne dépasse jamais 60 s jusqu'à n = 14. Mais deux points de plus multiplient son nombre de nœuds par 6 à 19 selon la taille. Sur les coûts de l'entrepôt, il est bien plus lent : environ 10 s pour 12 points, et plus de 60 s pour 14. La raison : dans une matrice aléatoire, un arc de coût 90 fait vite dépasser le meilleur coût ; dans l'entrepôt, les coûts se ressemblent davantage, et il faut presque finir la tournée avant de dépasser.

**c. Mémoire de Held-Karp.** Un état est un couple (S, j) : un ensemble S de points visités, sans le quai, et le dernier point j de S. Il y a n − 1 choix pour j, et chacun des n − 2 autres points est dans S ou non, soit 2ⁿ⁻² choix. On retrouve **(n − 1) · 2ⁿ⁻²**, et le dictionnaire contient exactement ce nombre d'états pour toutes les tailles.

**Qui se heurte à quel mur ?**

- **Branch and Bound : le mur du temps.** Il ne garde en mémoire que la tournée en cours et la meilleure, donc presque rien. Mais dans le pire cas, il visite un nombre de nœuds qui grandit comme (n − 1)!.
- **Held-Karp : le mur de la mémoire.** Son temps grandit comme n² · 2ⁿ, bien moins vite. Mais il garde tous ses états : 1 114 112 pour 18 points. Mesuré à part, cela occupe déjà environ 870 Mo, soit près de 800 octets par état. Chaque point de plus fait un peu plus que doubler ce nombre. À 30 points, il en faudrait 7,8 milliards.
- **La force brute** se heurte au mur du temps encore plus tôt : elle ne coupe rien. À 14 points, il y a 156 fois plus d'ordres qu'à 12. Estimation, non mesurée : environ 2 heures.

**Pourquoi partir d'une bonne solution ?** On coupe une branche quand elle dépasse le meilleur coût connu. Sans solution de départ, ce coût est infini : on ne coupe rien avant d'avoir fini une première tournée, souvent mauvaise. Avec le plus proche voisin, on coupe dès le début. Sur nos matrices aléatoires, cela évite 8 à 16 % des nœuds à partir de n = 8. Sur la tournée réelle, le gain est presque nul (22 004 132 nœuds contre 22 010 646) : Branch and Bound trouve vite une bonne tournée tout seul, et ce qui coûte cher ensuite, c'est de prouver qu'il n'y a pas mieux.

**Une borne plus fine.** Le coût partiel oublie tout ce qui reste à payer. Or il faudra encore quitter le point actuel et chaque point non visité, une fois chacun. On ajoute donc, pour chacun d'eux, le coût de son arc de sortie le moins cher. Cette somme ne dépasse jamais le vrai coût restant : on ne coupe donc jamais l'optimum (c'est la même idée qu'une heuristique admissible pour A\*). Nous l'avons essayée avec `borne_fine=True` : sur la tournée réelle, on passe de 22 millions à 1,5 million de nœuds, soit 15 fois moins. Une borne encore meilleure serait le coût d'un arbre couvrant minimal sur les points restants.

## Version 2 — Autonomie sous incertitude (extension, hors barème)

Dans la Version 1, le robot sait tout avant de partir. Ici, on garde le même entrepôt, les mêmes murs, les mêmes 12 points et le même départ, mais on lui cache le prix des cases et le sol peut le faire glisser. Le code est dans `slp/version2.py`, les mesures dans `experiences/version2.py`.

**Ce que le robot sait :** les murs, les 12 points, sa case et son arrivée. **Ce qu'il ignore :** le prix 1, 2 ou 3 de chaque case. Il le découvre en entrant dans la case, et pour les cases à une distance de Manhattan ≤ R.

**Nos choix, là où l'idée de départ ne disait rien :**

- **Le trajet** va du quai (point 0) au point 6, et le robot le refait 1 000 fois dans le même entrepôt, en gardant ce qu'il a appris.
- **Une glissade** arrive partout, avec la probabilité p : le robot se retrouve dans une autre case voisine accessible, tirée au hasard, et il en paie le prix. Dans une impasse, il n'y a pas d'autre voisine, donc pas de glissade.
- **Valeurs de base :** p = 0,2, R = 1, α = 0,1, ε = 0,1. Les tableaux donnent aussi p = 0.
- **Un trajet est raté** après 1 536 pas (4 par case). On compte alors le coût déjà payé.
- **R et le Q-learning :** l'état est seulement la case, donc R n'en fait pas partie. Voir une case change les notes de départ : une direction jamais essayée qui mène à une case vue commence à −prix au lieu de 0.
- **L'oracle** est A\* avec les vrais prix, qui repart de la case où il a glissé. On le mesure dans les mêmes conditions que les autres : avec des glissades, son coût moyen monte, et le regret se calcule par rapport à ce coût-là.

**Regret** = (coût du robot − coût de l'oracle) ÷ coût de l'oracle.

### A. Ce que coûte l'ignorance

<!-- tableaux version2 A -->

| Robot | Pas | Coût payé | Regret |
| --- | --- | --- | --- |
| Connaît tous les prix (oracle) | 48 | 57 | 0 % |
| Croit que tout coûte 1, sans rien corriger | 44 | 68 | 19,3 % |

Trajet du point 0 au point 6, sans glissade.

<!-- fin des tableaux -->

Sans connaître les prix, le chemin le plus court traverse la zone de tri, où chaque case coûte 3. Il a 4 pas de moins, mais coûte 11 de plus.

### B. Les méthodes comparées

<!-- tableaux version2 B -->

**Sans glissade (p = 0)**

| Méthode | Coût moyen | Pas moyens | Regret | Trajets réussis | Coût du 1er trajet |
| --- | --- | --- | --- | --- | --- |
| Oracle (A*, connaît les prix) | 57 | 48 | 0 % | 100 % | 57 |
| A*, corrige sa carte | 57 | 48 | 0 % | 100 % | 65 |
| A*, oublie tout après chaque trajet | 65 | 44 | 14 % | 100 % | 65 |
| Q-learning, γ = 0,95 | 305,2 | 293,6 | 435,4 % | 99,8 % | 1395,8 |
| Q-learning, γ = 0,95, examen sans hasard | 1541 | 1536 | 2603,5 % | 0 % | — |
| Q-learning, γ = 1 | 78,6 | 66,3 | 37,9 % | 100 % | 1330,6 |
| Q-learning, γ = 1, examen sans hasard | 353,8 | 345,6 | 520,7 % | 80 % | — |
| Marche au hasard | 1892,9 | 1461,6 | 3220,8 % | 14,8 % | 1799,8 |

Coût de référence, oracle sur ses 1000 trajets et 5 graines : 57.

**Avec glissades (p = 0,2)**

| Méthode | Coût moyen | Pas moyens | Regret | Trajets réussis | Coût du 1er trajet |
| --- | --- | --- | --- | --- | --- |
| Oracle (A*, connaît les prix) | 92,6 | 77,2 | 0,9 % | 100 % | 93 |
| A*, corrige sa carte | 92,6 | 77,2 | 0,9 % | 100 % | 103,2 |
| A*, oublie tout après chaque trajet | 105 | 70,9 | 14,3 % | 100 % | 103,2 |
| Q-learning, γ = 0,95 | 806,3 | 788,9 | 777,9 % | 74,8 % | 1603,4 |
| Q-learning, γ = 0,95, examen sans hasard | 1178,4 | 1165,5 | 1183,2 % | 43,8 % | — |
| Q-learning, γ = 1 | 155,2 | 131,1 | 69 % | 100 % | 1596,2 |
| Q-learning, γ = 1, examen sans hasard | 214,2 | 192,3 | 133,2 % | 96,8 % | — |
| Marche au hasard | 1903,6 | 1461,9 | 1972,8 % | 15,8 % | 1823,8 |

Coût de référence, oracle sur ses 1000 trajets et 5 graines : 91,8.

Un trajet est arrêté après 1536 pas (4 par case) : il compte comme raté, avec le coût déjà payé. Son vrai coût serait donc plus grand.

<!-- fin des tableaux -->

**Qui gagne ? A\* qui corrige sa carte, et de loin.** Sans glissade, il paie 65 au premier trajet, puis 57 dès le deuxième, comme l'oracle. Avec p = 0,2, ses 100 derniers trajets coûtent autant que ceux de l'oracle. Le 0,9 % affiché est du hasard : sur les mêmes trajets, l'oracle a exactement le même coût.

Nous attendions l'inverse, que le Q-learning batte A\* privé des vrais prix. Il ne bat même pas l'A\* qui oublie tout entre deux trajets (14 % de regret). La raison est simple : le robot connaît les murs, et A\* s'en sert. Il ne lui manque que les prix, et il suffit de voir une case une fois pour connaître le sien. Le Q-learning, lui, n'utilise pas la carte : il doit redécouvrir à force d'essais que tel couloir mène au point 6.

**La marche au hasard** n'arrive que dans 15 % des cas environ. Le Q-learning apprend donc bien quelque chose, mais lentement.

**L'examen sans hasard** est parfois plus mauvais que l'entraînement. Après 1 000 trajets, quelques notes sont encore fausses et peuvent renvoyer le robot d'une case à l'autre. En apprenant, il corrige la note ou un pas au hasard le sort de la boucle. À l'examen, rien ne l'aide.

### C. Le robot apprend-il ?

<!-- tableaux version2 C -->

![v2_apprentissage.png](figures/v2_apprentissage.png)

Regret moyen sur les 50 épisodes précédents, 5 graines :

| Méthode | p | Épisode 50 | Épisode 200 | Épisode 500 | Épisode 1000 |
| --- | --- | --- | --- | --- | --- |
| Q-learning, γ = 0,95 | 0 | 1599,1 % | 486,4 % | 174,6 % | 432,4 % |
| Q-learning, γ = 1 | 0 | 1559 % | 447,1 % | 164,1 % | 34,6 % |
| A*, corrige sa carte | 0 | 0,3 % | 0 % | 0 % | 0 % |
| Q-learning, γ = 0,95 | 0,2 | 1271,8 % | 605,7 % | 872,7 % | 823,6 % |
| Q-learning, γ = 1 | 0,2 | 1270,1 % | 497,6 % | 189,9 % | 64,2 % |
| A*, corrige sa carte | 0,2 | 0,7 % | 0,1 % | -1,1 % | 0,3 % |

<!-- fin des tableaux -->

Avec γ = 1, oui : le regret baisse tout au long des 1 000 épisodes. Il n'atteint pas zéro. Avec γ = 0,95, il baisse d'abord, puis remonte, vers l'épisode 700 sans glissade et dès l'épisode 200 avec : plus ses notes deviennent précises, plus le robot préfère tourner en rond (explication en F).

Les petits regrets négatifs d'A\* ne veulent pas dire qu'il bat l'oracle. Avec des glissades, la moyenne sur 50 épisodes bouge d'environ 1 % au hasard.

### D. Ce que le robot a compris

<!-- tableaux version2 D -->

Une flèche par case : la direction qui a la meilleure note. p = 0,2, R = 1. Sans flèche : rien ne distingue encore les directions de la case.

| γ | Épisode | Cases avec une flèche | Les flèches mènent du quai au point 6 ? |
| --- | --- | --- | --- |
| 0,95 | 0 | 0 | non |
| 0,95 | 50 | 383 | non |
| 0,95 | 200 | 383 | non |
| 0,95 | 500 | 383 | non |
| 0,95 | 1000 | 383 | non |
| 1 | 0 | 0 | non |
| 1 | 50 | 383 | non |
| 1 | 200 | 383 | non |
| 1 | 500 | 383 | non |
| 1 | 1000 | 383 | oui, coût 57 |

![v2_politique.png](figures/v2_politique.png)

<!-- fin des tableaux -->

C'est l'avantage d'un tableau de notes : on peut dessiner ce que le robot pense dans chaque case. À l'épisode 50, presque toutes les cases ont déjà une flèche, mais elles ne forment pas encore un chemin. À l'épisode 1 000, avec γ = 1, les flèches mènent du quai au point 6 par le chemin de l'oracle, de coût 57. La seule case sans flèche est l'arrivée : le trajet s'y termine, elle n'a donc jamais de note à comparer.

### E. L'effet de chaque réglage

<!-- tableaux version2 E -->

Un seul réglage change à la fois. Les autres gardent leur valeur de base : p (glissade) = 0,2, R (rayon de vue) = 1, α = 0,1, ε = 0,1.

| Réglage | γ = 0,95 : regret | γ = 0,95 : réussite | γ = 1 : regret | γ = 1 : réussite | γ = 1 : épisode de convergence | A*, corrige sa carte : regret |
| --- | --- | --- | --- | --- | --- | --- |
| ε = 0,05 | 894,7 % | 69 % | 61,3 % | 100 % | 825 | 0,9 % |
| ε = 0,1 | 777,9 % | 74,8 % | 69 % | 100 % | 807 | 0,9 % |
| ε = 0,3 | 379,7 % | 97,4 % | 87,3 % | 100 % | 883 | 0,9 % |
| α = 0,05 | 838,1 % | 77 % | 189,9 % | 100 % | 853 | 0,9 % |
| α = 0,1 | 777,9 % | 74,8 % | 69 % | 100 % | 807 | 0,9 % |
| α = 0,3 | 707,9 % | 78,8 % | 26,2 % | 100 % | 393 | 0,9 % |
| p (glissade) = 0 | 435,4 % | 99,8 % | 37,9 % | 100 % | 906 | 0 % |
| p (glissade) = 0,2 | 777,9 % | 74,8 % | 69 % | 100 % | 807 | 0,9 % |
| p (glissade) = 0,4 | 568 % | 6,6 % | 112,4 % | 99,4 % | 831 | -0,4 % |
| R (rayon de vue) = 0 | 777,4 % | 75,8 % | 62,1 % | 100 % | 898 | 0,9 % |
| R (rayon de vue) = 1 | 777,9 % | 74,8 % | 69 % | 100 % | 807 | 0,9 % |
| R (rayon de vue) = 2 | 748,4 % | 77,6 % | 61,7 % | 100 % | 925 | 0,9 % |
| R (rayon de vue) = 3 | 748,4 % | 77,6 % | 61,7 % | 100 % | 925 | 0,9 % |

Convergence : premier épisode à partir duquel le coût moyen sur 50 épisodes reste à moins de 10 % de sa valeur finale. « — » : moins de 95 % des trajets arrivent.

<!-- fin des tableaux -->

Lecture avec γ = 1, car avec γ = 0,95 aucun réglage ne sauve l'apprentissage.

- **α est le réglage qui compte le plus.** Avec 0,3, le regret final tombe à 26 %, et le coût se stabilise vers l'épisode 393. Avec 0,05, le robot n'a pas le temps d'apprendre (190 %).
- **ε est un compromis.** Plus de hasard coûte des pas inutiles à chaque trajet : 87 % de regret avec 0,3, contre 61 % avec 0,05.
- **p rend tout plus dur :** le regret passe de 38 % à 112 %. Le robot reçoit parfois le prix d'une case qu'il n'a pas choisie, et ses notes mettent plus longtemps à être justes.
- **R change peu de chose**, et R = 2 et R = 3 donnent exactement le même résultat. Ce n'est pas une erreur : pour corriger une note, le robot ne lit que les directions de la case suivante, qui mènent à deux pas au plus. Voir plus loin n'apporte rien à cette méthode.
- **L'épisode de convergence** dépasse 800 presque partout : en réalité, 1 000 trajets ne suffisent pas encore (voir G).

Les écarts de quelques points, comme entre R = 0 et R = 1, ne prouvent rien avec 5 graines.

### F. Pourquoi γ = 0,95 ne marche pas ici

<!-- tableaux version2 F -->

| γ | Aller au point 6 | Tourner en rond pour toujours | Le moins cher, vu par le robot |
| --- | --- | --- | --- |
| 0,95 | 24,92 | 24,76 (en s'arrêtant après 5 pas) | tourner en rond |
| 0,99 | 46,52 | 104,95 (en s'arrêtant après 5 pas) | aller au point 6 |
| 1 | 57 | infini | aller au point 6 |

Prix des cases du meilleur chemin, dans l'ordre : 3 3 1 2 1 3 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 2 1 1 2 1 1 1 1 1 1 1 1 1 1

<!-- fin des tableaux -->

Avec γ < 1, un prix payé dans i pas ne compte que pour γⁱ. À 48 pas, 0,95⁴⁸ ≈ 0,085 : la fin du trajet ne compte presque plus. Tourner en rond pour toujours dans une allée coûte alors, vu par le robot, 1 + 0,95 + 0,95² + … = 20, et pas l'infini.

Le calcul montre que ce n'est pas un manque d'entraînement. Aller au point 6 vaut 24,92, et s'arrêter en route pour tourner en rond vaut 24,76. **Même un robot qui aurait tout appris parfaitement n'irait pas au point 6.** C'est ce qu'on voit à l'examen : aucun trajet réussi avec γ = 0,95 sans glissade.

Avec γ = 1, le robot réduit vraiment le coût total, et ne jamais arriver coûte l'infini. C'est permis ici, car chaque trajet a une fin. γ = 0,99 conviendrait aussi.

### G. Et avec plus de trajets ?

<!-- tableaux version2 G -->

Q-learning avec γ = 1, 5 graines. « En apprenant » : les 100 trajets précédents, avec ε = 0,1. « Examen » : 100 trajets sans hasard et sans apprentissage.

| p | Trajets | Coût en apprenant | Regret en apprenant | Coût à l'examen | Regret à l'examen | Examens réussis |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 500 | 159,4 | 179,6 % | 2461,4 | 4218,2 % | 0 % |
| 0 | 1000 | 78,6 | 37,9 % | 353,8 | 520,7 % | 80 % |
| 0 | 2000 | 66,1 | 16 % | 57 | 0 % | 100 % |
| 0 | 3000 | 64,6 | 13,3 % | 57 | 0 % | 100 % |
| 0,2 | 500 | 274 | 198,4 % | 913,5 | 894,7 % | 65,8 % |
| 0,2 | 1000 | 155,2 | 69 % | 214,2 | 133,2 % | 96,8 % |
| 0,2 | 2000 | 109,4 | 19,1 % | 96,9 | 5,6 % | 99,8 % |
| 0,2 | 3000 | 106 | 15,4 % | 98,9 | 7,7 % | 99,6 % |

<!-- fin des tableaux -->

**Sans glissade, le Q-learning trouve le meilleur chemin.** Après 2 000 trajets, les 5 robots réussissent leur examen avec un coût de 57, comme l'oracle. Après 1 000, un robot sur cinq tournait encore en rond.

**Mais en apprenant, son regret ne tombe pas à zéro :** il reste vers 13 %. Ce n'est pas une erreur d'apprentissage, c'est le prix de ε = 0,1 : un pas sur dix est tiré au hasard, pour toujours. Pour descendre plus bas, il faut réduire ε au fil des trajets : essayé à part, avec ε multiplié par 0,995 à chaque trajet, le coût en apprenant atteint 57 après 2 000 trajets.

**Avec des glissades,** il reste 6 à 8 % de regret à l'examen, même après 3 000 trajets. Comme α ne diminue jamais, chaque glissade fait encore bouger les notes.

À retenir : sans glissade, le robot a besoin d'environ 2 000 trajets pour apprendre ce qu'A\* comprend en un seul.

**Limites.** Ce que le robot apprend vaut pour un seul entrepôt et une seule arrivée : si l'un des deux change, le Q-learning recommence à zéro, alors qu'A\* garde sa carte des prix. Le Q-learning deviendrait intéressant si le robot ne connaissait pas non plus les murs, ou si on ne savait pas écrire la règle du jeu. Ici, utiliser la carte vaut mieux.
