"""Questions 1 et 2 (Membre 1)."""
import unittest

from slp.structures import File, Pile


class TestPile(unittest.TestCase):
    def test_lifo(self):
        p = Pile()
        for x in (1, 2, 3):
            p.empiler(x)
        self.assertEqual(len(p), 3)
        self.assertEqual(p.sommet(), 3)
        self.assertEqual([p.depiler(), p.depiler(), p.depiler()], [3, 2, 1])
        self.assertTrue(p.est_vide())

    def test_depiler_vide(self):
        with self.assertRaises(IndexError):
            Pile().depiler()

    def test_sommet_vide(self):
        with self.assertRaises(IndexError):
            Pile().sommet()


class TestFile(unittest.TestCase):
    def test_fifo_melange(self):
        f = File()
        f.enfiler(1)
        f.enfiler(2)
        self.assertEqual(f.defiler(), 1)
        f.enfiler(3)
        f.enfiler(4)
        self.assertEqual(len(f), 3)
        self.assertEqual([f.defiler(), f.defiler(), f.defiler()], [2, 3, 4])
        self.assertTrue(f.est_vide())

    def test_defiler_vide(self):
        with self.assertRaises(IndexError):
            File().defiler()


if __name__ == "__main__":
    unittest.main()
