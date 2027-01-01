# Bonus : résultats

Fichier généré par `python -m experiences.bonus` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

## Question 24 : Branch and Bound contre Held-Karp

Les temps dépendent de la machine ; les coûts, les nœuds et les états sont reproductibles.

### La tournée réelle : les 12 points de l'entrepôt

Départ : plus proche voisin, coût 238.

| Méthode | Coût | Tournée | Taille de la recherche | Temps |
| --- | --- | --- | --- | --- |
| Force brute | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 39 916 800 ordres | 35,7 s |
| Branch and Bound | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 22 004 132 nœuds | 10,2 s |
| Branch and Bound, sans le plus proche voisin | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 22 010 646 nœuds | 10,1 s |
| Branch and Bound, borne plus fine | 214 | 0 → 5 → 8 → 10 → 9 → 6 → 7 → 4 → 1 → 2 → 3 → 11 → 0 | 1 479 128 nœuds | 638,7 ms |
| Held-Karp | 214 | 0 → 11 → 3 → 2 → 1 → 4 → 7 → 6 → 9 → 10 → 8 → 5 → 0 | 11 264 états | 29,7 ms |

### Benchmark : matrices aléatoires symétriques (5 par taille, coûts de 1 à 100)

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

### Les mêmes tailles avec les coûts de l'entrepôt (n premiers points de l'instance de 30)

| n | Coût optimal | B&B : nœuds | B&B : temps | B&B borne fine : nœuds | B&B borne fine : temps | Held-Karp : temps |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | 154 | 11 030 | 6,3 ms | 4 523 | 2,4 ms | 0,601 ms |
| 10 | 190 | 518 835 | 315,1 ms | 107 280 | 61,7 ms | 4 ms |
| 12 | 214 | 22 004 132 | 13,6 s | 1 479 128 | 829,3 ms | 26 ms |
| 14 | 219 | — | > 60 s | 19 582 265 | 10,5 s | 155,5 ms |

![q24_temps.png](../figures/q24_temps.png)
