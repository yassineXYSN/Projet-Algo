"""Questions 6 à 10 (Membres 1, 2, 3), Annexe B1 et trajets T1, T2."""
import math
import unittest

from outils_test import G_TEST, mini_b1, verifier_chemin
from slp import config
from slp.entrepot import Entrepot
from slp.recherche_aveugle import bfs, dfs
from slp.recherche_informee import (a_star, cout_uniforme, glouton, h_euclide,
                                    h_manhattan, h_nulle, h_tchebychev)

DEP, ARR = (1, 0), (1, 4)


class TestAnnexeB1(unittest.TestCase):
    def setUp(self):
        self.e = mini_b1()

    def test_bfs(self):
        chemin, cout, _ = bfs(self.e, DEP, ARR)
        verifier_chemin(self, self.e, chemin, DEP, ARR, cout)
        self.assertEqual((len(chemin) - 1, cout), (4, 10))

    def test_dfs_chemin_valide(self):
        chemin, cout, _ = dfs(self.e, DEP, ARR)
        verifier_chemin(self, self.e, chemin, DEP, ARR, cout)

    def test_cout_uniforme(self):
        chemin, cout, _ = cout_uniforme(self.e, DEP, ARR)
        verifier_chemin(self, self.e, chemin, DEP, ARR, cout)
        self.assertEqual((len(chemin) - 1, cout), (6, 6))

    def test_a_star(self):
        for h in (h_manhattan, h_nulle):
            chemin, cout, _ = a_star(self.e, DEP, ARR, h)
            verifier_chemin(self, self.e, chemin, DEP, ARR, cout)
            self.assertEqual((len(chemin) - 1, cout), (6, 6))

    def test_glouton(self):
        chemin, cout, _ = glouton(self.e, DEP, ARR, h_manhattan)
        verifier_chemin(self, self.e, chemin, DEP, ARR, cout)
        self.assertEqual(cout, 10)

    def test_depart_egal_arrivee(self):
        self.assertEqual(bfs(self.e, DEP, DEP), ([DEP], 0, 1))
        self.assertEqual(cout_uniforme(self.e, DEP, DEP), ([DEP], 0, 1))


class TestHeuristiques(unittest.TestCase):
    def test_nulles_a_l_arrivee(self):
        for h in (h_nulle, h_manhattan, h_euclide, h_tchebychev):
            self.assertEqual(h((3, 7), (3, 7)), 0)

    def test_valeurs(self):
        self.assertEqual(h_nulle((0, 0), (3, 4)), 0)
        self.assertEqual(h_manhattan((0, 0), (3, 4)), 7)
        self.assertTrue(math.isclose(h_euclide((0, 0), (3, 4)), 5))
        self.assertEqual(h_tchebychev((0, 0), (3, 4)), 4)


class TestTrajets(unittest.TestCase):
    """Propriétés vérifiables sur notre entrepôt (les valeurs dépendent de G)."""

    @classmethod
    def setUpClass(cls):
        cls.e = Entrepot(config.P, config.Q, G_TEST)
        cls.e.generer_dfs()
        cls.e.ouvrir_passages(config.nb_passages_a_ouvrir(G_TEST))

    def test_trajets(self):
        for i, j in (config.T1, config.T2):
            d, a = config.POINTS[i], config.POINTS[j]
            _, optimal, _ = cout_uniforme(self.e, d, a)
            for h in (h_nulle, h_manhattan, h_euclide, h_tchebychev):
                chemin, cout, _ = a_star(self.e, d, a, h)
                verifier_chemin(self, self.e, chemin, d, a, cout)
                self.assertEqual(cout, optimal)
            _, cout_w2, _ = a_star(self.e, d, a, h_manhattan, w=2)
            self.assertLessEqual(cout_w2, 2 * optimal)
            chemin_bfs, _, _ = bfs(self.e, d, a)
            chemin_ucs, _, _ = cout_uniforme(self.e, d, a)
            self.assertLessEqual(len(chemin_bfs), len(chemin_ucs))


if __name__ == "__main__":
    unittest.main()
