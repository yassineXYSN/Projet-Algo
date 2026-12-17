"""Partie 1.1 : Pile et File (Questions 1 et 2)"""

class Pile:
    def __init__(self):
        self._items = []

    def empiler(self, x):
        self._items.append(x)

    def depiler(self):
        if self.est_vide():
            raise IndexError("La pile est vide")
        return self._items.pop()

    def sommet(self):
        if self.est_vide():
            raise IndexError("La pile est vide")
        return self._items[-1]

    def est_vide(self) -> bool:
        return len(self._items) == 0

    def __len__(self) -> int:
        return len(self._items)

class File:
#Methode de deux piles
    def __init__(self):
        self.entree = Pile()
        self.sortie = Pile()

    def enfiler(self, x):
        self.entree.empiler(x)


    def defiler(self):
        if self.entree.est_vide() and self.sortie.est_vide():
            raise IndexError
        elif self.sortie.est_vide():
            while not self.entree.est_vide():
                self.sortie.empiler(self.entree.depiler())
        return self.sortie.depiler()


    def est_vide(self):
        return self.entree.est_vide() and self.sortie.est_vide()

    def __len__(self):
        return len(self.entree) + len(self.sortie)
