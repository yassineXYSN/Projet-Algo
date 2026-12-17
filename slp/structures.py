"""Partie 1.1 : structures de données (Questions 1 et 2). Bloc B1 (Option B) ; Membre 1 dans le plan actuel.

À REMPLIR : chaque méthode ci-dessous lève NotImplementedError. Remplacez ce `raise` par votre code.
Les exemples des docstrings montrent ce que la méthode doit faire ; ils ne disent pas comment.

Contraintes du sujet :
  - la Pile repose sur une liste Python (le module collections.deque est interdit) ;
  - la File n'utilise que deux objets Pile (une pile d'entrée et une pile de sortie) ;
  - Question 1 : écrire au moins trois tests de la Pile (tests/test_structures.py, à compléter).

Tests : python -m unittest tests.test_structures
"""


class Pile:
    """Pile LIFO, Last In First Out (Question 1, 1 pt).

    Exemple complet :
        >>> p = Pile()
        >>> p.est_vide()
        True
        >>> p.empiler(1); p.empiler(2); p.empiler(3)
        >>> len(p)
        3
        >>> p.sommet()        # regarde sans retirer
        3
        >>> p.depiler()       # le dernier entré sort le premier
        3
        >>> p.depiler()
        2
        >>> len(p)
        1
    """

    def __init__(self):
        """Crée une pile vide (le stockage interne est une liste Python).

        Exemple : Pile() -> une pile de longueur 0 ; est_vide() renvoie True.
        """
        raise NotImplementedError

    def empiler(self, x):
        """Ajoute x au sommet. Ne renvoie rien.

        Exemple : pile vide, empiler('a') puis empiler('b') -> sommet() == 'b' et len == 2.
        Accepte n'importe quelle valeur (int, tuple comme (3, 5), chaîne...).
        """
        raise NotImplementedError

    def depiler(self):
        """Retire et renvoie l'élément du sommet. Lève IndexError si la pile est vide.

        Exemple : après empiler(1), empiler(2) :
            depiler() -> 2, puis depiler() -> 1, puis depiler() -> IndexError.
        """
        raise NotImplementedError

    def sommet(self):
        """Renvoie l'élément du sommet sans le retirer. Lève IndexError si la pile est vide.

        Exemple : après empiler((0, 0)), empiler((0, 1)) :
            sommet() -> (0, 1), et len reste 2.
            Pile().sommet() -> IndexError.
        """
        raise NotImplementedError

    def est_vide(self):
        """Renvoie True si la pile ne contient aucun élément, False sinon.

        Exemple : Pile().est_vide() -> True ; après empiler(5) -> False ; après depiler() -> True.
        """
        raise NotImplementedError

    def __len__(self):
        """Renvoie le nombre d'éléments (permet d'écrire len(p)).

        Exemple : 0 pour une pile neuve ; 3 après trois empiler ; 2 après un depiler de plus.
        """
        raise NotImplementedError


class File:
    """File FIFO, First In First Out, construite uniquement avec deux Pile (Question 2, 2 pts).

    Elle servira au BFS. À justifier dans le journal : pourquoi defiler() est en O(1) amorti,
    même si un appel isolé peut coûter O(n).

    Exemple complet (séquence mélangée, c'est le cas qui piège) :
        >>> f = File()
        >>> f.enfiler(1); f.enfiler(2)
        >>> f.defiler()       # le premier entré sort le premier
        1
        >>> f.enfiler(3); f.enfiler(4)
        >>> len(f)
        3
        >>> f.defiler(), f.defiler(), f.defiler()
        (2, 3, 4)
        >>> f.est_vide()
        True
    """

    def __init__(self):
        """Crée une file vide, faite de deux objets Pile et de rien d'autre.

        Exemple : File() -> len == 0 ; est_vide() renvoie True.
        """
        raise NotImplementedError

    def enfiler(self, x):
        """Ajoute x en queue. Ne renvoie rien.

        Exemple : file vide, enfiler('a'), enfiler('b'), enfiler('c') -> len == 3,
        et les defiler() suivants rendront 'a', puis 'b', puis 'c'.
        """
        raise NotImplementedError

    def defiler(self):
        """Retire et renvoie l'élément de tête. Lève IndexError si la file est vide (convention d'équipe).

        Exemple : après enfiler(10), enfiler(20) :
            defiler() -> 10 ; enfiler(30) ; defiler() -> 20 ; defiler() -> 30 ; defiler() -> IndexError.
        """
        raise NotImplementedError

    def est_vide(self):
        """Renvoie True si la file ne contient aucun élément.

        Exemple : File().est_vide() -> True ; après enfiler(1) -> False ; après defiler() -> True.
        """
        raise NotImplementedError

    def __len__(self):
        """Renvoie le nombre d'éléments, quelle que soit la pile où ils se trouvent.

        Exemple : enfiler(1), enfiler(2), defiler(), enfiler(3) -> len == 2.
        """
        raise NotImplementedError
