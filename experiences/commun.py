"""Outils communs aux scripts d'expériences (aucun algorithme noté ici).

Les scripts appellent les fonctions de slp/ et mettent leurs résultats en forme :
    journal/resultats/partieN.md   les tableaux
    journal/figures/*.png          les courbes et les dessins
Rien n'est écrit en dur : tout est recalculé à partir de la graine G de slp/config.py.
"""

import json
import time

import matplotlib

matplotlib.use("Agg")  # enregistre les figures sans ouvrir de fenêtre
import matplotlib.pyplot as plt  # noqa: E402

from slp import config  # noqa: E402
from slp.entrepot import Entrepot  # noqa: E402

FIGURES = "journal/figures"      # chemins depuis la racine du dépôt
RESULTATS = "journal/resultats"
COULEURS = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # lisibles aussi par les daltoniens
EN_ATTENTE = "en attente"


def entrepot_groupe(ouvrir=True):
    """L'entrepôt du groupe : labyrinthe parfait, puis k passages ouverts si ouvrir."""
    g = config.graine()
    entrepot = Entrepot(config.P, config.Q, g)
    entrepot.generer_dfs()
    if ouvrir:
        entrepot.ouvrir_passages(config.nb_passages_a_ouvrir(g))
    return entrepot


def numeros_manquants():
    """Les numéros d'inscription encore à 0 dans config.py : tant qu'il en reste, G va changer."""
    return [nom for nom, valeur in vars(config).items() if nom.startswith("NUM_") and valeur == 0]


def essayer(f):
    """Renvoie f(), ou None si la fonction de slp/ n'est pas encore écrite."""
    try:
        return f()
    except NotImplementedError:
        return None


def chronometrer(f):
    """Renvoie (résultat de f(), temps en ms)."""
    debut = time.perf_counter()
    resultat = f()
    return resultat, 1000 * (time.perf_counter() - debut)


def nombre(x, decimales=2):
    """12.0 -> '12' ; 12.345 -> '12,35' ; 0.80 -> '0,8'."""
    return f"{x:.{decimales}f}".rstrip("0").rstrip(".").replace(".", ",")


def ecrire_json(nom, donnees):
    """Écrit les chiffres bruts dans journal/resultats/, pour les réutiliser ailleurs (présentation)."""
    with open(f"{RESULTATS}/{nom}", "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=1)
    print(f"Écrit : journal/resultats/{nom}")


class Rapport:
    """Accumule du texte Markdown, l'affiche à l'écran et l'écrit dans journal/resultats/."""

    def __init__(self, titre, commande, avec_graine=True):
        self.lignes = []
        self.texte(f"# {titre}")
        self.texte(f"Fichier généré par `{commande}` : ne pas le modifier à la main, relancer le script.")
        if not avec_graine:
            self.texte("Cette partie n'utilise pas la graine G : ses résultats ne changeront pas.")
            return
        self.texte(f"G = {config.graine()}, k = {config.nb_passages_a_ouvrir(config.graine())}")
        if numeros_manquants():
            self.texte(f"**G provisoire** : il manque {', '.join(numeros_manquants())} dans `slp/config.py`. "
                       "Relancer le script quand G sera définitif.")

    def texte(self, ligne):
        self.lignes += [ligne, ""]
        print(ligne + "\n")

    def tableau(self, entetes, lignes):
        rendu = ["| " + " | ".join(entetes) + " |", "|" + " --- |" * len(entetes)]
        rendu += ["| " + " | ".join(str(x) for x in ligne) + " |" for ligne in lignes]
        self.texte("\n".join(rendu))

    def figure(self, fig, nom):
        fig.savefig(f"{FIGURES}/{nom}", dpi=130, bbox_inches="tight")
        plt.close(fig)
        self.texte(f"![{nom}](../figures/{nom})")

    def ecrire(self, nom):
        with open(f"{RESULTATS}/{nom}", "w", encoding="utf-8") as fichier:
            fichier.write("\n".join(self.lignes).rstrip() + "\n")
        print(f"Écrit : journal/resultats/{nom}")
