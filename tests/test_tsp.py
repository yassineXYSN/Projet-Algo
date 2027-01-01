"""Questions 12 à 18 et bonus, Annexes B2, B3, B4."""
import math
import random
import unittest

from outils_test import G_TEST, M_B2, tournee_valide
from slp.tsp_base import cout_tournee, plus_proche_voisin
from slp.tsp_exact import branch_and_bound, force_brute, held_karp
from slp.tsp_genetique import algo_genetique, croisement_ox, mutation_echange
from slp.tsp_local import (descente_2opt, proba_metropolis, recuit_simule,
                           voisin_2opt, voisin_echange)


class TestB2(unittest.TestCase):
    def test_cout_tournee(self):
        self.assertEqual(cout_tournee([0, 4, 1, 2, 3], M_B2), 38)
        self.assertEqual(cout_tournee([0, 1, 2, 3, 4], M_B2), 33)

    def test_plus_proche_voisin(self):
        self.assertEqual(plus_proche_voisin(M_B2), [0, 4, 1, 2, 3])

    def test_held_karp(self):
        cout, tournee = held_karp(M_B2)
        self.assertEqual(cout, 32)
        self.assertIn(tournee, ([0, 2, 1, 3, 4], [0, 4, 3, 1, 2]))

    def test_descente_2opt(self):
        depart = [0, 1, 2, 3, 4]
        fin = descente_2opt(depart, M_B2)
        tournee_valide(self, fin, 5)
        self.assertEqual(cout_tournee(fin, M_B2), 32)
        self.assertEqual(depart, [0, 1, 2, 3, 4], "la tournée reçue ne doit pas être modifiée")

    def test_branch_and_bound(self):
        cout, tournee, _ = branch_and_bound(M_B2)
        self.assertEqual(cout, 32)
        tournee_valide(self, tournee, 5)

    def test_force_brute(self):
        cout, tournee, nb_ordres = force_brute(M_B2)
        self.assertEqual((cout, nb_ordres), (32, 24))       # (5 - 1)! = 24 ordres
        tournee_valide(self, tournee, 5)


class TestMethodesExactes(unittest.TestCase):
    """Bonus : force brute, Branch and Bound et Held-Karp doivent trouver le même optimum."""

    def test_meme_optimum(self):
        rng = random.Random(G_TEST)
        for n in (1, 2, 3, 5, 7, 8):
            for _ in range(5):
                M = [[0 if i == j else rng.randint(1, 30) for j in range(n)] for i in range(n)]
                optimum, _ = held_karp(M)
                self.assertEqual(force_brute(M)[0], optimum)
                for options in ({}, {"initialiser": False}, {"borne_fine": True}):
                    cout, tournee, _ = branch_and_bound(M, **options)
                    self.assertEqual(cout, optimum, f"n = {n}, {options}")
                    tournee_valide(self, tournee, n)
                    self.assertEqual(cout_tournee(tournee, M), cout)

    def test_elagage_utile(self):
        rng = random.Random(G_TEST)
        M = [[0 if i == j else rng.randint(1, 100) for j in range(9)] for i in range(9)]
        _, _, noeuds = branch_and_bound(M)
        _, _, noeuds_fine = branch_and_bound(M, borne_fine=True)
        sans_elagage = 1 + sum(math.perm(8, k) for k in range(1, 9))    # toutes les tournées partielles
        self.assertLess(noeuds, sans_elagage)
        self.assertLessEqual(noeuds_fine, noeuds)

    def test_limite_de_temps(self):
        M = [[0 if i == j else 1 for j in range(12)] for i in range(12)]
        with self.assertRaises(TimeoutError):
            branch_and_bound(M, limite_s=0.01)


class TestB3(unittest.TestCase):
    def test_metropolis(self):
        for delta, T, attendu in ((5, 100, 0.951), (5, 10, 0.607), (6, 2, 0.050), (5, 1, 0.0067)):
            self.assertAlmostEqual(proba_metropolis(delta, T), attendu, places=3)


class TestB4(unittest.TestCase):
    def test_ox(self):
        p1 = [1, 2, 3, 4, 5, 6, 7, 8]
        p2 = [8, 6, 4, 2, 7, 5, 3, 1]
        self.assertEqual(croisement_ox(p1, p2, 3, 5), [8, 2, 7, 4, 5, 6, 3, 1])


class TestVoisinagesEtOperateurs(unittest.TestCase):
    def test_voisins_valides(self):
        rng = random.Random(G_TEST)
        t = [0, 1, 2, 3, 4]
        for voisin in (voisin_echange, voisin_2opt):
            for _ in range(50):
                v = voisin(t, rng)
                tournee_valide(self, v, 5)
            self.assertEqual(t, [0, 1, 2, 3, 4])

    def test_mutation_valide(self):
        rng = random.Random(G_TEST)
        for _ in range(50):
            tournee_valide(self, mutation_echange([0, 1, 2, 3, 4], 1.0, rng), 5)


class TestMetaheuristiques(unittest.TestCase):
    def test_recuit_reproductible(self):
        res = [recuit_simule(M_B2, 50, 0.9, 20, voisin_2opt, random.Random(G_TEST)) for _ in range(2)]
        self.assertEqual(res[0], res[1])
        tournee_valide(self, res[0][0], 5)
        self.assertGreaterEqual(cout_tournee(res[0][0], M_B2), 32)

    def test_genetique(self):
        res = [algo_genetique(M_B2, 20, 30, 0.1, 3, 2, random.Random(G_TEST)) for _ in range(2)]
        self.assertEqual(res[0], res[1])
        meilleure, hist_meilleur, hist_div = res[0]
        tournee_valide(self, meilleure, 5)
        for a, b in zip(hist_meilleur, hist_meilleur[1:]):
            self.assertLessEqual(b, a, "avec élitisme, le meilleur coût ne remonte jamais")


if __name__ == "__main__":
    unittest.main()
