"""Partie 1.2 : l'entrepôt (Questions 3, 4 et 5). Bloc B1 (Option B).

Plan actuel : Membre 1 (génération, voisins, passages), Membre 2 (cout, afficher).

À REMPLIR : chaque méthode ci-dessous lève NotImplementedError. Remplacez ce `raise` par votre code.
Les exemples des docstrings montrent ce que la méthode doit faire ; ils ne disent pas comment.

Conventions du sujet :
  - grille P = 16 lignes x Q = 24 colonnes (384 cases) ; une case est un tuple (ligne, colonne),
    ligne 0 au nord, colonne 0 à l'ouest ;
  - on passe d'une case à l'une de ses 4 voisines (N, S, E, O) seulement s'il n'y a pas de mur ;
  - le bord extérieur reste toujours fermé ; la grille compte 16 x 23 + 15 x 24 = 728 murs intérieurs ;
  - toute l'aléa passe par random.Random(G) ; jamais random.seed().
Comment stocker les murs : à vous de choisir. Les autres parties n'appellent que voisins() et cout().

Petites grilles pour vérifier à la main (2 x 2) :

    (0,0) | (0,1)        4 murs intérieurs : (0,0)-(0,1), (1,0)-(1,1), (0,0)-(1,0), (0,1)-(1,1)
    ------+------        labyrinthe parfait : 2 x 2 - 1 = 3 passages, il reste 1 mur fermé
    (1,0) | (1,1)        3 x 3 : 12 murs intérieurs, labyrinthe parfait = 8 passages

Tests : python -m unittest tests.test_entrepot
"""


class Entrepot:
    """Grille P x Q de cases séparées par des murs.

    Utilisation prévue (c'est ce que font les tests et les autres parties) :
        e = Entrepot(16, 24, G)
        e.generer_dfs()                                   # labyrinthe parfait : 383 passages
        e.ouvrir_passages(config.nb_passages_a_ouvrir(G))  # entrepôt : 383 + k passages
        e.voisins((8, 23)), e.cout((8, 23)), e.afficher()
    """

    def __init__(self, P, Q, graine):
        """Crée un entrepôt P x Q où TOUS les murs sont fermés (aucun passage).

        Entrées : P (int, lignes), Q (int, colonnes), graine (int, la graine G).
        Garde au moins self.P, self.Q, self.graine, et UN générateur random.Random(graine)
        à l'entrepôt : il sert à generer_dfs() puis à ouvrir_passages(), dans cet ordre.

        Exemple :
            e = Entrepot(2, 2, 2026)
            e.nb_passages()       -> 0
            e.voisins((0, 0))     -> []      (tous les murs sont fermés)
            e.P, e.Q              -> (2, 2)
        """
        raise NotImplementedError

    # ----- Génération (Questions 3 et 4) ---------------------------------------

    def generer_dfs(self):
        """Question 3 (4 pts) : génère un labyrinthe parfait avec votre Pile. Ne renvoie rien.

        Démarre d'une case tirée au hasard avec le générateur de l'entrepôt ; abat des murs ;
        à la fin, toutes les cases sont reliées et il n'y a aucune boucle.

        Exemples (vrais pour n'importe quelle graine) :
            Entrepot(2, 2, g) puis generer_dfs()   -> nb_passages() == 3, il reste 1 mur fermé
            Entrepot(3, 3, g) puis generer_dfs()   -> nb_passages() == 8
            Entrepot(16, 24, G) puis generer_dfs() -> nb_passages() == 383
            même graine deux fois                  -> exactement les mêmes voisins() partout
            toutes les cases atteignables depuis (0, 0)
        """
        raise NotImplementedError

    def voisins(self, case):
        """Renvoie la liste des cases accessibles depuis case (voisines sans mur entre elles).

        Entrée : case = (ligne, colonne). Sortie : liste de cases, dans l'ordre imposé
        NORD, SUD, EST, OUEST (on saute celles qui sont derrière un mur ou hors de la grille).
        Seul endroit à modifier pour la question « diagonales » de la soutenance.

        Exemples sur une grille 2 x 2 dont les 4 passages sont ouverts
        (Entrepot(2, 2, g), generer_dfs(), puis ouvrir_passages(1)) :
            voisins((0, 0)) -> [(1, 0), (0, 1)]      sud, puis est
            voisins((0, 1)) -> [(1, 1), (0, 0)]      sud, puis ouest
            voisins((1, 0)) -> [(0, 0), (1, 1)]      nord, puis est
            voisins((1, 1)) -> [(0, 1), (1, 0)]      nord, puis ouest
        Sur une grille 3 x 3 toute ouverte : voisins((1, 1)) -> [(0, 1), (2, 1), (1, 2), (1, 0)]
        Avant toute génération : voisins(n'importe quelle case) -> []
        Symétrie : si b est dans voisins(a), alors a est dans voisins(b).
        """
        raise NotImplementedError

    def ouvrir_passages(self, k):
        """Question 4 (3 pts) : abat k murs intérieurs encore fermés, choisis au hasard. Ne renvoie rien.

        Entrée : k = 40 + (G mod 31) = config.nb_passages_a_ouvrir(G), donc entre 40 et 70.
        Utilise le même générateur que generer_dfs(), après lui. Le bord n'est jamais ouvert.

        Exemples :
            2 x 2 après generer_dfs() (3 passages), ouvrir_passages(1) -> nb_passages() == 4
            16 x 24 après generer_dfs(), ouvrir_passages(k)            -> nb_passages() == 383 + k
            avec G = 2026 : k = 40 + 2026 mod 31 = 40 + 11 = 51       -> nb_passages() == 434
            (après le labyrinthe il reste 728 - 383 = 345 murs intérieurs fermés, donc k tient toujours)
        """
        raise NotImplementedError

    def nb_passages(self):
        """Renvoie le nombre de passages ouverts (paires de cases voisines sans mur). Aide aux tests.

        Chaque passage compte une seule fois (le passage a-b et le passage b-a sont le même).

        Exemples :
            Entrepot(2, 2, g)                        -> 0
            après generer_dfs()                      -> 3
            après ouvrir_passages(1)                 -> 4
            Entrepot(16, 24, G) après generer_dfs()  -> 383
        """
        raise NotImplementedError

    # ----- Coûts et affichage (Question 5) -------------------------------------

    def cout(self, case):
        """Question 5 (4 pts) : coût pour ENTRER dans case : 3, 2 ou 1.

        Règles du sujet, dans cet ordre :
          3  zone encombrée : distance de Manhattan <= 2 du quai (point 0, (8, 23))
             ou de la zone de tri (point 7, (10, 10)) ; 13 cases autour du point 7 et 9 autour
             du quai (il touche le bord est), soit 22 ;
          2  sol glissant : parmi les cases ordinaires (pas de coût 3) qui ne sont pas des points
             d'intérêt, classées ligne par ligne (352 cases), 5 % arrondi = 18 cases tirées avec
             un NOUVEAU random.Random(G) (pas celui du labyrinthe : les coûts ne dépendent pas des murs) ;
          1  sinon.
        Le tirage peut être fait une seule fois (par exemple au premier appel) puis gardé.

        Exemples (vrais pour toute graine) :
            cout((8, 23))  -> 3     le quai lui-même (distance 0)
            cout((9, 22))  -> 3     distance 1 + 1 = 2 du quai
            cout((6, 23))  -> 3     distance 2 du quai
            cout((10, 10)) -> 3     la zone de tri
            cout((10, 12)) -> 3     distance 2 de la zone de tri
            cout((11, 11)) -> 3     distance 1 + 1 = 2 de la zone de tri
            cout((1, 3))   -> 1     point d'intérêt 1, loin des deux zones : jamais glissant
            cout((4, 22))  -> 1     point 11, distance 4 + 1 = 5 du quai
            cout((10, 13)) -> 1 ou 2 selon G   distance 3 : case ordinaire
        Contrôles : sur les 384 cases, exactement 22 renvoient 3 et 18 renvoient 2 ;
        aucun des 12 points d'intérêt ne renvoie 2. Seul endroit à modifier si le jury change la règle.
        """
        raise NotImplementedError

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
        raise NotImplementedError
