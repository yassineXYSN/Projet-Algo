# Version 2 : résultats

Fichier généré par `python -m experiences.version2` : ne pas le modifier à la main, relancer le script.

G = 5332, k = 40

**G provisoire** : il manque NUM_RAYEN dans `slp/config.py`. Relancer le script quand G sera définitif.

Tous ces chiffres sont reproductibles : ils ne dépendent que de G.

## Question A : ce que coûte l'ignorance

| Robot | Pas | Coût payé | Regret |
| --- | --- | --- | --- |
| Connaît tous les prix (oracle) | 48 | 57 | 0 % |
| Croit que tout coûte 1, sans rien corriger | 44 | 68 | 19,3 % |

Trajet du point 0 au point 6, sans glissade.

## Question B : les méthodes, sur les 100 derniers trajets de 1000

### Sans glissade (p = 0)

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

### Avec glissades (p = 0,2)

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

## Question C : le robot apprend-il ?

![v2_apprentissage.png](../figures/v2_apprentissage.png)

Regret moyen sur les 50 épisodes précédents, 5 graines :

| Méthode | p | Épisode 50 | Épisode 200 | Épisode 500 | Épisode 1000 |
| --- | --- | --- | --- | --- | --- |
| Q-learning, γ = 0,95 | 0 | 1599,1 % | 486,4 % | 174,6 % | 432,4 % |
| Q-learning, γ = 1 | 0 | 1559 % | 447,1 % | 164,1 % | 34,6 % |
| A*, corrige sa carte | 0 | 0,3 % | 0 % | 0 % | 0 % |
| Q-learning, γ = 0,95 | 0,2 | 1271,8 % | 605,7 % | 872,7 % | 823,6 % |
| Q-learning, γ = 1 | 0,2 | 1270,1 % | 497,6 % | 189,9 % | 64,2 % |
| A*, corrige sa carte | 0,2 | 0,7 % | 0,1 % | -1,1 % | 0,3 % |

## Question D : ce que le robot a compris (graine G)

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

![v2_politique.png](../figures/v2_politique.png)

## Question E : l'effet de chaque réglage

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

## Question F : pourquoi γ = 0,95 ne marche pas ici

| γ | Aller au point 6 | Tourner en rond pour toujours | Le moins cher, vu par le robot |
| --- | --- | --- | --- |
| 0,95 | 24,92 | 24,76 (en s'arrêtant après 5 pas) | tourner en rond |
| 0,99 | 46,52 | 104,95 (en s'arrêtant après 5 pas) | aller au point 6 |
| 1 | 57 | infini | aller au point 6 |

Prix des cases du meilleur chemin, dans l'ordre : 3 3 1 2 1 3 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 2 1 1 2 1 1 1 1 1 1 1 1 1 1

## Question G : et avec 3000 trajets ?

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
