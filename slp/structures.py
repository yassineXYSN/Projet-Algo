"""Partie 1.1 : structures de données (Questions 1 et 2). Responsable : Membre 1.

Contraintes du sujet : la Pile repose sur une liste Python (collections.deque interdit),
la File n'utilise que deux objets Pile.
"""


class Pile:
    """Pile LIFO (Question 1)."""

    def __init__(self):
        raise NotImplementedError

    def empiler(self, x):
        """Ajoute x au sommet. Ne renvoie rien."""
        raise NotImplementedError

    def depiler(self):
        """Retire et renvoie l'élément du sommet. Lève IndexError si la pile est vide."""
        raise NotImplementedError

    def sommet(self):
        """Renvoie l'élément du sommet sans le retirer. Lève IndexError si la pile est vide."""
        raise NotImplementedError

    def est_vide(self):
        """Renvoie True si la pile ne contient aucun élément."""
        raise NotImplementedError

    def __len__(self):
        """Renvoie le nombre d'éléments."""
        raise NotImplementedError


class File:
    """File FIFO construite uniquement avec deux Pile (Question 2).

    À justifier dans le journal : pourquoi defiler() est en O(1) amorti.
    """

    def __init__(self):
        raise NotImplementedError

    def enfiler(self, x):
        """Ajoute x en queue. Ne renvoie rien."""
        raise NotImplementedError

    def defiler(self):
        """Retire et renvoie l'élément de tête. Lève IndexError si la file est vide (convention d'équipe)."""
        raise NotImplementedError

    def est_vide(self):
        """Renvoie True si la file ne contient aucun élément."""
        raise NotImplementedError

    def __len__(self):
        """Renvoie le nombre d'éléments."""
        raise NotImplementedError
