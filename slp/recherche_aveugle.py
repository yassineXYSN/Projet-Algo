"""Partie 2.1 : recherche aveugle (Questions 6 et 7).

Responsables : Membre 2 (bfs), Membre 1 (dfs).
Toutes les fonctions renvoient (chemin, cout, nb_explores) :
- chemin : liste de cases du départ à l'arrivée incluses ;
- cout : somme des coûts des cases où l'on entre (départ non compté, arrivée comptée) ;
- nb_explores : nombre de cases retirées de la frontière, arrivée comprise.
Pas de chemin : ([], math.inf, nb_explores). Départ = arrivée : ([depart], 0, 1).
N'utiliser que entrepot.voisins(case) et entrepot.cout(case).
"""


def bfs(entrepot, depart, arrivee):
    """Question 6 (Membre 2) : parcours en largeur avec la classe File.

    Annexe B1 : de (1, 0) à (1, 4), 4 pas, coût 10.
    """
    raise NotImplementedError


def dfs(entrepot, depart, arrivee):
    """Question 7 (Membre 1) : parcours en profondeur avec la classe Pile."""
    raise NotImplementedError
