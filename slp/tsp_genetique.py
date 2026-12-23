"""Partie 3.4 : algorithme génétique (Question 17).

Le quai (0) reste toujours en tête : croisement et mutation ne portent que sur les 11 autres zones.
"""
from slp import trace
from slp.tsp_base import cout_tournee


def croisement_ox(parent1, parent2, debut, fin):
    """Croisement ordonné OX (Annexe A) ; renvoie l'enfant (nouvelle liste).

    Le segment parent1[debut..fin] (bornes incluses) est copié à la même place, puis les places
    libres sont remplies de gauche à droite avec les gènes de parent2 dans leur ordre, sans doublon.
    Annexe B4 : parents [1..8] et [8,6,4,2,7,5,3,1], segment 3 à 5 -> [8,2,7,4,5,6,3,1].
    """
    n = len(parent1)
    enfant = [None] * n
    enfant[debut:fin + 1] = parent1[debut:fin + 1]          # 1) segment copié à la même place
    deja = set(parent1[debut:fin + 1])
    restants = [g for g in parent2 if g not in deja]        # 2) gènes de parent2, dans l'ordre
    k = 0
    for i in range(n):                                       # 3) places libres, de gauche à droite
        if enfant[i] is None:
            enfant[i] = restants[k]
            k += 1
    return enfant


def selection_tournoi(population, couts, k_tournoi, rng):
    """Tire k_tournoi individus au hasard ; renvoie le meilleur (coût le plus faible)."""
    candidats = rng.sample(range(len(population)), k_tournoi)
    gagnant = min(candidats, key=lambda i: couts[i])
    return population[gagnant]


def mutation_echange(tournee, p_mut, rng):
    """Avec la probabilité p_mut, échange deux zones ; renvoie une nouvelle tournée valide."""
    mutant = list(tournee)
    if len(mutant) >= 3 and rng.random() < p_mut:
        i, j = rng.sample(range(1, len(mutant)), 2)          # jamais la position 0 (quai)
        mutant[i], mutant[j] = mutant[j], mutant[i]
    return mutant


def diversite(population):
    """Nombre de tournées distinctes dans la population."""
    return len({tuple(t) for t in population})


def _croiser(parent1, parent2, rng):
    """OX sur les zones seulement (sans le quai), puis on remet 0 en tête."""
    z1, z2 = parent1[1:], parent2[1:]
    if len(z1) < 2:
        return list(parent1)
    debut, fin = sorted(rng.sample(range(len(z1)), 2))
    return [0] + croisement_ox(z1, z2, debut, fin)


def algo_genetique(M, taille_pop, n_gen, p_mut, k_tournoi, n_elite, rng):
    """Question 17 : renvoie (meilleure_tournee, historique_meilleur_cout, historique_diversite).

    Sélection par tournoi, croisement OX, mutation par échange, élitisme (n_elite meilleurs conservés).
    """
    n = len(M)
    zones = list(range(1, n))

    # Population initiale : permutations aléatoires des zones, quai en tête
    population = []
    for _ in range(taille_pop):
        z = zones[:]
        rng.shuffle(z)
        population.append([0] + z)

    hist_meilleur, hist_div = [], []
    meilleure, meilleur_cout = None, None

    for gen in range(n_gen + 1):
        couts = [cout_tournee(t, M) for t in population]
        ordre = sorted(range(taille_pop), key=lambda i: couts[i])   # du meilleur au pire
        if meilleur_cout is None or couts[ordre[0]] < meilleur_cout:
            meilleure, meilleur_cout = list(population[ordre[0]]), couts[ordre[0]]
        hist_meilleur.append(couts[ordre[0]])
        hist_div.append(diversite(population))
        trace.emit("generation", gen=gen, best_cost=couts[ordre[0]],
                   best_tournee=list(population[ordre[0]]), diversity=hist_div[-1])
        if gen == n_gen:
            break                                    # dernière génération évaluée : on s'arrête

        # Élitisme : les n_elite meilleurs passent tels quels
        nouvelle = [list(population[i]) for i in ordre[:n_elite]]
        # Le reste : tournoi -> croisement OX -> mutation
        while len(nouvelle) < taille_pop:
            p1 = selection_tournoi(population, couts, k_tournoi, rng)
            p2 = selection_tournoi(population, couts, k_tournoi, rng)
            enfant = _croiser(p1, p2, rng)
            nouvelle.append(mutation_echange(enfant, p_mut, rng))
        population = nouvelle

    return meilleure, hist_meilleur, hist_div