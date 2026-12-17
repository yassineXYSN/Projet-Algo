
class Node:
    def __init__(self, val= None, next= None):
        self.val = val
        self.next = next

class Pile:

    def __init__(self):
        self.top = None

    def empiler(self, x):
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
        return self.top is None

    def __len__(self):
        aux_p = self.top
        l = 0
        while aux_p is not None:
            l+=1
            aux_p = aux_p.next
        return l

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
