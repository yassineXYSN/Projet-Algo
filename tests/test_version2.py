"""Version 2 : le monde caché, les trois robots, et la même règle du jeu pour tous."""
import random
import unittest

from outils_test import G_TEST, MiniEntrepot, mini_b1
from experiences.version2 import examen
from slp.version2 import DIRECTIONS, Monde, RobotAStar, RobotHasard, RobotQ, jouer, regret, trajet

DEPART, ARRIVEE = (1, 0), (1, 4)          # Annexe B1 : tout droit coûte 10, le détour coûte 6


def monde_b1(p_glisse=0, rayon=1):
    return Monde(mini_b1(), DEPART, ARRIVEE, p_glisse, rayon)


class TestMonde(unittest.TestCase):
    def test_sorties_sont_les_voisins(self):
        monde = monde_b1()
        for case, sorties in monde.sorties.items():
            self.assertEqual(sorted(sorties.values()), sorted(monde.entrepot.voisins(case)))
            for a, voisine in sorties.items():
                self.assertEqual(voisine, (case[0] + DIRECTIONS[a][0], case[1] + DIRECTIONS[a][1]))

    def test_glissade(self):
        rng = random.Random(G_TEST)
        sans, avec = monde_b1(0), monde_b1(0.4)
        est = DIRECTIONS.index((0, 1))
        self.assertTrue(all(sans.avancer((1, 1), est, rng) == (1, 2) for _ in range(200)))
        arrivees = [avec.avancer((1, 1), est, rng) for _ in range(5000)]
        self.assertTrue(set(arrivees) <= set(avec.sorties[(1, 1)].values()))
        self.assertAlmostEqual(sum(a != (1, 2) for a in arrivees) / 5000, 0.4, delta=0.03)

    def test_impasse_ne_glisse_pas(self):
        monde = Monde(MiniEntrepot([[1, 1, 1]]), (0, 0), (0, 2), p_glisse=1)
        self.assertEqual(monde.avancer((0, 0), DIRECTIONS.index((0, 1)), random.Random(1)), (0, 1))

    def test_rayon(self):
        self.assertEqual(monde_b1(rayon=0).visibles((1, 1)), {(1, 1): 3})
        self.assertEqual(len(monde_b1(rayon=1).visibles((1, 1))), 5)
        self.assertEqual(len(monde_b1(rayon=9).visibles((1, 1))), 15)


class TestRobotAStar(unittest.TestCase):
    def test_oracle(self):
        monde = monde_b1()
        rng = random.Random(G_TEST)
        self.assertEqual(jouer(monde, RobotAStar(monde, tout_connu=True), 3, rng), [(6, 6, True)] * 3)

    def test_corrige_sa_carte(self):
        monde = monde_b1(rayon=0)
        couts = [cout for cout, _, _ in jouer(monde, RobotAStar(monde), 30, random.Random(G_TEST))]
        self.assertGreater(couts[0], 6)          # il croit que tout coûte 1, et part tout droit
        self.assertEqual(couts[-1], 6)           # il finit par connaître le détour

    def test_sans_memoire(self):
        monde = monde_b1(rayon=0)
        trajets = jouer(monde, RobotAStar(monde, memoire=False), 5, random.Random(G_TEST))
        self.assertEqual(len(set(trajets)), 1)   # il refait toujours les mêmes erreurs


class TestRobotQ(unittest.TestCase):
    def test_formule(self):
        """Une mise à jour calculée à la main : Q = 0 + 0,5 * (-3 + 0,9 * (-2) - 0) = -2,4."""
        monde = monde_b1(rayon=0)
        robot = RobotQ(monde, random.Random(G_TEST), alpha=0.5, gamma=0.9)
        robot.decouvrir = lambda case: None
        for a in monde.sorties[(1, 1)]:
            robot.Q[1][1][a] = -2 - a
        est = DIRECTIONS.index((0, 1))
        robot.retenir((1, 0), est, (1, 1), 3)
        self.assertAlmostEqual(robot.Q[1][0][est], -2.4)

    def test_arrivee_sans_suite(self):
        monde = monde_b1()
        robot = RobotQ(monde, random.Random(G_TEST), alpha=1)
        robot.retenir((0, 4), DIRECTIONS.index((1, 0)), ARRIVEE, 1)
        self.assertEqual(robot.Q[0][4][DIRECTIONS.index((1, 0))], -1)

    def test_apprend_le_meilleur_chemin(self):
        monde = monde_b1()
        rng = random.Random(G_TEST)
        robot = RobotQ(monde, rng, gamma=1)
        self.assertEqual(set(robot.politique().values()), {None})     # au départ, il ne sait rien
        jouer(monde, robot, 500, rng)
        robot.epsilon = 0
        self.assertEqual(trajet(monde, robot, rng), (6, 6, True))

    def test_reproductible(self):
        resultats = []
        for _ in range(2):
            rng = random.Random(G_TEST)
            monde = monde_b1(p_glisse=0.2)
            resultats.append(jouer(monde, RobotQ(monde, rng), 50, rng))
        self.assertEqual(resultats[0], resultats[1])


    def test_examen_sans_effet(self):
        """Faire passer un examen ne change pas la suite de l'apprentissage."""
        resultats = []
        for avec_examen in (False, True):
            rng = random.Random(G_TEST)
            monde = monde_b1(p_glisse=0.2)
            robot = RobotQ(monde, rng, gamma=1)
            debut = jouer(monde, robot, 20, rng)
            if avec_examen:
                examen(monde, robot)
            resultats.append((debut, jouer(monde, robot, 20, rng), robot.Q))
        self.assertEqual(resultats[0], resultats[1])

    def test_rayon_au_dela_de_2(self):
        """Une mise à jour ne lit que les notes de la case suivante : R = 2 et R = 3 donnent la même chose."""
        resultats = []
        for rayon in (2, 3):
            rng = random.Random(G_TEST)
            monde = monde_b1(p_glisse=0.2, rayon=rayon)
            resultats.append(jouer(monde, RobotQ(monde, rng), 50, rng))
        self.assertEqual(resultats[0], resultats[1])


class TestRegles(unittest.TestCase):
    def test_limite_de_pas(self):
        monde = monde_b1()
        monde.limite_pas = 3                     # il en faut au moins 4
        cout, pas, arrive = trajet(monde, RobotHasard(monde, random.Random(G_TEST)), random.Random(G_TEST))
        self.assertEqual((pas, arrive), (3, False))
        self.assertGreaterEqual(cout, 3)

    def test_regret(self):
        self.assertEqual(regret(57, 57), 0)
        self.assertAlmostEqual(regret(68, 57), 0.193, places=3)


if __name__ == "__main__":
    unittest.main()
