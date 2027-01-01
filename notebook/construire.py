"""Construit le notebook à partir du code du dépôt, sans le modifier (outil, hors barème).

    python notebook/construire.py              # écrit le notebook, sans ses sorties
    python notebook/construire.py --verifier   # vérifie que chaque fonction est identique à l'original

Chaque fonction et chaque classe est recopiée ligne à ligne depuis slp/, experiences/ et tests/.
Seules les lignes « from slp ... » et « from experiences ... » disparaissent : tout est dans le notebook.
Pour l'exécuter et enregistrer les sorties, depuis la racine :
    python -m jupyter nbconvert --to notebook --execute --inplace notebook/smart_logistics_planner.ipynb
"""

import ast
import json
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
NOTEBOOK = RACINE / "notebook" / "smart_logistics_planner.ipynb"

# Pas dans le notebook, et pourquoi
EXCLUS = {
    "experiences/commun.py": {"ecrire_json"},      # ne sert qu'à écrire des fichiers
    "experiences/partie1.py": {"main"}, "experiences/partie2.py": {"main"},
    "experiences/partie3.py": {"main"}, "experiences/partie4.py": {"main"},
    "tests/outils_test.py": {"verifier_chemin", "tournee_valide"},   # outils des tests unittest
}
SOURCES = ["slp/config.py", "slp/trace.py", "slp/structures.py", "slp/entrepot.py", "slp/recherche_aveugle.py",
           "slp/recherche_informee.py", "slp/tsp_base.py", "slp/tsp_exact.py", "slp/tsp_local.py",
           "slp/tsp_genetique.py", "slp/csp.py", "slp/version2.py", "experiences/commun.py", "experiences/partie1.py",
           "experiences/partie2.py", "experiences/partie3.py", "experiences/partie4.py", "tests/outils_test.py"]

DEFINITION = (ast.FunctionDef, ast.ClassDef)


def nom_de(noeud):
    """Nom défini par une instruction du module, ou None."""
    if isinstance(noeud, DEFINITION):
        return noeud.name
    if isinstance(noeud, ast.Assign):
        cible = noeud.targets[0]
        return ast.unparse(cible)
    return None


def definitions(fichier):
    """{nom: texte exact} des fonctions, classes et constantes du module."""
    texte = (RACINE / fichier).read_text(encoding="utf-8")
    lignes = texte.splitlines()
    return {nom_de(n): "\n".join(lignes[n.lineno - 1:n.end_lineno])
            for n in ast.parse(texte).body if nom_de(n)}


def sans_docstring_de_module(fichier):
    texte = (RACINE / fichier).read_text(encoding="utf-8")
    premier = ast.parse(texte).body[0]
    return "\n".join(texte.splitlines()[premier.end_lineno:]).strip("\n")


def code(fichier, *noms):
    """Cellule de code : les définitions demandées, recopiées telles quelles."""
    textes = definitions(fichier)
    corps = "\n\n\n".join(textes[nom] for nom in noms)
    return cellule("code", f"# {fichier}\n{corps}")


def cellule(genre, texte):
    c = {"cell_type": genre, "metadata": {}, "source": texte.strip("\n").splitlines(keepends=True)}
    if genre == "code":
        c.update(execution_count=None, outputs=[])
    return c


def md(texte):
    return cellule("markdown", texte)


def py(texte):
    return cellule("code", texte)


AVEUGLE, INFORMEE = "slp/recherche_aveugle.py", "slp/recherche_informee.py"
BASE, EXACT, LOCAL, GENE = "slp/tsp_base.py", "slp/tsp_exact.py", "slp/tsp_local.py", "slp/tsp_genetique.py"
CSP, VERSION2, COMMUN = "slp/csp.py", "slp/version2.py", "experiences/commun.py"
E1, E2, E3, E4 = (f"experiences/partie{i}.py" for i in (1, 2, 3, 4))


def cellules():
    return [
        md("""
# Smart Logistics Planner

Projet final « Problem Solving & Algorithm Engineering », classe 1C IA, Dr. Hichem Loussifi.

Ce notebook contient **tout le projet**, dans l'ordre du sujet, puis la Version 2. Il se suffit à lui-même : les fonctions de `slp/` y sont recopiées telles quelles, et chaque partie utilise celles qui précèdent.

- Pour chaque question : une phrase d'introduction, le code, puis son exécution.
- La première ligne de chaque cellule de code recopiée indique son fichier d'origine.
- Les **analyses** et les réponses aux questions du sujet sont dans le [journal](../journal/journal.md).

> Notebook généré par `notebook/construire.py`. Pour changer une fonction, la modifier dans `slp/`, puis relancer ce script.
"""),
        md("""
## Préparation

Les bibliothèques utilisées : uniquement celles autorisées par le sujet.
"""),
        py("""
import heapq
import math
import random
import time
from itertools import count, permutations

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
"""),
        md("""
### La graine G, la grille et les 12 points d'intérêt

Tant qu'un numéro d'inscription vaut 0, **G est provisoire** et les résultats des Parties 1 à 3 changeront.
"""),
        cellule("code", "# slp/config.py\n" + sans_docstring_de_module("slp/config.py")),
        md("""
Dans le dépôt, ces valeurs s'écrivent `config.POINTS`, `config.graine()`, etc. Les deux petites classes ci-dessous, propres au notebook, gardent cette écriture : les fonctions sont donc recopiées sans rien changer. `trace` sert seulement à la visualisation 3D ; ici, il ne fait rien.
"""),
        cellule("code", "# slp/trace.py\n" + sans_docstring_de_module("slp/trace.py")),
        py("""
# Propre au notebook : garde l'écriture config.X et trace.X des fonctions
class config:
    G, P, Q, POINTS, QUAI, ZONE_TRI, T1, T2 = G, P, Q, POINTS, QUAI, ZONE_TRI, T1, T2
    NB_PASSAGES_LABYRINTHE = NB_PASSAGES_LABYRINTHE
    NB_CASES_ENCOMBREES, NB_CASES_GLISSANTES = NB_CASES_ENCOMBREES, NB_CASES_GLISSANTES
    graine, nb_passages_a_ouvrir = staticmethod(graine), staticmethod(nb_passages_a_ouvrir)


class trace:
    emit, actif, enregistrer = staticmethod(emit), staticmethod(actif), enregistrer


print("G =", config.graine(), " k =", config.nb_passages_a_ouvrir(config.graine()))
"""),
        md("### Outils d'affichage et jeux d'essai de l'Annexe B"),
        code(COMMUN, "COULEURS", "EN_ATTENTE", "FIGURES", "RESULTATS", "essayer", "chronometrer", "nombre",
             "numeros_manquants", "Rapport"),
        py("""
# Propre au notebook : affiche les tableaux et les figures ici, au lieu de les écrire dans journal/
from IPython.display import Markdown, display


class RapportNotebook(Rapport):
    def __init__(self):
        self.lignes = []

    def texte(self, ligne):
        if not ligne.startswith("## "):       # le titre de la question est déjà au-dessus
            display(Markdown(ligne))

    def figure(self, fig, nom):
        display(fig)
        plt.close(fig)


r = RapportNotebook()
"""),
        code("tests/outils_test.py", "COUTS_B1", "MiniEntrepot", "mini_b1", "M_B2"),

        # ----- Partie 1 -----
        md("""
## Partie 1 — Le plan de l'entrepôt (14 pts)

### Question 1 : La mémoire du robot (la Pile)

Une structure LIFO, faite avec une liste Python. Elle sert au labyrinthe, à la `File` et à DFS.
"""),
        code("slp/structures.py", "Pile"),
        py("""
pile = Pile()
for x in (1, 2, 3):
    pile.empiler(x)
print("sommet :", pile.sommet(), " taille :", len(pile))
print("dépilés :", pile.depiler(), pile.depiler(), pile.depiler(), " vide :", pile.est_vide())
try:
    pile.depiler()
except IndexError as erreur:
    print("IndexError :", erreur)
"""),
        md("""
### Question 2 : La File construite avec deux Piles

Une structure FIFO, faite avec deux objets `Pile`. Elle sert à BFS et à AC-3.
"""),
        code("slp/structures.py", "File"),
        py("""
file = File()
for x in (1, 2, 3):
    file.enfiler(x)
print("défilés :", file.defiler(), file.defiler(), file.defiler(), " vide :", file.est_vide())
"""),
        code(E1, "question2"),
        py("question2(r)"),
        md("""
### Questions 3, 4 et 5 : la classe Entrepot

Une seule classe répond aux trois questions : `generer_dfs` et `voisins` (Q3), `ouvrir_passages` (Q4), `cout` et `afficher` (Q5). `generer_dfs` utilise notre `Pile`.
"""),
        code("slp/entrepot.py", "Entrepot"),
        code(COMMUN, "entrepot_groupe"),
        md("""
### Question 3 : Génération par DFS

Le labyrinthe parfait doit avoir 16 × 24 − 1 = 383 passages.
"""),
        py("""
labyrinthe = entrepot_groupe(ouvrir=False)
print("passages :", labyrinthe.nb_passages())
"""),
        md("""
### Question 4 : Un vrai entrepôt : ouvrir des passages

On abat k murs de plus. Le contrôle complet des Questions 3 et 4 utilise BFS et DFS : il est juste après la Question 7.
"""),
        py("""
entrepot = entrepot_groupe()
print("passages :", entrepot.nb_passages(), "= 383 +", config.nb_passages_a_ouvrir(config.graine()))
"""),
        md("""
### Question 5 : Coûts et affichage

On attend 22 cases de coût 3 et 18 cases de coût 2.
"""),
        code(E1, "CASES", "question5"),
        py("question5(r, labyrinthe, entrepot)"),

        # ----- Partie 2 -----
        md("""
## Partie 2 — Le robot en route (24 pts)

Toutes les recherches renvoient `(chemin, cout, nb_explores)` et n'utilisent que `entrepot.voisins` et `entrepot.cout`.

### Question 6 : BFS, le plus court chemin en nombre de pas

BFS utilise notre `File`. Sur l'Annexe B1, on attend 4 pas et un coût de 10.
"""),
        code(AVEUGLE, "_resultat", "bfs"),
        py("""
chemin, cout, explores = bfs(mini_b1(), (1, 0), (1, 4))
print("Annexe B1 :", len(chemin) - 1, "pas, coût", cout)
chemin, cout, explores = bfs(entrepot, POINTS[0], POINTS[1])
print("Trajet T1 :", len(chemin) - 1, "pas, coût", cout, ",", explores, "cases explorées")
"""),
        md("""
### Question 7 : DFS

DFS utilise notre `Pile`. On compare avec BFS sur les deux versions du plan.
"""),
        code(AVEUGLE, "dfs"),
        code(E2, "TRAJETS", "cases", "lancer", "question7"),
        py("question7(r, entrepot, labyrinthe)"),
        md("""
### Retour sur les Questions 3 et 4

BFS et DFS existent maintenant : on peut faire les contrôles complets du labyrinthe et de l'entrepôt.
"""),
        code(E1, "question3", "question4"),
        py("question3(r, labyrinthe)\nquestion4(r, labyrinthe, entrepot)"),
        md("""
### Question 8 : Coût uniforme (Dijkstra)

La file de priorité est `heapq`, autorisé par le sujet. Sur l'Annexe B1, on attend 6 pas et un coût de 6.
"""),
        code(INFORMEE, "_chemin_et_cout", "cout_uniforme"),
        py("""
chemin, cout, explores = cout_uniforme(mini_b1(), (1, 0), (1, 4))
print("Annexe B1 :", len(chemin) - 1, "pas, coût", cout)
"""),
        md("""
### Question 9 : A* et le duel des heuristiques

Les quatre heuristiques, puis A*. Les preuves d'admissibilité sont dans le [journal](../journal/journal.md).
"""),
        code(INFORMEE, "h_nulle", "h_manhattan", "h_euclide", "h_tchebychev"),
        code(INFORMEE, "a_star"),
        code(E2, "tous_les_trajets", "question9"),
        py("question9(r, entrepot)"),
        md("""
### Retour sur les Questions 6 et 8

A\\* avec h nulle donne le coût minimal de référence : on compare BFS et le coût uniforme sur les 132 trajets.
"""),
        code(E2, "cout_optimal", "question6", "question8"),
        py("question6(r, entrepot)\nquestion8(r, entrepot)"),
        md("""
### Question 10 : Aller plus vite, au prix de l'optimalité

Le glouton suit h seule ; A\\* pondéré utilise w = 2.
"""),
        code(INFORMEE, "glouton"),
        code(E2, "METHODES", "question10"),
        py("question10(r, entrepot)"),
        md("""
### Question 11 : Comparaison des méthodes

Le tableau des 9 méthodes sur T1 et T2, puis les chemins et les cases explorées de BFS et d'A\\* (Manhattan).
"""),
        code(E2, "Espion", "question11"),
        py("question11(r, entrepot)"),

        # ----- Partie 3 -----
        md("""
## Partie 3 — La grande tournée (30 pts)

### Question 12 : La matrice des coûts

`matrice_couts` appelle A\\* (Partie 2) sur l'entrepôt (Partie 1). Toute la suite ne lit plus que cette matrice.
"""),
        code(BASE, "matrice_couts"),
        code(E3, "compter_appels_a_star", "question12"),
        py("M = question12(r, entrepot)"),
        md("""
### Question 13 : Une première solution, gloutonne

Sur l'Annexe B2, on attend la tournée 0 → 4 → 1 → 2 → 3 → 0, de coût 38.
"""),
        code(BASE, "cout_tournee", "plus_proche_voisin"),
        code(E3, "fleches", "question13"),
        py("""
tournee = plus_proche_voisin(M_B2)
print("Annexe B2 :", tournee, "coût", cout_tournee(tournee, M_B2))
question13(r, M)
"""),
        md("""
### Question 14 : Held-Karp (programmation dynamique)

L'optimum exact. Sur l'Annexe B2, on attend 32, avec 32 états.
"""),
        code(EXACT, "held_karp", "held_karp.nb_etats"),
        code(E3, "question14"),
        py("""
print("Annexe B2 :", held_karp(M_B2), "états :", held_karp.nb_etats)
optimum = question14(r, M)
"""),
        md("""
### Question 15 : La descente 2-opt

Sur l'Annexe B2, on attend un coût de 32 en partant de [0, 1, 2, 3, 4].
"""),
        code(LOCAL, "descente_2opt"),
        code(E3, "G", "tournee_aleatoire", "question15"),
        py("""
print("Annexe B2 : coût", cout_tournee(descente_2opt([0, 1, 2, 3, 4], M_B2), M_B2))
question15(r, M, optimum)
"""),
        md("""
### Question 16 : Le recuit simulé

Il part de la tournée du plus proche voisin (Q13) et utilise deux voisinages. L'Annexe B3 donne les probabilités attendues.
"""),
        code(LOCAL, "voisin_echange", "voisin_2opt", "proba_metropolis", "calibrer_T0", "recuit_simule"),
        code(E3, "GRAINES", "VOISINAGES", "ALPHAS", "N_PALIER", "moyenne", "temperature_initiale", "lancer_recuit",
             "question16"),
        py("""
for delta, T in ((5, 100), (5, 10), (6, 2), (5, 1)):
    print(f"Annexe B3 : T = {T}, ΔE = {delta}, P = {proba_metropolis(delta, T):.4f}")
question16(r, M)
"""),
        md("""
### Question 17 : L'algorithme génétique

Sélection par tournoi, croisement OX, mutation par échange et élitisme. L'Annexe B4 donne l'enfant attendu : 8 2 7 4 5 6 3 1.
"""),
        code(GENE, "croisement_ox", "selection_tournoi", "mutation_echange", "diversite", "_croiser",
             "algo_genetique"),
        code(E3, "TAUX_MUTATION", "lancer_genetique", "question17"),
        py("""
print("Annexe B4 :", croisement_ox([1, 2, 3, 4, 5, 6, 7, 8], [8, 6, 4, 2, 7, 5, 3, 1], 3, 5))
question17(r, M)
"""),
        md("""
### Question 18 : Comparaison finale sur deux instances

L'instance de 30 points se construit avec le même entrepôt et la même `matrice_couts`. Cette cellule est la plus longue (une trentaine de secondes).
"""),
        code(BASE, "instance_30"),
        code(E3, "comparer", "essai_60_zones", "question18"),
        py("question18(r, entrepot, M, optimum)"),

        # ----- Partie 4 -----
        md("""
## Partie 4 — Le rayonnage (22 pts)

Cette partie ne dépend ni de l'entrepôt ni de G. Elle réutilise seulement notre `File`, dans AC-3.

### Question 19 : Modéliser

Une classe `CSP` générique, puis les 11 règles du sujet.
"""),
        code(CSP, "VARIABLES", "EMPLACEMENTS", "CSP", "rayonnage"),
        code(E4, "question19"),
        py("question19(r)"),
        md("""
### Question 20 : Retour arrière simple

La même fonction sert à la Question 21, avec les options `mrv` et `fc`. `verifier` contrôle une solution sans passer par le solveur.
"""),
        code(CSP, "backtracking", "verifier"),
        code(E4, "question20"),
        py("question20(r)"),
        md("""
### Question 22 : AC-3

Elle passe avant la Question 21, dont le tableau utilise aussi AC-3. La file d'arcs est notre `File` de la Partie 1.
"""),
        code(CSP, "reviser", "ac3"),
        code(E4, "domaine", "question22"),
        py("question22(r)"),
        md("""
### Question 21 : Choisir intelligemment

Les cinq variantes doivent trouver le même nombre de solutions.
"""),
        code(E4, "VARIANTES", "resoudre", "question21"),
        py("question21(r)"),
        md("""
### Question 23 : La contrainte de trop

FR, UR et EL doivent toutes être sous la caméra, qui ne couvre que deux emplacements.
"""),
        code(CSP, "rayonnage_camera"),
        code(E4, "question23"),
        py("question23(r)"),
        md("""
## Bonus — Question 24 : Branch and Bound contre Held-Karp (+5 pts)

La force brute essaie tous les ordres ; Branch and Bound coupe les branches déjà trop chères. Sur l'Annexe B2, on attend 32.

Les essais de cette cellule sont courts. Le benchmark complet, les 39 916 800 ordres de la tournée réelle et les courbes sont dans le [journal](../journal/journal.md) (`python -m experiences.bonus`, environ 3 minutes).
"""),
        code(EXACT, "force_brute", "branch_and_bound"),
        py("""
print("Annexe B2 :", force_brute(M_B2), branch_and_bound(M_B2))

M10 = [ligne[:10] for ligne in M[:10]]          # les 10 premiers points de l'entrepôt
essais = [("Force brute", lambda: force_brute(M10)), ("Branch and Bound", lambda: branch_and_bound(M10)),
          ("Branch and Bound, borne plus fine", lambda: branch_and_bound(M10, borne_fine=True)),
          ("Held-Karp", lambda: (*held_karp(M10), held_karp.nb_etats))]
lignes = []
for nom, f in essais:
    (cout, _, taille), ms = chronometrer(f)
    lignes.append([nom, cout, taille, nombre(ms, 1)])
r.tableau(["Méthode (10 points)", "Coût", "Ordres, nœuds ou états", "Temps (ms)"], lignes)

cout, _, noeuds = branch_and_bound(M, borne_fine=True)
print("Tournée réelle, 12 points :", cout, "en", noeuds, "nœuds. Held-Karp :", optimum)
"""),

        # ----- Version 2 -----
        md("""
## Version 2 — Autonomie sous incertitude (extension, hors barème)

Même entrepôt, mais le robot ne connaît plus les prix des cases, et il peut glisser. Il refait 1 000 fois le trajet du quai au point 6.

`Monde` cache les prix. Les robots ont tous les mêmes trois méthodes, et `trajet` leur applique la même règle du jeu. `RobotAStar` réutilise notre `a_star` de la Question 9.
"""),
        code(VERSION2, "DIRECTIONS", "Monde", "RobotHasard", "RobotAStar", "RobotQ", "trajet", "jouer", "regret"),
        md("""
Un essai court, avec une seule graine et sans glissade. Les résultats complets (5 graines, glissades, réglages, courbes et flèches) sont dans le [journal](../journal/journal.md) (`python -m experiences.version2`, environ 7 minutes).
"""),
        py("""
monde = Monde(entrepot, POINTS[0], POINTS[6], p_glisse=0, rayon=1)
robots = [("Oracle", lambda rng: RobotAStar(monde, tout_connu=True)),
          ("A*, corrige sa carte", lambda rng: RobotAStar(monde)),
          ("Q-learning, γ = 1", lambda rng: RobotQ(monde, rng, gamma=1)),
          ("Marche au hasard", lambda rng: RobotHasard(monde, rng))]
_, cout_oracle, _ = a_star(entrepot, POINTS[0], POINTS[6], h_manhattan)      # sans glissade, c'est l'oracle
lignes = []
for nom, creer in robots:
    rng = random.Random(G)
    couts = [cout for cout, _, _ in jouer(monde, creer(rng), 1000, rng)]
    final = moyenne(couts[-100:])
    lignes.append([nom, couts[0], nombre(final, 1), nombre(100 * regret(final, cout_oracle), 1)])
r.tableau(["Robot", "Coût du 1er trajet", "Coût moyen des 100 derniers", "Regret (%)"], lignes)
"""),
    ]


def verifier():
    """Chaque fonction, classe et constante : présente une seule fois, identique à l'original."""
    contenu = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    recopies = {}
    for c in contenu["cells"]:
        texte = "".join(c["source"])
        if c["cell_type"] != "code":
            continue
        origine = texte.splitlines()[0][2:] if texte.startswith("# ") else None
        for n in ast.walk(ast.parse(texte)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                modules = [a.name for a in n.names] + [getattr(n, "module", None) or ""]
                assert not any(m.split(".")[0] in ("slp", "experiences", "tests") for m in modules), texte
        if origine not in SOURCES:
            continue
        lignes = texte.splitlines()
        for n in ast.parse(texte).body:
            if nom_de(n):
                cle = (origine, nom_de(n))
                assert cle not in recopies, f"{cle} est deux fois dans le notebook"
                recopies[cle] = "\n".join(lignes[n.lineno - 1:n.end_lineno])
    attendus = {(f, nom): texte for f in SOURCES for nom, texte in definitions(f).items()
                if nom not in EXCLUS.get(f, set())
                and not (f == "tests/outils_test.py" and nom == "G_TEST")}
    manquants, en_trop = set(attendus) - set(recopies), set(recopies) - set(attendus)
    differents = [cle for cle in recopies if cle in attendus and recopies[cle] != attendus[cle]]
    assert not (manquants or en_trop or differents), \
        f"manquants : {manquants} ; en trop : {en_trop} ; différents : {differents}"
    noms = [nom for (f, nom) in recopies]
    doubles = {n for n in noms if noms.count(n) > 1}
    return len(recopies), doubles


def main(args):
    if "--verifier" in args:
        total, doubles = verifier()
        print(f"{total} définitions identiques à l'original, chacune une seule fois. "
              f"Noms définis dans deux modules : {sorted(doubles) or 'aucun'}")
        return
    contenu = {
        "cells": [{"id": f"c{i:03d}", **c} for i, c in enumerate(cellules())],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5,
    }
    NOTEBOOK.write_text(json.dumps(contenu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(contenu['cells'])} cellules écrites dans {NOTEBOOK.relative_to(RACINE)}")


if __name__ == "__main__":
    main(sys.argv[1:])
