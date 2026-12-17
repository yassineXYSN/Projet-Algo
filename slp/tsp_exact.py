"""Partie 3.2 et bonus : méthodes exactes (Questions 14 et 24).

Responsables : Membre 5 (held_karp), Membre 2 (branch_and_bound, bonus).
"""


def held_karp(M):
    """Question 14 : renvoie (cout_optimal, tournee_optimale).

    Mémoïsation : dictionnaire dont les clés sont (frozenset(visites), dernier).
    Annexe B2 : coût 32, tournée [0, 2, 1, 3, 4] ou son inverse ; 32 états pour n = 5.
    """
    raise NotImplementedError


def branch_and_bound(M):
    """Question 24 (bonus) : renvoie (cout_optimal, tournee_optimale, nb_noeuds).

    Élagage si cout_partiel >= meilleur_cout ; meilleur_cout initialisé avec le plus proche voisin.
    Doit trouver le même coût optimal que held_karp (Annexe B2 : 32).
    """
    raise NotImplementedError
