"""Expériences — Partie 2 (Questions 6 à 11).

Produit les tableaux et les figures du journal en appelant les fonctions de slp/.
Une fonction pas encore écrite (NotImplementedError) donne « en attente » dans les tableaux :
dès qu'elle existe, relancer le script suffit.

Lancement depuis la racine :
    python -m experiences.partie2
"""

from experiences.commun import (EN_ATTENTE, Rapport, chronometrer, entrepot_groupe, essayer,
                                nombre)
from slp import config
from slp.recherche_aveugle import bfs, dfs
from slp.recherche_informee import (a_star, cout_uniforme, glouton, h_euclide, h_manhattan,
                                    h_nulle, h_tchebychev)

TRAJETS = {"T1": config.T1, "T2": config.T2}

# Les 9 lignes du tableau de la Question 11, dans l'ordre du sujet
METHODES = [
    ("BFS", bfs),
    ("DFS", dfs),
    ("Coût uniforme", cout_uniforme),
    ("Glouton (Manhattan)", lambda e, d, a: glouton(e, d, a, h_manhattan)),
    ("A* (h nulle)", lambda e, d, a: a_star(e, d, a, h_nulle)),
    ("A* (Tchebychev)", lambda e, d, a: a_star(e, d, a, h_tchebychev)),
    ("A* (Euclide)", lambda e, d, a: a_star(e, d, a, h_euclide)),
    ("A* (Manhattan)", lambda e, d, a: a_star(e, d, a, h_manhattan)),
    ("A* pondéré (Manhattan, w = 2)", lambda e, d, a: a_star(e, d, a, h_manhattan, w=2)),
]


def cases(trajet):
    i, j = trajet
    return config.POINTS[i], config.POINTS[j]


def tous_les_trajets():
    """Les 12 x 11 = 132 trajets entre deux points d'intérêt différents."""
    n = len(config.POINTS)
    return [(i, j) for i in range(n) for j in range(n) if i != j]


def lancer(methode, entrepot, trajet):
    """(chemin, cout, nb_explores), ou None si la méthode n'est pas encore écrite."""
    return essayer(lambda: methode(entrepot, *cases(trajet)))


def cout_optimal(entrepot, trajet):
    """Coût minimal : A* avec h nulle (vérifié égal au coût uniforme dans la Question 8)."""
    return a_star(entrepot, *cases(trajet), h_nulle)[1]


class Espion:
    """Même interface que l'entrepôt, mais note les cases développées (pour les dessiner)."""

    def __init__(self, entrepot):
        self.entrepot = entrepot
        self.explorees = []

    def voisins(self, case):
        if case not in self.explorees:
            self.explorees.append(case)
        return self.entrepot.voisins(case)

    def cout(self, case):
        return self.entrepot.cout(case)


def question6(r, entrepot):
    r.texte("## Question 6 : le chemin de BFS est-il aussi le moins coûteux ?")
    exemples = []
    for i, j in tous_les_trajets():
        resultat = lancer(bfs, entrepot, (i, j))
        if resultat is None:
            r.texte(f"`bfs` : {EN_ATTENTE}.")
            return
        chemin, cout, _ = resultat
        chemin_opt, cout_opt, _ = a_star(entrepot, *cases((i, j)), h_nulle)
        if cout > cout_opt:
            exemples.append((cout - cout_opt, i, j, len(chemin) - 1, cout, len(chemin_opt) - 1, cout_opt))
    r.texte(f"Contre-exemples : {len(exemples)} trajets sur {len(tous_les_trajets())} entre points d'intérêt.")
    exemples.sort(key=lambda x: (-x[0], x[1], x[2]))
    r.tableau(["Trajet", "BFS : pas", "BFS : coût", "Optimal : pas", "Optimal : coût"],
              [(f"{i} → {j}", pas, cout, pas_opt, cout_opt)
               for _, i, j, pas, cout, pas_opt, cout_opt in exemples[:3]])


def question7(r, entrepot, labyrinthe):
    r.texte("## Question 7 (et comparaison de la Question 4) : longueur des chemins de BFS et DFS")
    lignes = []
    for nom, e in (("labyrinthe parfait (k = 0)", labyrinthe), ("notre entrepôt (k > 0)", entrepot)):
        for t, trajet in TRAJETS.items():
            resultats = [lancer(f, e, trajet) for f in (bfs, dfs)]
            lignes.append([nom, t] + [EN_ATTENTE if x is None else len(x[0]) - 1 for x in resultats])
    r.tableau(["Plan", "Trajet", "BFS : pas", "DFS : pas"], lignes)


def question8(r, entrepot):
    r.texte("## Question 8 : coût uniforme contre BFS, sur les 132 trajets entre points d'intérêt")
    trajets = tous_les_trajets()
    dijkstra = [lancer(cout_uniforme, entrepot, t) for t in trajets]
    largeur = [lancer(bfs, entrepot, t) for t in trajets]
    if None in dijkstra or None in largeur:
        r.texte(f"`cout_uniforme` ou `bfs` : {EN_ATTENTE}.")
        return
    optimaux = [cout_optimal(entrepot, t) for t in trajets]
    lignes = []
    for nom, resultats in (("BFS", largeur), ("Coût uniforme", dijkstra)):
        ecarts = [x[1] - opt for x, opt in zip(resultats, optimaux)]
        lignes.append([nom, sum(e == 0 for e in ecarts), sum(e > 0 for e in ecarts), max(ecarts)])
    r.tableau(["Méthode", "Trajets au coût minimal", "Trajets trop chers", "Pire surcoût"], lignes)


def question9(r, entrepot):
    r.texte("## Question 9 : cases explorées par A* selon l'heuristique")
    heuristiques = [("h_nulle", h_nulle), ("h_tchebychev", h_tchebychev),
                    ("h_euclide", h_euclide), ("h_manhattan", h_manhattan)]
    lignes = []
    for nom, h in heuristiques:
        t1, t2 = (a_star(entrepot, *cases(t), h) for t in TRAJETS.values())
        tous = [a_star(entrepot, *cases(t), h) for t in tous_les_trajets()]
        moyenne = sum(x[2] for x in tous) / len(tous)
        lignes.append([nom, t1[1], t1[2], t2[1], t2[2], nombre(moyenne, 1)])
    r.tableau(["Heuristique", "T1 coût", "T1 explorées", "T2 coût", "T2 explorées",
               "Explorées en moyenne (132 trajets)"], lignes)


def question10(r, entrepot):
    r.texte("## Question 10 : glouton et A* pondéré (w = 2), rapport coût trouvé / coût optimal")
    methodes = [("Glouton (Manhattan)", METHODES[3][1], "aucune garantie"),
                ("A* pondéré (Manhattan, w = 2)", METHODES[8][1], "≤ 2")]
    trajets = list(TRAJETS.values()) + tous_les_trajets()
    lignes = []
    for nom, f, borne in methodes:
        rapports = [lancer(f, entrepot, t)[1] / cout_optimal(entrepot, t) for t in trajets]
        lignes.append([nom, nombre(rapports[0]), nombre(rapports[1]), nombre(max(rapports)), borne])
    r.tableau(["Méthode", "T1", "T2", "Pire rapport (132 trajets)", "Borne théorique"], lignes)


def question11(r, entrepot):
    r.texte("## Question 11 : comparaison des méthodes")
    lignes, temps = [], []
    for nom, f in METHODES:
        ligne, durees, optimal = [nom], [nom], True
        for trajet in TRAJETS.values():
            resultat = lancer(f, entrepot, trajet)
            if resultat is None:
                ligne += [EN_ATTENTE] * 3
                durees.append(EN_ATTENTE)
                optimal = None
                continue
            chemin, cout, explores = resultat
            ligne += [len(chemin) - 1, cout, explores]
            essais = [chronometrer(lambda: f(entrepot, *cases(trajet)))[1] for _ in range(20)]
            durees.append(nombre(min(essais)))
            optimal = optimal and cout == cout_optimal(entrepot, trajet)
        ligne.append(EN_ATTENTE if optimal is None else "oui" if optimal else "non")
        lignes.append(ligne)
        temps.append(durees)
    r.tableau(["Méthode", "T1 pas", "T1 coût", "T1 explorées", "T2 pas", "T2 coût", "T2 explorées",
               "Optimal en coût ?"], lignes)
    r.texte("Temps d'une requête (meilleur de 20 essais, dépend de la machine) :")
    r.tableau(["Méthode", "T1 (ms)", "T2 (ms)"], temps)

    for nom, f, fichier in (("BFS", bfs, "bfs"), ("A* (Manhattan)", METHODES[7][1], "a_star")):
        for t, trajet in TRAJETS.items():
            espion = Espion(entrepot)
            resultat = lancer(f, espion, trajet)
            if resultat is None:
                r.texte(f"Figure {nom}, {t} : {EN_ATTENTE}.")
                continue
            chemin, cout, explores = resultat
            fig = entrepot.afficher(chemins=[chemin], explores=espion.explorees + [chemin[-1]])
            fig.axes[0].set_title(f"{nom}, {t} : {len(chemin) - 1} pas, coût {cout}, {explores} cases explorées")
            r.figure(fig, f"q11_{fichier}_{t}.png")


def main():
    r = Rapport("Partie 2 : résultats", "python -m experiences.partie2")
    entrepot = entrepot_groupe()
    labyrinthe = entrepot_groupe(ouvrir=False)
    question6(r, entrepot)
    question7(r, entrepot, labyrinthe)
    question8(r, entrepot)
    question9(r, entrepot)
    question10(r, entrepot)
    question11(r, entrepot)
    r.ecrire("partie2.md")


if __name__ == "__main__":
    main()
