"""Partie 3.2 et bonus : méthodes exactes (Questions 14 et 24)."""
from slp import trace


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


def branch_and_bound(M):
    """Question 24 (bonus) : renvoie (cout_optimal, tournee_optimale, nb_noeuds).

    Élagage si cout_partiel >= meilleur_cout ; meilleur_cout initialisé avec le plus proche voisin.
    Doit trouver le même coût optimal que held_karp (Annexe B2 : 32).
    """
    raise NotImplementedError