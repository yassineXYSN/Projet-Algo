"""Partie 1.2 : l'entrepôt (Questions 3, 4 et 5).

Responsables : Membre 1 (génération, voisins, passages), Membre 2 (cout, afficher).
Une case est un tuple (ligne, colonne) ; ligne 0 au nord, colonne 0 à l'ouest.
"""


class Entrepot:
    """Grille P x Q de cases séparées par des murs."""

    def __init__(self, P, Q, graine):
        """Crée un entrepôt P x Q où tous les murs sont fermés.

        Contrat : l'entrepôt garde son propre générateur random.Random(graine),
        utilisé par generer_dfs() puis par ouvrir_passages(), dans cet ordre.
        """
        raise NotImplementedError

    # ----- Membre 1 -----------------------------------------------------------

    def generer_dfs(self):
        """Question 3 : génère un labyrinthe parfait avec la Pile. Ne renvoie rien.

        Contrôles : exactement P*Q - 1 = 383 passages, toutes les cases atteignables
        depuis (0, 0), voisins() symétrique, même graine = même labyrinthe.
        """
        raise NotImplementedError

    def voisins(self, case):
        """Renvoie la liste des cases accessibles depuis case (pas de mur entre elles).

        Ordre imposé par le contrat : nord, sud, est, ouest (pour départager les égalités
        de la même façon chez tout le monde). Seul endroit à modifier pour les diagonales.
        """
        raise NotImplementedError

    def ouvrir_passages(self, k):
        """Question 4 : abat k murs intérieurs restants, choisis au hasard. Ne renvoie rien.

        k = 40 + (G mod 31). Contrôle : nb_passages() == 383 + k ; le bord n'est jamais ouvert.
        """
        raise NotImplementedError

    def nb_passages(self):
        """Renvoie le nombre de passages ouverts (paires de cases voisines sans mur). Aide aux tests."""
        raise NotImplementedError

    # ----- Membre 2 -----------------------------------------------------------

    def cout(self, case):
        """Question 5 : coût pour ENTRER dans case : 3 (encombrée), 2 (glissante) ou 1.

        Contrôle : 22 cases de coût 3 et 18 cases de coût 2.
        Contrat : le tirage des sols glissants utilise un nouveau random.Random(G).
        Seul endroit à modifier si le jury change la règle de coût.
        """
        raise NotImplementedError

    def afficher(self, chemins=None, explores=None):
        """Question 5 : dessin matplotlib (murs, couleurs de coût, 12 points numérotés,
        chemins et cases explorées s'ils sont fournis). Doit ressembler à la Figure 2.

        chemins : liste de chemins (chaque chemin = liste de cases) ou None.
        explores : ensemble ou liste de cases explorées, ou None.
        """
        raise NotImplementedError
