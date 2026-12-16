"""Partie 2.1 et 2.2 : coût uniforme, A*, glouton et heuristiques (Questions 8, 9, 10).

Responsable : Membre 3. Même format de retour que recherche_aveugle :
(chemin, cout, nb_explores). File de priorité avec heapq ; à priorité égale,
on départage par ordre d'insertion.
"""


def h_nulle(case, arrivee):
    """Heuristique toujours nulle."""
    raise NotImplementedError


def h_manhattan(case, arrivee):
    """Heuristique de Manhattan (formule en Annexe A)."""
    raise NotImplementedError


def h_euclide(case, arrivee):
    """Heuristique euclidienne (formule en Annexe A)."""
    raise NotImplementedError


def h_tchebychev(case, arrivee):
    """Heuristique de Tchebychev (formule en Annexe A)."""
    raise NotImplementedError


def cout_uniforme(entrepot, depart, arrivee):
    """Question 8 : recherche à coût uniforme (Dijkstra).

    Annexe B1 : de (1, 0) à (1, 4), 6 pas, coût 6 (chemin unique).
    """
    raise NotImplementedError


def a_star(entrepot, depart, arrivee, h, w=1):
    """Question 9 : A* avec priorité f = g + w * h(case, arrivee).

    Si une case est retrouvée par un chemin moins coûteux, mettre à jour son g et son parent
    (pas de doublon dans la frontière). Annexe B1 : coût 6 avec h_manhattan et h_nulle.
    """
    raise NotImplementedError


def glouton(entrepot, depart, arrivee, h):
    """Question 10 : recherche gloutonne, priorité f = h seule.

    Annexe B1 avec h_manhattan : coût 10.
    """
    raise NotImplementedError
