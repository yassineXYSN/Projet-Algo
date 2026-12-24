"""Questions 19 à 23."""
import unittest
from itertools import permutations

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

    def test_toutes_les_solutions_par_force_brute(self):
        """Même nombre de solutions qu'en essayant les 181 440 rangements sans doublon."""
        nombre = sum(verifier(dict(zip(VARIABLES, places))) for places in permutations(range(1, 10), 7))
        _, stats = backtracking(rayonnage(), toutes=True)
        self.assertEqual(stats["solutions"], nombre)


class TestAC3(unittest.TestCase):
    """Contrôles repris des tests d'Ikram."""

    def test_domaines_apres_ac3(self):
        csp = rayonnage()
        avant = {v: set(d) for v, d in csp.domaines.items()}
        self.assertTrue(ac3(csp))
        self.assertEqual(csp.domaines["CH"], {6, 7, 8, 9})
        self.assertEqual(csp.domaines["EL"], {1, 2, 3, 4, 5})
        for v in ("FR", "UR", "LO", "FG", "VR"):
            self.assertEqual(csp.domaines[v], avant[v])

    def test_ac3_ne_voit_pas_la_camera(self):
        self.assertTrue(ac3(rayonnage_camera()))


if __name__ == "__main__":
    unittest.main()
