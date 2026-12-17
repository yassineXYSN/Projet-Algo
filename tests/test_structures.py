"""Questions 1 et 2."""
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

    def test_sommet_ne_retire_pas(self):
        p = Pile()
        p.empiler("a")
        p.empiler("b")
        self.assertEqual(p.sommet(), "b")
        self.assertEqual(p.sommet(), "b")
        self.assertEqual(len(p), 2)

    def test_cases_tuples(self):
        p = Pile()
        p.empiler((0, 0))
        p.empiler((8, 23))
        self.assertEqual(p.depiler(), (8, 23))
        self.assertEqual(p.depiler(), (0, 0))
        self.assertTrue(p.est_vide())

    def test_vider_puis_reutiliser(self):
        p = Pile()
        p.empiler(1)
        p.depiler()
        self.assertTrue(p.est_vide())
        self.assertEqual(len(p), 0)
        with self.assertRaises(IndexError):
            p.depiler()
        p.empiler(7)
        self.assertEqual(p.sommet(), 7)
        self.assertEqual(len(p), 1)

    def test_grand_nombre(self):
        p = Pile()
        for i in range(1000):
            p.empiler(i)
        self.assertEqual(len(p), 1000)
        self.assertEqual([p.depiler() for _ in range(1000)], list(range(999, -1, -1)))
        self.assertTrue(p.est_vide())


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


    def test_nouvelle_file_vide(self):
        f = File()
        self.assertTrue(f.est_vide())
        self.assertEqual(len(f), 0)

    def test_ordre_fifo_simple(self):
        f = File()
        for x in ("a", "b", "c"):
            f.enfiler(x)
        self.assertFalse(f.est_vide())
        self.assertEqual([f.defiler(), f.defiler(), f.defiler()], ["a", "b", "c"])
        self.assertTrue(f.est_vide())

    def test_vider_puis_reutiliser(self):
        f = File()
        f.enfiler(1)
        f.defiler()
        with self.assertRaises(IndexError):
            f.defiler()
        f.enfiler((2, 3))
        self.assertEqual(len(f), 1)
        self.assertEqual(f.defiler(), (2, 3))

    def test_alternance_longue(self):
        f = File()
        attendu = []
        sortis = []
        n = 0
        for tour in range(200):
            for _ in range(tour % 4 + 1):
                f.enfiler(n)
                attendu.append(n)
                n += 1
            for _ in range(tour % 3 + 1):
                if not f.est_vide():
                    sortis.append(f.defiler())
        while not f.est_vide():
            sortis.append(f.defiler())
        self.assertEqual(sortis, attendu)

    def test_seulement_deux_piles(self):
        f = File()
        f.enfiler(1)
        piles = [v for v in vars(f).values() if isinstance(v, Pile)]
        autres = [v for v in vars(f).values() if not isinstance(v, Pile)]
        self.assertEqual(len(piles), 2)
        self.assertEqual(autres, [])


if __name__ == "__main__":
    unittest.main()
