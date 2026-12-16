"""Le crochet de trace ne doit rien faire hors enregistrement."""
import unittest

from slp import trace


class TestTrace(unittest.TestCase):
    def test_inactif_par_defaut(self):
        self.assertFalse(trace.actif())
        trace.emit("frontier_pop", case=(0, 0), g=0)

    def test_enregistrement(self):
        with trace.enregistrer() as evenements:
            trace.emit("frontier_pop", case=(0, 0), g=0)
            trace.emit("path", chemin=[(0, 0)], cout=0, nb_explores=1)
        self.assertEqual([e["ev"] for e in evenements], ["frontier_pop", "path"])
        self.assertEqual(evenements[1]["t"], 1)
        self.assertFalse(trace.actif())


if __name__ == "__main__":
    unittest.main()
