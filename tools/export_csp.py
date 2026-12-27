"""Partie 4 : enregistre le rayonnage pour le visualiseur 3D (outil hors barème).

Les fonctions de slp/csp.py sont appelées telles quelles et observées de l'extérieur :
  - placements et retraits : les trace.emit() de backtracking() ;
  - refus d'une place : on note chaque csp.compatible() qui répond False.
"""

import time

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


def enregistrer_csp(options):
    return {**probleme(csp.rayonnage), "variants": {
        "first": {"label": "First solution", **chercher(csp.rayonnage, False, **options)},
        "all": {"label": "All solutions", **chercher(csp.rayonnage, True, **options)}}}
