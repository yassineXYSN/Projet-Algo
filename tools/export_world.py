"""Exporte l'entrepôt de l'équipe en JSON pour le visualiseur 3D (outil hors barème).

Utilise uniquement l'interface imposée de l'Entrepot (voisins, cout) : ce script marche
dès que la Partie 1 de l'équipe est écrite, et ne contient aucun algorithme noté.

    python -m tools.export_world            # écrit traces/world.json
"""

import json
import pathlib

from slp import config
from slp.entrepot import Entrepot

SORTIE = pathlib.Path(__file__).resolve().parent.parent / "traces" / "world.json"


def construire_monde(entrepot):
    cases = [(l, c) for l in range(config.P) for c in range(config.Q)]
    passages = set()
    for a in cases:
        for b in entrepot.voisins(a):
            passages.add(tuple(sorted((a, b))))
    return {
        "G": config.G,
        "P": config.P,
        "Q": config.Q,
        "points": [list(p) for p in config.POINTS],
        "couts": [[entrepot.cout((l, c)) for c in range(config.Q)] for l in range(config.P)],
        "passages": [[list(a), list(b)] for a, b in sorted(passages)],
    }


def main():
    g = config.graine()
    entrepot = Entrepot(config.P, config.Q, g)
    entrepot.generer_dfs()
    entrepot.ouvrir_passages(config.nb_passages_a_ouvrir(g))
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps(construire_monde(entrepot)))
    print(f"monde écrit dans {SORTIE}")


if __name__ == "__main__":
    main()
