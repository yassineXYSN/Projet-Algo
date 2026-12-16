"""Partie 3.3 : recherche locale et recuit simulé (Questions 15 et 16).

Responsable : Membre 5. Le quai (0) reste toujours en tête de la tournée.
Aucune fonction ne modifie la tournée reçue : elle renvoie une nouvelle liste.
Attention : M n'est pas forcément symétrique, recalculer le coût complet après une inversion.
"""


def descente_2opt(tournee, M):
    """Question 15 : tant qu'un voisin 2-opt est strictement meilleur, s'y déplacer.

    Renvoie la tournée finale (optimum local).
    Annexe B2 : depuis [0, 1, 2, 3, 4] (coût 33), arrive à un coût de 32.
    """
    raise NotImplementedError


def voisin_echange(tournee, rng):
    """Question 16b : renvoie un voisin obtenu en échangeant deux zones (pas le quai)."""
    raise NotImplementedError


def voisin_2opt(tournee, rng):
    """Question 16b : renvoie un voisin obtenu en inversant un segment (pas le quai)."""
    raise NotImplementedError


def proba_metropolis(delta_e, T):
    """Probabilité d'accepter une dégradation delta_e > 0 à la température T (Annexe A).

    Annexe B3 : (5, 100) -> 0,951 ; (5, 10) -> 0,607 ; (6, 2) -> 0,050 ; (5, 1) -> 0,0067.
    """
    raise NotImplementedError


def calibrer_T0(M, tournee, voisinage, rng, n=1000):
    """Question 16a : T0 tel qu'environ 80 % des mouvements dégradants soient acceptés au départ,
    mesuré sur n voisins tirés depuis la tournée initiale. Renvoie T0.
    """
    raise NotImplementedError


def recuit_simule(M, T0, alpha, n_palier, voisinage, rng, T_fin=0.5):
    """Question 16 : recuit simulé depuis la tournée du plus proche voisin.

    voisinage : voisin_echange ou voisin_2opt (fonction (tournee, rng) -> tournee).
    Refroidissement par palier : n_palier itérations à T constante, puis T = alpha * T ;
    arrêt quand T < T_fin.
    Renvoie (meilleure_tournee, historique_couts) où historique_couts est la liste des coûts courants.
    """
    raise NotImplementedError
