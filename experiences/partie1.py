"""Expériences — Partie 1 (bloc B1 ; M1 et M2 dans le plan actuel).

Ce script produit les tableaux et figures du journal pour les Questions 1 à 5.
À REMPLIR : les fonctions ci-dessous lèvent NotImplementedError. Ce ne sont pas des algorithmes
notés : elles appellent vos fonctions de slp/ et mettent les résultats en forme.

Règles : graine G lue dans slp.config, figures enregistrées dans journal/figures/.
Lancement depuis la racine du dépôt :
    python -m experiences.partie1
"""

from slp import config  # noqa: F401


def construire_entrepot(g, ouvrir=True):
    """Construit l'entrepôt du groupe : Entrepot(P, Q, g), generer_dfs(), puis ouvrir_passages(k) si ouvrir.

    Exemples :
        construire_entrepot(2026, ouvrir=False).nb_passages() -> 383
        construire_entrepot(2026).nb_passages()               -> 434   (k = 51 pour G = 2026)
    """
    raise NotImplementedError


def controles_partie1(g):
    """Renvoie les valeurs de contrôle de la Partie 1, pour le journal.

    Exemple avec G = 2026 :
        controles_partie1(2026) -> {
            "passages_labyrinthe": 383,
            "k": 51,
            "passages_entrepot": 434,
            "cases_cout_3": 22,
            "cases_cout_2": 18,
            "cases_cout_1": 344,     # 384 - 22 - 18
        }
    """
    raise NotImplementedError


def figures_partie1(g):
    """Enregistre les figures de la Question 5 avec Entrepot.afficher().

    Sortie attendue :
        journal/figures/labyrinthe.png   le labyrinthe parfait (k = 0)
        journal/figures/entrepot.png     l'entrepôt après ouverture des k passages (comme la Figure 2)
    Renvoie la liste des chemins de fichiers écrits, par exemple
        ["journal/figures/labyrinthe.png", "journal/figures/entrepot.png"]
    """
    raise NotImplementedError


def main():
    g = config.graine()
    print(controles_partie1(g))
    print(figures_partie1(g))


if __name__ == "__main__":
    main()
