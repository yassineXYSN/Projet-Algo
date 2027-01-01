"""Expériences — Version 2 : autonomie sous incertitude (extension, hors barème).

Le robot refait NB_EPISODES fois le trajet du point 0 au point 6 sans connaître les prix des cases.
On compare le Q-learning à l'oracle, à A* sur une carte incomplète et à une marche au hasard.
Écrit aussi tous les chiffres, les courbes et les flèches dans journal/resultats/version2.json.

Lancement depuis la racine (environ 8 minutes) :
    python -m experiences.version2
"""

import math
import random

import matplotlib.pyplot as plt

from experiences.commun import COULEURS, Rapport, ecrire_json, entrepot_groupe, nombre
from experiences.partie3 import G, moyenne
from slp import config
from slp.recherche_informee import a_star, h_manhattan
from slp.version2 import DIRECTIONS, Monde, RobotAStar, RobotHasard, RobotQ, jouer, regret

TRAJET = (0, 6)                            # points d'intérêt : du quai à la zone F
GRAINES = [G + i for i in range(5)]        # G, G+1, ..., G+4
NB_EPISODES = 1000
DERNIERS = 100                             # le résultat final est la moyenne des 100 derniers
FENETRE = 50                               # moyenne glissante des courbes
INSTANTANES = [0, 50, 200, 500, 1000]      # épisodes où l'on regarde la politique
LONGUE_DUREE = [500, 1000, 2000, 3000]     # pour l'essai avec plus de trajets
BASE = {"p_glisse": 0.2, "rayon": 1, "alpha": 0.1, "epsilon": 0.1}
GAMMAS = [0.95, 1]                         # le réglage prévu, puis celui qui compte le coût total
BALAYAGE = [("epsilon", [0.05, 0.1, 0.3]), ("alpha", [0.05, 0.1, 0.3]),
            ("p_glisse", [0, 0.2, 0.4]), ("rayon", [0, 1, 2, 3])]
NOMS = {"epsilon": "ε", "alpha": "α", "p_glisse": "p (glissade)", "rayon": "R (rayon de vue)"}
LETTRES = "NSEO"                           # dans l'ordre de DIRECTIONS

deja_fait = {}                             # évite de relancer deux fois la même expérience


def creer_monde(entrepot, p_glisse, rayon):
    depart, arrivee = TRAJET
    return Monde(entrepot, config.POINTS[depart], config.POINTS[arrivee], p_glisse, rayon)


def creer_robot(methode, monde, rng, alpha, gamma, epsilon):
    if methode == "oracle":
        return RobotAStar(monde, tout_connu=True)
    if methode == "a_star":
        return RobotAStar(monde)
    if methode == "a_star_sans_memoire":
        return RobotAStar(monde, memoire=False)
    if methode == "hasard":
        return RobotHasard(monde, rng)
    return RobotQ(monde, rng, alpha, gamma, epsilon)


def examen(monde, robot):
    """100 trajets sans hasard et sans apprentissage. Le robot est ensuite remis comme avant."""
    avant = robot.epsilon, robot.alpha, robot.rng
    rng = random.Random(G)                 # un autre générateur : l'examen ne change pas la suite
    robot.epsilon, robot.alpha, robot.rng = 0, 0, rng
    resultat = jouer(monde, robot, DERNIERS, rng)
    robot.epsilon, robot.alpha, robot.rng = avant
    return resultat


def lancer(entrepot, methode, p_glisse=0.2, rayon=1, alpha=0.1, gamma=1, epsilon=0.1):
    """Une méthode, 5 graines. Renvoie les trajets, l'examen final et la politique à plusieurs moments."""
    if methode != "q":                     # ces réglages ne changent rien aux autres méthodes
        alpha = gamma = epsilon = None
    cle = (methode, p_glisse, rayon, alpha, gamma, epsilon)
    if cle in deja_fait:
        return deja_fait[cle]
    trajets, examens, politiques = [], [], {}
    for graine in GRAINES:
        rng = random.Random(graine)
        monde = creer_monde(entrepot, p_glisse, rayon)
        robot = creer_robot(methode, monde, rng, alpha, gamma, epsilon)
        historique = []
        for instant in INSTANTANES:        # même robot, même rng : comme un seul appel de 1000 épisodes
            historique += jouer(monde, robot, instant - len(historique), rng)
            if methode == "q" and graine == G:
                politiques[instant] = robot.politique()
        trajets.append(historique)
        if methode == "q":
            examens.append(examen(monde, robot))
    deja_fait[cle] = {"trajets": trajets, "examens": examens, "politiques": politiques}
    return deja_fait[cle]


def ecart_type(valeurs):
    m = moyenne(valeurs)
    return math.sqrt(moyenne([(x - m) ** 2 for x in valeurs]))


def resume(historiques):
    """Moyennes sur tous les trajets reçus : coût, pas, part de trajets réussis (%)."""
    tous = [t for historique in historiques for t in historique]
    return {"cout": moyenne([t[0] for t in tous]), "pas": moyenne([t[1] for t in tous]),
            "reussite": 100 * moyenne([t[2] for t in tous])}


def cout_oracle(entrepot, p_glisse):
    """Coût moyen de l'oracle dans les mêmes conditions, sur tous ses trajets."""
    return resume(lancer(entrepot, "oracle", p_glisse)["trajets"])["cout"]


def courbe(historiques):
    """Par épisode : coût moyen et écart-type sur les 5 graines, puis moyenne glissante."""
    couts = [[h[e][0] for h in historiques] for e in range(NB_EPISODES)]
    moyennes = [moyenne(c) for c in couts]
    glissante = [moyenne(moyennes[max(0, e - FENETRE + 1):e + 1]) for e in range(NB_EPISODES)]
    return {"cout_moyen": moyennes, "ecart_type": [ecart_type(c) for c in couts], "moyenne_glissante": glissante}


def convergence(historiques):
    """Premier épisode à partir duquel la moyenne glissante reste à moins de 10 % du coût final.

    None si moins de 95 % des derniers trajets arrivent : le robot n'a pas convergé vers une solution.
    """
    final = resume([h[-DERNIERS:] for h in historiques])
    if final["reussite"] < 95:
        return None
    glissante = courbe(historiques)["moyenne_glissante"]
    episode = NB_EPISODES
    while episode > 0 and abs(glissante[episode - 1] - final["cout"]) <= 0.1 * final["cout"]:
        episode -= 1
    return episode + 1


def pourcent(x):
    return f"{nombre(100 * x, 1)} %"


def points_de_depart(r, entrepot):
    """Sans glissade : ce que gagne celui qui connaît les prix."""
    r.texte("## Question A : ce que coûte l'ignorance")
    monde = creer_monde(entrepot, 0, 1)
    chemin, cout, _ = a_star(entrepot, monde.depart, monde.arrivee, h_manhattan)
    aveugle = RobotAStar(monde)            # sa carte est vide : tout coûte 1
    cru, pas, _ = a_star(aveugle, monde.depart, monde.arrivee, h_manhattan)
    paye = sum(entrepot.cout(case) for case in cru[1:])
    r.tableau(["Robot", "Pas", "Coût payé", "Regret"],
              [["Connaît tous les prix (oracle)", len(chemin) - 1, cout, "0 %"],
               ["Croit que tout coûte 1, sans rien corriger", pas, paye, pourcent(regret(paye, cout))]])
    r.texte(f"Trajet du point {TRAJET[0]} au point {TRAJET[1]}, sans glissade.")
    return {"oracle": {"pas": len(chemin) - 1, "cout": cout}, "tout_a_1": {"pas": pas, "cout": paye}}


def tableau_final(r, entrepot):
    r.texte(f"## Question B : les méthodes, sur les {DERNIERS} derniers trajets de {NB_EPISODES}")
    lignes_json = []
    for p in (0, BASE["p_glisse"]):
        r.texte(f"### {'Sans glissade (p = 0)' if p == 0 else f'Avec glissades (p = {nombre(p)})'}")
        reference = cout_oracle(entrepot, p)
        essais = [("Oracle (A*, connaît les prix)", lancer(entrepot, "oracle", p)["trajets"], DERNIERS),
                  ("A*, corrige sa carte", lancer(entrepot, "a_star", p)["trajets"], DERNIERS),
                  ("A*, oublie tout après chaque trajet",
                   lancer(entrepot, "a_star_sans_memoire", p)["trajets"], DERNIERS)]
        for gamma in GAMMAS:
            q = lancer(entrepot, "q", p, gamma=gamma)
            nom = f"Q-learning, γ = {nombre(gamma)}"
            essais += [(nom, q["trajets"], DERNIERS), (nom + ", examen sans hasard", q["examens"], DERNIERS)]
        essais.append(("Marche au hasard", lancer(entrepot, "hasard", p)["trajets"], DERNIERS))
        lignes = []
        for nom, historiques, n in essais:
            x = resume([h[-n:] for h in historiques])
            x.update(methode=nom, p=p, regret=regret(x["cout"], reference),
                     premier_trajet=moyenne([h[0][0] for h in historiques]))
            lignes_json.append(x)
            lignes.append([nom, nombre(x["cout"], 1), nombre(x["pas"], 1), pourcent(x["regret"]),
                           f"{nombre(x['reussite'], 1)} %",
                           "—" if "examen" in nom else nombre(x["premier_trajet"], 1)])
        r.tableau(["Méthode", "Coût moyen", "Pas moyens", "Regret", "Trajets réussis", "Coût du 1er trajet"], lignes)
        r.texte(f"Coût de référence, oracle sur ses {NB_EPISODES} trajets et {len(GRAINES)} graines : "
                f"{nombre(reference, 1)}.")
    limite = creer_monde(entrepot, 0, 1).limite_pas
    r.texte(f"Un trajet est arrêté après {limite} pas (4 par case) : il compte comme raté, "
            "avec le coût déjà payé. Son vrai coût serait donc plus grand.")
    return lignes_json


def apprentissage(r, entrepot):
    r.texte("## Question C : le robot apprend-il ?")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    donnees, lignes = [], []
    for p, ax in zip((0, BASE["p_glisse"]), axes):
        reference = cout_oracle(entrepot, p)
        series = [(f"Q-learning, γ = {nombre(g)}", lancer(entrepot, "q", p, gamma=g)["trajets"]) for g in GAMMAS]
        series.append(("A*, corrige sa carte", lancer(entrepot, "a_star", p)["trajets"]))
        for (nom, historiques), couleur in zip(series, COULEURS):
            c = courbe(historiques)
            donnees.append({"methode": nom, "p": p, "oracle": reference, **c})
            episodes = range(1, NB_EPISODES + 1)
            ax.plot(episodes, c["moyenne_glissante"], color=couleur, linewidth=2, label=nom)
            # écart-type entre les graines, lissé de la même façon
            ecarts = [moyenne(c["ecart_type"][max(0, e - FENETRE + 1):e + 1]) for e in range(NB_EPISODES)]
            ax.fill_between(episodes, [max(1, m - s) for m, s in zip(c["moyenne_glissante"], ecarts)],
                            [m + s for m, s in zip(c["moyenne_glissante"], ecarts)], color=couleur, alpha=0.15)
            lignes.append([nom, nombre(p)] + [pourcent(regret(c["moyenne_glissante"][e - 1], reference))
                                              for e in (50, 200, 500, 1000)])
        ax.axhline(reference, color="black", linestyle=":", label=f"oracle ({nombre(reference, 1)})")
        ax.set_title("sans glissade" if p == 0 else f"avec glissades, p = {nombre(p)}")
        ax.set_yscale("log")
        ax.set_xlabel("épisode")
        ax.grid(alpha=0.25)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    axes[0].set_ylabel(f"coût du trajet (moyenne sur {FENETRE} épisodes)")
    r.figure(fig, "v2_apprentissage.png")
    r.texte(f"Regret moyen sur les {FENETRE} épisodes précédents, {len(GRAINES)} graines :")
    r.tableau(["Méthode", "p", "Épisode 50", "Épisode 200", "Épisode 500", "Épisode 1000"], lignes)
    return donnees


def suivre_les_fleches(monde, politique):
    """Chemin obtenu en suivant les flèches sans glisser. Il s'arrête s'il boucle ou n'a plus de flèche."""
    case, chemin = monde.depart, [monde.depart]
    while case != monde.arrivee and politique[case] is not None:
        case = monde.sorties[case][politique[case]]
        if case in chemin:
            return chemin, False
        chemin.append(case)
    return chemin, case == monde.arrivee


def dessiner_politique(ax, entrepot, politique, titre):
    for l in range(entrepot.lignes):
        for c in range(entrepot.colonnes):
            if c < entrepot.colonnes - 1 and entrepot.mur_ver[l][c]:
                ax.plot([c + 0.5, c + 0.5], [l - 0.5, l + 0.5], color="black", linewidth=1)
            if l < entrepot.lignes - 1 and entrepot.mur_hor[l][c]:
                ax.plot([c - 0.5, c + 0.5], [l + 0.5, l + 0.5], color="black", linewidth=1)
    fleches = [(l, c, DIRECTIONS[a]) for (l, c), a in politique.items() if a is not None]
    if fleches:
        ax.quiver([c for _, c, _ in fleches], [l for l, _, _ in fleches], [d[1] for _, _, d in fleches],
                  [d[0] for _, _, d in fleches], color=COULEURS[0], angles="xy", scale_units="xy", scale=1.6,
                  pivot="mid", width=0.004)
    for point in TRAJET:
        l, c = config.POINTS[point]
        ax.scatter(c, l, color="red", s=90, zorder=5)
        ax.text(c, l, str(point), color="white", ha="center", va="center", fontsize=8, zorder=6)
    ax.set_title(titre)
    ax.set_xlim(-0.5, entrepot.colonnes - 0.5)
    ax.set_ylim(entrepot.lignes - 0.5, -0.5)
    ax.set_xticks([])
    ax.set_yticks([])


def politique_apprise(r, entrepot):
    r.texte("## Question D : ce que le robot a compris (graine G)")
    r.texte(f"Une flèche par case : la direction qui a la meilleure note. p = {nombre(BASE['p_glisse'])}, "
            f"R = {BASE['rayon']}. Sans flèche : rien ne distingue encore les directions de la case.")
    monde = creer_monde(entrepot, BASE["p_glisse"], BASE["rayon"])
    donnees, lignes = [], []
    for gamma in GAMMAS:
        politiques = lancer(entrepot, "q", gamma=gamma)["politiques"]
        for episode, politique in politiques.items():
            chemin, arrive = suivre_les_fleches(monde, politique)
            cout = sum(monde.prix[case] for case in chemin[1:])
            nb = sum(a is not None for a in politique.values())
            lignes.append([nombre(gamma), episode, nb, f"oui, coût {cout}" if arrive else "non"])
            donnees.append({
                "gamma": gamma, "episode": episode, "cases_avec_fleche": nb, "arrive": arrive,
                "cout_sans_glisser": cout if arrive else None, "chemin": chemin,
                "fleches": ["".join("." if politique[(l, c)] is None else LETTRES[politique[(l, c)]]
                                    for c in range(entrepot.colonnes)) for l in range(entrepot.lignes)]})
    r.tableau(["γ", "Épisode", "Cases avec une flèche", "Les flèches mènent du quai au point 6 ?"], lignes)
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    for ax, episode in zip(axes.flat, (0, 50, 200, 500)):
        dessiner_politique(ax, entrepot, lancer(entrepot, "q", gamma=1)["politiques"][episode], f"épisode {episode}")
    fig.suptitle("Politique apprise par le Q-learning (γ = 1)")
    r.figure(fig, "v2_politique.png")
    return donnees


def reglages(r, entrepot):
    r.texte("## Question E : l'effet de chaque réglage")
    r.texte("Un seul réglage change à la fois. Les autres gardent leur valeur de base : "
            + ", ".join(f"{NOMS[nom]} = {nombre(v)}" for nom, v in BASE.items()) + ".")
    donnees, lignes = [], []
    for nom, valeurs in BALAYAGE:
        for valeur in valeurs:
            options = dict(BASE, **{nom: valeur})
            reference = cout_oracle(entrepot, options["p_glisse"])
            a_star_final = resume([h[-DERNIERS:] for h in lancer(
                entrepot, "a_star", options["p_glisse"], options["rayon"])["trajets"]])
            ligne = [f"{NOMS[nom]} = {nombre(valeur)}"]
            for gamma in GAMMAS:
                essai = lancer(entrepot, "q", gamma=gamma, **options)
                final = resume([h[-DERNIERS:] for h in essai["trajets"]])
                final_examen = resume(essai["examens"])
                episode = convergence(essai["trajets"])
                donnees.append({"reglage": nom, "valeur": valeur, "gamma": gamma, "oracle": reference,
                                "regret_final": regret(final["cout"], reference), "reussite": final["reussite"],
                                "regret_examen": regret(final_examen["cout"], reference),
                                "reussite_examen": final_examen["reussite"], "convergence": episode,
                                "regret_a_star": regret(a_star_final["cout"], reference)})
                ligne += [pourcent(regret(final["cout"], reference)), f"{nombre(final['reussite'], 1)} %"]
            ligne.append(episode or "—")
            lignes.append(ligne + [pourcent(regret(a_star_final["cout"], reference))])
    r.tableau(["Réglage", "γ = 0,95 : regret", "γ = 0,95 : réussite", "γ = 1 : regret", "γ = 1 : réussite",
               "γ = 1 : épisode de convergence", "A*, corrige sa carte : regret"],
              lignes)
    r.texte("Convergence : premier épisode à partir duquel le coût moyen sur 50 épisodes reste à moins de 10 % "
            "de sa valeur finale. « — » : moins de 95 % des trajets arrivent.")
    return donnees


def total_actualise(prix, gamma):
    """prix[0] + gamma * prix[1] + gamma² * prix[2] + ... : ce que le Q-learning cherche à réduire."""
    return sum(gamma ** i * p for i, p in enumerate(prix))


def pourquoi_gamma(r, entrepot):
    """Compare deux plans, vus par le robot : aller au point 6, ou s'arrêter en route et tourner en rond."""
    r.texte("## Question F : pourquoi γ = 0,95 ne marche pas ici")
    monde = creer_monde(entrepot, 0, 1)
    chemin, _, _ = a_star(entrepot, monde.depart, monde.arrivee, h_manhattan)
    prix = [monde.prix[case] for case in chemin[1:]]
    # Tourner en rond : suivre le chemin jusqu'à une case de prix 1, puis faire des allers-retours
    # entre elle et une voisine de prix 1. arrets : les nombres de pas après lesquels c'est possible.
    arrets = [i for i in range(1, len(chemin)) if monde.prix[chemin[i]] == 1
              and any(monde.prix[v] == 1 for v in entrepot.voisins(chemin[i]))]
    lignes, donnees = [], []
    for gamma in (0.95, 0.99):
        aller = total_actualise(prix, gamma)
        rond, arret = min((total_actualise(prix[:i] + [1] * 3000, gamma), i) for i in arrets)
        donnees.append({"gamma": gamma, "aller_au_point_6": aller, "tourner_en_rond": rond, "apres_pas": arret})
        lignes.append([nombre(gamma), nombre(aller), f"{nombre(rond)} (en s'arrêtant après {arret} pas)",
                       "aller au point 6" if aller < rond else "tourner en rond"])
    aller = total_actualise(prix, 1)
    donnees.append({"gamma": 1, "aller_au_point_6": aller, "tourner_en_rond": None, "apres_pas": None})
    lignes.append(["1", nombre(aller), "infini", "aller au point 6"])
    r.tableau(["γ", "Aller au point 6", "Tourner en rond pour toujours", "Le moins cher, vu par le robot"], lignes)
    r.texte("Prix des cases du meilleur chemin, dans l'ordre : " + " ".join(str(p) for p in prix))
    return donnees


def plus_de_trajets(r, entrepot):
    r.texte(f"## Question G : et avec {LONGUE_DUREE[-1]} trajets ?")
    r.texte("Q-learning avec γ = 1, 5 graines. « En apprenant » : les 100 trajets précédents, avec ε = 0,1. "
            "« Examen » : 100 trajets sans hasard et sans apprentissage.")
    donnees, lignes = [], []
    for p in (0, BASE["p_glisse"]):
        reference = cout_oracle(entrepot, p)
        en_apprenant, examens = {n: [] for n in LONGUE_DUREE}, {n: [] for n in LONGUE_DUREE}
        for graine in GRAINES:
            rng = random.Random(graine)
            monde = creer_monde(entrepot, p, BASE["rayon"])
            robot = RobotQ(monde, rng, gamma=1)
            historique = []
            for n in LONGUE_DUREE:
                historique += jouer(monde, robot, n - len(historique), rng)
                en_apprenant[n].append(historique[-DERNIERS:])
                examens[n].append(examen(monde, robot))
        for n in LONGUE_DUREE:
            a, e = resume(en_apprenant[n]), resume(examens[n])
            donnees.append({"p": p, "episode": n, "oracle": reference, "cout": a["cout"],
                            "regret": regret(a["cout"], reference), "cout_examen": e["cout"],
                            "regret_examen": regret(e["cout"], reference), "reussite_examen": e["reussite"]})
            lignes.append([nombre(p), n, nombre(a["cout"], 1), pourcent(regret(a["cout"], reference)),
                           nombre(e["cout"], 1), pourcent(regret(e["cout"], reference)),
                           f"{nombre(e['reussite'], 1)} %"])
    r.tableau(["p", "Trajets", "Coût en apprenant", "Regret en apprenant", "Coût à l'examen",
               "Regret à l'examen", "Examens réussis"], lignes)
    return donnees


def main():
    r = Rapport("Version 2 : résultats", "python -m experiences.version2")
    r.texte("Tous ces chiffres sont reproductibles : ils ne dépendent que de G.")
    entrepot = entrepot_groupe()
    donnees = {"G": G, "trajet": TRAJET, "graines": GRAINES, "episodes": NB_EPISODES, "base": BASE,
               "gammas": GAMMAS, "fenetre": FENETRE, "derniers": DERNIERS}
    donnees["ignorance"] = points_de_depart(r, entrepot)
    donnees["tableau_final"] = tableau_final(r, entrepot)
    donnees["courbes"] = apprentissage(r, entrepot)
    donnees["politiques"] = politique_apprise(r, entrepot)
    donnees["reglages"] = reglages(r, entrepot)
    donnees["pourquoi_gamma"] = pourquoi_gamma(r, entrepot)
    donnees["plus_de_trajets"] = plus_de_trajets(r, entrepot)
    r.ecrire("version2.md")
    ecrire_json("version2.json", donnees)


if __name__ == "__main__":
    main()
