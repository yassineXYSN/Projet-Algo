"""Enregistre les événements trace.emit() d'un appel et les écrit en JSON (outil hors barème).

    python -m tools.record a_star 0 5      # trajet du point 0 au point 5, h = Manhattan
    python -m tools.record bfs 0 1
    python -m tools.record csp            # backtracking simple sur le rayonnage

Le fichier va dans traces/<nom>.json ; le visualiseur le rejoue avec traces/world.json.
Ajoutez ici d'autres scénarios (recuit, génétique...) quand les fonctions existent.
"""

import json
import pathlib
import random
import sys

from slp import config, trace
from slp.entrepot import Entrepot

DOSSIER = pathlib.Path(__file__).resolve().parent.parent / "traces"


def _entrepot():
    g = config.graine()
    e = Entrepot(config.P, config.Q, g)
    e.generer_dfs()
    e.ouvrir_passages(config.nb_passages_a_ouvrir(g))
    return e


def scenario_recherche(nom, i, j):
    from slp import recherche_aveugle, recherche_informee
    fonctions = {
        "bfs": lambda e, d, a: recherche_aveugle.bfs(e, d, a),
        "dfs": lambda e, d, a: recherche_aveugle.dfs(e, d, a),
        "ucs": lambda e, d, a: recherche_informee.cout_uniforme(e, d, a),
        "a_star": lambda e, d, a: recherche_informee.a_star(e, d, a, recherche_informee.h_manhattan),
        "glouton": lambda e, d, a: recherche_informee.glouton(e, d, a, recherche_informee.h_manhattan),
    }
    e = _entrepot()
    d, a = config.POINTS[int(i)], config.POINTS[int(j)]
    with trace.enregistrer() as evenements:
        fonctions[nom](e, d, a)
    return {"type": "recherche", "algo": nom, "depart": list(d), "arrivee": list(a), "evenements": evenements}


def scenario_csp():
    from slp.csp import backtracking, rayonnage
    with trace.enregistrer() as evenements:
        backtracking(rayonnage())
    return {"type": "csp", "algo": "backtracking", "evenements": evenements}


def scenario_recuit():
    from slp.tsp_base import matrice_couts
    from slp.tsp_local import recuit_simule, voisin_2opt
    e = _entrepot()
    M = matrice_couts(e, config.POINTS)
    with trace.enregistrer() as evenements:
        recuit_simule(M, 100, 0.95, 100, voisin_2opt, random.Random(config.graine()))
    return {"type": "tsp", "algo": "recuit", "evenements": evenements}


def main(args):
    if not args:
        print(__doc__)
        return
    nom = args[0]
    if nom == "csp":
        donnees = scenario_csp()
    elif nom == "recuit":
        donnees = scenario_recuit()
    else:
        donnees = scenario_recherche(nom, *args[1:3])
    DOSSIER.mkdir(exist_ok=True)
    sortie = DOSSIER / f"{'_'.join(args)}.json"
    sortie.write_text(json.dumps(donnees, default=list))
    print(f"{len(donnees['evenements'])} événements écrits dans {sortie}")


if __name__ == "__main__":
    main(sys.argv[1:])
