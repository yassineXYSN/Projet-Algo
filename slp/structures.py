
class Node:
    def __init__(self, val= None, next= None):
        self.val = val
        self.next = next

class Pile:

    def __init__(self):
        self.top = None

    def empiler(self, x: str):
        new_node = Node(x, self.top)
        self.top = new_node
        return None

        
    def depiler(self):
        if self.top == None:
            raise IndexError
        else :
            val = self.top.val          
            self.top = self.top.next
            return val

    def sommet(self):
        if self.top != None:
            return(self.top.val)
        else: raise IndexError

    def est_vide(self) -> bool:
        return self._sommet is None

    def __len__(self):
        aux_p = self.top
        l = 0
        while aux_p is not None:
            l+=1
            aux_p = aux_p.next
        return l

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
