"""Exécute les algorithmes de l'équipe et enregistre leurs étapes (outil hors barème).

    python tools/export_runs.py             # écrit viz/public/scene.json et runs.json

On n'écrit ni ne recopie aucun algorithme : on appelle ceux de slp/ et on observe de l'extérieur.
  - recherches : un entrepôt « espion » note l'ordre des appels à voisins() ;
  - labyrinthe : une Pile « espionne » note chaque empiler / depiler de generer_dfs ;
  - tournées : export_tours.py ; rayonnage : export_csp.py.
Les réglages viennent d'experiences/. Une fonction vide (NotImplementedError) va dans
"unavailable" : "not available yet".
"""

import sys
from unittest import mock

from export_scene import construire, ecrire, scene  # ajoute aussi la racine à sys.path
import export_csp
import export_tours
from experiences import partie2
from export_tours import chronometrer

from slp import config, entrepot, recherche_aveugle, recherche_informee

TRAJETS = {"T1": config.T1, "T2": config.T2}  # Question 11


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
    _, ms = chronometrer(lambda: tout(nouveau()), essais=5)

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
    (chemin, cout, explores), ms = chronometrer(lambda: f(monde, depart, arrivee), essais=5)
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

    matrice, provisoire = export_tours.enregistrer(monde, labyrinthe, ajouter)

    for cle, nom, options in export_csp.RECHERCHES:
        ajouter(cle, nom, 4, "csp", lambda options=options: export_csp.enregistrer_csp(options))
    ajouter("ac3", "AC-3 on the shelf", 4, "ac3", export_csp.enregistrer_ac3)
    ajouter("camera", "Camera case (Question 23)", 4, "ac3", export_csp.enregistrer_camera)

    return {"G": config.graine(), "provisionalLegs": provisoire, "matrix": matrice,
            "runs": runs, "unavailable": absents}


if __name__ == "__main__":
    monde = construire()
    ecrire("scene.json", scene(monde))  # toujours le même entrepôt dans les deux fichiers
    ecrire("runs.json", exporter(monde))
