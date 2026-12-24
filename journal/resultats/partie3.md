# Partie 3 : résultats

Fichier généré par `python -m experiences.partie3` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

## Question 12 : la matrice des coûts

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

## Question 13 : le plus proche voisin

Tournée : 0 → 5 → 8 → 10 → 9 → 6 → 4 → 1 → 2 → 3 → 11 → 7 → 0, coût 238

## Question 14 : Held-Karp

- Optimum : 214, tournée 0 → 11 → 3 → 2 → 1 → 4 → 7 → 6 → 9 → 10 → 8 → 5 → 0
- États dans le dictionnaire : 11264, formule (n − 1) · 2^(n − 2) = 11264
- Temps : 31,4 ms

## Question 15 : descente 2-opt depuis 10 tournées aléatoires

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

## Question 16 : recuit simulé

a. Température initiale : Échange T0 = 178,5, 2-opt T0 = 116

c. Coût moyen sur 10 graines (G à G+9), n_palier = 20 :

| Voisinage | α = 0,8 | α = 0,95 | α = 0,995 |
| --- | --- | --- | --- |
| Échange | 226,4 | 221,9 | 215,2 |
| 2-opt | 219,2 | 214 | 214 |

d. Coût courant au fil des itérations (voisin_2opt, graine G) :

![q16_recuit.png](../figures/q16_recuit.png)

Probabilité d'accepter ΔE = 5 : T = 100 → 0,9512, T = 10 → 0,6065, T = 1 → 0,0067

## Question 17 : algorithme génétique (graine G)

| p_mut | Meilleur coût | Atteint à la génération | Diversité au départ | Diversité à la fin | Diversité moyenne |
| --- | --- | --- | --- | --- | --- |
| 0,01 | 214 | 10 | 60 | 2 | 3,9 |
| 0,1 | 218 | 14 | 60 | 8 | 9,2 |
| 0,3 | 214 | 19 | 60 | 16 | 21,3 |
| 0,8 | 218 | 28 | 60 | 60 | 57,5 |

![q17_genetique.png](../figures/q17_genetique.png)

Rôle de l'élitisme avec p_mut = 0,8 (moyenne sur 10 graines, G à G+9) :

| Élite | Meilleur coût de la dernière génération | Meilleur coût rencontré | Générations où le meilleur coût remonte |
| --- | --- | --- | --- |
| 2 | 219,3 | 219,3 | 0 |
| 0 | 251,4 | 217,3 | 128,3 |

## Question 18 : comparaison finale (10 graines, G à G+9)

Les temps dépendent de la machine ; les écarts sont reproductibles.

### Instance de 12 points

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

### Instance de 30 points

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

### Essai à 60 zones, pour l'analyse (10 lancements par méthode, graines G à G+9)

Matrice 61 × 61 : 1,9 s, à calculer une seule fois.

| Méthode | Coût moyen | Meilleur coût | Pire coût | Temps des 10 lancements (s) |
| --- | --- | --- | --- | --- |
| Plus proche voisin | 414 | 414 | 414 | 0 |
| Descente 2-opt (départ aléatoire) | 346,5 | 331 | 365 | 2,84 |
| Recuit simulé (2-opt, α = 0,995) | 345,7 | 340 | 354 | 1,18 |
| Recuit simulé (2-opt, α = 0,999) | 331,5 | 325 | 338 | 5,38 |
| Algorithme génétique (p_mut = 0,1) | 584,2 | 514 | 729 | 2,6 |
