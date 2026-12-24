"""Expériences — Partie 4 (Questions 19 à 23).

Produit les tableaux du journal en appelant les fonctions de slp/csp.py.

Lancement depuis la racine :
    python -m experiences.partie4
"""

import math

from experiences.commun import Rapport, chronometrer, nombre
from slp.csp import EMPLACEMENTS, VARIABLES, ac3, backtracking, rayonnage, rayonnage_camera, verifier

# (nom, mrv, fc, AC-3 avant ?) : les 5 lignes du tableau de la Question 21
VARIANTES = [
    ("Backtracking simple", False, False, False),
    ("+ MRV et degré", True, False, False),
    ("+ forward checking", False, True, False),
    ("+ MRV, degré et forward checking", True, True, False),
    ("AC-3 puis MRV, degré et forward checking", True, True, True),
]


def domaine(csp, variable):
    return "{" + ", ".join(str(v) for v in sorted(csp.domaines[variable])) + "}"


def question19(r):
    r.texte("## Question 19 : modélisation")
    csp = rayonnage()
    n, m = len(VARIABLES), len(EMPLACEMENTS)
    r.texte(f"{n} variables, {m} emplacements, {len(csp.contraintes)} contraintes binaires "
            f"({math.comb(n, 2)} « tous différents » et {len(csp.contraintes) - math.comb(n, 2)} règles de distance).")
    r.tableau(["Force brute", "Affectations à tester"],
              [["(a) sans la règle 1", f"{m}^{n} = {m ** n}"],
               ["(b) avec la règle 1 seulement", f"{m}! / {m - n}! = {math.perm(m, n)}"]])


def question20(r):
    r.texte("## Question 20 : retour arrière simple")
    premiere, une = backtracking(rayonnage())
    _, toutes = backtracking(rayonnage(), toutes=True)
    r.tableau(["Recherche", "Nœuds visités", "Retours arrière", "Solutions"],
              [["Première solution", une["noeuds"], une["retours"], une["solutions"]],
               ["Toutes les solutions", toutes["noeuds"], toutes["retours"], toutes["solutions"]]])
    r.texte("Première solution : " + ", ".join(f"{v} = {premiere[v]}" for v in VARIABLES)
            + f" (11 règles vérifiées : {'oui' if verifier(premiere) else 'non'})")


def resoudre(mrv, fc, avec_ac3):
    """(stats, temps total en ms, AC-3 compris) pour la recherche de toutes les solutions."""
    csp = rayonnage()
    temps = 0
    if avec_ac3:
        _, temps = chronometrer(lambda: ac3(csp))
    _, stats = backtracking(csp, mrv=mrv, fc=fc, toutes=True)
    return stats, temps + stats["temps_ms"]


def question21(r):
    r.texte("## Question 21 : comparaison des variantes (toutes les solutions)")
    lignes = []
    for nom, mrv, fc, avec_ac3 in VARIANTES:
        essais = [resoudre(mrv, fc, avec_ac3) for _ in range(20)]
        stats = essais[0][0]
        lignes.append([nom, stats["noeuds"], stats["retours"], nombre(min(t for _, t in essais)),
                       stats["solutions"]])
    r.tableau(["Variante", "Nœuds visités", "Retours arrière", "Temps (ms)", "Solutions"], lignes)
    r.texte("Temps : meilleur de 20 essais, AC-3 compris ; il dépend de la machine.")


def question22(r):
    r.texte("## Question 22 : domaines avant et après AC-3, sans aucune affectation")
    avant, apres = rayonnage(), rayonnage()
    resultat = ac3(apres)
    r.tableau(["Palette", "Avant", "Après", "Valeurs retirées"],
              [[v, domaine(avant, v), domaine(apres, v),
                len(avant.domaines[v]) - len(apres.domaines[v])] for v in VARIABLES])
    r.texte(f"ac3() renvoie {resultat}.")


def question23(r):
    r.texte("## Question 23 : FR, UR et EL sous la caméra")
    csp = rayonnage_camera()
    resultat = ac3(csp)
    r.texte(f"a. AC-3 seul renvoie {resultat}. Domaines après AC-3 : "
            + ", ".join(f"{v} {domaine(csp, v)}" for v in VARIABLES))
    lignes = []
    for nom, mrv, fc, avec_ac3 in VARIANTES:
        csp = rayonnage_camera()
        if avec_ac3:
            ac3(csp)
        _, stats = backtracking(csp, mrv=mrv, fc=fc, toutes=True)
        lignes.append([nom, stats["solutions"], stats["noeuds"], stats["retours"]])
    r.texte("b. Backtracking :")
    r.tableau(["Variante", "Solutions", "Nœuds visités", "Retours arrière"], lignes)


def main():
    r = Rapport("Partie 4 : résultats", "python -m experiences.partie4", avec_graine=False)
    question19(r)
    question20(r)
    question21(r)
    question22(r)
    question23(r)
    r.ecrire("partie4.md")


if __name__ == "__main__":
    main()
