"""Outils partagés par les tests (pas des algorithmes notés)."""

from slp import config

# Graine utilisée par les tests : G du groupe si elle est définie, sinon 2026.
# Les valeurs de contrôle (383, 22, 18...) sont les mêmes pour toutes les graines.
G_TEST = config.G if config.G is not None else 2026

# Annexe B1 : mini-entrepôt 3 x 5, tous passages ouverts, coûts d'entrée par case
COUTS_B1 = [
    [1, 1, 1, 1, 1],
    [1, 3, 3, 3, 1],
    [3, 3, 3, 3, 3],
]


class MiniEntrepot:
    """Remplaçant de l'Entrepot pour l'Annexe B1 : seulement voisins() et cout()."""

    def __init__(self, couts):
        self.couts = couts
        self.lignes = len(couts)
        self.colonnes = len(couts[0])

    def voisins(self, case):
        l, c = case
        resultat = []
        for dl, dc in ((-1, 0), (1, 0), (0, 1), (0, -1)):  # nord, sud, est, ouest
            nl, nc = l + dl, c + dc
            if 0 <= nl < self.lignes and 0 <= nc < self.colonnes:
                resultat.append((nl, nc))
        return resultat

    def cout(self, case):
        return self.couts[case[0]][case[1]]


def mini_b1():
    return MiniEntrepot(COUTS_B1)


def verifier_chemin(test, entrepot, chemin, depart, arrivee, cout_annonce):
    """Vérifie qu'un chemin est valide et que son coût annoncé suit la règle du sujet."""
    test.assertGreater(len(chemin), 0, "chemin vide")
    test.assertEqual(chemin[0], depart)
    test.assertEqual(chemin[-1], arrivee)
    for a, b in zip(chemin, chemin[1:]):
        test.assertIn(b, entrepot.voisins(a), f"{a} -> {b} n'est pas un déplacement autorisé")
    test.assertEqual(sum(entrepot.cout(c) for c in chemin[1:]), cout_annonce)


# Annexe B2 : matrice de 5 points
M_B2 = [
    [0, 12, 10, 19, 8],
    [12, 0, 3, 7, 2],
    [10, 3, 0, 6, 20],
    [19, 7, 6, 0, 4],
    [8, 2, 20, 4, 0],
]


def tournee_valide(test, tournee, n):
    test.assertEqual(tournee[0], 0)
    test.assertEqual(sorted(tournee), list(range(n)))
