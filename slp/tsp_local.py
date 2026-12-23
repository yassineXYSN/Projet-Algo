"""Partie 3.3 : recherche locale et recuit simulé (Questions 15 et 16).

Le quai (0) reste toujours en tête de la tournée.
Aucune fonction ne modifie la tournée reçue : elle renvoie une nouvelle liste.
Attention : M n'est pas forcément symétrique, recalculer le coût complet après une inversion.
"""
import math

from slp import trace
from slp.tsp_base import cout_tournee, plus_proche_voisin


def descente_2opt(tournee, M):
    """Question 15 : tant qu'un voisin 2-opt est strictement meilleur, s'y déplacer.

    Renvoie la tournée finale (optimum local).
    Annexe B2 : depuis [0, 1, 2, 3, 4] (coût 33), arrive à un coût de 32.
    """
    courante = list(tournee)                     # copie : on ne touche pas la tournée reçue
    cout_courant = cout_tournee(courante, M)
    n = len(courante)
    ameliore = True
    while ameliore:
        ameliore = False
        for i in range(1, n - 1):                # i >= 1 : le quai reste en tête
            for k in range(i + 1, n):
                voisin = courante[:i] + courante[i:k + 1][::-1] + courante[k + 1:]
                cout = cout_tournee(voisin, M)   # coût complet (M pas symétrique)
                if cout < cout_courant:          # strictement meilleur
                    courante, cout_courant = voisin, cout
                    ameliore = True
                    break                        # première amélioration : on repart du début
            if ameliore:
                break
    return courante


def voisin_echange(tournee, rng):
    """Question 16b : renvoie un voisin obtenu en échangeant deux zones (pas le quai)."""
    voisin = list(tournee)
    if len(voisin) < 3:
        return voisin
    i, j = rng.sample(range(1, len(voisin)), 2)  # deux positions distinctes, jamais 0
    voisin[i], voisin[j] = voisin[j], voisin[i]
    return voisin


def voisin_2opt(tournee, rng):
    """Question 16b : renvoie un voisin obtenu en inversant un segment (pas le quai)."""
    voisin = list(tournee)
    if len(voisin) < 3:
        return voisin
    i, k = sorted(rng.sample(range(1, len(voisin)), 2))
    voisin[i:k + 1] = voisin[i:k + 1][::-1]
    return voisin


def proba_metropolis(delta_e, T):
    """Probabilité d'accepter une dégradation delta_e > 0 à la température T (Annexe A).

    Annexe B3 : (5, 100) -> 0,951 ; (5, 10) -> 0,607 ; (6, 2) -> 0,050 ; (5, 1) -> 0,0067.
    """
    return math.exp(-delta_e / T)


def calibrer_T0(M, tournee, voisinage, rng, n=1000):
    """Question 16a : T0 tel qu'environ 80 % des mouvements dégradants soient acceptés au départ,
    mesuré sur n voisins tirés depuis la tournée initiale. Renvoie T0.
    """
    cout_depart = cout_tournee(tournee, M)
    degradations = []
    for _ in range(n):
        delta = cout_tournee(voisinage(tournee, rng), M) - cout_depart
        if delta > 0:                            # seulement les mouvements dégradants
            degradations.append(delta)
    if not degradations:
        return 1.0
    moyenne = sum(degradations) / len(degradations)
    return -moyenne / math.log(0.8)              # e^(-moyenne/T0) = 0,8


def recuit_simule(M, T0, alpha, n_palier, voisinage, rng, T_fin=0.5):
    """Question 16 : recuit simulé depuis la tournée du plus proche voisin.

    voisinage : voisin_echange ou voisin_2opt (fonction (tournee, rng) -> tournee).
    Refroidissement par palier : n_palier itérations à T constante, puis T = alpha * T ;
    arrêt quand T < T_fin.
    Renvoie (meilleure_tournee, historique_couts) où historique_couts est la liste des coûts courants.
    """
    courante = plus_proche_voisin(M)
    cout_courant = cout_tournee(courante, M)
    meilleure, meilleur_cout = list(courante), cout_courant
    historique = [cout_courant]
    T = T0
    iteration = 0
    while T >= T_fin:
        for _ in range(n_palier):                # palier : T constante
            voisin = voisinage(courante, rng)
            cout = cout_tournee(voisin, M)
            delta = cout - cout_courant
            accepte = delta <= 0 or rng.random() < proba_metropolis(delta, T)
            if accepte:
                courante, cout_courant = voisin, cout
                if cout_courant < meilleur_cout:
                    meilleure, meilleur_cout = list(courante), cout_courant
            historique.append(cout_courant)
            iteration += 1
            if trace.actif():
                trace.emit("tour", iter=iteration, cost=cout_courant,
                           tournee=list(courante), T=T, accepted=accepte)
        T = alpha * T                            # refroidissement après le palier
        trace.emit("palier", T=T)
    return meilleure, historique