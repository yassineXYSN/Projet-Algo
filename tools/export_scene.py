"""Exporte l'entrepôt pour le visualiseur 3D (outil hors barème).

    python tools/export_scene.py            # écrit viz/public/scene.json

Chaque méthode vient de l'Entrepot de l'équipe si elle marche, sinon d'EntrepotExemple ;
le champ "sources" du JSON dit laquelle a servi. Aucun algorithme noté ici.
"""

import json
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))  # pour `python tools/export_scene.py` depuis la racine

from slp import config  # noqa: E402
from slp.entrepot import Entrepot  # noqa: E402
from slp.entrepot_exemple import EntrepotExemple  # noqa: E402

PUBLIC = RACINE / "viz" / "public"
CASES = [(l, c) for l in range(config.P) for c in range(config.Q)]
GRAINE_EXEMPLE = 2026  # graine d'EntrepotExemple, voir sa docstring

# Mêmes 12 points que config.POINTS, dans le même ordre : (nom affiché, genre de repère).
NOMS = [
    ("Dock", "dock"),
    ("Mechanical parts", "zone"),
    ("Electronics", "zone"),
    ("Textiles", "zone"),
    ("Cleaning supplies", "zone"),
    ("Dry food", "zone"),
    ("Office supplies", "zone"),
    ("Sorting zone", "sorting"),
    ("Toys", "zone"),
    ("Books", "zone"),
    ("Tools", "zone"),
    ("Charging station", "charger"),
]


class Monde:
    """L'entrepôt montré : voisins() et cout() viennent de l'objet qui sait répondre."""

    lignes, colonnes = config.P, config.Q

    def __init__(self, murs, couts, graine, sources):
        self.voisins = murs.voisins
        self.cout = couts.cout
        self.graine = graine
        self.sources = sources


def _essayer(quoi, f):
    """Renvoie True si f() marche. Un stub est normal ; toute autre erreur est affichée."""
    try:
        f()
        return True
    except NotImplementedError:
        print(f"  {quoi} : pas encore écrit, repli sur EntrepotExemple")
    except Exception as e:  # code d'un coéquipier en cours d'écriture : ne pas bloquer l'export
        print(f"  {quoi} : ERREUR {type(e).__name__}: {e}, repli sur EntrepotExemple")
    return False


def construire():
    g = config.graine()
    reel, exemple = Entrepot(config.P, config.Q, g), EntrepotExemple()

    def murs():
        reel.generer_dfs()
        reel.ouvrir_passages(config.nb_passages_a_ouvrir(g))
        if not any(reel.voisins(case) for case in CASES):
            raise ValueError("aucun passage ouvert")

    def couts():
        faux = [case for case in CASES if reel.cout(case) not in (1, 2, 3)]
        if faux:
            raise ValueError(f"cout{faux[0]} n'est ni 1, ni 2, ni 3")

    murs_ok, couts_ok = _essayer("murs", murs), _essayer("cout", couts)
    return Monde(
        reel if murs_ok else exemple,
        reel if couts_ok else exemple,
        g if murs_ok else GRAINE_EXEMPLE,
        {"walls": "Entrepot" if murs_ok else "EntrepotExemple",
         "costs": "Entrepot" if couts_ok else "EntrepotExemple"},
    )


def scene(monde):
    P, Q = monde.lignes, monde.colonnes

    def mur(a, b):
        return int(b not in monde.voisins(a))

    return {
        "rows": P,
        "cols": Q,
        "G": config.graine(),
        "seed": monde.graine,
        "k": config.nb_passages_a_ouvrir(monde.graine),
        "passages": sum(len(monde.voisins(case)) for case in CASES) // 2,
        "sources": monde.sources,
        # même forme que mur_ver et mur_hor : 1 = mur fermé
        "wallsV": [[mur((l, c), (l, c + 1)) for c in range(Q - 1)] for l in range(P)],
        "wallsH": [[mur((l, c), (l + 1, c)) for c in range(Q)] for l in range(P - 1)],
        "costs": [[monde.cout((l, c)) for c in range(Q)] for l in range(P)],
        "points": [{"cell": list(case), "name": nom, "kind": genre}
                   for case, (nom, genre) in zip(config.POINTS, NOMS, strict=True)],
    }


def ecrire(nom, donnees, dossier=PUBLIC):
    dossier = pathlib.Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / nom
    chemin.write_text(json.dumps(donnees, separators=(",", ":"), ensure_ascii=False) + "\n",
                      encoding="utf-8", newline="\n")
    print(f"{chemin} ({chemin.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    ecrire("scene.json", scene(construire()))
