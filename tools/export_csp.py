"""Partie 4 : enregistre le rayonnage pour le visualiseur 3D (outil hors barème).

Les fonctions de slp/csp.py sont appelées telles quelles et observées de l'extérieur :
  - placements et retraits : les trace.emit() de backtracking() ;
  - refus d'une place : on note chaque csp.compatible() qui répond False.
"""

import time
from unittest import mock

from experiences import partie4
from slp import csp, trace

# Les 11 règles du sujet, numérotées comme dans slp/csp.py (texte affiché par l'application).
REGLES = {
    1: "two pallets never share a place",
    2: "FR (chilled) stays in places 1 to 3",
    3: "UR (urgent) stays in places 1 to 3",
    4: "CH (chemicals) stays in places 5 to 9",
    5: "CH is at least 5 places from FR",
    6: "LO (heavy) stays in places 1 to 4",
    7: "FG (fragile) is never in place 1",
    8: "FG is at least 2 places from LO",
    9: "EL is at most 2 places from UR",
    10: "EL is at least 2 places from FG",
    11: "VR (bulk) is at least 2 places from CH",
}
REGLE_DE_PAIRE = {frozenset(paire): n for paire, n in (
    (("CH", "FR"), 5), (("FG", "LO"), 8), (("EL", "UR"), 9), (("EL", "FG"), 10), (("VR", "CH"), 11))}
REGLE_UNAIRE = {"FR": 2, "UR": 3, "CH": 4, "LO": 6, "FG": 7}

# (identifiant, nom affiché, options de backtracking)
RECHERCHES = [
    ("csp", "Shelf CSP, backtracking", {}),
    ("csp_mrv_fc", "Shelf CSP, MRV + forward checking", {"mrv": True, "fc": True}),
]


def regle(x, a, y, b):
    """Numéro de la règle qui interdit à la fois x = a et y = b."""
    return 1 if a == b else REGLE_DE_PAIRE[frozenset((x, y))]


def probleme(rayonnage):
    """Ce qui décrit le problème avant toute recherche."""
    p = rayonnage()
    return {"slots": len(csp.EMPLACEMENTS), "variables": list(p.variables),
            "domains": {v: sorted(p.domaines[v]) for v in p.variables},
            "rules": REGLES, "unary": REGLE_UNAIRE}


def chercher(rayonnage, toutes, **options):
    """Une recherche de backtracking() : événements dans l'ordre et compteurs de la fonction."""
    temps = []
    for _ in range(5):  # sans enregistrement, pour le temps
        p = rayonnage()
        debut = time.perf_counter()
        csp.backtracking(p, toutes=toutes, **options)
        temps.append(time.perf_counter() - debut)

    p = rayonnage()
    compatible, posees, lus = p.compatible, set(), [0]
    with trace.enregistrer() as evenements:

        def observe(x, a, y, b):
            ok = compatible(x, a, y, b)
            for ev in evenements[lus[0]:]:  # quelles palettes sont posées en ce moment ?
                if ev["ev"] == "assign":
                    posees.add(ev["var"])
                elif ev["ev"] == "unassign":
                    posees.discard(ev["var"])
            lus[0] = len(evenements)
            if not ok and y in posees:  # un placement refusé (sinon : filtrage du forward checking)
                trace.emit("reject", var=x, val=a, other=y, otherVal=b, rule=regle(x, a, y, b))
            return ok

        p.compatible = observe
        solution, stats = csp.backtracking(p, toutes=toutes, **options)

    etapes = []
    for ev in evenements:
        if ev["ev"] == "reject":
            etapes.append(["reject", ev["var"], ev["val"], ev["other"], ev["otherVal"], ev["rule"]])
            continue
        etapes.append([ev["ev"], ev["var"], ev["val"]])
        # Première solution : la suite ne fait que dépiler la récursion, les palettes restent posées.
        if not toutes and ev["ev"] == "assign" and ev["depth"] == len(p.variables):
            break
    return {"steps": etapes, "solution": solution, "nodes": stats["noeuds"],
            "backtracks": stats["retours"], "solutions": stats["solutions"],
            "ms": round(min(temps) * 1000, 3)}


def propager(rayonnage):
    """Une exécution d'ac3() : chaque valeur retirée, dans l'ordre, observée autour de reviser()."""
    temps = []
    for _ in range(5):
        p = rayonnage()
        debut = time.perf_counter()
        csp.ac3(p)
        temps.append(time.perf_counter() - debut)

    retraits, reviser = [], csp.reviser

    def observe(p, x, y):
        avant = set(p.domaines[x])
        resultat = reviser(p, x, y)
        for a in sorted(avant - p.domaines[x]):
            retraits.append([x, a, y, REGLE_DE_PAIRE.get(frozenset((x, y)), 1)])
        return resultat

    p = rayonnage()
    with mock.patch.object(csp, "reviser", observe):
        resultat = csp.ac3(p)
    return {"removals": retraits, "after": {v: sorted(p.domaines[v]) for v in p.variables},
            "result": resultat, "ms": round(min(temps) * 1000, 3)}


# Les variantes de la Question 21, dans l'ordre d'experiences/partie4.py (noms affichés).
VARIANTES = ["Plain backtracking", "+ MRV and degree", "+ forward checking",
             "+ MRV, degree and forward checking", "AC-3, then MRV, degree and forward checking"]


def tableau_camera():
    """Question 23 : [variante, solutions, nœuds, retours] pour les 5 variantes."""
    lignes = []
    for nom, (_, mrv, fc, avec_ac3) in zip(VARIANTES, partie4.VARIANTES, strict=True):
        p = csp.rayonnage_camera()
        if avec_ac3:
            csp.ac3(p)
        _, stats = csp.backtracking(p, mrv=mrv, fc=fc, toutes=True)
        lignes.append([nom, stats["solutions"], stats["noeuds"], stats["retours"]])
    return lignes


def enregistrer_ac3():
    return {**probleme(csp.rayonnage), **propager(csp.rayonnage)}


def enregistrer_camera():
    """AC-3 ne voit rien, puis le retour arrière cherche toutes les solutions et n'en trouve aucune."""
    return {**probleme(csp.rayonnage_camera), **propager(csp.rayonnage_camera),
            "search": {"label": "Backtracking", **chercher(csp.rayonnage_camera, True)},
            "table": tableau_camera()}


def enregistrer_csp(options):
    return {**probleme(csp.rayonnage), "variants": {
        "first": {"label": "First solution", **chercher(csp.rayonnage, False, **options)},
        "all": {"label": "All solutions", **chercher(csp.rayonnage, True, **options)}}}
