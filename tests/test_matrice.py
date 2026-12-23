"""Question 12 (matrice des coûts) et Question 18 (instance à 30 points).

Tests seulement : ils appellent matrice_couts et instance_30 de slp/tsp_base.py,
qui elles-mêmes appellent a_star + h_manhattan de la Partie 2.
Tant que a_star n'est pas écrite, ces tests donnent NotImplementedError (normal).
"""
import unittest

from outils_test import MiniEntrepot, mini_b1
from slp import config
from slp.tsp_base import instance_30, matrice_couts


class TestMatriceB1(unittest.TestCase):
    """Annexe B1 : mini-entrepôt 3 x 5 sans murs, valeurs calculées à la main."""

    def test_b1_aller_retour_egaux(self):
        # (1,0) -> (1,4) : détour par la ligne 0 = 6 ; le retour aussi = 6
        M = matrice_couts(mini_b1(), [(1, 0), (1, 4)])
        self.assertEqual(M, [[0, 6], [6, 0]])

    def test_b1_aller_retour_differents(self):
        # (0,0) -> (1,1) : 1 + 3 = 4 ; (1,1) -> (0,0) : 1 + 1 = 2
        M = matrice_couts(mini_b1(), [(0, 0), (1, 1)])
        self.assertEqual(M, [[0, 4], [2, 0]], "M n'est pas forcément symétrique")

    def test_forme_generale(self):
        points = [(0, 0), (1, 4), (2, 2), (1, 0)]
        M = matrice_couts(mini_b1(), points)
        n = len(points)
        self.assertIsInstance(M, list)
        self.assertEqual(len(M), n, "nombre de lignes = len(points)")
        for i in range(n):
            self.assertIsInstance(M[i], list)
            self.assertEqual(len(M[i]), n, "nombre de colonnes = len(points)")
            self.assertEqual(M[i][i], 0, "diagonale nulle")
            for j in range(n):
                self.assertIsInstance(M[i][j], int, "un coût, pas un nombre de pas ni un float")
                if i != j:
                    self.assertGreater(M[i][j], 0)

    def test_ne_modifie_pas_points(self):
        points = [(1, 0), (1, 4)]
        matrice_couts(mini_b1(), points)
        self.assertEqual(points, [(1, 0), (1, 4)])


def grand_entrepot_ouvert():
    """16 x 24 sans murs, coût 1 partout : assez pour tester la forme de instance_30."""
    return MiniEntrepot([[1] * config.Q for _ in range(config.P)])


class TestInstance30(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.points, cls.M30 = instance_30(grand_entrepot_ouvert())

    def test_30_points(self):
        self.assertEqual(len(self.points), 30)

    def test_12_premiers_sont_les_points_d_interet(self):
        self.assertEqual(list(self.points[:12]), list(config.POINTS))

    def test_18_cases_libres(self):
        ajout = self.points[12:]
        self.assertEqual(len(ajout), 18)
        self.assertEqual(len(set(ajout)), 18, "pas de doublon")
        for case in ajout:
            self.assertNotIn(case, config.POINTS, "jamais un point d'intérêt")
            l, c = case
            self.assertTrue(0 <= l < config.P and 0 <= c < config.Q, f"{case} hors grille")

    def test_matrice_30x30(self):
        self.assertEqual(len(self.M30), 30)
        for i in range(30):
            self.assertEqual(len(self.M30[i]), 30)
            self.assertEqual(self.M30[i][i], 0)

    def test_reproductible(self):
        points2, M2 = instance_30(grand_entrepot_ouvert())
        self.assertEqual(points2, self.points, "même G -> mêmes 18 cases")
        self.assertEqual(M2, self.M30)


if __name__ == "__main__":
    unittest.main()
