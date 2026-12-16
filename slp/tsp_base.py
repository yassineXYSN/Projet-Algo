"""Partie 3.1 : préparation de la tournée (Questions 12 et 13, entrée de la Question 18).

Responsable : Membre 4.
M est une liste de listes d'entiers : M[i][j] = coût du chemin A* (Manhattan) du point i au point j.
Une tournée est une liste d'indices qui commence par 0, sans 0 final ; son coût inclut le retour au quai.
"""


def matrice_couts(entrepot, points):
    """Question 12 : renvoie la matrice des coûts len(points) x len(points), M[i][i] = 0."""
    raise NotImplementedError


def cout_tournee(tournee, M):
    """Question 13 : coût de la tournée, retour au quai compris.

    Annexe B2 : cout_tournee([0, 4, 1, 2, 3], M_B2) == 38.
    """
    raise NotImplementedError


def plus_proche_voisin(M):
    """Question 13 : tournée gloutonne depuis le quai (à égalité, le plus petit indice).

    Annexe B2 : [0, 4, 1, 2, 3], coût 38.
    """
    raise NotImplementedError


def instance_30(entrepot):
    """Question 18 : renvoie (points, M30) pour l'instance à 30 points.

    points = les 12 points d'intérêt + 18 cases libres tirées avec random.Random(G).sample
    parmi les cases qui ne sont pas des points d'intérêt, classées ligne par ligne.
    M30 = matrice_couts(entrepot, points).
    """
    raise NotImplementedError
