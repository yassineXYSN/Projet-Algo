"""Questions 19 à 23 (Membres 7 et 2)."""
import unittest

from slp.csp import VARIABLES, ac3, backtracking, rayonnage, rayonnage_camera, verifier


class TestModele(unittest.TestCase):
    def test_domaines_unaires(self):
        csp = rayonnage()
        self.assertEqual(sorted(csp.domaines["FR"]), [1, 2, 3])
        self.assertEqual(sorted(csp.domaines["UR"]), [1, 2, 3])
        self.assertEqual(sorted(csp.domaines["CH"]), [5, 6, 7, 8, 9])
        self.assertEqual(sorted(csp.domaines["LO"]), [1, 2, 3, 4])
        self.assertNotIn(1, csp.domaines["FG"])

    def test_verifier_rejette(self):
        mauvaise = {"FR": 5, "UR": 1, "CH": 9, "LO": 2, "FG": 4, "EL": 3, "VR": 6}  # règle 2 violée
        self.assertFalse(verifier(mauvaise))
        doublon = {"FR": 1, "UR": 1, "CH": 9, "LO": 2, "FG": 4, "EL": 3, "VR": 6}   # règle 1 violée
        self.assertFalse(verifier(doublon))


class TestResolution(unittest.TestCase):
    def test_solution_valide(self):
        solution, stats = backtracking(rayonnage())
        self.assertIsNotNone(solution)
        self.assertEqual(set(solution), set(VARIABLES))
        self.assertTrue(verifier(solution))
        self.assertGreater(stats["noeuds"], 0)

    def test_meme_nombre_de_solutions(self):
        """Valeur de contrôle du sujet : identique pour toutes les variantes."""
        nombres = set()
        for mrv in (False, True):
            for fc in (False, True):
                _, stats = backtracking(rayonnage(), mrv=mrv, fc=fc, toutes=True)
                nombres.add(stats["solutions"])
        csp = rayonnage()
        self.assertTrue(ac3(csp))
        _, stats = backtracking(csp, mrv=True, fc=True, toutes=True)
        nombres.add(stats["solutions"])
        self.assertEqual(len(nombres), 1)

    def test_camera_sans_solution(self):
        solution, stats = backtracking(rayonnage_camera(), toutes=True)
        self.assertIsNone(solution)
        self.assertEqual(stats["solutions"], 0)


if __name__ == "__main__":
    unittest.main()
