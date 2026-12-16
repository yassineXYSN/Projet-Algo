"""Questions 3, 4 et 5 (Membres 1 et 2)."""
import unittest

from outils_test import G_TEST
from slp import config
from slp.entrepot import Entrepot
from slp.recherche_aveugle import bfs


def toutes_les_cases():
    return [(l, c) for l in range(config.P) for c in range(config.Q)]


def labyrinthe(k=0):
    e = Entrepot(config.P, config.Q, G_TEST)
    e.generer_dfs()
    if k:
        e.ouvrir_passages(k)
    return e


class TestGeneration(unittest.TestCase):
    def test_383_passages(self):
        self.assertEqual(labyrinthe().nb_passages(), config.NB_PASSAGES_LABYRINTHE)

    def test_symetrie_voisins(self):
        e = labyrinthe()
        for a in toutes_les_cases():
            for b in e.voisins(a):
                self.assertIn(a, e.voisins(b))

    def test_toutes_atteignables(self):
        e = labyrinthe()
        for case in toutes_les_cases():
            chemin, _, _ = bfs(e, (0, 0), case)
            self.assertTrue(chemin, f"{case} inatteignable depuis (0, 0)")

    def test_reproductible(self):
        a, b = labyrinthe(), labyrinthe()
        for case in toutes_les_cases():
            self.assertEqual(a.voisins(case), b.voisins(case))

    def test_ouvrir_passages(self):
        k = config.nb_passages_a_ouvrir(G_TEST)
        self.assertEqual(labyrinthe(k).nb_passages(), config.NB_PASSAGES_LABYRINTHE + k)

    def test_bord_ferme(self):
        e = labyrinthe(config.nb_passages_a_ouvrir(G_TEST))
        for (l, c) in toutes_les_cases():
            for (vl, vc) in e.voisins((l, c)):
                self.assertTrue(0 <= vl < config.P and 0 <= vc < config.Q)


class TestCouts(unittest.TestCase):
    def setUp(self):
        self.e = labyrinthe(config.nb_passages_a_ouvrir(G_TEST))

    def test_valeurs_de_controle(self):
        couts = [self.e.cout(case) for case in toutes_les_cases()]
        self.assertEqual(couts.count(3), config.NB_CASES_ENCOMBREES)
        self.assertEqual(couts.count(2), config.NB_CASES_GLISSANTES)
        self.assertTrue(all(c in (1, 2, 3) for c in couts))

    def test_points_jamais_glissants(self):
        for p in config.POINTS:
            self.assertNotEqual(self.e.cout(p), 2)


if __name__ == "__main__":
    unittest.main()
