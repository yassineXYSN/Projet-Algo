"""Expériences — Partie 1 (Questions 2 à 5).

Produit les valeurs de contrôle et les dessins du journal en appelant les fonctions de slp/.

Lancement depuis la racine :
    python -m experiences.partie1
"""

from experiences.commun import Rapport, entrepot_groupe, nombre
from slp import config
from slp.recherche_aveugle import bfs, dfs
from slp.structures import File

CASES = [(l, c) for l in range(config.P) for c in range(config.Q)]


def question2(r):
    r.texte("## Question 2 : éléments déplacés entre les deux piles par defiler()")
    lignes = []
    for n in (10, 100, 1000):
        file = File()
        for x in range(n):
            file.enfiler(x)
        deplaces = []
        while not file.est_vide():
            deplaces.append(len(file.entree) if file.sortie.est_vide() else 0)
            file.defiler()
        lignes.append([n, max(deplaces), deplaces.count(0), nombre(sum(deplaces) / n)])
    r.tableau(["Éléments enfilés puis défilés", "Pire appel", "Appels sans aucun déplacement",
               "Déplacements par appel, en moyenne"], lignes)


def question3(r, labyrinthe):
    r.texte("## Question 3 : contrôles du labyrinthe parfait")
    atteintes = sum(bool(bfs(labyrinthe, (0, 0), case)[0]) for case in CASES)
    symetrique = all(a in labyrinthe.voisins(b) for a in CASES for b in labyrinthe.voisins(a))
    r.tableau(["Contrôle", "Attendu", "Obtenu"], [
        ["Passages ouverts", config.NB_PASSAGES_LABYRINTHE, labyrinthe.nb_passages()],
        ["Cases atteignables depuis (0, 0)", len(CASES), atteintes],
        ["voisins() symétrique", "oui", "oui" if symetrique else "non"],
    ])


def question4(r, labyrinthe, entrepot):
    r.texte("## Question 4 : ouverture des passages")
    k = config.nb_passages_a_ouvrir(config.graine())
    r.tableau(["Contrôle", "Attendu", "Obtenu"],
              [["Passages après ouverture", f"383 + {k} = {383 + k}", entrepot.nb_passages()]])
    r.texte("BFS et DFS sur les deux versions :")
    lignes = []
    for nom, e in (("labyrinthe parfait (k = 0)", labyrinthe), (f"entrepôt (k = {k})", entrepot)):
        for trajet, (i, j) in (("T1", config.T1), ("T2", config.T2)):
            largeur = bfs(e, config.POINTS[i], config.POINTS[j])
            profondeur = dfs(e, config.POINTS[i], config.POINTS[j])
            lignes.append([nom, trajet, len(largeur[0]) - 1, len(profondeur[0]) - 1,
                           "oui" if largeur[0] == profondeur[0] else "non"])
    r.tableau(["Plan", "Trajet", "BFS : pas", "DFS : pas", "Même chemin ?"], lignes)


def question5(r, labyrinthe, entrepot):
    r.texte("## Question 5 : coûts et affichage")
    couts = [entrepot.cout(case) for case in CASES]
    r.tableau(["Cases", "Attendu", "Obtenu"], [
        ["Encombrées (coût 3)", config.NB_CASES_ENCOMBREES, couts.count(3)],
        ["Glissantes (coût 2)", config.NB_CASES_GLISSANTES, couts.count(2)],
        ["Ordinaires (coût 1)", len(CASES) - config.NB_CASES_ENCOMBREES - config.NB_CASES_GLISSANTES,
         couts.count(1)],
    ])
    for e, titre, fichier in ((labyrinthe, "Labyrinthe parfait (k = 0)", "q5_labyrinthe.png"),
                              (entrepot, "Entrepôt après ouverture des passages", "q5_entrepot.png")):
        fig = e.afficher()
        fig.axes[0].set_title(titre)
        r.figure(fig, fichier)


def main():
    r = Rapport("Partie 1 : résultats", "python -m experiences.partie1")
    labyrinthe = entrepot_groupe(ouvrir=False)
    entrepot = entrepot_groupe()
    question2(r)
    question3(r, labyrinthe)
    question4(r, labyrinthe, entrepot)
    question5(r, labyrinthe, entrepot)
    r.ecrire("partie1.md")


if __name__ == "__main__":
    main()
