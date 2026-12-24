"""Partie 2.1 et 2.2 : coût uniforme, A*, glouton et heuristiques (Questions 8, 9, 10).

Même format de retour que recherche_aveugle :
(chemin, cout, nb_explores). File de priorité avec heapq ; à priorité égale,
on départage par ordre d'insertion.
"""
import heapq
import math
from itertools import count

def _chemin_et_cout(entrepot, parents, arrivee):
    """Remonte les parents depuis l'arrivée ; renvoie (chemin, cout)."""
    chemin = []
    case = arrivee
    while case is not None:
        chemin.append(case)
        case = parents[case]
    chemin.reverse()

    cout = 0
    for case in chemin[1:]:
        cout += entrepot.cout(case)
    return chemin, cout



def h_nulle(case, arrivee):
    """Heuristique toujours nulle."""
    return 0


def h_manhattan(case, arrivee):
    """Heuristique de Manhattan (formule en Annexe A)."""
    ecart_lignes = abs(case[0] - arrivee[0])
    ecart_colonnes = abs(case[1] - arrivee[1])
    return ecart_lignes + ecart_colonnes


def h_euclide(case, arrivee):
    """Heuristique euclidienne (formule en Annexe A)."""
    ecart_lignes = abs(case[0] - arrivee[0])
    ecart_colonnes = abs(case[1] - arrivee[1])
    return math.sqrt(ecart_lignes ** 2 + ecart_colonnes ** 2)


def h_tchebychev(case, arrivee):
    """Heuristique de Tchebychev (formule en Annexe A)."""
    ecart_lignes = abs(case[0] - arrivee[0])
    ecart_colonnes = abs(case[1] - arrivee[1])
    return max(ecart_lignes, ecart_colonnes)


def cout_uniforme(entrepot, depart, arrivee):
    """Question 8 : recherche à coût uniforme (Dijkstra).

    Annexe B1 : de (1, 0) à (1, 4), 6 pas, coût 6 (chemin unique).
    """
    compteur = count()  # départage les égalités par ordre d'insertion
    g = {depart: 0}
    parents = {depart: None}
    frontiere = [(0, next(compteur), depart)]
    fermes = set()
    nb_explores = 0
    while frontiere:
        _, _, case = heapq.heappop(frontiere)
        if case in fermes:
            continue  # entrée périmée : un meilleur chemin a déjà été traité
        fermes.add(case)
        nb_explores += 1
        if case == arrivee:
            chemin, cout = _chemin_et_cout(entrepot, parents, arrivee)
            return chemin, cout, nb_explores
        for voisin in entrepot.voisins(case):
            nouveau_g = g[case] + entrepot.cout(voisin)
            if voisin not in fermes and nouveau_g < g.get(voisin, math.inf):
                g[voisin] = nouveau_g
                parents[voisin] = case
                heapq.heappush(frontiere, (nouveau_g, next(compteur), voisin))
    return [], math.inf, nb_explores


def a_star(entrepot, depart, arrivee, h, w=1):
    """Question 9 : A* avec priorité f = g + w * h(case, arrivee).

    Si une case est retrouvée par un chemin moins coûteux, mettre à jour son g et son parent
    (pas de doublon dans la frontière). Annexe B1 : coût 6 avec h_manhattan et h_nulle.
    """
    frontiere = [depart]        # cases en attente
    g = {depart: 0}             # coût payé depuis le départ
    parents = {depart: None}    # case d'où l'on vient
    nb_explores = 0

    while len(frontiere) > 0:
        # 1. Choisir la case de plus petit f
        meilleure = frontiere[0]
        meilleur_f = g[meilleure] + w * h(meilleure, arrivee)
        for case in frontiere:
            f = g[case] + w * h(case, arrivee)
            if f < meilleur_f:
                meilleure = case
                meilleur_f = f

        # 2. La retirer : elle est explorée
        frontiere.remove(meilleure)
        nb_explores += 1

        # 3. Si c'est l'arrivée, c'est fini
        if meilleure == arrivee:
            chemin, cout = _chemin_et_cout(entrepot, parents, arrivee)
            return chemin, cout, nb_explores

        # 4. Regarder les voisines
        for voisine in entrepot.voisins(meilleure):
            nouveau_g = g[meilleure] + entrepot.cout(voisine)
            if voisine not in g or nouveau_g < g[voisine]:
                g[voisine] = nouveau_g
                parents[voisine] = meilleure
                if voisine not in frontiere:
                    frontiere.append(voisine)

    return [], math.inf, nb_explores    # aucun chemin


def glouton(entrepot, depart, arrivee, h):
    """Question 10 : recherche gloutonne, priorité f = h seule.

    Annexe B1 avec h_manhattan : coût 10.
    """
    frontiere = [depart]        # cases en attente
    parents = {depart: None}    # case d'où l'on vient (et cases déjà vues)
    nb_explores = 0

    while len(frontiere) > 0:
        # 1. Choisir la case de plus petit h
        meilleure = frontiere[0]
        for case in frontiere:
            if h(case, arrivee) < h(meilleure, arrivee):
                meilleure = case

        # 2. La retirer : elle est explorée
        frontiere.remove(meilleure)
        nb_explores += 1

        # 3. Si c'est l'arrivée, c'est fini
        if meilleure == arrivee:
            chemin, cout = _chemin_et_cout(entrepot, parents, arrivee)
            return chemin, cout, nb_explores

        # 4. Ajouter les voisines jamais vues
        for voisine in entrepot.voisins(meilleure):
            if voisine not in parents:
                parents[voisine] = meilleure
                frontiere.append(voisine)

    return [], math.inf, nb_explores    # aucun chemin
