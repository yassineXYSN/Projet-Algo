"""Partie 3 : enregistre les tournées pour le visualiseur 3D (outil hors barème).

Les réglages et les graines sont ceux d'experiences/partie3.py, donc ceux du journal. Chaque
configuration est lancée avec les 10 graines G à G+9 (comme la Question 18) ; l'application rejoue
le lancement de la graine G.
"""

import random
import time
from unittest import mock

from experiences import partie3
from slp import config, recherche_informee, trace, tsp_base, tsp_exact, tsp_local


def chronometrer(f, essais=3):
    """(résultat, meilleur temps en ms), mesuré sans espion. Pas de nouvel essai au-delà d'une seconde."""
    meilleur, total = float("inf"), 0
    for _ in range(essais):
        debut = time.perf_counter()
        resultat = f()
        duree = time.perf_counter() - debut
        meilleur, total = min(meilleur, duree), total + duree
        if total > 1:
            break
    return resultat, round(meilleur * 1000, 3)


class Distances:
    """Matrice des coûts et chemins entre points.

    Normalement matrice_couts et a_star de l'équipe. Tant que a_star est vide, on suit les
    couloirs creusés par generer_dfs (l'unique chemin du labyrinthe parfait, sans raccourci) :
    chemins valides mais PAS les plus courts, donc marqués "provisional".
    """

    def __init__(self, monde, labyrinthe, points=None):
        self.monde, self.points = monde, points or config.POINTS
        n = range(len(self.points))
        try:
            self.M = tsp_base.matrice_couts(monde, self.points)
            self.provisoire = False
        except NotImplementedError:
            if labyrinthe is None:
                raise
            self.provisoire = True
            self.parent, pile = {}, []
            for x in labyrinthe["steps"]:
                if x:
                    self.parent[tuple(x)] = pile[-1] if pile else None
                    pile.append(tuple(x))
                else:
                    pile.pop()
            self.M = [[self._cout(self.chemin(i, j)) for j in n] for i in n]

    def _cout(self, chemin):
        return sum(self.monde.cout(case) for case in chemin[1:])

    def _racine(self, case):
        lignee = []
        while case is not None:
            lignee.append(case)
            case = self.parent[case]
        return lignee

    def chemin(self, i, j):
        a, b = self.points[i], self.points[j]
        if not self.provisoire:
            return recherche_informee.a_star(self.monde, a, b, recherche_informee.h_manhattan)[0]
        aller, retour = self._racine(a), self._racine(b)
        while len(aller) > 1 and len(retour) > 1 and aller[-2] == retour[-2]:
            aller.pop()
            retour.pop()
        return aller + retour[-2::-1]


# ----- Une configuration : lancer(graine) -> tournée, ses images et son compteur ----


def _sans_images(f, **infos):
    return lambda M, graine: ({"tour": f(M, graine), **infos}, [])


def _nn(M, graine):
    return tsp_base.plus_proche_voisin(M)


def _deux_opt(M, graine):
    """Question 15 et 18 : descente depuis la tournée aléatoire de la graine."""
    return tsp_local.descente_2opt(partie3.tournee_aleatoire(len(M), random.Random(graine)), M)


def _images_deux_opt(M, graine):
    essais = []

    def espion(tournee, matrice):
        cout = tsp_base.cout_tournee(tournee, matrice)
        if not essais or cout < essais[-1][1]:
            essais.append((list(tournee), cout))
        return cout

    with mock.patch.object(tsp_local, "cout_tournee", espion):
        tournee = _deux_opt(M, graine)
    return {"tour": tournee}, [{"tour": t, "cost": c} for t, c in essais]


def _recuit(voisinage, alpha, T0):
    def lancer(M, graine):
        return partie3.lancer_recuit(M, T0, alpha, voisinage, graine)

    def images(M, graine):
        with trace.enregistrer() as evenements:
            tournee, historique = lancer(M, graine)
        # une image par palier de température : la tournée courante à la fin du palier
        essais, dernier = [], None
        for ev in evenements:
            if ev["ev"] == "tour":
                dernier = {"tour": ev["tournee"], "cost": ev["cost"], "value": round(ev["T"], 2)}
            elif ev["ev"] == "palier":
                essais.append(dernier)
        return {"tour": tournee, "count": len(historique) - 1, "countLabel": "Iterations"}, essais

    return (lambda M, graine: lancer(M, graine)[0]), images


def _genetique(p_mut):
    def lancer(M, graine):
        return partie3.lancer_genetique(M, p_mut, graine)

    def images(M, graine):
        with trace.enregistrer() as evenements:
            tournee, historique, _ = lancer(M, graine)
        essais = [{"tour": ev["best_tournee"], "cost": ev["best_cost"], "value": ev["diversity"]}
                  for ev in evenements if ev["ev"] == "generation"]
        return {"tour": tournee, "count": len(historique) - 1, "countLabel": "Generations"}, essais

    return (lambda M, graine: lancer(M, graine)[0]), images


def _nombre(x):
    return f"{x:g}"


def configurations(M):
    """{méthode: {clé: (lancer, images)}} : les configurations du tableau de la Question 18."""
    recuit = {}
    for (nom, voisinage), cle in zip(partie3.VOISINAGES, ("swap", "2opt"), strict=True):
        T0 = partie3.temperature_initiale(M, voisinage)
        for alpha in partie3.ALPHAS:
            recuit[f"{cle}|{_nombre(alpha)}"] = _recuit(voisinage, alpha, T0)
    return {
        "nearest": {"": (_nn, _sans_images(_nn))},
        "two_opt": {"": (_deux_opt, _images_deux_opt)},
        "annealing": recuit,
        "genetic": {_nombre(p): _genetique(p) for p in partie3.TAUX_MUTATION},
    }


PICKERS = {
    "annealing": [{"label": "Neighbourhood", "options": [["swap", "Swap"], ["2opt", "2-opt"]]},
                  {"label": "Cooling factor alpha",
                   "options": [[_nombre(a), f"α = {_nombre(a)}"] for a in partie3.ALPHAS]}],
    "genetic": [{"label": "Mutation rate",
                 "options": [[_nombre(p), f"p = {_nombre(p)}"] for p in partie3.TAUX_MUTATION]}],
}
SERIES = {"annealing": "Temperature", "genetic": "Diversity"}
NOMS = {"nearest": "Nearest neighbour", "two_opt": "2-opt descent", "annealing": "Simulated annealing",
        "genetic": "Genetic algorithm", "held_karp": "Held-Karp (exact)"}


class Instance:
    """Une instance de la Question 18 : sa matrice, les 10 graines de chaque configuration, sa référence."""

    def __init__(self, distances, optimum=None):
        self.distances, M = distances, distances.M
        self.configs = configurations(M)
        self.essais = {methode: {cle: [lancer(M, g) for g in partie3.GRAINES]
                                 for cle, (lancer, _) in configs.items()}
                       for methode, configs in self.configs.items()}
        tous = [t for configs in self.essais.values() for tournees in configs.values() for t in tournees]
        self.meilleure = min(tous, key=lambda t: tsp_base.cout_tournee(t, M))
        self.reference = optimum if optimum is not None else tsp_base.cout_tournee(self.meilleure, M)

    def parcours(self, tournee):
        M = self.distances.M
        boucle = zip(tournee, tournee[1:] + tournee[:1])
        return [{"path": [list(c) for c in self.distances.chemin(i, j)], "cost": M[i][j]} for i, j in boucle]

    def rejouer(self, run, images, ms):
        """Les données d'une tournée : images jusqu'à elle et chemins entre ses points."""
        cout = tsp_base.cout_tournee(run["tour"], self.distances.M)
        fin = {"tour": run["tour"], "cost": cout}
        if images and "value" in images[-1]:
            fin["value"] = images[-1]["value"]
        if not images or images[-1]["tour"] != run["tour"]:
            images = images + [fin]
        return {**run, "cost": cout, "ms": ms, "evolution": images, "legs": self.parcours(run["tour"])}

    def configuration(self, methode, cle):
        lancer, images = self.configs[methode][cle]
        M = self.distances.M
        _, ms = chronometrer(lambda: lancer(M, config.graine()))
        couts = [tsp_base.cout_tournee(t, M) for t in self.essais[methode][cle]]
        ecarts = [100 * (c - self.reference) / self.reference for c in couts]
        graines = {"count": len(couts), "cost": round(partie3.moyenne(couts), 2), "gap": round(partie3.moyenne(ecarts), 2),
                   "best": round(min(ecarts), 2), "worst": round(max(ecarts), 2)}
        run, essais = images(M, config.graine())
        return {**self.rejouer(run, essais, ms), "seeds": graines}

    def run(self, methode):
        """La méthode, sur sa meilleure configuration (plus petit coût moyen, comme à la Question 18)."""
        essais = self.essais[methode]
        M = self.distances.M
        choisie = min(essais, key=lambda cle: partie3.moyenne([tsp_base.cout_tournee(t, M) for t in essais[cle]]))
        variantes = {cle: self.configuration(methode, cle) for cle in self.configs[methode]}
        donnees = {**variantes[choisie], "provisional": self.distances.provisoire,
                   "reference": self.reference}
        if methode in PICKERS:
            donnees.update(variants=variantes, chosen=choisie, pickers=PICKERS[methode], series=SERIES[methode])
        return donnees

    def exacte(self, resoudre, chrono=True):
        """Une seule tournée, sans graine : une méthode exacte, ou la meilleure connue (sans temps)."""
        M = self.distances.M
        run, ms = chronometrer(lambda: resoudre(M))
        return {**self.rejouer(run, [], ms if chrono else None), "provisional": self.distances.provisoire,
                "reference": self.reference}


def held_karp(M):
    _, tournee = tsp_exact.held_karp(M)
    return {"tour": tournee, "count": tsp_exact.held_karp.nb_etats, "countLabel": "States stored"}


def branch_and_bound(M):
    _, tournee, noeuds = tsp_exact.branch_and_bound(M)
    return {"tour": tournee, "count": noeuds, "countLabel": "Nodes explored"}


def enregistrer(monde, labyrinthe, ajouter):
    """Ajoute les tournées de 12 puis de 30 points ; renvoie (matrice 12 × 12, provisoire)."""
    try:
        distances = Distances(monde, labyrinthe)
        petite = Instance(distances, tsp_exact.held_karp(distances.M)[0])
    except Exception as e:  # sans matrice, chaque tournée ci-dessous signale la même cause
        distances = petite = e

    def douze(f):
        if isinstance(petite, Exception):
            raise petite
        return f(petite)

    for cle, nom in NOMS.items():
        f = (lambda i: i.exacte(held_karp)) if cle == "held_karp" else (lambda i, cle=cle: i.run(cle))
        ajouter(cle, nom, 3, "tour", lambda f=f: douze(f))
    ajouter("branch_bound", "Branch and Bound", 3, "tour", lambda: douze(lambda i: i.exacte(branch_and_bound)))
    if isinstance(petite, Exception):
        return None, False

    points, _ = tsp_base.instance_30(monde)  # Question 18 : les 12 points et 18 cases tirées avec G
    grande = Instance(Distances(monde, None, points))
    cases = {"instance": 30, "points": [list(p) for p in points]}
    for cle in ("nearest", "two_opt", "annealing", "genetic"):
        ajouter(f"{cle}30", f"{NOMS[cle]}, 30 points", 3, "tour", lambda cle=cle: {**grande.run(cle), **cases})
    ajouter("best30", "Best known tour, 30 points", 3, "tour",
            lambda: {**grande.exacte(lambda M: {"tour": grande.meilleure}, chrono=False), **cases})
    return distances.M, distances.provisoire
