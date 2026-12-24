"""
Partie 4 : le rayonnage (CSP).
Indépendant des autres parties : aucun import du projet, aucun hasard.
Lancement : python partie4_csp.py
"""
import time
from collections import deque


# ---------------------------------------------------------------------------
# Question 19 : la classe CSP générique
# ---------------------------------------------------------------------------
class CSP:
    def __init__(self, variables, domaines, contraintes):
        """
        variables   : liste de noms, ex. ["FR", "UR", ...]
        domaines    : dict  nom -> ensemble de valeurs possibles
        contraintes : liste de triplets binaires (X, Y, fonction)
                      fonction(valeur_de_X, valeur_de_Y) -> bool
        """
        self.variables = list(variables)
        self.domaines = {v: set(d) for v, d in domaines.items()}
        self.contraintes = list(contraintes)
        self._construire_index()

    def _construire_index(self):
        """arcs[(X, Y)] = fonctions f(a, b) à vérifier, a valeur de X, b valeur de Y.
        Une contrainte (X, Y, f) donne aussi l'arc inverse (Y, X)."""
        self.arcs = {}
        for x, y, f in self.contraintes:
            self.arcs.setdefault((x, y), []).append(f)
            self.arcs.setdefault((y, x), []).append(lambda b, a, f=f: f(a, b))
        self.voisins = {v: set() for v in self.variables}
        for (x, y) in self.arcs:
            self.voisins[x].add(y)

    def ajouter_contrainte(self, x, y, f):
        self.contraintes.append((x, y, f))
        self._construire_index()

    def restreindre(self, var, valeurs):
        """Contrainte unaire : on réduit directement le domaine."""
        self.domaines[var] &= set(valeurs)

    def compatible(self, x, a, y, b):
        """Vrai si x=a et y=b respectent toutes les contraintes entre x et y."""
        return all(f(a, b) for f in self.arcs.get((x, y), []))

    def degre(self, var, non_affectees):
        """Nombre de contraintes qui relient var à une variable pas encore placée."""
        return sum(1 for x, y, _ in self.contraintes
                   if (x == var and y in non_affectees) or (y == var and x in non_affectees))

    def copie(self):
        c = CSP(self.variables, self.domaines, self.contraintes)
        return c


def construire_rayonnage():
    """Encode les 11 règles du sujet."""
    V = ["FR", "UR", "CH", "LO", "FG", "EL", "VR"]
    csp = CSP(V, {v: range(1, 10) for v in V}, [])

    # Règle 1 : tous différents (une contrainte par paire)
    for i, x in enumerate(V):
        for y in V[i + 1:]:
            csp.contraintes.append((x, y, lambda a, b: a != b))

    # Règles unaires : 2, 3, 4, 6, 7
    csp.restreindre("FR", range(1, 4))                      # règle 2
    csp.restreindre("UR", range(1, 4))                      # règle 3
    csp.restreindre("CH", range(5, 10))                     # règle 4
    csp.restreindre("LO", range(1, 5))                      # règle 6
    csp.domaines["FG"].discard(1)                           # règle 7

    # Règles binaires : 5, 8, 9, 10, 11
    csp.contraintes += [
        ("CH", "FR", lambda a, b: abs(a - b) >= 5),         # règle 5
        ("FG", "LO", lambda a, b: abs(a - b) >= 2),         # règle 8
        ("EL", "UR", lambda a, b: abs(a - b) <= 2),         # règle 9
        ("EL", "FG", lambda a, b: abs(a - b) >= 2),         # règle 10
        ("VR", "CH", lambda a, b: abs(a - b) >= 2),         # règle 11
    ]
    csp._construire_index()
    return csp


# ---------------------------------------------------------------------------
# Questions 20 et 21 : retour arrière, MRV + degré, forward checking
# ---------------------------------------------------------------------------
def backtracking(csp, mrv=False, fc=False, toutes=True):
    """
    Retourne un dict : noeuds, retours, solutions, temps_ms, premiere.
    noeuds  = nombre d'appels récursifs
    retours = nombre de fois où une variable n'a plus aucune valeur possible
    toutes  = True : on compte toutes les solutions ; False : on s'arrête à la 1re
    """
    stats = {"noeuds": 0, "retours": 0, "solutions": 0, "premiere": None}
    t0 = time.perf_counter()

    def choisir_variable(affectation, domaines):
        restantes = [v for v in csp.variables if v not in affectation]
        if not mrv:
            return restantes[0]                      # ordre fixe du sujet
        # MRV : le plus petit domaine ; à égalité, le plus grand degré
        return min(restantes, key=lambda v: (len(domaines[v]),
                                             -csp.degre(v, set(restantes))))

    def rec(affectation, domaines):
        stats["noeuds"] += 1
        if len(affectation) == len(csp.variables):
            stats["solutions"] += 1
            if stats["premiere"] is None:
                stats["premiere"] = dict(affectation)
            return not toutes                        # True = on peut s'arrêter
        var = choisir_variable(affectation, domaines)
        a_une_valeur = False
        for val in sorted(domaines[var]):
            if not all(csp.compatible(var, val, autre, v)
                       for autre, v in affectation.items()):
                continue
            nouveaux = domaines
            if fc:                                   # forward checking
                nouveaux = {u: set(d) for u, d in domaines.items()}
                nouveaux[var] = {val}
                vide = False
                for u in csp.voisins[var]:
                    if u in affectation:
                        continue
                    nouveaux[u] = {b for b in nouveaux[u]
                                   if csp.compatible(u, b, var, val)}
                    if not nouveaux[u]:
                        vide = True
                        break
                if vide:                             # domaine vide : on abandonne
                    continue
            a_une_valeur = True
            affectation[var] = val
            stop = rec(affectation, nouveaux)
            del affectation[var]
            if stop:
                return True
        if not a_une_valeur:
            stats["retours"] += 1
        return False

    rec({}, {v: set(d) for v, d in csp.domaines.items()})
    stats["temps_ms"] = (time.perf_counter() - t0) * 1000
    return stats


# ---------------------------------------------------------------------------
# Question 22 : AC-3
# ---------------------------------------------------------------------------
def ac3(csp):
    """Rend tous les arcs cohérents (modifie csp.domaines).
    Renvoie False si un domaine devient vide."""
    file = deque(csp.arcs.keys())
    while file:
        x, y = file.popleft()
        if reviser(csp, x, y):
            if not csp.domaines[x]:
                return False
            for z in csp.voisins[x]:                 # les voisins de x sont à revoir
                if z != y:
                    file.append((z, x))
    return True


def reviser(csp, x, y):
    """Supprime de D(x) les valeurs sans support dans D(y)."""
    supprime = False
    for a in list(csp.domaines[x]):
        if not any(csp.compatible(x, a, y, b) for b in csp.domaines[y]):
            csp.domaines[x].discard(a)
            supprime = True
    return supprime


def afficher_domaines(csp, titre):
    print(titre)
    for v in csp.variables:
        print(f"  {v}: {sorted(csp.domaines[v])}")


# ---------------------------------------------------------------------------
# Tests (assert)
# ---------------------------------------------------------------------------
def verifier(sol):
    """Contrôle indépendant d'une solution, directement avec les règles du sujet."""
    s = sol
    assert len(set(s.values())) == 7
    assert 1 <= s["FR"] <= 3 and 1 <= s["UR"] <= 3
    assert 5 <= s["CH"] <= 9 and abs(s["CH"] - s["FR"]) >= 5
    assert 1 <= s["LO"] <= 4 and s["FG"] != 1
    assert abs(s["FG"] - s["LO"]) >= 2
    assert abs(s["EL"] - s["UR"]) <= 2 and abs(s["EL"] - s["FG"]) >= 2
    assert abs(s["VR"] - s["CH"]) >= 2


def tests():
    # Analyse de la question 19
    assert 9 ** 7 == 4_782_969
    assert 9 * 8 * 7 * 6 * 5 * 4 * 3 == 181_440

    # Une solution trouvée est bien valide
    r = backtracking(construire_rayonnage(), toutes=False)
    verifier(r["premiere"])

    # Le nombre de solutions est le même pour toutes les variantes
    nb = set()
    for mrv in (False, True):
        for fc in (False, True):
            nb.add(backtracking(construire_rayonnage(), mrv=mrv, fc=fc)["solutions"])
    c = construire_rayonnage()
    assert ac3(c)
    nb.add(backtracking(c, mrv=True, fc=True)["solutions"])
    assert len(nb) == 1, f"nombres de solutions différents : {nb}"

    # AC-3 : CH perd 5, EL perd 6 à 9, rien d'autre ne bouge
    c = construire_rayonnage()
    avant = {v: set(d) for v, d in c.domaines.items()}
    assert ac3(c)
    assert c.domaines["CH"] == {6, 7, 8, 9}
    assert c.domaines["EL"] == {1, 2, 3, 4, 5}
    for v in ("FR", "UR", "LO", "FG", "VR"):
        assert c.domaines[v] == avant[v]

    # Question 23 : AC-3 ne voit rien, le backtracking prouve l'impossibilité
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    assert ac3(c) is True
    c2 = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c2.restreindre(v, {1, 2})
    assert backtracking(c2)["solutions"] == 0
    print("Tous les tests passent.\n")


# ---------------------------------------------------------------------------
# Programme principal : produit tous les résultats demandés
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    tests()

    # Question 20 / 21 : tableau des variantes
    print("Question 21 : comparaison des variantes")
    print(f"{'Variante':<42}{'Noeuds':>8}{'Retours':>9}{'Solutions':>11}{'Temps (ms)':>12}")
    variantes = [("Backtracking simple", False, False, False),
                 ("+ MRV et degré", True, False, False),
                 ("+ forward checking", False, True, False),
                 ("+ MRV, degré et forward checking", True, True, False),
                 ("AC-3 puis MRV, degré et forward checking", True, True, True)]
    for nom, mrv, fc, avec_ac3 in variantes:
        c = construire_rayonnage()
        if avec_ac3:
            ac3(c)
        r = backtracking(c, mrv=mrv, fc=fc)
        print(f"{nom:<42}{r['noeuds']:>8}{r['retours']:>9}{r['solutions']:>11}{r['temps_ms']:>12.2f}")

    # Question 22 : domaines avant / après AC-3
    print()
    c = construire_rayonnage()
    afficher_domaines(c, "Question 22 : domaines AVANT AC-3")
    ac3(c)
    afficher_domaines(c, "Domaines APRÈS AC-3")

    # Question 23 : la contrainte de trop
    print("\nQuestion 23 : FR, UR, EL dans {1, 2}")
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    print("  AC-3 renvoie :", ac3(c), "(il ne détecte pas l'impossibilité)")
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    r = backtracking(c)
    print(f"  Backtracking : {r['solutions']} solution, {r['noeuds']} noeuds visités")

    # Une solution lisible
    sol = backtracking(construire_rayonnage(), toutes=False)["premiere"]
    allee = ["  "] * 9
    for pal, place in sol.items():
        allee[place - 1] = pal
    print("\nExemple de rangement (places 1 à 9) :", " | ".join(allee))
"""
==============================================================================
PARTIE 4 : LE RAYONNAGE (problème de satisfaction de contraintes, CSP)
==============================================================================
Objectif : ranger 7 palettes (FR, UR, CH, LO, FG, EL, VR) sur 9 emplacements
numérotés de 1 (côté quai) à 9 (fond), en respectant 11 règles de sécurité et
de logistique. Deux emplacements restent libres.

Contenu du fichier (dans l'ordre) :
  1. class CSP              (Q19) : modèle générique d'un CSP
  2. construire_rayonnage() (Q19) : encode les 11 règles du sujet
  3. backtracking()     (Q20, Q21) : retour arrière + options MRV / forward checking
  4. ac3(), reviser()       (Q22) : propagation de contraintes (cohérence d'arc)
  5. tests()                      : vérifications automatiques (assert)
  6. programme principal    (Q21 à Q23) : produit les tableaux du journal

Ce fichier est INDÉPENDANT des autres parties : il n'utilise ni l'entrepôt,
ni la Pile, ni A*, ni la graine G (le problème n'a rien d'aléatoire).
Lancement : python partie4_csp.py      (aucune bibliothèque externe)
==============================================================================
"""
import time
from collections import deque   # utilisé seulement par AC-3 (file d'arcs à traiter)


# =============================================================================
# 1. QUESTION 19 : LA CLASSE CSP GÉNÉRIQUE
# =============================================================================
class CSP:
    """
    RÔLE
        Représente n'importe quel problème de satisfaction de contraintes.
        La classe ne connaît RIEN du rayonnage : c'est ce qui la rend générique
        (on pourrait l'utiliser pour un sudoku ou un coloriage de carte).

    UN CSP, C'EST TROIS ÉLÉMENTS
        - variables   : ce qu'il faut décider (ici : les 7 palettes)
        - domaines    : les valeurs possibles de chaque variable (ici : les places)
        - contraintes : les règles à respecter

    TYPES DE CONTRAINTES
        - unaire  (une seule variable) : réduit directement le domaine
                  -> méthode restreindre()
        - binaire (deux variables)     : triplet (X, Y, fonction)
                  fonction(valeur_de_X, valeur_de_Y) renvoie True si OK
    """

    def __init__(self, variables, domaines, contraintes):
        """
        FONCTIONNALITÉ : construit le CSP et prépare un index des contraintes.
        PARAMÈTRES
            variables   : liste de noms, par exemple ["FR", "UR", ...]
            domaines    : dict  nom -> ensemble de valeurs possibles
            contraintes : liste de triplets binaires (X, Y, fonction)
        """
        self.variables = list(variables)
        # On copie les domaines en ensembles : on pourra ainsi les modifier
        # (AC-3, restreindre) sans toucher aux données d'origine.
        self.domaines = {v: set(d) for v, d in domaines.items()}
        self.contraintes = list(contraintes)
        self._construire_index()

    def _construire_index(self):
        """
        FONCTIONNALITÉ : construit deux tables de consultation, pour aller vite.
            arcs[(X, Y)] : liste des fonctions f(a, b) à vérifier,
                           où a est une valeur de X et b une valeur de Y.
            voisins[X]   : ensemble des variables reliées à X par une contrainte.
        POURQUOI : une contrainte (X, Y, f) doit pouvoir s'utiliser dans les
        DEUX sens. Pour le sens inverse (Y, X), on retourne l'ordre des arguments.
        """
        self.arcs = {}
        for x, y, f in self.contraintes:
            self.arcs.setdefault((x, y), []).append(f)
            # sens inverse : f est appelée avec (valeur_de_X, valeur_de_Y),
            # donc ici a = valeur de Y et b = valeur de X.
            self.arcs.setdefault((y, x), []).append(lambda a, b, f=f: f(b, a))
        self.voisins = {v: set() for v in self.variables}
        for (x, _y) in self.arcs:
            self.voisins[x].add(_y)

    def ajouter_contrainte(self, x, y, f):
        """
        FONCTIONNALITÉ : ajoute une règle binaire après coup (utile en soutenance
        quand on demande d'ajouter une règle en direct).
        EXEMPLE : csp.ajouter_contrainte("VR", "LO", lambda a, b: abs(a - b) >= 3)
        """
        self.contraintes.append((x, y, f))
        self._construire_index()

    def restreindre(self, var, valeurs):
        """
        FONCTIONNALITÉ : contrainte UNAIRE. On garde seulement, dans le domaine
        de var, les valeurs autorisées.
        EXEMPLE : csp.restreindre("FR", {1, 2, 3})   # règle 2 du sujet
        """
        self.domaines[var] &= set(valeurs)

    def compatible(self, x, a, y, b):
        """
        FONCTIONNALITÉ : teste si "x = a" et "y = b" respectent TOUTES les
        contraintes qui relient x et y.
        RETOUR : True / False. S'il n'y a aucune contrainte entre x et y,
        la liste est vide et all([]) vaut True (aucune règle n'est violée).
        """
        return all(f(a, b) for f in self.arcs.get((x, y), []))

    def degre(self, var, non_affectees):
        """
        FONCTIONNALITÉ : heuristique du DEGRÉ (utilisée par MRV en cas d'égalité).
        Compte les contraintes qui relient var à une variable pas encore placée.
        PLUS le degré est grand, PLUS var influence les autres : on la place tôt.
        """
        return sum(1 for x, y, _ in self.contraintes
                   if (x == var and y in non_affectees)
                   or (y == var and x in non_affectees))


# =============================================================================
# 2. QUESTION 19 : ENCODER LE PROBLÈME DU RAYONNAGE
# =============================================================================
def construire_rayonnage():
    """
    RÔLE
        Crée un objet CSP qui contient les 7 palettes, les 9 places et les 11
        règles du sujet. Chaque appel renvoie un CSP NEUF (les tests et le
        tableau comparatif en ont besoin de plusieurs, indépendants).
    RETOUR
        un objet CSP prêt à être résolu.
    """
    V = ["FR", "UR", "CH", "LO", "FG", "EL", "VR"]
    # Au départ, chaque palette peut aller sur n'importe laquelle des 9 places.
    csp = CSP(V, {v: range(1, 10) for v in V}, [])

    # --- Règle 1 : tous différents -----------------------------------------
    # Deux palettes ne partagent jamais une place : une contrainte "a != b"
    # pour chacune des 21 paires de palettes.
    for i, x in enumerate(V):
        for y in V[i + 1:]:
            csp.contraintes.append((x, y, lambda a, b: a != b))

    # --- Règles UNAIRES (2, 3, 4, 6, 7) : réduisent directement le domaine -
    csp.restreindre("FR", range(1, 4))      # règle 2 : froid dans les places 1 à 3
    csp.restreindre("UR", range(1, 4))      # règle 3 : urgent dans les places 1 à 3
    csp.restreindre("CH", range(5, 10))     # règle 4 : chimique dans les places 5 à 9
    csp.restreindre("LO", range(1, 5))      # règle 6 : lourd dans les places 1 à 4
    csp.domaines["FG"].discard(1)           # règle 7 : fragile jamais en place 1

    # --- Règles BINAIRES (5, 8, 9, 10, 11) : lient deux palettes -----------
    csp.contraintes += [
        ("CH", "FR", lambda a, b: abs(a - b) >= 5),   # règle 5  : chimique loin du frais
        ("FG", "LO", lambda a, b: abs(a - b) >= 2),   # règle 8  : fragile à l'écart du lourd
        ("EL", "UR", lambda a, b: abs(a - b) <= 2),   # règle 9  : électronique près de l'urgent
        ("EL", "FG", lambda a, b: abs(a - b) >= 2),   # règle 10 : électronique à l'écart du fragile
        ("VR", "CH", lambda a, b: abs(a - b) >= 2),   # règle 11 : vrac à l'écart du chimique
    ]
    csp._construire_index()   # on reconstruit l'index car on a ajouté des règles
    return csp


# =============================================================================
# 3. QUESTIONS 20 ET 21 : RETOUR ARRIÈRE (BACKTRACKING)
# =============================================================================
def backtracking(csp, mrv=False, fc=False, toutes=True):
    """
    RÔLE
        Résout le CSP en plaçant les variables UNE PAR UNE. Si une variable n'a
        plus aucune valeur compatible avec celles déjà posées, on revient en
        arrière sur la variable précédente et on essaie une autre valeur.

    PARAMÈTRES
        csp    : le problème à résoudre
        mrv    : False -> ordre fixe du sujet (FR, UR, CH, LO, FG, EL, VR)
                 True  -> MRV + degré : on place d'abord la variable qui a le
                          MOINS de valeurs possibles (à égalité : la plus
                          contrainte). Elle a le plus de chances de bloquer,
                          donc mieux vaut la traiter tôt.
        fc     : True -> FORWARD CHECKING : après chaque placement, on retire
                 des domaines des variables voisines les valeurs devenues
                 impossibles, et on abandonne dès qu'un domaine devient vide.
        toutes : True -> compte TOUTES les solutions
                 False -> s'arrête à la première

    RETOUR : un dict avec
        noeuds    : nombre d'appels récursifs
        retours   : nombre de fois où une variable n'a plus aucune valeur possible
        solutions : nombre de solutions trouvées
        premiere  : la première solution (dict palette -> place)
        temps_ms  : durée d'exécution en millisecondes
    """
    stats = {"noeuds": 0, "retours": 0, "solutions": 0, "premiere": None}
    t0 = time.perf_counter()

    def choisir_variable(affectation, domaines):
        """Choisit la prochaine variable à placer (ordre fixe ou MRV + degré)."""
        restantes = [v for v in csp.variables if v not in affectation]
        if not mrv:
            return restantes[0]
        # clé de tri : (taille du domaine, -degré) -> plus petit domaine d'abord,
        # puis le plus grand degré (le signe moins inverse l'ordre).
        return min(restantes, key=lambda v: (len(domaines[v]),
                                             -csp.degre(v, set(restantes))))

    def rec(affectation, domaines):
        """
        Fonction récursive : place une variable puis s'appelle pour la suivante.
        affectation : dict des palettes déjà placées (palette -> place)
        domaines    : domaines courants (modifiés seulement avec forward checking)
        RETOUR      : True si l'on doit tout arrêter (mode "première solution").
        """
        stats["noeuds"] += 1                       # un appel récursif = un nœud

        # Cas de base : toutes les palettes sont placées -> c'est une solution.
        if len(affectation) == len(csp.variables):
            stats["solutions"] += 1
            if stats["premiere"] is None:
                stats["premiere"] = dict(affectation)   # on garde une copie
            return not toutes

        var = choisir_variable(affectation, domaines)
        a_une_valeur = False                       # var a-t-elle au moins une place possible ?

        for val in sorted(domaines[var]):          # valeurs dans l'ordre croissant
            # Test : val est-elle compatible avec toutes les palettes déjà posées ?
            if not all(csp.compatible(var, val, autre, v)
                       for autre, v in affectation.items()):
                continue

            nouveaux = domaines
            if fc:
                # FORWARD CHECKING : on copie les domaines (pour pouvoir revenir
                # en arrière sans rien casser), puis on filtre les voisins non placés.
                nouveaux = {u: set(d) for u, d in domaines.items()}
                nouveaux[var] = {val}
                vide = False
                for u in csp.voisins[var]:
                    if u in affectation:
                        continue
                    nouveaux[u] = {b for b in nouveaux[u]
                                   if csp.compatible(u, b, var, val)}
                    if not nouveaux[u]:            # un domaine vide = impasse
                        vide = True
                        break
                if vide:
                    continue                       # on abandonne cette valeur tout de suite

            a_une_valeur = True
            affectation[var] = val                 # on place la palette
            stop = rec(affectation, nouveaux)      # on passe à la suivante
            del affectation[var]                   # RETOUR ARRIÈRE : on défait le placement
            if stop:
                return True

        if not a_une_valeur:                       # aucune valeur possible : retour arrière
            stats["retours"] += 1
        return False

    rec({}, {v: set(d) for v, d in csp.domaines.items()})
    stats["temps_ms"] = (time.perf_counter() - t0) * 1000
    return stats


# =============================================================================
# 4. QUESTION 22 : AC-3 (COHÉRENCE D'ARC)
# =============================================================================
def reviser(csp, x, y):
    """
    RÔLE
        Étape de base d'AC-3 : rend l'arc (x, y) cohérent.
    PRINCIPE
        Une valeur a du domaine de x est gardée seulement s'il existe AU MOINS
        UNE valeur b dans le domaine de y compatible avec elle (un "support").
        Sinon, a ne peut apparaître dans aucune solution : on la supprime.
    EXEMPLE
        CH = 5 n'a aucun support dans FR : il faudrait FR = 0 ou 10, hors de
        {1, 2, 3}. Donc 5 est supprimé du domaine de CH.
    RETOUR : True si au moins une valeur a été supprimée du domaine de x.
    """
    supprime = False
    for a in list(csp.domaines[x]):           # list(...) : on modifie le domaine en boucle
        if not any(csp.compatible(x, a, y, b) for b in csp.domaines[y]):
            csp.domaines[x].discard(a)
            supprime = True
    return supprime


def ac3(csp):
    """
    RÔLE
        Rend TOUS les arcs cohérents (algorithme AC-3), SANS aucune affectation.
        Modifie csp.domaines directement.
    FONCTIONNEMENT
        1. On met tous les arcs dans une file.
        2. On retire un arc (x, y) et on le révise.
        3. Si le domaine de x a rétréci, les arcs (z, x) doivent être revus :
           ils s'appuyaient peut-être sur une valeur qui vient de disparaître.
        4. On s'arrête quand la file est vide.
    RETOUR
        False si un domaine est devenu vide (le problème est impossible),
        True sinon.
    ATTENTION : True ne garantit PAS qu'il existe une solution (voir Q23).
    """
    file = deque(csp.arcs.keys())
    while file:
        x, y = file.popleft()
        if reviser(csp, x, y):
            if not csp.domaines[x]:
                return False                  # domaine vide : impossible
            for z in csp.voisins[x]:          # les voisins de x sont à revoir
                if z != y:
                    file.append((z, x))
    return True


def afficher_domaines(csp, titre):
    """RÔLE : affiche le domaine de chaque variable (pour les questions 22 et 23)."""
    print(titre)
    for v in csp.variables:
        print(f"  {v}: {sorted(csp.domaines[v])}")


# =============================================================================
# 5. TESTS AUTOMATIQUES (assert)
# =============================================================================
def verifier(sol):
    """
    RÔLE
        Contrôle INDÉPENDANT d'une solution : on retape les règles du sujet
        directement (sans passer par la classe CSP). Si CSP contenait une
        erreur d'encodage, ce contrôle la détecterait.
    """
    s = sol
    assert len(set(s.values())) == 7                                  # règle 1
    assert 1 <= s["FR"] <= 3 and 1 <= s["UR"] <= 3                    # règles 2, 3
    assert 5 <= s["CH"] <= 9 and abs(s["CH"] - s["FR"]) >= 5          # règles 4, 5
    assert 1 <= s["LO"] <= 4 and s["FG"] != 1                         # règles 6, 7
    assert abs(s["FG"] - s["LO"]) >= 2                                # règle 8
    assert abs(s["EL"] - s["UR"]) <= 2 and abs(s["EL"] - s["FG"]) >= 2  # règles 9, 10
    assert abs(s["VR"] - s["CH"]) >= 2                                # règle 11


def tests():
    """
    RÔLE : vérifier que tout le code est correct. Si un assert échoue, le
    programme s'arrête avec une erreur. Cette fonction est appelée au lancement.
    """
    # Analyse de la question 19 : nombre d'affectations en force brute.
    assert 9 ** 7 == 4_782_969                      # sans la règle 1
    assert 9 * 8 * 7 * 6 * 5 * 4 * 3 == 181_440     # avec la règle 1

    # Une solution trouvée respecte bien toutes les règles du sujet.
    r = backtracking(construire_rayonnage(), toutes=False)
    verifier(r["premiere"])

    # VALEUR DE CONTRÔLE du sujet : le nombre de solutions doit être le MÊME
    # pour toutes les variantes (MRV, forward checking, AC-3 ne changent pas
    # l'ensemble des solutions, seulement la vitesse pour les trouver).
    nb = set()
    for mrv in (False, True):
        for fc in (False, True):
            nb.add(backtracking(construire_rayonnage(), mrv=mrv, fc=fc)["solutions"])
    c = construire_rayonnage()
    assert ac3(c)
    nb.add(backtracking(c, mrv=True, fc=True)["solutions"])
    assert len(nb) == 1, f"nombres de solutions différents : {nb}"

    # AC-3 : CH perd 5, EL perd 6 à 9, les autres domaines ne bougent pas.
    c = construire_rayonnage()
    avant = {v: set(d) for v, d in c.domaines.items()}
    assert ac3(c)
    assert c.domaines["CH"] == {6, 7, 8, 9}
    assert c.domaines["EL"] == {1, 2, 3, 4, 5}
    for v in ("FR", "UR", "LO", "FG", "VR"):
        assert c.domaines[v] == avant[v]

    # Question 23 : AC-3 ne voit pas l'impossibilité, le backtracking la prouve.
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    assert ac3(c) is True
    c2 = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c2.restreindre(v, {1, 2})
    assert backtracking(c2)["solutions"] == 0
    print("Tous les tests passent.\n")


# =============================================================================
# 6. PROGRAMME PRINCIPAL : produit les résultats du journal d'expériences
# =============================================================================
# Ce bloc ne s'exécute que si on lance CE fichier directement. Si un camarade
# fait "import partie4_csp" dans main.py, rien de tout ceci ne se lance.
if __name__ == "__main__":
    tests()

    # --- Question 21 : tableau comparatif des 5 variantes -------------------
    print("Question 21 : comparaison des variantes")
    print(f"{'Variante':<42}{'Noeuds':>8}{'Retours':>9}{'Solutions':>11}{'Temps (ms)':>12}")
    variantes = [("Backtracking simple", False, False, False),
                 ("+ MRV et degré", True, False, False),
                 ("+ forward checking", False, True, False),
                 ("+ MRV, degré et forward checking", True, True, False),
                 ("AC-3 puis MRV, degré et forward checking", True, True, True)]
    for nom, mrv, fc, avec_ac3 in variantes:
        c = construire_rayonnage()
        if avec_ac3:
            ac3(c)                      # on nettoie les domaines AVANT la recherche
        r = backtracking(c, mrv=mrv, fc=fc)
        print(f"{nom:<42}{r['noeuds']:>8}{r['retours']:>9}{r['solutions']:>11}{r['temps_ms']:>12.2f}")

    # --- Question 22 : domaines avant / après AC-3 --------------------------
    print()
    c = construire_rayonnage()
    afficher_domaines(c, "Question 22 : domaines AVANT AC-3")
    ac3(c)
    afficher_domaines(c, "Domaines APRÈS AC-3")

    # --- Question 23 : la contrainte de trop (FR, UR, EL dans {1, 2}) -------
    print("\nQuestion 23 : FR, UR, EL dans {1, 2}")
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    print("  AC-3 renvoie :", ac3(c), "(il ne détecte pas l'impossibilité)")
    c = construire_rayonnage()
    for v in ("FR", "UR", "EL"):
        c.restreindre(v, {1, 2})
    r = backtracking(c)
    print(f"  Backtracking : {r['solutions']} solution, {r['noeuds']} noeuds visités")

    # --- Exemple lisible : un rangement complet de l'allée ------------------
    sol = backtracking(construire_rayonnage(), toutes=False)["premiere"]
    allee = ["  "] * 9
    for pal, place in sol.items():
        allee[place - 1] = pal
    print("\nExemple de rangement (places 1 à 9) :", " | ".join(allee))
