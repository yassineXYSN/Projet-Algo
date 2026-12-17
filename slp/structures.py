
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

    def __init__(self):
        self.curr = None

    def enfiler(self, x):
        if self.curr is None:
            self.curr = Node(x)
        else:
            aux = self.curr
            while self.curr.next is not None:
                self.curr = self.curr.next
            self.curr.next = Node(x)
            self.curr = aux
        return None


    def defiler(self):
        if self.curr is None:
            raise IndexError
        else :
            val = self.curr.val
            self.curr = self.curr.next
            return(val)


    def est_vide(self):
        return self.curr is None

    def __len__(self):
        run = self.curr
        l = 0
        while run is not None:
            run = run.next
            l+=1
        return l
