"""Partie 4 : le rayonnage (Questions 19 à 23).

Responsables : Membre 7 (CSP, rayonnage, backtracking), Membre 2 (ac3, contrainte caméra).
Une contrainte binaire est un triplet (X, Y, fonction) où fonction(valeur_X, valeur_Y) renvoie un booléen.
Les contraintes unaires réduisent directement les domaines.
"""

# Ordre imposé pour le backtracking simple (Question 20)
VARIABLES = ["FR", "UR", "CH", "LO", "FG", "EL", "VR"]
EMPLACEMENTS = list(range(1, 10))


class CSP:
    """Problème de satisfaction de contraintes générique (Question 19)."""

    def __init__(self, variables, domaines, contraintes):
        """variables : liste de noms ; domaines : dict nom -> liste de valeurs ;
        contraintes : liste de triplets (X, Y, fonction)."""
        raise NotImplementedError

    def voisins(self, variable):
        """Renvoie les variables liées à variable par au moins une contrainte."""
        raise NotImplementedError

    def copie(self):
        """Renvoie une copie indépendante (domaines copiés) pour ne pas abîmer l'original."""
        raise NotImplementedError


def rayonnage():
    """Question 19 : renvoie le CSP des 7 palettes sur les emplacements 1 à 9 avec les 11 règles.

    Seul endroit à modifier si le jury ajoute une règle de rangement.
    """
    raise NotImplementedError


def rayonnage_camera():
    """Question 23 (Membre 2) : le rayonnage plus FR, UR, EL dans {1, 2}."""
    raise NotImplementedError


def verifier(affectation):
    """Renvoie True si affectation (dict palette -> emplacement) respecte les 11 règles.

    Vérificateur indépendant du solveur, utilisé par les tests.
    """
    raise NotImplementedError


def backtracking(csp, mrv=False, fc=False, toutes=False):
    """Questions 20 et 21 : renvoie (solution, stats).

    solution : dict variable -> valeur, ou None ; stats : {"noeuds": int, "retours": int, "solutions": int}.
    mrv=False : variables dans l'ordre VARIABLES, valeurs croissantes.
    mrv=True : moins de valeurs possibles d'abord, à égalité le plus de contraintes (degré).
    fc=True : forward checking. toutes=True : compter toutes les solutions.
    Contrôle : le nombre de solutions est identique pour toutes les variantes.
    """
    raise NotImplementedError


def ac3(csp):
    """Question 22 (Membre 2) : rend tous les arcs cohérents en réduisant csp en place.

    Renvoie False si un domaine devient vide, True sinon.
    """
    raise NotImplementedError
