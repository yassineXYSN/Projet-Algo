# Partie 4 : résultats

Fichier généré par `python -m experiences.partie4` : ne pas le modifier à la main, relancer le script.

Cette partie n'utilise pas la graine G : ses résultats ne changeront pas.

## Question 19 : modélisation

7 variables, 9 emplacements, 26 contraintes binaires (21 « tous différents » et 5 règles de distance).

| Force brute | Affectations à tester |
| --- | --- |
| (a) sans la règle 1 | 9^7 = 4782969 |
| (b) avec la règle 1 seulement | 9! / 2! = 181440 |

## Question 20 : retour arrière simple

| Recherche | Nœuds visités | Retours arrière | Solutions |
| --- | --- | --- | --- |
| Première solution | 9 | 1 | 1 |
| Toutes les solutions | 573 | 46 | 239 |

Première solution : FR = 1, UR = 2, CH = 6, LO = 3, FG = 7, EL = 4, VR = 8 (11 règles vérifiées : oui)

## Question 21 : comparaison des variantes (toutes les solutions)

| Variante | Nœuds visités | Retours arrière | Temps (ms) | Solutions |
| --- | --- | --- | --- | --- |
| Backtracking simple | 573 | 46 | 3,97 | 239 |
| + MRV et degré | 567 | 46 | 5,03 | 239 |
| + forward checking | 522 | 0 | 3,14 | 239 |
| + MRV, degré et forward checking | 422 | 0 | 3,02 | 239 |
| AC-3 puis MRV, degré et forward checking | 422 | 0 | 4,2 | 239 |

Temps : meilleur de 20 essais, AC-3 compris ; il dépend de la machine.

## Question 22 : domaines avant et après AC-3, sans aucune affectation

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

## Question 23 : FR, UR et EL sous la caméra

a. AC-3 seul renvoie True. Domaines après AC-3 : FR {1, 2}, UR {1, 2}, CH {6, 7, 8, 9}, LO {1, 2, 3, 4}, FG {3, 4, 5, 6, 7, 8, 9}, EL {1, 2}, VR {1, 2, 3, 4, 5, 6, 7, 8, 9}

b. Backtracking :

| Variante | Solutions | Nœuds visités | Retours arrière |
| --- | --- | --- | --- |
| Backtracking simple | 0 | 75 | 49 |
| + MRV et degré | 0 | 5 | 2 |
| + forward checking | 0 | 3 | 2 |
| + MRV, degré et forward checking | 0 | 3 | 2 |
| AC-3 puis MRV, degré et forward checking | 0 | 3 | 2 |
