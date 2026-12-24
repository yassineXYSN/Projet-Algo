"""Partie 1.2 : l'entrepôt (Questions 3, 4 et 5)"""
import random
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from slp import config
from slp.structures import Pile, File
class Entrepot:

    def __init__(self, P, Q, graine):
        self.lignes = P
        self.colonnes = Q
        self.graine = graine
        self.rng = random.Random(graine)
        self.mur_ver = [[True for _ in range(Q - 1)] for _ in range(P)]
        self.mur_hor = [[True for _ in range(Q)] for _ in range(P - 1)]
        self.glissantes = self._tirer_glissantes()


    def _cases_adjacentes(self,case: tuple[int,int]):
        ligne,colonne = case
        voisins = []
        if ligne > 0:
            voisins.append((ligne - 1, colonne))
        if ligne < (self.lignes - 1):
            voisins.append((ligne + 1, colonne))
        if colonne < (self.colonnes - 1):
            voisins.append((ligne, colonne + 1))
        if colonne > 0:
            voisins.append((ligne, colonne - 1))
        return(voisins)

    def _abattre_mur(self, case1: tuple[int,int], case2: tuple[int,int]):
        if case1[0] == case2[0]:
            self.mur_ver[case1[0]][min(case1[1], case2[1])] = False
        elif case1[1] == case2[1]:
            self.mur_hor[min(case1[0],case2[0])][ case1[1]] = False

                
    def generer_dfs(self):
        """Question 3 (4 pts) : génère un labyrinthe parfait avec votre Pile. Ne renvoie rien.

        Démarre d'une case tirée au hasard avec le générateur de l'entrepôt ; abat des murs ;
        à la fin, toutes les cases sont reliées et il n'y a aucune boucle.
        """
        visited = set()
        pile = Pile()
        case = (self.rng.randint(0, self.lignes - 1),self.rng.randint(0, self.colonnes - 1))
        pile.empiler(case)
        visited.add(case)
        while True:
            voisins = self._cases_adjacentes(pile.sommet())
            l = list()
            for i in voisins:
                if i not in visited:
                    l.append(i)
            if len(l) > 0:
                choosed = self.rng.choice(l)
                self._abattre_mur(pile.sommet(), choosed)
                visited.add(choosed)
                pile.empiler(choosed)
            else:
                pile.depiler()
            if pile.est_vide():
                break

    
    def voisins(self, case: tuple[int,int]):
        all_voisins = self._cases_adjacentes(case)
        voisins=[]
        for voisin in all_voisins:
            if case[0] == voisin[0] and self.mur_ver[case[0]][min(case[1], voisin[1])] == False:
                voisins.append(voisin)
            elif case[1] == voisin[1] and self.mur_hor[min(case[0],voisin[0])][ case[1]] == False:
                voisins.append(voisin)
        return(voisins)

    def ouvrir_passages(self, k):
        nb_murs = self.lignes * (self.colonnes - 1) + (self.lignes - 1) * self.colonnes - self.nb_passages() 
        rando_values = set(self.rng.sample(range(1, nb_murs + 1), k))
        trues = 0
        for matrix in (self.mur_ver, self.mur_hor):
            for r in range(len(matrix)):
                for c in range(len(matrix[r])):
                    if matrix[r][c] is True:
                        trues += 1
                        if trues in rando_values:
                            matrix[r][c] = False



    def nb_passages(self):
        return sum(row.count(False) for row in self.mur_hor) + sum(row.count(False) for row in self.mur_ver)


    def _distance(self, case1: tuple[int,int], case2: tuple[int,int]):
        return abs(case1[0] - case2[0]) + abs(case1[1] - case2[1])


    def _est_encombree(self, case: tuple[int,int]):
        quai = config.POINTS[config.QUAI]
        tri = config.POINTS[config.ZONE_TRI]
        return self._distance(case, quai) <= 2 or self._distance(case, tri) <= 2


    def _tirer_glissantes(self):
        ordinaires = []
        for l in range(self.lignes):
            for c in range(self.colonnes):
                if not self._est_encombree((l, c)) and (l, c) not in config.POINTS:
                    ordinaires.append((l, c))
        rng = random.Random(self.graine)    # nouveau générateur : les coûts ne dépendent pas des murs
        return set(rng.sample(ordinaires, round(0.05 * len(ordinaires))))


    def cout(self, case):
        if self._est_encombree(case):
            return 3
        if case in self.glissantes:
            return 2
        return 1

    def afficher(self, chemins=None, explores=None):
        """Question 5 : dessine l'entrepôt avec matplotlib. Doit ressembler à la Figure 2 du sujet.

        Entrées :
          chemins  : None, ou une liste de chemins ; un chemin est une liste de cases
                     [(l0, c0), (l1, c1), ...] du départ à l'arrivée ;
          explores : None, ou un ensemble (ou une liste) de cases explorées par une recherche.
        Sortie : la figure matplotlib (pour pouvoir faire fig.savefig("journal/figures/entrepot.png")).

        Ce que le dessin montre :
          - la grille 16 x 24, ligne 0 en haut, colonne 0 à gauche ;
          - les murs en noir (bord compris), les passages ouverts sans trait ;
          - chaque case colorée selon cout() : une couleur pour 1, une pour 2, une pour 3, avec une légende ;
          - les 12 points d'intérêt marqués et numérotés de 0 à 11 (config.POINTS) ;
          - si chemins est donné : chaque chemin tracé en ligne par les centres des cases ;
          - si explores est donné : ces cases ombrées ou marquées d'un point.

        Exemples d'appel :
            e.afficher()                                            -> l'entrepôt seul
            e.afficher(chemins=[[(8, 23), (8, 22), (7, 22)]])       -> plus un chemin de 2 pas
            e.afficher(chemins=[c1, c2], explores={(8, 23), (8, 22)}) -> deux chemins et 2 cases explorées
        Doit marcher dans les trois cas sans erreur.
        """
        fig, ax = plt.subplots(figsize=(12, 8))

        # 1. les cases, colorées selon leur coût
        couleurs = ["white", "skyblue", "orange"]
        couts = [[self.cout((l, c)) for c in range(self.colonnes)] for l in range(self.lignes)]
        ax.imshow(couts, cmap=ListedColormap(couleurs), vmin=1, vmax=3)

        # 2. les murs : x = colonne, y = ligne, et le bord d'une case est à 0.5 de son centre
        for l in range(self.lignes):
            for c in range(self.colonnes - 1):
                if self.mur_ver[l][c]:
                    ax.plot([c + 0.5, c + 0.5], [l - 0.5, l + 0.5], color="black", linewidth=2)
        for l in range(self.lignes - 1):
            for c in range(self.colonnes):
                if self.mur_hor[l][c]:
                    ax.plot([c - 0.5, c + 0.5], [l + 0.5, l + 0.5], color="black", linewidth=2)
        for bord in ax.spines.values():
            bord.set_linewidth(3)

        # 3. les cases explorées
        if explores:
            ax.scatter([c for l, c in explores], [l for l, c in explores], color="green", s=25, zorder=3)

        # 4. les chemins
        if chemins:
            for i in range(len(chemins)):
                ax.plot([c for l, c in chemins[i]], [l for l, c in chemins[i]],
                        linewidth=3, zorder=4, label=f"chemin {i + 1}")

        # 5. les points d'intérêt numérotés
        for i in range(len(config.POINTS)):
            l, c = config.POINTS[i]
            if l < self.lignes and c < self.colonnes:
                ax.scatter(c, l, color="red", s=200, zorder=5)
                ax.text(c, l, str(i), color="white", ha="center", va="center", zorder=6)

        # 6. la légende et les axes
        noms = ["allée (1)", "sol glissant (2)", "zone encombrée (3)"]
        legende = [Patch(facecolor=couleurs[i], edgecolor="black", label=noms[i]) for i in range(3)]
        legende += ax.get_legend_handles_labels()[0]
        ax.legend(handles=legende, loc="upper center", bbox_to_anchor=(0.5, -0.05), ncol=4)
        ax.set_xticks(range(self.colonnes))
        ax.set_yticks(range(self.lignes))
        ax.set_xlim(-0.5, self.colonnes - 0.5)
        ax.set_ylim(self.lignes - 0.5, -0.5)
        return fig
