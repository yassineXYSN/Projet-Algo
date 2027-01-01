"""Partie 3.2 et bonus : méthodes exactes (Questions 14 et 24)."""
import math
import time
from itertools import permutations

from slp import trace
from slp.tsp_base import cout_tournee, plus_proche_voisin


def held_karp(M):
    """Question 14 : renvoie (cout_optimal, tournee_optimale).

    Mémoïsation : dictionnaire dont les clés sont (frozenset(visites), dernier).
    Annexe B2 : coût 32, tournée [0, 2, 1, 3, 4] ou son inverse ; 32 états pour n = 5.
    Après l'appel, held_karp.nb_etats contient le nombre d'états du dictionnaire.
    """
    n = len(M)
    if n == 1:
        held_karp.nb_etats = 0
        return 0, [0]

    # C[(S, j)] = (coût minimal pour partir de 0, visiter exactement S, finir en j ; prédécesseur)
    C = {}

    # Cas de base : S = {j}, on va directement du quai à j
    for j in range(1, n):
        C[(frozenset([j]), j)] = (M[0][j], 0)

    # Ensembles de taille 2, 3, ..., n-1 construits à partir de ceux de taille - 1
    for taille in range(2, n):
        precedents = [S for (S, _) in C if len(S) == taille - 1]
        for S_moins in set(precedents):
            for j in range(1, n):
                if j in S_moins:
                    continue
                S = S_moins | {j}
                if (S, j) in C:
                    continue
                # C(S, j) = min sur i dans S\{j} de C(S\{j}, i) + M[i][j]
                meilleur, pred = None, None
                for i in S_moins:
                    cout = C[(S_moins, i)][0] + M[i][j]
                    if meilleur is None or cout < meilleur:
                        meilleur, pred = cout, i
                C[(S, j)] = (meilleur, pred)

    held_karp.nb_etats = len(C)
    trace.emit("hk_states", count=len(C))

    # Fermeture : revenir au quai depuis le dernier point j
    tous = frozenset(range(1, n))
    cout_optimal, dernier = None, None
    for j in range(1, n):
        cout = C[(tous, j)][0] + M[j][0]
        if cout_optimal is None or cout < cout_optimal:
            cout_optimal, dernier = cout, j

    # Reconstruction de la tournée en remontant les prédécesseurs
    tournee_inverse = []
    S, j = tous, dernier
    while j != 0:
        tournee_inverse.append(j)
        _, pred = C[(S, j)]
        S, j = S - {j}, pred
    tournee = [0] + tournee_inverse[::-1]
    return cout_optimal, tournee


held_karp.nb_etats = 0


def force_brute(M):
    """Question 24 (bonus) : essaie tous les ordres de visite, sans rien couper.

    Renvoie (cout_optimal, tournee_optimale, nb_ordres), avec nb_ordres = (n - 1)!.
    Annexe B2 : coût 32, 24 ordres.
    """
    meilleur_cout, meilleure_tournee = math.inf, None
    nb_ordres = 0
    for ordre in permutations(range(1, len(M))):     # le quai reste en tête
        nb_ordres += 1
        tournee = [0] + list(ordre)
        cout = cout_tournee(tournee, M)
        if cout < meilleur_cout:
            meilleur_cout, meilleure_tournee = cout, tournee
    return meilleur_cout, meilleure_tournee, nb_ordres


def branch_and_bound(M, initialiser=True, borne_fine=False, limite_s=None):
    """Question 24 (bonus) : renvoie (cout_optimal, tournee_optimale, nb_noeuds).

    Élagage si cout_partiel >= meilleur_cout ; meilleur_cout initialisé avec le plus proche voisin.
    Doit trouver le même coût optimal que held_karp (Annexe B2 : 32).
    Un nœud est une tournée partielle visitée, c'est-à-dire un appel de explorer.
    Options, pour l'analyse :
    - initialiser=False : partir d'un meilleur coût infini au lieu du plus proche voisin ;
    - borne_fine=True : ajouter au coût partiel le minimum qu'il reste forcément à payer ;
    - limite_s : lever TimeoutError au-delà de ce nombre de secondes.
    """
    n = len(M)
    meilleur_cout, meilleure_tournee = math.inf, None
    if initialiser:
        meilleure_tournee = plus_proche_voisin(M)
        meilleur_cout = cout_tournee(meilleure_tournee, M)

    # Arc le moins cher qui part de chaque point : il faudra bien quitter chaque point une fois
    sortie_min = [min([M[i][j] for j in range(n) if j != i], default=0) for i in range(n)]
    nb_noeuds = 0
    debut = time.perf_counter()
    tournee = [0]                                    # tournée partielle, modifiée puis remise en état
    visites = {0}

    def explorer(cout_partiel, reste_min):
        nonlocal meilleur_cout, meilleure_tournee, nb_noeuds
        nb_noeuds += 1
        if limite_s is not None and time.perf_counter() - debut > limite_s:
            raise TimeoutError(f"plus de {limite_s} s")

        # 1. Élagage : cette branche ne peut plus battre la meilleure tournée connue
        borne = cout_partiel + reste_min if borne_fine else cout_partiel
        if borne >= meilleur_cout:
            return

        # 2. Tournée complète : on ajoute le retour au quai
        actuel = tournee[-1]
        if len(tournee) == n:
            cout = cout_partiel + M[actuel][0]
            if cout < meilleur_cout:
                meilleur_cout, meilleure_tournee = cout, list(tournee)
            return

        # 3. Sinon, on essaie chaque zone non visitée, puis on revient en arrière
        for j in range(1, n):
            if j not in visites:
                tournee.append(j)
                visites.add(j)
                explorer(cout_partiel + M[actuel][j], reste_min - sortie_min[actuel])
                visites.remove(j)
                tournee.pop()

    explorer(0, sum(sortie_min))
    return meilleur_cout, meilleure_tournee, nb_noeuds
