"""Partie 3.4 : algorithme génétique (Question 17). Responsable : Membre 6.

Le quai (0) reste toujours en tête : croisement et mutation ne portent que sur les 11 autres zones.
"""


def croisement_ox(parent1, parent2, debut, fin):
    """Croisement ordonné OX (Annexe A) ; renvoie l'enfant (nouvelle liste).

    Le segment parent1[debut..fin] (bornes incluses) est copié à la même place, puis les places
    libres sont remplies de gauche à droite avec les gènes de parent2 dans leur ordre, sans doublon.
    Annexe B4 : parents [1..8] et [8,6,4,2,7,5,3,1], segment 3 à 5 -> [8,2,7,4,5,6,3,1].
    """
    raise NotImplementedError


def selection_tournoi(population, couts, k_tournoi, rng):
    """Tire k_tournoi individus au hasard ; renvoie le meilleur (coût le plus faible)."""
    raise NotImplementedError


def mutation_echange(tournee, p_mut, rng):
    """Avec la probabilité p_mut, échange deux zones ; renvoie une nouvelle tournée valide."""
    raise NotImplementedError


def diversite(population):
    """Nombre de tournées distinctes dans la population."""
    raise NotImplementedError


def algo_genetique(M, taille_pop, n_gen, p_mut, k_tournoi, n_elite, rng):
    """Question 17 : renvoie (meilleure_tournee, historique_meilleur_cout, historique_diversite).

    Sélection par tournoi, croisement OX, mutation par échange, élitisme (n_elite meilleurs conservés).
    """
    raise NotImplementedError
