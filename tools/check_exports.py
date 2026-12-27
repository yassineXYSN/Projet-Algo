"""Vérifie les exports du visualiseur (outil hors barème).

    python tools/check_exports.py

Deux contrôles sur un export tout neuf :
  1. cohérence : aucun chemin ne traverse un mur, les coûts s'additionnent, chaque tournée visite
     tous ses points, chaque placement de palette respecte les règles ;
  2. accord avec le journal : les chiffres sont ceux des tableaux de journal/resultats/.
Branch and Bound n'est pas écrit : une DOUBLURE (held_karp et un compteur inventé) vérifie seulement
que son enregistrement marchera.
"""

import contextlib
import io
import re
from unittest import mock

import export_runs
import export_tours
from export_scene import CASES, RACINE, construire, scene

from slp import config, csp, tsp_base, tsp_exact


def verifier_scene(s):
    ouverts = sum(row.count(0) for row in s["wallsV"]) + sum(row.count(0) for row in s["wallsH"])
    assert ouverts == s["passages"] == config.NB_PASSAGES_LABYRINTHE + s["k"], ouverts
    couts = [c for row in s["costs"] for c in row]
    assert couts.count(3) == config.NB_CASES_ENCOMBREES
    assert couts.count(2) == config.NB_CASES_GLISSANTES
    assert [tuple(p["cell"]) for p in s["points"]] == config.POINTS


def verifier_chemin(monde, chemin, cout, depart, arrivee):
    chemin = [tuple(c) for c in chemin]
    assert (chemin[0], chemin[-1]) == (depart, arrivee)
    for a, b in zip(chemin, chemin[1:]):
        assert b in monde.voisins(a), f"{a} -> {b} traverse un mur"
    assert sum(monde.cout(c) for c in chemin[1:]) == cout


def verifier_tournee(monde, t, points):
    n = len(points)
    for image in t["evolution"]:
        assert image["tour"][0] == 0 and sorted(image["tour"]) == list(range(n))
    assert (t["evolution"][-1]["tour"], t["evolution"][-1]["cost"]) == (t["tour"], t["cost"])
    assert len(t["legs"]) == n and sum(leg["cost"] for leg in t["legs"]) == t["cost"]
    boucle = t["tour"] + [0]
    for i, j, leg in zip(boucle, boucle[1:], t["legs"]):
        verifier_chemin(monde, leg["path"], leg["cost"], points[i], points[j])


def verifier_recherche_csp(rayonnage, recherche):
    """Rejoue les événements : chaque placement est permis, chaque refus justifié, les comptes collent."""
    p, posees = rayonnage(), {}
    noeuds, retours, solutions, feuille = 1, 0, 0, False
    for op, var, val, *refus in recherche["steps"]:
        if op == "reject":
            autre, v, _ = refus
            assert posees[autre] == v and not p.compatible(var, val, autre, v)
        elif op == "assign":
            assert val in p.domaines[var] and var not in posees
            assert all(p.compatible(var, val, autre, v) for autre, v in posees.items())
            posees[var] = val
            noeuds, feuille = noeuds + 1, True
            if len(posees) == len(p.variables):
                assert csp.verifier(posees)
                solutions += 1
        else:
            retours += feuille and len(posees) < len(p.variables)
            assert posees.pop(var) == val
            feuille = False
    assert (noeuds, retours, solutions) == (recherche["nodes"], recherche["backtracks"], recherche["solutions"])


def verifier_runs(r, monde):
    for run in r["runs"]:
        if run["family"] == "maze":
            poses = [tuple(x) for x in run["steps"] if x]
            assert sorted(poses) == CASES and run["steps"].count(0) == len(CASES)
            assert run["carved"] == config.NB_PASSAGES_LABYRINTHE
            assert len(run["opened"]) == config.nb_passages_a_ouvrir(monde.graine)
        elif run["family"] == "search":
            for t in run["trips"].values():
                depart, arrivee = config.POINTS[t["from"]], config.POINTS[t["to"]]
                verifier_chemin(monde, t["path"], t["cost"], depart, arrivee)
                developpees = [tuple(case) for case, _ in t["steps"]]
                assert developpees[0] == depart and developpees[-1] == arrivee
                assert len(developpees) == t["explored"]
        elif run["family"] == "tour":
            points = [tuple(p) for p in run.get("points", config.POINTS)]
            for t in [run, *run.get("variants", {}).values()]:
                verifier_tournee(monde, t, points)
        elif run["family"] == "csp":
            for recherche in run["variants"].values():
                verifier_recherche_csp(csp.rayonnage, recherche)
        elif run["family"] == "ac3":
            domaines = {v: set(d) for v, d in run["domains"].items()}
            for var, val, _, _ in run["removals"]:
                domaines[var].remove(val)
            assert {v: sorted(d) for v, d in domaines.items()} == run["after"]
            if "search" in run:
                verifier_recherche_csp(csp.rayonnage_camera, run["search"])
                assert run["search"]["solutions"] == 0


# ----- Accord avec journal/resultats/ ------------------------------------------------


def tableaux(partie, question):
    """Les tableaux d'une question : une liste de tableaux, chacun une liste de lignes de texte."""
    texte = (RACINE / "journal" / "resultats" / f"partie{partie}.md").read_text(encoding="utf-8")
    section = next(s for s in texte.split("\n## ") if s.startswith(f"Question {question} "))
    blocs = re.findall(r"(?:^\|.*\n?)+", section, re.MULTILINE)
    return [[[c.strip() for c in ligne.strip("|").split("|")]
             for i, ligne in enumerate(bloc.strip().split("\n")) if i != 1] for bloc in blocs], section


def egal(journal, valeur):
    """valeur, arrondie comme dans le journal, est le nombre écrit (« 11,21 »)."""
    decimales = len(journal.partition(",")[2])
    assert abs(float(journal.replace(",", ".")) - valeur) <= 0.5 * 10 ** -decimales + 1e-9, (journal, valeur)


def domaine(texte):
    return [int(x) for x in re.findall(r"\d+", texte)]


def verifier_partie2(runs):
    (table, _), _ = tableaux(2, 11)
    ids = {journal: cle for cle, _, journal in export_runs.NOMS_Q11}
    assert len(table) == 10
    for ligne in table[1:]:
        trips = runs[ids[ligne[0]]]["trips"]
        for k, t in enumerate(("T1", "T2")):
            pas, cout, explores = ligne[1 + 3 * k:4 + 3 * k]
            assert (int(pas), int(cout), int(explores)) == (
                len(trips[t]["path"]) - 1, trips[t]["cost"], trips[t]["explored"]), (ligne[0], t)


def verifier_partie3(r, runs):
    (matrice,), _ = tableaux(3, 12)
    assert [[int(c) for c in ligne[1:]] for ligne in matrice[1:]] == r["matrix"]
    _, texte = tableaux(3, 13)
    assert int(re.search(r"coût (\d+)", texte)[1]) == runs["nearest"]["cost"]
    _, texte = tableaux(3, 14)
    assert int(re.search(r"Optimum : (\d+)", texte)[1]) == runs["held_karp"]["cost"]
    assert int(re.search(r"dictionnaire : (\d+)", texte)[1]) == runs["held_karp"]["count"]
    (descentes,), _ = tableaux(3, 15)  # la première descente du journal est celle de la graine G
    images = runs["two_opt"]["evolution"]
    assert [int(descentes[1][1]), int(descentes[1][2])] == [images[0]["cost"], runs["two_opt"]["cost"]]

    (recuit,), _ = tableaux(3, 16)
    for ligne, voisinage in zip(recuit[1:], ("swap", "2opt"), strict=True):
        for alpha, cout in zip(("0.8", "0.95", "0.995"), ligne[1:], strict=True):
            egal(cout, runs["annealing"]["variants"][f"{voisinage}|{alpha}"]["seeds"]["cost"])

    (genetique, _), _ = tableaux(3, 17)
    for p, meilleur, generation, debut, fin, moyenne in genetique[1:]:
        t = runs["genetic"]["variants"][p.replace(",", ".")]
        couts = [e["cost"] for e in t["evolution"][:301]]
        diversites = [e["value"] for e in t["evolution"][:301]]
        assert (int(meilleur), int(generation)) == (t["cost"], couts.index(t["cost"])), p
        assert (int(debut), int(fin)) == (diversites[0], diversites[-1]), p
        egal(moyenne, sum(diversites) / len(diversites))

    blocs, texte = tableaux(3, 18)
    assert [int(x) for x in re.findall(r"coût (\d+)\.", texte)][:2] == [
        runs["held_karp"]["reference"], runs["best30"]["reference"]]
    for (configs, methodes), suffixe in zip((blocs[0:2], blocs[2:4]), ("", "30"), strict=True):
        for nom, ecart in configs[1:]:
            trouve = re.match(r"(Échange|2-opt), α = (\S+)", nom)
            if trouve:
                cle = f"{'swap' if trouve[1] == 'Échange' else '2opt'}|{trouve[2].replace(',', '.')}"
                egal(ecart, runs["annealing" + suffixe]["variants"][cle]["seeds"]["gap"])
            else:
                cle = nom.partition("= ")[2].replace(",", ".")
                egal(ecart, runs["genetic" + suffixe]["variants"][cle]["seeds"]["gap"])
        for ligne, methode in zip(methodes[1:5], ("nearest", "two_opt", "annealing", "genetic")):
            graines = runs[methode + suffixe]["seeds"]
            for texte_journal, cle in zip(ligne[1:4], ("gap", "best", "worst")):
                egal(texte_journal, graines[cle])


def verifier_partie4(runs):
    (table,), _ = tableaux(4, 20)
    for ligne, cle in zip(table[1:], ("first", "all"), strict=True):
        t = runs["csp"]["variants"][cle]
        assert [int(x) for x in ligne[1:]] == [t["nodes"], t["backtracks"], t["solutions"]]
    (table,), _ = tableaux(4, 21)
    for numero, cle in ((1, "csp"), (4, "csp_mrv_fc")):
        t = runs[cle]["variants"]["all"]
        assert [int(table[numero][k]) for k in (1, 2, 4)] == [t["nodes"], t["backtracks"], t["solutions"]]
    (table,), _ = tableaux(4, 22)
    for palette, avant, apres, _ in table[1:]:
        assert (domaine(avant), domaine(apres)) == (
            runs["ac3"]["domains"][palette], runs["ac3"]["after"][palette]), palette
    (table,), texte = tableaux(4, 23)
    for ligne, exporte in zip(table[1:], runs["camera"]["table"], strict=True):
        assert [int(x) for x in ligne[1:]] == exporte[1:]
    for palette, places in re.findall(r"([A-Z]{2}) \{([^}]*)\}", texte):
        assert domaine(places) == runs["camera"]["after"][palette], palette


def main():
    monde = construire()
    s = scene(monde)
    verifier_scene(s)
    with contextlib.redirect_stdout(io.StringIO()):
        r = export_runs.exporter(monde)
    verifier_runs(r, monde)
    print(f"cohérence : {len(r['runs'])} exécutions valides, "
          f"{len(r['unavailable'])} en attente ({', '.join(x['label'] for x in r['unavailable'])})")
    assert [x["id"] for x in r["unavailable"]] == ["branch_bound"], r["unavailable"]

    runs = {run["id"]: run for run in r["runs"]}
    verifier_partie2(runs)
    verifier_partie3(r, runs)
    verifier_partie4(runs)
    print("journal : les Parties 2, 3 et 4 concordent avec journal/resultats/")

    M = r["matrix"]
    with mock.patch.object(tsp_exact, "branch_and_bound", lambda M: (*tsp_exact.held_karp(M), 1234)):
        run = export_tours.branch_and_bound(M)
    assert run["count"] == 1234 and tsp_base.cout_tournee(run["tour"], M) == runs["held_karp"]["cost"]
    print("doublure : l'enregistrement de Branch and Bound est prêt")


if __name__ == "__main__":
    main()
