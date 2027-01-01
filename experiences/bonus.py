"""Expériences — Bonus (Question 24) : force brute, Branch and Bound et Held-Karp.

Produit les tableaux et les courbes du journal en appelant les fonctions de slp/tsp_exact.py.
Écrit aussi tous les chiffres dans journal/resultats/bonus.json.

Lancement depuis la racine (environ 3 minutes) :
    python -m experiences.bonus
"""

import math
import random

import matplotlib.pyplot as plt

from experiences.commun import COULEURS, Rapport, chronometrer, ecrire_json, entrepot_groupe, nombre
from experiences.partie3 import G, fleches, moyenne
from slp import config
from slp.tsp_base import cout_tournee, instance_30, matrice_couts, plus_proche_voisin
from slp.tsp_exact import branch_and_bound, force_brute, held_karp

LIMITE_S = 60                          # temps maximal par exécution, donné par le sujet
TAILLES = [4, 6, 8, 10, 12, 14]
TAILLES_HELD_KARP = [15, 16, 17, 18]   # Held-Karp seul
TAILLE_MAX_BRUTE = 10                  # au-delà, seulement la tournée réelle de 12 points
NB_MATRICES = 5                        # matrices aléatoires par taille


def matrice_aleatoire(n, rng):
    """Matrice symétrique n x n, coûts entiers entre 1 et 100, diagonale à 0."""
    M = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            M[i][j] = M[j][i] = rng.randint(1, 100)
    return M


def mesurer_bb(M, **options):
    """(coût, nœuds, temps en ms) de Branch and Bound, ou None au-delà de la limite de temps."""
    try:
        (cout, _, noeuds), ms = chronometrer(lambda: branch_and_bound(M, limite_s=LIMITE_S, **options))
        return cout, noeuds, ms
    except TimeoutError:
        return None


def entier(x):
    """39916800 -> '39 916 800'."""
    return f"{round(x):,}".replace(",", " ")


def duree(ms):
    """Une durée lisible, ou '> 60 s' si la limite est dépassée."""
    if ms is None:
        return f"> {LIMITE_S} s"
    return f"{nombre(ms / 1000, 1)} s" if ms >= 1000 else f"{nombre(ms, 1 if ms >= 1 else 3)} ms"


def tournee_reelle(r, entrepot):
    """Les trois méthodes sur la vraie tournée de la Version 1 (12 points de l'entrepôt)."""
    r.texte("### La tournée réelle : les 12 points de l'entrepôt")
    M = matrice_couts(entrepot, config.POINTS)
    depart = plus_proche_voisin(M)
    r.texte(f"Départ : plus proche voisin, coût {cout_tournee(depart, M)}.")
    essais = [
        ("Force brute", "ordres", lambda: force_brute(M)),
        ("Branch and Bound", "nœuds", lambda: branch_and_bound(M)),
        ("Branch and Bound, sans le plus proche voisin", "nœuds", lambda: branch_and_bound(M, initialiser=False)),
        ("Branch and Bound, borne plus fine", "nœuds", lambda: branch_and_bound(M, borne_fine=True)),
        ("Held-Karp", "états", lambda: (*held_karp(M), held_karp.nb_etats)),
    ]
    resultats = []
    for nom, unite, f in essais:
        (cout, tournee, taille), ms = chronometrer(f)
        resultats.append({"methode": nom, "cout": cout, "tournee": tournee, "taille": taille,
                          "unite": unite, "ms": ms})
    r.tableau(["Méthode", "Coût", "Tournée", "Taille de la recherche", "Temps"],
              [[x["methode"], x["cout"], fleches(x["tournee"]), f"{entier(x['taille'])} {x['unite']}",
                duree(x["ms"])] for x in resultats])
    return {"n": len(M), "depart_plus_proche_voisin": cout_tournee(depart, M), "methodes": resultats}


def benchmark(r):
    """Temps moyen sur des matrices aléatoires symétriques, puis Held-Karp seul jusqu'à n = 18."""
    r.texte(f"### Benchmark : matrices aléatoires symétriques ({NB_MATRICES} par taille, coûts de 1 à 100)")
    rng = random.Random(G)
    resultats = []
    for n in TAILLES:
        matrices = [matrice_aleatoire(n, rng) for _ in range(NB_MATRICES)]
        hk = [chronometrer(lambda: held_karp(M)) for M in matrices]
        variantes = {nom: [mesurer_bb(M, **options) for M in matrices]
                     for nom, options in (("bb", {}), ("bb_sans_ppv", {"initialiser": False}),
                                          ("bb_fine", {"borne_fine": True}))}
        x = {"n": n, "ordres": math.factorial(n - 1), "hk_ms": moyenne([ms for _, ms in hk]),
             "hk_etats": held_karp.nb_etats, "formule": (n - 1) * 2 ** (n - 2)}
        for nom, mesures in variantes.items():
            finis = [m for m in mesures if m is not None]
            complet = len(finis) == NB_MATRICES
            x[f"{nom}_finis"] = len(finis)
            x[f"{nom}_ms"] = moyenne([m[2] for m in finis]) if complet else None
            x[f"{nom}_ms_max"] = max(m[2] for m in finis) if complet else None
            x[f"{nom}_noeuds"] = moyenne([m[1] for m in finis]) if complet else None
            x["memes_couts"] = x.get("memes_couts", True) and all(
                m is None or m[0] == cout for m, ((cout, _), _) in zip(mesures, hk))
        if n <= TAILLE_MAX_BRUTE:
            (cout, _, _), x["brute_ms"] = chronometrer(lambda: force_brute(matrices[0]))
            x["memes_couts"] = x["memes_couts"] and cout == hk[0][0][0]
        resultats.append(x)

    for n in TAILLES_HELD_KARP:
        _, ms = chronometrer(lambda: held_karp(matrice_aleatoire(n, rng)))
        resultats.append({"n": n, "hk_ms": ms, "hk_etats": held_karp.nb_etats,
                          "formule": (n - 1) * 2 ** (n - 2)})

    petits = [x for x in resultats if "bb_ms" in x]
    r.tableau(["n", "Force brute : ordres", "Force brute : temps", "B&B : nœuds", "B&B : temps",
               "B&B : pire temps", "Held-Karp : temps"],
              [[x["n"], entier(x["ordres"]), duree(x["brute_ms"]) if "brute_ms" in x else "non lancée",
                entier(x["bb_noeuds"]) if x["bb_noeuds"] else "—", duree(x["bb_ms"]), duree(x["bb_ms_max"]),
                duree(x["hk_ms"])] for x in petits])
    r.texte("Branch and Bound et Held-Karp (et la force brute quand elle est lancée) donnent le même coût optimal : "
            + ("oui, partout." if all(x["memes_couts"] for x in petits) else "NON, à vérifier."))
    r.texte("Nœuds visités en moyenne, selon le départ et la borne :")
    r.tableau(["n", "Sans le plus proche voisin", "Avec (version du sujet)", "Avec, et borne plus fine"],
              [[x["n"]] + [entier(x[c]) if x[c] else "—" for c in ("bb_sans_ppv_noeuds", "bb_noeuds", "bb_fine_noeuds")]
               for x in petits])
    r.texte("Mémoire de Held-Karp :")
    r.tableau(["n", "États dans le dictionnaire", "Formule (n − 1) · 2^(n − 2)", "Temps"],
              [[x["n"], entier(x["hk_etats"]), entier(x["formule"]), duree(x["hk_ms"])] for x in resultats])
    return resultats


def sur_entrepot(r, entrepot):
    """Branch and Bound sur les n premiers points de l'instance de 30 points (Question 18)."""
    r.texte("### Les mêmes tailles avec les coûts de l'entrepôt (n premiers points de l'instance de 30)")
    _, M30 = instance_30(entrepot)
    resultats = []
    for n in (8, 10, 12, 14):
        M = [ligne[:n] for ligne in M30[:n]]
        bb, fine = mesurer_bb(M), mesurer_bb(M, borne_fine=True)
        (cout, _), ms = chronometrer(lambda: held_karp(M))
        resultats.append({"n": n, "cout": cout, "hk_ms": ms,
                          "bb_noeuds": bb and bb[1], "bb_ms": bb and bb[2],
                          "bb_fine_noeuds": fine and fine[1], "bb_fine_ms": fine and fine[2]})
    r.tableau(["n", "Coût optimal", "B&B : nœuds", "B&B : temps", "B&B borne fine : nœuds",
               "B&B borne fine : temps", "Held-Karp : temps"],
              [[x["n"], x["cout"], entier(x["bb_noeuds"]) if x["bb_noeuds"] else "—", duree(x["bb_ms"]),
                entier(x["bb_fine_noeuds"]) if x["bb_fine_noeuds"] else "—", duree(x["bb_fine_ms"]),
                duree(x["hk_ms"])] for x in resultats])
    return resultats


def courbes(r, mesures, entrepot):
    fig, (gauche, droite) = plt.subplots(1, 2, figsize=(13, 5))
    series = [("Force brute", "brute_ms", "ordres"), ("Branch and Bound", "bb_ms", "bb_noeuds"),
              ("Held-Karp", "hk_ms", "hk_etats")]
    for (nom, temps, taille), couleur in zip(series, COULEURS):
        points = [x for x in mesures if x.get(temps) is not None]
        gauche.plot([x["n"] for x in points], [x[temps] / 1000 for x in points], "o-", color=couleur, label=nom)
        points = [x for x in mesures if x.get(taille) is not None]
        droite.plot([x["n"] for x in points], [x[taille] for x in points], "o-", color=couleur, label=nom)
    points = [x for x in entrepot if x["bb_ms"] is not None]
    gauche.plot([x["n"] for x in points], [x["bb_ms"] / 1000 for x in points], "s--", color=COULEURS[3],
                label="Branch and Bound, coûts de l'entrepôt")
    droite.plot([x["n"] for x in points], [x["bb_noeuds"] for x in points], "s--", color=COULEURS[3],
                label="Branch and Bound, coûts de l'entrepôt")
    gauche.axhline(LIMITE_S, color="black", linestyle=":", label=f"limite de {LIMITE_S} s")
    gauche.set_title("Temps (échelle logarithmique)")
    gauche.set_ylabel("secondes")
    droite.set_title("Ordres, nœuds ou états (échelle logarithmique)")
    for ax in (gauche, droite):
        ax.set_yscale("log")
        ax.set_xlabel("nombre de points n")
        ax.grid(alpha=0.25)
    fig.legend(*gauche.get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    r.figure(fig, "q24_temps.png")


def main():
    r = Rapport("Bonus : résultats", "python -m experiences.bonus")
    r.texte("## Question 24 : Branch and Bound contre Held-Karp")
    r.texte("Les temps dépendent de la machine ; les coûts, les nœuds et les états sont reproductibles.")
    entrepot = entrepot_groupe()
    reelle = tournee_reelle(r, entrepot)
    aleatoires = benchmark(r)
    entrepots = sur_entrepot(r, entrepot)
    courbes(r, aleatoires, entrepots)
    r.ecrire("bonus.md")
    ecrire_json("bonus.json", {"G": G, "limite_s": LIMITE_S, "matrices_par_taille": NB_MATRICES,
                               "tournee_reelle": reelle, "matrices_aleatoires": aleatoires,
                               "couts_entrepot": entrepots})


if __name__ == "__main__":
    main()
