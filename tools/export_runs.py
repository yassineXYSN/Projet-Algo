"""Exécute les algorithmes de l'équipe et enregistre leurs étapes (outil hors barème).

    python tools/export_runs.py             # écrit viz/public/scene.json et runs.json

Rien n'est modifié dans slp/ : on observe de l'extérieur.
  - recherches : un entrepôt « espion » note l'ordre des appels à voisins() ;
  - labyrinthe : une Pile « espionne » note chaque empiler / depiler de generer_dfs ;
  - 2-opt : on note chaque tournée strictement meilleure passée à cout_tournee ;
  - recuit, génétique, CSP : événements trace.emit() déjà prévus dans slp/trace.py.
Une fonction encore vide (NotImplementedError) va dans "unavailable" : "not available yet".
"""

import random
import sys
import time
from unittest import mock

from export_scene import construire, ecrire, scene  # ajoute aussi la racine à sys.path
import export_csp
from experiences import partie2

from slp import (config, entrepot, recherche_aveugle, recherche_informee, trace,
                 tsp_base, tsp_exact, tsp_genetique, tsp_local)

TRAJETS = {"T1": config.T1, "T2": config.T2}  # Question 11


def chronometrer(f, essais=5):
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


# ----- Partie 1 : construction de l'entrepôt -------------------------------------


def enregistrer_labyrinthe(monde):
    if monde.sources["walls"] != "Entrepot":
        raise NotImplementedError
    journal = []

    class PileEspionne(entrepot.Pile):
        def empiler(self, x):
            journal.append(x)
            super().empiler(x)

        def depiler(self):
            journal.append(None)
            return super().depiler()

    def nouveau():
        return entrepot.Entrepot(config.P, config.Q, monde.graine)

    def passages(e):
        return {(a, b) for a in _cases() for b in e.voisins(a) if a < b}

    def tout(e):
        e.generer_dfs()
        e.ouvrir_passages(config.nb_passages_a_ouvrir(monde.graine))

    e = nouveau()
    with mock.patch.object(entrepot, "Pile", PileEspionne):
        e.generer_dfs()
    avant = passages(e)
    e.ouvrir_passages(config.nb_passages_a_ouvrir(monde.graine))
    apres = passages(e)
    _, ms = chronometrer(lambda: tout(nouveau()))

    etapes, profondeur, maximum = [], 0, 0
    for x in journal:
        profondeur += 1 if x is not None else -1
        maximum = max(maximum, profondeur)
        etapes.append(list(x) if x is not None else 0)  # 0 = depiler
    return {"steps": etapes, "opened": [[list(a), list(b)] for a, b in sorted(apres - avant)],
            "carved": len(avant), "maxDepth": maximum, "ms": ms}


def _cases():
    return [(l, c) for l in range(config.P) for c in range(config.Q)]


# ----- Partie 2 : recherches -----------------------------------------------------


class Espion:
    """Même interface que l'entrepôt ; note chaque appel à voisins(), dans l'ordre.

    Une case développée deux fois (A* pondéré) apparaît deux fois, comme dans le compte de la fonction.
    """

    def __init__(self, monde):
        self.monde, self.developpees = monde, []

    def voisins(self, case):
        resultat = self.monde.voisins(case)
        self.developpees.append((case, resultat))
        return list(resultat)

    def cout(self, case):
        return self.monde.cout(case)


def enregistrer_recherche(monde, f, i, j):
    depart, arrivee = config.POINTS[i], config.POINTS[j]
    (chemin, cout, explores), ms = chronometrer(lambda: f(monde, depart, arrivee))
    espion = Espion(monde)
    f(espion, depart, arrivee)
    if chemin:
        espion.developpees.append((arrivee, []))  # l'arrivée est retirée puis on s'arrête
    vues, etapes = {depart}, []
    for case, voisins in espion.developpees:
        nouvelles = [v for v in voisins if v not in vues]
        vues.update(nouvelles)
        etapes.append([list(case), [list(v) for v in nouvelles]])
    if len(etapes) != explores:
        print(f"    note : {len(etapes)} cases observées, {explores} annoncées par la fonction")
    return {"from": i, "to": j, "steps": etapes, "path": [list(c) for c in chemin],
            "cost": cout if chemin else None, "explored": explores, "ms": ms}


# Les 9 méthodes de la Question 11 sont celles d'experiences/partie2.py, dans le même ordre :
# (identifiant, nom affiché, nom dans le journal)
NOMS_Q11 = [
    ("bfs", "BFS", "BFS"),
    ("dfs", "DFS", "DFS"),
    ("ucs", "Uniform cost", "Coût uniforme"),
    ("greedy", "Greedy best-first", "Glouton (Manhattan)"),
    ("a_star_zero", "A*, h = 0", "A* (h nulle)"),
    ("a_star_chebyshev", "A*, Chebyshev", "A* (Tchebychev)"),
    ("a_star_euclid", "A*, Euclidean", "A* (Euclide)"),
    ("a_star", "A*, Manhattan", "A* (Manhattan)"),
    ("a_star_weighted", "Weighted A*, w = 2", "A* pondéré (Manhattan, w = 2)"),
]


def recherches():
    return [(cle, nom, f) for (cle, nom, journal), (autre, f) in zip(NOMS_Q11, partie2.METHODES, strict=True)
            if journal == autre or sys.exit(f"experiences/partie2.py a changé : {autre}")]


# ----- Partie 3 : tournées -------------------------------------------------------


class Distances:
    """Matrice des coûts et chemins entre points.

    Normalement matrice_couts et a_star de l'équipe. Tant que a_star est vide, on suit les
    couloirs creusés par generer_dfs (l'unique chemin du labyrinthe parfait, sans raccourci) :
    chemins valides mais PAS les plus courts, donc marqués "provisional".
    """

    def __init__(self, monde, labyrinthe):
        self.monde = monde
        n = range(len(config.POINTS))
        try:
            self.M = tsp_base.matrice_couts(monde, config.POINTS)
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
        a, b = config.POINTS[i], config.POINTS[j]
        if not self.provisoire:
            return recherche_informee.a_star(self.monde, a, b, recherche_informee.h_manhattan)[0]
        aller, retour = self._racine(a), self._racine(b)
        while len(aller) > 1 and len(retour) > 1 and aller[-2] == retour[-2]:
            aller.pop()
            retour.pop()
        return aller + retour[-2::-1]


def _nn(M):
    return {"tour": tsp_base.plus_proche_voisin(M)}, []


def _deux_opt(M):
    essais = []

    def espion(tournee, matrice):
        cout = tsp_base.cout_tournee(tournee, matrice)
        if not essais or cout < essais[-1][1]:
            essais.append((list(tournee), cout))
        return cout

    with mock.patch.object(tsp_local, "cout_tournee", espion):
        tournee = tsp_local.descente_2opt(tsp_base.plus_proche_voisin(M), M)
    return {"tour": tournee}, essais


def _held_karp(M):
    _, tournee = tsp_exact.held_karp(M)
    return {"tour": tournee, "count": tsp_exact.held_karp.nb_etats, "countLabel": "States stored"}, []


def _branch_and_bound(M):
    _, tournee, noeuds = tsp_exact.branch_and_bound(M)
    return {"tour": tournee, "count": noeuds, "countLabel": "Nodes explored"}, []


def _recuit(M):
    rng = random.Random(config.graine())
    T0 = tsp_local.calibrer_T0(M, tsp_base.plus_proche_voisin(M), tsp_local.voisin_2opt, rng)
    with trace.enregistrer() as evenements:
        tournee, historique = tsp_local.recuit_simule(M, T0, 0.95, 100, tsp_local.voisin_2opt, rng)
    # une image par palier de température suffit : 100 itérations par palier
    essais, dernier = [], None
    for ev in evenements:
        if ev["ev"] == "tour":
            dernier = (ev["tournee"], ev["cost"])
        elif ev["ev"] == "palier" and dernier:
            essais.append(dernier)
    return {"tour": tournee, "count": len(historique) - 1, "countLabel": "Iterations"}, essais


def _genetique(M):
    rng = random.Random(config.graine())
    with trace.enregistrer() as evenements:
        tournee, historique, _ = tsp_genetique.algo_genetique(M, 60, 120, 0.2, 3, 2, rng)
    essais = [(ev["best_tournee"], ev["best_cost"]) for ev in evenements if ev["ev"] == "generation"]
    return {"tour": tournee, "count": len(historique) - 1, "countLabel": "Generations"}, essais


TOURNEES = [
    ("nearest", "Nearest neighbour", _nn),
    ("two_opt", "2-opt descent", _deux_opt),
    ("annealing", "Simulated annealing", _recuit),
    ("genetic", "Genetic algorithm", _genetique),
    ("held_karp", "Held-Karp (exact)", _held_karp),
    ("branch_bound", "Branch and Bound", _branch_and_bound),
]


def enregistrer_tournee(f, distances):
    M = distances.M
    (run, essais), ms = chronometrer(lambda: f(M), essais=3)
    tournee = run["tour"]
    essais.append((tournee, tsp_base.cout_tournee(tournee, M)))
    images = [e for i, e in enumerate(essais) if i == 0 or e[0] != essais[i - 1][0]]
    boucle = zip(tournee, tournee[1:] + tournee[:1])
    return {**run, "cost": essais[-1][1], "ms": ms, "provisional": distances.provisoire,
            "evolution": [{"tour": t, "cost": c} for t, c in images],
            "legs": [{"path": [list(c) for c in distances.chemin(i, j)], "cost": M[i][j]}
                     for i, j in boucle]}


# ----- Assemblage ----------------------------------------------------------------


def exporter(monde):
    runs, absents = [], []

    def ajouter(cle, nom, partie, famille, f):
        """f() -> données ; un stub ou une erreur va dans "unavailable" sans arrêter l'export."""
        try:
            donnees = f()
        except NotImplementedError:
            absents.append({"id": cle, "label": nom, "part": partie, "status": "not available yet"})
            print(f"  {nom} : pas encore disponible")
        except Exception as e:  # code d'un coéquipier en cours d'écriture
            absents.append({"id": cle, "label": nom, "part": partie,
                            "status": f"error: {type(e).__name__}: {e}"})
            print(f"  {nom} : ERREUR {type(e).__name__}: {e}")
        else:
            runs.append({"id": cle, "label": nom, "part": partie, "family": famille, **donnees})
            print(f"  {nom} : ok")
            return donnees

    labyrinthe = ajouter("maze", "Maze generation (DFS)", 1, "maze", lambda: enregistrer_labyrinthe(monde))

    for cle, nom, f in recherches():
        ajouter(cle, nom, 2, "search", lambda f=f: {
            "trips": {t: enregistrer_recherche(monde, f, *points) for t, points in TRAJETS.items()}})

    try:
        distances = Distances(monde, labyrinthe)
    except Exception as e:  # sans matrice, chaque tournée ci-dessous signale la même cause
        distances = e

    def tournee(f):
        if isinstance(distances, Exception):
            raise distances
        return enregistrer_tournee(f, distances)

    for cle, nom, f in TOURNEES:
        ajouter(cle, nom, 3, "tour", lambda f=f: tournee(f))

    for cle, nom, options in export_csp.RECHERCHES:
        ajouter(cle, nom, 4, "csp", lambda options=options: export_csp.enregistrer_csp(options))
    ajouter("ac3", "AC-3 on the shelf", 4, "ac3", export_csp.enregistrer_ac3)
    ajouter("camera", "Camera case (Question 23)", 4, "ac3", export_csp.enregistrer_camera)

    return {"G": config.graine(), "provisionalLegs": getattr(distances, "provisoire", False),
            "runs": runs, "unavailable": absents}


if __name__ == "__main__":
    monde = construire()
    ecrire("scene.json", scene(monde))  # toujours le même entrepôt dans les deux fichiers
    ecrire("runs.json", exporter(monde))
