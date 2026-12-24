"""Partie 2.1 : recherche aveugle (Questions 6 et 7).

Toutes les fonctions renvoient (chemin, cout, nb_explores) :
- chemin : liste de cases du départ à l'arrivée incluses ;
- cout : somme des coûts des cases où l'on entre (départ non compté, arrivée comptée) ;
- nb_explores : nombre de cases retirées de la frontière, arrivée comprise.
Pas de chemin : ([], math.inf, nb_explores). Départ = arrivée : ([depart], 0, 1).
N'utiliser que entrepot.voisins(case) et entrepot.cout(case).
"""
import math

from slp.structures import File, Pile


def _resultat(entrepot, parents, arrivee, nb_explores):
    if arrivee not in parents:
        return [], math.inf, nb_explores
    chemin = [arrivee]
    while parents[chemin[-1]] is not None:
        chemin.append(parents[chemin[-1]])
    chemin.reverse()
    cout = sum(entrepot.cout(case) for case in chemin[1:])
    return chemin, cout, nb_explores


def bfs(entrepot, depart, arrivee):
    """Question 6 : parcours en largeur avec la classe File.

    Annexe B1 : de (1, 0) à (1, 4), 4 pas, coût 10.
    """
    file = File()
    file.enfiler(depart)
    parents = {depart: None}  # marqué à l'insertion : chaque case entre une seule fois
    nb_explores = 0
    while not file.est_vide():
        case = file.defiler()
        nb_explores += 1
        if case == arrivee:
            break
        for voisin in entrepot.voisins(case):
            if voisin not in parents:
                parents[voisin] = case
                file.enfiler(voisin)
    return _resultat(entrepot, parents, arrivee, nb_explores)


def dfs(entrepot, depart, arrivee):
    """Question 7 : parcours en profondeur avec la classe Pile."""
    pile = Pile()
    pile.empiler((depart, None))
    parents = {}  # marqué au dépilement : une case peut être empilée plusieurs fois
    nb_explores = 0
    while not pile.est_vide():
        case, parent = pile.depiler()
        if case in parents:
            continue
        parents[case] = parent
        nb_explores += 1
        if case == arrivee:
            break
        for voisin in entrepot.voisins(case):
            if voisin not in parents:
                pile.empiler((voisin, case))
    return _resultat(entrepot, parents, arrivee, nb_explores)
