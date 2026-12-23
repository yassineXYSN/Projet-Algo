"""Partie 3.1 : préparation de la tournée (Questions 12 et 13, entrée de la Question 18).

M est une liste de listes d'entiers : M[i][j] = coût du chemin A* (Manhattan) du point i au point j.
Une tournée est une liste d'indices qui commence par 0, sans 0 final ; son coût inclut le retour au quai.
"""
import random

from slp import config
from slp.recherche_informee import a_star, h_manhattan


def matrice_couts(entrepot, points):
    """Question 12 : renvoie la matrice des coûts len(points) x len(points), M[i][i] = 0."""
    n = len(points)
    M = [[0] * n for _ in range(n)]          # n lignes indépendantes, diagonale déjà à 0
    for i in range(n):
        for j in range(n):
            if i != j:                       # M[i][i] = 0 sans appeler A*
                _, cout, _ = a_star(entrepot, points[i], points[j], h_manhattan)
                M[i][j] = cout               # le coût, pas le nombre de pas
    return M


def cout_tournee(tournee, M):
    """Question 13 : coût de la tournée, retour au quai compris.

    Annexe B2 : cout_tournee([0, 4, 1, 2, 3], M_B2) == 38.
    """
    total = 0
    for i in range(len(tournee) - 1):
        total += M[tournee[i]][tournee[i + 1]]   # du point i au point suivant
    total += M[tournee[-1]][tournee[0]]          # retour au quai
    return total


def plus_proche_voisin(M):
    """Question 13 : tournée gloutonne depuis le quai (à égalité, le plus petit indice).

    Annexe B2 : [0, 4, 1, 2, 3], coût 38.
    """
    n = len(M)
    tournee = [0]
    visites = {0}
    actuel = 0
    while len(tournee) < n:
        meilleur = None
        for j in range(n):                       # indices croissants
            if j not in visites:
                if meilleur is None or M[actuel][j] < M[actuel][meilleur]:  # < strict : à égalité on garde le plus petit indice
                    meilleur = j
        tournee.append(meilleur)
        visites.add(meilleur)
        actuel = meilleur
    return tournee


def instance_30(entrepot):
    """Question 18 : renvoie (points, M30) pour l'instance à 30 points.

    points = les 12 points d'intérêt + 18 cases libres tirées avec random.Random(G).sample
    parmi les cases qui ne sont pas des points d'intérêt, classées ligne par ligne.
    M30 = matrice_couts(entrepot, points).
    """
    libres = [(l, c)
              for l in range(entrepot.P)             # ligne par ligne...
              for c in range(entrepot.Q)             # ...puis colonne par colonne
              if (l, c) not in config.POINTS]
    rng = random.Random(config.graine())             # jamais random.seed()
    points = list(config.POINTS) + rng.sample(libres, 18)
    M30 = matrice_couts(entrepot, points)
    return points, M30