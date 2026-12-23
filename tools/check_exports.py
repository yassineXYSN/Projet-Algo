"""Vérifie les exports du visualiseur (outil hors barème).

    python tools/check_exports.py                 # vérifie l'export réel puis l'export doublé
    python tools/check_exports.py --doublures D   # écrit en plus l'export doublé dans le dossier D

« Doublé » : les fonctions des Parties 2 et 4 (et le bonus) sont remplacées par des DOUBLURES qui
récitent des données toutes prêtes. Elles ne cherchent rien et ne résolvent rien : elles servent
seulement à vérifier que l'enregistreur et le visualiseur marcheront quand le vrai code arrivera.
"""

import contextlib
import io
import sys
from unittest import mock

import export_runs
from export_scene import CASES, construire, ecrire, scene

from slp import (config, csp, recherche_aveugle, recherche_informee, trace, tsp_base,
                 tsp_exact)


def verifier_scene(s, monde):
    ouverts = sum(row.count(0) for row in s["wallsV"]) + sum(row.count(0) for row in s["wallsH"])
    assert ouverts == s["passages"] == config.NB_PASSAGES_LABYRINTHE + s["k"], ouverts
    couts = [c for row in s["costs"] for c in row]
    assert couts.count(3) == config.NB_CASES_ENCOMBREES
    assert couts.count(2) == config.NB_CASES_GLISSANTES
    assert [tuple(p["cell"]) for p in s["points"]] == config.POINTS


def verifier_chemin(monde, chemin, cout, i, j):
    chemin = [tuple(c) for c in chemin]
    assert (chemin[0], chemin[-1]) == (config.POINTS[i], config.POINTS[j])
    for a, b in zip(chemin, chemin[1:]):
        assert b in monde.voisins(a), f"{a} -> {b} traverse un mur"
    assert sum(monde.cout(c) for c in chemin[1:]) == cout


def verifier_runs(r, monde):
    for run in r["runs"]:
        if run["family"] == "maze":
            poses = [tuple(x) for x in run["steps"] if x]
            assert sorted(poses) == CASES and run["steps"].count(0) == len(CASES)
            assert run["carved"] == config.NB_PASSAGES_LABYRINTHE
            assert len(run["opened"]) == config.nb_passages_a_ouvrir(monde.graine)
        elif run["family"] == "search":
            for t in run["trips"].values():
                verifier_chemin(monde, t["path"], t["cost"], t["from"], t["to"])
                developpees = [tuple(case) for case, _ in t["steps"]]
                assert developpees[0] == config.POINTS[t["from"]]
                assert config.POINTS[t["to"]] in developpees
                assert len(set(developpees)) == len(developpees) <= len(CASES)
        elif run["family"] == "tour":
            n = len(config.POINTS)
            for image in run["evolution"]:
                assert image["tour"][0] == 0 and sorted(image["tour"]) == list(range(n))
            assert run["evolution"][-1] == {"tour": run["tour"], "cost": run["cost"]}
            assert sum(leg["cost"] for leg in run["legs"]) == run["cost"]
            assert len(run["legs"]) == n
            boucle = run["tour"] + [0]
            for i, j, leg in zip(boucle, boucle[1:], run["legs"]):
                verifier_chemin(monde, leg["path"], leg["cost"], i, j)


# ----- Doublures : aucune recherche, des listes récitées ---------------------------


def doublures(monde):
    couloirs = export_runs.Distances.__new__(export_runs.Distances)
    with mock.patch.object(tsp_base, "matrice_couts", side_effect=NotImplementedError):
        couloirs.__init__(monde, export_runs.enregistrer_labyrinthe(monde))

    def recherche(zone):
        """Récite les cases de zone(chemin, départ), puis le couloir du labyrinthe comme chemin."""
        def reciter(e, depart, arrivee, *_):
            chemin = couloirs.chemin(config.POINTS.index(depart), config.POINTS.index(arrivee))
            for case in zone(chemin, depart):
                e.voisins(case)
            return chemin, sum(e.cout(c) for c in chemin[1:]), len(zone(chemin, depart))
        return reciter

    def backtracking(_csp, mrv=False, fc=False, toutes=False):
        script = [("FR", 1), ("UR", 2), ("CH", 5), ("LO", 3), ("FG", 4), ("EL", 6), ("VR", 8)]
        if not fc:  # un essai raté de plus, pour montrer un retour arrière
            script.insert(5, ("EL", 7))
        poses = {}
        for var, val in script:
            if var in poses:
                trace.emit("unassign", var=var, val=poses[var])
            trace.emit("assign", var=var, val=val, depth=len(poses))
            poses[var] = val
        return poses, {"noeuds": len(script), "retours": len(script) - len(poses), "solutions": 1}

    large = recherche(lambda chemin, d: sorted(
        CASES, key=lambda c: (abs(c[0] - d[0]) + abs(c[1] - d[1]), c not in chemin)))
    etroit = recherche(lambda chemin, d: chemin)
    pile = contextlib.ExitStack()
    held_karp = tsp_exact.held_karp
    for module, nom, f in (
        (recherche_aveugle, "bfs", large), (recherche_aveugle, "dfs", etroit),
        (recherche_informee, "cout_uniforme", large), (recherche_informee, "a_star", etroit),
        (recherche_informee, "glouton", etroit), (tsp_base, "a_star", etroit),
        (tsp_exact, "branch_and_bound", lambda M: (*held_karp(M), 1234)),
        (csp, "rayonnage", lambda: None), (csp, "backtracking", backtracking),
    ):
        pile.enter_context(mock.patch.object(module, nom, f))
    return pile


def main(args):
    monde = construire()
    s = scene(monde)
    verifier_scene(s, monde)
    with contextlib.redirect_stdout(io.StringIO()):
        reel = export_runs.exporter(monde)
    verifier_runs(reel, monde)
    print(f"export réel : {len(reel['runs'])} exécutions valides, {len(reel['unavailable'])} en attente")

    with doublures(monde), contextlib.redirect_stdout(io.StringIO()):
        double = export_runs.exporter(monde)
    verifier_runs(double, monde)
    assert not double["unavailable"], double["unavailable"]
    print(f"export doublé : {len(double['runs'])} exécutions valides")
    if args[:1] == ["--doublures"]:
        ecrire("scene.json", s, args[1])
        ecrire("runs.json", double, args[1])


if __name__ == "__main__":
    main(sys.argv[1:])
