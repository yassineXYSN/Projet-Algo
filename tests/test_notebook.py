"""Le notebook contient les mêmes fonctions que slp/, recopiées à l'identique."""
import importlib.util
import pathlib
import unittest

CHEMIN = pathlib.Path(__file__).resolve().parent.parent / "notebook" / "construire.py"


class TestNotebook(unittest.TestCase):
    def test_copies_identiques(self):
        spec = importlib.util.spec_from_file_location("construire", CHEMIN)
        construire = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(construire)
        total, doubles = construire.verifier()     # échoue si une copie manque ou diffère
        self.assertGreater(total, 100)
        self.assertLessEqual(doubles, {"G"})       # G : même valeur dans config.py et partie3.py


if __name__ == "__main__":
    unittest.main()
