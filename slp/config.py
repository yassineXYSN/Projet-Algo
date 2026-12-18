"""Constantes partagées par tout le projet (contrat d'interface).

Toute modification passe par une Pull Request vue par toute l'équipe.
"""

# Graine du groupe : G = (somme des numéros d'inscription Esprit, sans les lettres) mod 10 000.
# À calculer une seule fois, à écrire ici ET en première ligne du README.
# Ne pas mettre les numéros d'inscription dans le dépôt, seulement G.
NUM_YASSINE=2630650
NUM_GAITH=2415915
NUM_AKREM=2634933
NUM_IKRAM=2635485
NUM_ASMA=0
NUM_RAYEN=0
NUM_SAIF=2632931
G = ( NUM_YASSINE + NUM_GAITH + NUM_AKREM + NUM_IKRAM + NUM_ASMA + NUM_RAYEN + NUM_SAIF ) % 10000

# Taille de l'entrepôt
P = 16  # lignes (ligne 0 au nord)
Q = 24  # colonnes (colonne 0 à l'ouest)

# Les 12 points d'intérêt : POINTS[i] est la case du point i (identiques pour tous les groupes).
POINTS = [
    (8, 23),   # 0  Quai d'expédition (départ et retour de tous les robots)
    (1, 3),    # 1  Zone A, pièces mécaniques
    (2, 11),   # 2  Zone B, composants électroniques
    (1, 20),   # 3  Zone C, textile
    (5, 6),    # 4  Zone D, produits d'entretien
    (6, 15),   # 5  Zone E, alimentaire sec
    (9, 2),    # 6  Zone F, fournitures de bureau
    (10, 10),  # 7  Zone de tri, carrefour central
    (12, 18),  # 8  Zone H, jouets
    (14, 5),   # 9  Zone I, livres
    (14, 14),  # 10 Zone J, outillage
    (4, 22),   # 11 Borne de charge
]
QUAI = 0
ZONE_TRI = 7

# Trajets de la Question 11 : (indice départ, indice arrivée)
T1 = (0, 1)
T2 = (9, 11)

# Valeurs de contrôle données par le sujet (identiques pour tous les groupes)
NB_PASSAGES_LABYRINTHE = P * Q - 1   # 383
NB_CASES_ENCOMBREES = 22             # cases de coût 3
NB_CASES_GLISSANTES = 18             # cases de coût 2

# Interrupteur pour la modification en direct « déplacements en diagonale » (soutenance)
DIAGONALES = False


def graine():
    """Renvoie G, ou lève une erreur claire tant que G n'est pas renseignée."""
    if G is None:
        raise RuntimeError("G n'est pas encore définie : renseignez G dans slp/config.py")
    return G


def nb_passages_a_ouvrir(g):
    """k = 40 + (G mod 31), formule de la Question 4."""
    return 40 + g % 31
