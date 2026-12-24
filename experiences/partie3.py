"""Expériences — Partie 3 (Questions 12 à 18).

Produit les tableaux et les courbes du journal en appelant les fonctions de slp/.

Lancement depuis la racine :
    python -m experiences.partie3
"""

import random

import matplotlib.pyplot as plt

from experiences.commun import COULEURS, Rapport, chronometrer, entrepot_groupe, nombre
from slp import config
from slp.tsp_base import cout_tournee, instance_30, matrice_couts, plus_proche_voisin
from slp.tsp_exact import held_karp
from slp.tsp_genetique import algo_genetique
from slp.tsp_local import (calibrer_T0, descente_2opt, proba_metropolis, recuit_simule,
                           voisin_2opt, voisin_echange)

G = config.graine()
GRAINES = [G + i for i in range(10)]                      # G, G+1, ..., G+9
VOISINAGES = [("Échange", voisin_echange), ("2-opt", voisin_2opt)]
ALPHAS = [0.8, 0.95, 0.995]
N_PALIER = 20
TAUX_MUTATION = [0.01, 0.1, 0.3, 0.8]


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


def fleches(tournee):
    return " → ".join(str(i) for i in tournee + [0])


def tournee_aleatoire(n, rng):
    zones = list(range(1, n))
    rng.shuffle(zones)
    return [0] + zones


def temperature_initiale(M, voisinage):
    return calibrer_T0(M, plus_proche_voisin(M), voisinage, random.Random(G))


def lancer_recuit(M, T0, alpha, voisinage, graine):
    return recuit_simule(M, T0, alpha, N_PALIER, voisinage, random.Random(graine))


def lancer_genetique(M, p_mut, graine, n_elite=2):
    """Réglages du sujet : population 60, 300 générations, tournoi de 3, élite de 2."""
    return algo_genetique(M, 60, 300, p_mut, 3, n_elite, random.Random(graine))


def compter_appels_a_star(entrepot, points):
    """Renvoie (matrice, nombre d'appels à a_star faits par matrice_couts)."""
    appels = 0
    noms = matrice_couts.__globals__          # les noms que matrice_couts utilise
    original = noms["a_star"]

    def a_star_compte(*args):
        nonlocal appels
        appels += 1
        return original(*args)

    noms["a_star"] = a_star_compte
    try:
        return matrice_couts(entrepot, points), appels
    finally:
        noms["a_star"] = original


def question12(r, entrepot):
    r.texte("## Question 12 : la matrice des coûts")
    points = config.POINTS
    M, appels = compter_appels_a_star(entrepot, points)
    n = len(M)
    r.tableau(["M[i][j]"] + [f"j = {j}" for j in range(n)], [[f"i = {i}"] + M[i] for i in range(n)])
    differents = [(i, j) for i in range(n) for j in range(i + 1, n) if M[i][j] != M[j][i]]
    relation = all(M[i][j] - M[j][i] == entrepot.cout(points[j]) - entrepot.cout(points[i])
                   for i in range(n) for j in range(n))
    r.texte(f"- Appels à A* : {appels}\n"
            f"- Couples (i, j), i < j, avec M[i][j] ≠ M[j][i] : {len(differents)} sur {n * (n - 1) // 2}\n"
            f"- Relation M[i][j] − M[j][i] = cout(j) − cout(i) vérifiée partout : {'oui' if relation else 'non'}")
    r.texte("Couples concernés : " + ", ".join(str(c) for c in differents))
    return M


def question13(r, M):
    r.texte("## Question 13 : le plus proche voisin")
    tournee = plus_proche_voisin(M)
    r.texte(f"Tournée : {fleches(tournee)}, coût {cout_tournee(tournee, M)}")


def question14(r, M):
    r.texte("## Question 14 : Held-Karp")
    (optimum, tournee), ms = chronometrer(lambda: held_karp(M))
    n = len(M)
    r.texte(f"- Optimum : {optimum}, tournée {fleches(tournee)}\n"
            f"- États dans le dictionnaire : {held_karp.nb_etats}, "
            f"formule (n − 1) · 2^(n − 2) = {(n - 1) * 2 ** (n - 2)}\n"
            f"- Temps : {nombre(ms, 1)} ms")
    return optimum


def question15(r, M, optimum):
    r.texte("## Question 15 : descente 2-opt depuis 10 tournées aléatoires")
    rng = random.Random(G)
    lignes = []
    for essai in range(1, 11):
        depart = tournee_aleatoire(len(M), rng)
        arrivee = descente_2opt(depart, M)
        cout = cout_tournee(arrivee, M)
        lignes.append([essai, cout_tournee(depart, M), cout, "oui" if cout == optimum else "non"])
    r.tableau(["Essai", "Coût de départ", "Coût final", "Optimum atteint ?"], lignes)
    r.texte(f"Optimum atteint {sum(x[3] == 'oui' for x in lignes)} fois sur 10.")


def question16(r, M):
    r.texte("## Question 16 : recuit simulé")
    T0 = {nom: temperature_initiale(M, v) for nom, v in VOISINAGES}
    r.texte("a. Température initiale : " + ", ".join(f"{nom} T0 = {nombre(t, 1)}" for nom, t in T0.items()))
    r.texte("c. Coût moyen sur 10 graines (G à G+9), n_palier = 20 :")
    lignes = []
    for nom, voisinage in VOISINAGES:
        couts = [moyenne([cout_tournee(lancer_recuit(M, T0[nom], a, voisinage, g)[0], M) for g in GRAINES])
                 for a in ALPHAS]
        lignes.append([nom] + [nombre(c, 1) for c in couts])
    r.tableau(["Voisinage"] + [f"α = {nombre(a, 3)}" for a in ALPHAS], lignes)

    r.texte("d. Coût courant au fil des itérations (voisin_2opt, graine G) :")
    fig, ax = plt.subplots(figsize=(10, 5))
    for alpha, couleur in reversed(list(zip(ALPHAS, COULEURS))):  # la plus longue dessous
        _, historique = lancer_recuit(M, T0["2-opt"], alpha, voisin_2opt, G)
        ax.plot(range(1, len(historique) + 1), historique, color=couleur, linewidth=1.2,
                 label=f"α = {nombre(alpha, 3)} ({len(historique) - 1} itérations)")
    ax.set_xscale("log")
    ax.set_xlabel("itération (échelle logarithmique)")
    ax.set_ylabel("coût courant")
    ax.set_title("Recuit simulé : coût courant selon le refroidissement")
    ax.grid(alpha=0.25)
    ax.legend()
    r.figure(fig, "q16_recuit.png")
    r.texte("Probabilité d'accepter ΔE = 5 : "
            + ", ".join(f"T = {T} → {nombre(proba_metropolis(5, T), 4)}" for T in (100, 10, 1)))


def question17(r, M):
    r.texte("## Question 17 : algorithme génétique (graine G)")
    fig, (haut, bas) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    lignes = []
    for p_mut, couleur in zip(TAUX_MUTATION, COULEURS):
        tournee, couts, diversites = lancer_genetique(M, p_mut, G)
        final = cout_tournee(tournee, M)
        lignes.append([nombre(p_mut), final, couts.index(final), diversites[0], diversites[-1],
                       nombre(moyenne(diversites), 1)])
        haut.plot(couts, color=couleur, linewidth=2, label=f"p_mut = {nombre(p_mut)}")
        bas.plot(diversites, color=couleur, linewidth=1.5, label=f"p_mut = {nombre(p_mut)}")
    r.tableau(["p_mut", "Meilleur coût", "Atteint à la génération", "Diversité au départ",
               "Diversité à la fin", "Diversité moyenne"], lignes)
    haut.set_ylabel("meilleur coût")
    haut.set_title("Algorithme génétique : meilleur coût et diversité selon p_mut")
    bas.set_ylabel("diversité (tournées distinctes sur 60)")
    bas.set_xlabel("génération")
    for ax in (haut, bas):
        ax.grid(alpha=0.25)
    haut.legend()
    r.figure(fig, "q17_genetique.png")

    r.texte("Rôle de l'élitisme avec p_mut = 0,8 (moyenne sur 10 graines, G à G+9) :")
    lignes = []
    for n_elite in (2, 0):
        essais = [lancer_genetique(M, 0.8, g, n_elite) for g in GRAINES]
        remontees = [sum(b > a for a, b in zip(couts, couts[1:])) for _, couts, _ in essais]
        lignes.append([n_elite, nombre(moyenne([couts[-1] for _, couts, _ in essais]), 1),
                       nombre(moyenne([min(couts) for _, couts, _ in essais]), 1),
                       nombre(moyenne(remontees), 1)])
    r.tableau(["Élite", "Meilleur coût de la dernière génération", "Meilleur coût rencontré",
               "Générations où le meilleur coût remonte"], lignes)


def comparer(r, M, optimum=None):
    """Tableau de la Question 18 pour une instance. Sans optimum : meilleure tournée connue."""
    def mesurer(f):
        """[(coût, temps en ms)] pour les 10 graines."""
        resultats = [chronometrer(lambda: f(g)) for g in GRAINES]
        return [(cout_tournee(tournee, M), ms) for tournee, ms in resultats]

    def meilleure_configuration(configurations):
        """Celle du plus petit coût moyen (à égalité, la première de la liste)."""
        essais = [(nom, mesurer(f)) for nom, f in configurations]
        return min(essais, key=lambda x: moyenne([c for c, _ in x[1]])), essais

    T0 = {nom: temperature_initiale(M, v) for nom, v in VOISINAGES}
    recuits = [(f"{nom}, α = {nombre(a, 3)}",
                lambda g, nom=nom, v=v, a=a: lancer_recuit(M, T0[nom], a, v, g)[0])
               for nom, v in VOISINAGES for a in ALPHAS]
    genetiques = [(f"p_mut = {nombre(p)}", lambda g, p=p: lancer_genetique(M, p, g)[0]) for p in TAUX_MUTATION]

    (nom_recuit, recuit), tous_recuits = meilleure_configuration(recuits)
    (nom_gen, genetique), tous_genetiques = meilleure_configuration(genetiques)
    mesures = [
        ("Plus proche voisin", mesurer(lambda g: plus_proche_voisin(M))),
        ("Descente 2-opt (départ aléatoire)",
         mesurer(lambda g: descente_2opt(tournee_aleatoire(len(M), random.Random(g)), M))),
        (f"Recuit simulé ({nom_recuit})", recuit),
        (f"Algorithme génétique ({nom_gen})", genetique),
    ]
    if optimum is not None:
        reference = optimum
        mesures.append(("Held-Karp", mesurer(lambda g: held_karp(M)[1])))
        r.texte(f"Référence : optimum de Held-Karp, coût {reference}.")
    else:
        reference = min(c for _, m in mesures + tous_recuits + tous_genetiques for c, _ in m)
        r.texte(f"Référence : meilleure tournée connue (toutes méthodes et configurations), coût {reference}.")
    r.texte("Choix des configurations (écart moyen en % sur les 10 graines) :")
    r.tableau(["Configuration", "Écart moyen (%)"],
              [[nom, nombre(100 * (moyenne([c for c, _ in m]) - reference) / reference)]
               for nom, m in tous_recuits + tous_genetiques])
    lignes = []
    for nom, mesure in mesures:
        ecarts = [100 * (c - reference) / reference for c, _ in mesure]
        lignes.append([nom, nombre(moyenne(ecarts)), nombre(min(ecarts)), nombre(max(ecarts)),
                       nombre(moyenne([ms for _, ms in mesure]))])
    r.tableau(["Méthode", "Écart moyen (%)", "Meilleur écart (%)", "Pire écart (%)", "Temps moyen (ms)"],
              lignes)


def question18(r, entrepot, M, optimum):
    r.texte("## Question 18 : comparaison finale (10 graines, G à G+9)")
    r.texte("Les temps dépendent de la machine ; les écarts sont reproductibles.")
    r.texte("### Instance de 12 points")
    comparer(r, M, optimum)
    r.texte("### Instance de 30 points")
    _, M30 = instance_30(entrepot)
    comparer(r, M30)
    essai_60_zones(r, entrepot)


def essai_60_zones(r, entrepot):
    """Pour l'analyse : mêmes méthodes sur le quai et 60 zones (12 points d'intérêt + 49 cases libres)."""
    r.texte("### Essai à 60 zones, pour l'analyse (10 lancements par méthode, graines G à G+9)")
    libres = [(l, c) for l in range(entrepot.lignes) for c in range(entrepot.colonnes)
              if (l, c) not in config.POINTS]
    points = config.POINTS + random.Random(G).sample(libres, 49)
    M, ms_matrice = chronometrer(lambda: matrice_couts(entrepot, points))
    T0 = temperature_initiale(M, voisin_2opt)
    methodes = [
        ("Plus proche voisin", lambda g: plus_proche_voisin(M)),
        ("Descente 2-opt (départ aléatoire)",
         lambda g: descente_2opt(tournee_aleatoire(len(M), random.Random(g)), M)),
        ("Recuit simulé (2-opt, α = 0,995)", lambda g: lancer_recuit(M, T0, 0.995, voisin_2opt, g)[0]),
        ("Recuit simulé (2-opt, α = 0,999)", lambda g: lancer_recuit(M, T0, 0.999, voisin_2opt, g)[0]),
        ("Algorithme génétique (p_mut = 0,1)", lambda g: lancer_genetique(M, 0.1, g)[0]),
    ]
    lignes = []
    for nom, f in methodes:
        tournees, ms = chronometrer(lambda: [f(g) for g in GRAINES])
        couts = [cout_tournee(t, M) for t in tournees]
        lignes.append([nom, nombre(moyenne(couts), 1), min(couts), max(couts), nombre(ms / 1000, 2)])
    r.texte(f"Matrice {len(M)} × {len(M)} : {nombre(ms_matrice / 1000, 1)} s, à calculer une seule fois.")
    r.tableau(["Méthode", "Coût moyen", "Meilleur coût", "Pire coût", "Temps des 10 lancements (s)"], lignes)


def main():
    r = Rapport("Partie 3 : résultats", "python -m experiences.partie3")
    entrepot = entrepot_groupe()
    M = question12(r, entrepot)
    question13(r, M)
    optimum = question14(r, M)
    question15(r, M, optimum)
    question16(r, M)
    question17(r, M)
    question18(r, entrepot, M, optimum)
    r.ecrire("partie3.md")


if __name__ == "__main__":
    main()
