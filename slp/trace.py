"""Enregistreur d'événements pour la visualisation 3D (hors algorithmes notés).

Par défaut emit() ne fait rien : les exécutions notées et les mesures de temps ne sont pas touchées,
et aucune signature imposée ne change. Pour enregistrer :

    from slp import trace
    with trace.enregistrer() as evenements:
        a_star(entrepot, depart, arrivee, h_manhattan)
    # evenements est une liste de dict ; tools/record.py l'écrit en JSON

Chaque responsable ajoute lui-même des lignes trace.emit(...) aux moments clés de son algorithme.
Noms d'événements (voir le plan) :
  Partie 1 : maze_push(case), maze_pop(case), carve(a, b), open(a, b)
  Partie 2 : frontier_push(case, g, f), frontier_pop(case, g), parent_update(case, g),
             path(chemin, cout, nb_explores)
  Partie 3 : tour(iter, cost, tournee, T, accepted), palier(T),
             generation(gen, best_cost, best_tournee, diversity), hk_states(count)
  Partie 4 : assign(var, val, depth), unassign(var, val), prune(var, val, by), backtrack(var),
             domains(snapshot), solution(assignment)
"""

_evenements = None


def emit(evenement, **donnees):
    """Ajoute un événement si un enregistrement est en cours ; sinon ne fait rien."""
    if _evenements is None:
        return
    donnees["t"] = len(_evenements)
    donnees["ev"] = evenement
    _evenements.append(donnees)


def actif():
    """True si un enregistrement est en cours."""
    return _evenements is not None


class enregistrer:
    """Gestionnaire de contexte : collecte les événements émis pendant le bloc with."""

    def __enter__(self):
        global _evenements
        self._precedent = _evenements
        _evenements = []
        return _evenements

    def __exit__(self, *exc):
        global _evenements
        _evenements = self._precedent
        return False
