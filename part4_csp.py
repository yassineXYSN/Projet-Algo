"""
Partie 4 - Le rayonnage (CSP)
Smart Logistics Planner - 1C IA

Variables : FR, UR, CH, LO, FG, EL, VR
Domaines  : emplacements 1..9
Contraintes : règles 1 à 11 du sujet
"""

import time

# ============================================================
# Q19 : Modélisation générique d'un CSP
# ============================================================

class CSP:
    def __init__(self, variables, domaines, contraintes):
        """
        variables : liste de noms
        domaines  : dict {var: iterable de valeurs}
        contraintes : liste de tuples
            - (X, fonction)        : contrainte unaire (filtre le domaine)
            - (X, Y, fonction)     : contrainte binaire (fonction(vx, vy) -> bool)
        """
        self.variables = list(variables)
        self.domaines = {x: set(domaines[x]) for x in self.variables}
        self.contraintes_binaires = []
        self.voisins = {x: set() for x in self.variables}

        for c in contraintes:
            if len(c) == 2:
                X, f = c
                self.domaines[X] = {v for v in self.domaines[X] if f(v)}
            elif len(c) == 3:
                X, Y, f = c
                self.contraintes_binaires.append((X, Y, f))
                self.voisins[X].add(Y)
                self.voisins[Y].add(X)

        # Cache des contraintes binaires : ACCUMULER toutes les contraintes
        # pour chaque paire (X, Y), ne pas écraser.
        self._cache = {}
        for (X, Y, f) in self.contraintes_binaires:
            # Direction (X, Y)
            if (X, Y) in self._cache:
                prev = self._cache[(X, Y)]
                self._cache[(X, Y)] = (lambda a, b, p=prev, c=f: p(a, b) and c(a, b))
            else:
                self._cache[(X, Y)] = f

            # Direction inverse (Y, X) : f(b, a)
            rev = (lambda a, b, c=f: c(b, a))
            if (Y, X) in self._cache:
                prev = self._cache[(Y, X)]
                self._cache[(Y, X)] = (lambda a, b, p=prev, c=rev: p(a, b) and c(a, b))
            else:
                self._cache[(Y, X)] = rev

    def contrainte_ok(self, X, vx, Y, vy):
        f = self._cache.get((X, Y))
        if f is None:
            return True
        return f(vx, vy)

    def voisins_de(self, X):
        return self.voisins[X]

    def copie_domaines(self):
        return {x: set(self.domaines[x]) for x in self.variables}


# ============================================================
# Encodage du problème du rayonnage
# ============================================================

def construire_csp_rayonnage():
    variables = ['FR', 'UR', 'CH', 'LO', 'FG', 'EL', 'VR']
    domaines = {x: list(range(1, 10)) for x in variables}

    def diff(a, b):          return a != b
    def abs_ge(a, b, k):     return abs(a - b) >= k
    def abs_le(a, b, k):     return abs(a - b) <= k

    contraintes = [
        # --- Règles unaires (2,3,4,6,7) ---
        ('FR', lambda v: 1 <= v <= 3),
        ('UR', lambda v: 1 <= v <= 3),
        ('CH', lambda v: 5 <= v <= 9),
        ('LO', lambda v: 1 <= v <= 4),
        ('FG', lambda v: v != 1),

        # --- Règles binaires (5,8,9,10,11) ---
        ('CH', 'FR', lambda a, b: abs_ge(a, b, 5)),
        ('FG', 'LO', lambda a, b: abs_ge(a, b, 2)),
        ('EL', 'UR', lambda a, b: abs_le(a, b, 2)),
        ('EL', 'FG', lambda a, b: abs_ge(a, b, 2)),
        ('VR', 'CH', lambda a, b: abs_ge(a, b, 2)),
    ]

    # --- Règle 1 : tous différents ---
    for i in range(len(variables)):
        for j in range(i + 1, len(variables)):
            contraintes.append((variables[i], variables[j], diff))

    return CSP(variables, domaines, contraintes)


# ============================================================
# Q20 + Q21 : Backtracking (simple, MRV/degré, forward checking)
# ============================================================

def backtracking(csp, compter_tout=False, mrv=False, fc=False):
    """
    Retourne :
      si compter_tout=False : (solution_ou_None, noeuds, backtracks)
      si compter_tout=True  : (liste_solutions, noeuds, backtracks)
    """
    noeuds = [0]
    backtracks = [0]
    solutions = []
    domaines = csp.copie_domaines()
    affectation = {}

    def choisir_variable():
        non_assignees = [x for x in csp.variables if x not in affectation]
        if not non_assignees:
            return None
        if not mrv:
            return non_assignees[0]
        def cle(x):
            nb = len(domaines[x])
            deg = sum(1 for y in csp.voisins_de(x) if y not in affectation)
            return (nb, -deg)   # moins de valeurs, puis plus de degré
        return min(non_assignees, key=cle)

    def compatible(x, vx):
        for y, vy in affectation.items():
            if y == x:
                continue
            if not csp.contrainte_ok(x, vx, y, vy):
                return False
        return True

    def filtrer_voisins(x, vx):
        sauvegarde = {}
        for y in csp.voisins_de(x):
            if y in affectation:
                continue
            sauvegarde[y] = set(domaines[y])
            domaines[y] = {vy for vy in domaines[y]
                           if csp.contrainte_ok(x, vx, y, vy)}
            if not domaines[y]:
                return False, sauvegarde
        return True, sauvegarde

    def restaurer(sauvegarde):
        for y, vals in sauvegarde.items():
            domaines[y] = vals

    def backtrack():
        noeuds[0] += 1

        if len(affectation) == len(csp.variables):
            solutions.append(dict(affectation))
            return True

        x = choisir_variable()
        if x is None:
            return True

        trouve = False
        for vx in sorted(domaines[x]):
            if not compatible(x, vx):
                continue

            affectation[x] = vx

            sauvegarde = None
            if fc:
                ok, sauvegarde = filtrer_voisins(x, vx)
                if not ok:
                    restaurer(sauvegarde)
                    del affectation[x]
                    continue

            ok_branch = backtrack()
            if ok_branch:
                trouve = True
                if not compter_tout:
                    if fc:
                        restaurer(sauvegarde)
                    del affectation[x]
                    return True

            if fc:
                restaurer(sauvegarde)
            del affectation[x]

        if not trouve:
            backtracks[0] += 1
        return trouve

    backtrack()

    if compter_tout:
        return solutions, noeuds[0], backtracks[0]
    sol = solutions[0] if solutions else None
    return sol, noeuds[0], backtracks[0]


# ============================================================
# Q22 : AC-3
# ============================================================

def ac3(csp):
    """
    Rend tous les arcs cohérents (mute csp.domaines en place).
    Retourne True si tous les domaines restent non vides, False sinon.
    """
    domaines = csp.domaines  # mutation en place

    file = []
    for (X, Y, f) in csp.contraintes_binaires:
        file.append((X, Y))
        file.append((Y, X))

    while file:
        X, Y = file.pop(0)

        a_supprimer = []
        for vx in domaines[X]:
            support = False
            for vy in domaines[Y]:
                if csp.contrainte_ok(X, vx, Y, vy):
                    support = True
                    break
            if not support:
                a_supprimer.append(vx)

        if a_supprimer:
            for vx in a_supprimer:
                domaines[X].discard(vx)
            if not domaines[X]:
                return False
            for Z in csp.voisins_de(X):
                if Z != Y:
                    file.append((Z, X))

    return True


# ============================================================
# MAIN : exécute Q19 -> Q23 et affiche les résultats
# ============================================================

def main():
    print("=" * 70)
    print("PARTIE 4 - LE RAYONNAGE (CSP)")
    print("=" * 70)

    # ---------------- Q19 ----------------
    print("\n--- Q19 : Modélisation ---")
    csp = construire_csp_rayonnage()
    print("Variables :", csp.variables)
    for v in csp.variables:
        print(f"  {v} : {sorted(csp.domaines[v])}")
    print("Contraintes binaires :", len(csp.contraintes_binaires))

    print("\nAnalyse Q19 :")
    print(f"  (a) sans règle 1 : 9^7 = {9**7}")
    print(f"  (b) avec règle 1 : 9!/(9-7)! = {9*8*7*6*5*4*3}")

    # ---------------- Q20 ----------------
    print("\n--- Q20 : Backtracking simple ---")
    sol, n, b = backtracking(csp, compter_tout=False)
    print(f"Première solution : {sol}")
    print(f"Noeuds : {n} | Backtracks : {b}")

    solutions, n, b = backtracking(csp, compter_tout=True)
    nb_ref = len(solutions)
    ref_set = {frozenset(s.items()) for s in solutions}
    print(f"Nombre total de solutions : {nb_ref}")
    print(f"Noeuds (toutes solutions) : {n} | Backtracks : {b}")

    # ---------------- Q21 ----------------
    print("\n--- Q21 : Variantes ---")
    print(f"{'Variante':42s} | {'Noeuds':>7s} | {'Backtracks':>10s} | {'Temps (ms)':>10s}")
    print("-" * 80)

    variantes = [
        ("Backtracking simple",              dict(mrv=False, fc=False)),
        ("+ MRV et degré",                   dict(mrv=True,  fc=False)),
        ("+ Forward checking",               dict(mrv=False, fc=True)),
        ("+ MRV, degré et forward checking", dict(mrv=True,  fc=True)),
    ]

    for nom, kwargs in variantes:
        t0 = time.perf_counter()
        sols, n, b = backtracking(csp, compter_tout=True, **kwargs)
        t1 = time.perf_counter()
        t_ms = (t1 - t0) * 1000
        print(f"{nom:42s} | {n:7d} | {b:10d} | {t_ms:10.2f}")
        cur_set = {frozenset(s.items()) for s in sols}
        if cur_set != ref_set:
            print(f"  [!] {nom}: missing {len(ref_set - cur_set)}, extra {len(cur_set - ref_set)}")
        assert len(sols) == nb_ref, f"ERREUR : solutions différentes pour {nom}"

    # AC-3 puis MRV + FC
    t0 = time.perf_counter()
    csp_ac3 = construire_csp_rayonnage()
    ok = ac3(csp_ac3)
    if ok:
        sols, n, b = backtracking(csp_ac3, compter_tout=True, mrv=True, fc=True)
    else:
        sols, n, b = [], 0, 0
    t1 = time.perf_counter()
    t_ms = (t1 - t0) * 1000
    print(f"{'AC-3 puis MRV, degré et FC':42s} | {n:7d} | {b:10d} | {t_ms:10.2f}")
    assert len(sols) == nb_ref, "ERREUR : AC-3 a changé le nombre de solutions"

    # ---------------- Q22 ----------------
    print("\n--- Q22 : AC-3 ---")
    csp_ac3 = construire_csp_rayonnage()
    print("Domaines AVANT AC-3 :")
    for v in csp_ac3.variables:
        print(f"  {v} : {sorted(csp_ac3.domaines[v])}")

    ok = ac3(csp_ac3)
    print(f"\nAC-3 ok : {ok}")
    print("Domaines APRÈS AC-3 :")
    for v in csp_ac3.variables:
        print(f"  {v} : {sorted(csp_ac3.domaines[v])}")

    # ---------------- Q23 ----------------
    print("\n--- Q23 : Contrainte de la caméra ---")
    csp_cam = construire_csp_rayonnage()
    csp_cam.domaines['FR'] = {1, 2}
    csp_cam.domaines['UR'] = {1, 2}
    csp_cam.domaines['EL'] = {1, 2}

    ok = ac3(csp_cam)
    print(f"AC-3 seul détecte l'impossibilité ? {'OUI' if not ok else 'NON'}")
    print(f"AC-3 retourne : {ok}")

    sol, n, b = backtracking(csp_cam, compter_tout=False)
    print(f"Backtracking : solution = {sol} | noeuds = {n} | backtracks = {b}")

    sols, n, b = backtracking(csp_cam, compter_tout=True)
    print(f"Backtracking (toutes solutions) : {len(sols)} solution(s) | noeuds = {n} | backtracks = {b}")


if __name__ == "__main__":
    main()