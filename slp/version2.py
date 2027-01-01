"""Version 2 : autonomie sous incertitude (extension du projet, hors barème).

Même entrepôt, mêmes 12 points, mêmes murs. Mais le robot ne connaît plus les prix des cases,
et le sol peut le faire glisser. Il refait le même trajet beaucoup de fois et s'améliore.

- Monde : ce que le robot ne sait pas. Il cache les prix et fait glisser.
- Trois robots, avec les mêmes trois méthodes : commencer(), choisir(case), retenir(...).
      RobotQ       apprend une note par case et par direction (Q-learning)
      RobotAStar   calcule un chemin avec les prix qu'il connaît, et recommence s'il se trompait
      RobotHasard  avance au hasard
- jouer(monde, robot, nb_episodes, rng) : la même règle du jeu pour tous.

Toutes les fonctions aléatoires reçoivent un générateur rng, créé avec la graine G.
"""
from slp.recherche_informee import a_star, h_manhattan

DIRECTIONS = [(-1, 0), (1, 0), (0, 1), (0, -1)]       # nord, sud, est, ouest


class Monde:
    """L'entrepôt tel qu'il est vraiment. Le robot n'en voit qu'une partie."""

    def __init__(self, entrepot, depart, arrivee, p_glisse=0.2, rayon=1):
        self.entrepot = entrepot
        self.depart = depart
        self.arrivee = arrivee
        self.p_glisse = p_glisse
        self.rayon = rayon
        self.limite_pas = 4 * entrepot.lignes * entrepot.colonnes     # au-delà, le trajet est raté
        cases = [(l, c) for l in range(entrepot.lignes) for c in range(entrepot.colonnes)]
        self.prix = {case: entrepot.cout(case) for case in cases}     # caché au robot
        # sorties[case] = {numéro de direction: case voisine}, sans les directions bloquées par un mur
        self.sorties = {case: {} for case in cases}
        for l, c in cases:
            voisines = entrepot.voisins((l, c))
            for a in range(len(DIRECTIONS)):
                voisine = (l + DIRECTIONS[a][0], c + DIRECTIONS[a][1])
                if voisine in voisines:
                    self.sorties[(l, c)][a] = voisine

    def avancer(self, case, action, rng):
        """Case où le robot arrive vraiment. S'il glisse, c'est une autre voisine, au hasard."""
        autres = [voisine for a, voisine in self.sorties[case].items() if a != action]
        if autres and rng.random() < self.p_glisse:
            return rng.choice(autres)
        return self.sorties[case][action]

    def visibles(self, case):
        """{case: prix} pour les cases à une distance de Manhattan <= rayon, celle du robot comprise."""
        l, c = case
        vues = {}
        for dl in range(-self.rayon, self.rayon + 1):
            reste = self.rayon - abs(dl)
            for dc in range(-reste, reste + 1):
                if (l + dl, c + dc) in self.prix:
                    vues[(l + dl, c + dc)] = self.prix[(l + dl, c + dc)]
        return vues


class RobotHasard:
    """Choisit une direction possible au hasard, à chaque pas."""

    def __init__(self, monde, rng):
        self.monde = monde
        self.rng = rng

    def commencer(self):
        pass

    def choisir(self, case):
        return self.rng.choice(list(self.monde.sorties[case]))

    def retenir(self, case, action, suivante, prix):
        pass


class RobotAStar:
    """Suit le chemin de A* (Manhattan) calculé sur sa carte, c'est-à-dire les prix qu'il connaît.

    Une case jamais vue est supposée coûter 1. Quand il découvre qu'il se trompait, il recalcule.
    - tout_connu=True : il a la vraie carte dès le départ. C'est l'oracle.
    - memoire=False : il oublie les prix découverts à la fin de chaque trajet.
    """

    def __init__(self, monde, tout_connu=False, memoire=True):
        self.monde = monde
        self.memoire = memoire
        self.connus = dict(monde.prix) if tout_connu else {}
        self.prochaine = {}                 # plan : case -> case suivante

    # Les deux méthodes que a_star demande à un entrepôt
    def voisins(self, case):
        return list(self.monde.sorties[case].values())

    def cout(self, case):
        return self.connus.get(case, 1)

    def decouvrir(self, case):
        for vue, prix in self.monde.visibles(case).items():
            if self.cout(vue) != prix:
                self.prochaine = {}         # la carte était fausse : l'ancien plan ne vaut plus rien
            self.connus[vue] = prix

    def commencer(self):
        if not self.memoire:
            self.connus = {}
            self.prochaine = {}
        self.decouvrir(self.monde.depart)

    def choisir(self, case):
        if case not in self.prochaine:      # pas de plan pour cette case : on en calcule un
            chemin, _, _ = a_star(self, case, self.monde.arrivee, h_manhattan)
            for i in range(len(chemin) - 1):
                self.prochaine[chemin[i]] = chemin[i + 1]
        for action, voisine in self.monde.sorties[case].items():
            if voisine == self.prochaine[case]:
                return action

    def retenir(self, case, action, suivante, prix):
        self.decouvrir(suivante)


class RobotQ:
    """Q-learning : Q[l][c][a] est la note de la direction a dans la case (l, c).

    La récompense est l'opposé du prix payé : la meilleure note est donc la moins négative.
    Toutes les notes partent de 0. Comme tout coûte au moins 1, une direction jamais essayée
    a la meilleure note : le robot a envie d'essayer ce qu'il ne connaît pas.
    """

    def __init__(self, monde, rng, alpha=0.1, gamma=0.95, epsilon=0.1):
        self.monde = monde
        self.rng = rng
        self.alpha = alpha                  # vitesse d'apprentissage
        self.gamma = gamma                  # importance de la suite du trajet
        self.epsilon = epsilon              # part de hasard
        self.Q = [[[0.0] * len(DIRECTIONS) for _ in range(monde.entrepot.colonnes)]
                  for _ in range(monde.entrepot.lignes)]
        self.vues = set()

    def meilleure_note(self, case):
        notes = self.Q[case[0]][case[1]]
        return max(notes[a] for a in self.monde.sorties[case])

    def decouvrir(self, case):
        """Le rayon de vue : une direction jamais essayée qui mène à une case vue prend la note -prix."""
        for vue, prix in self.monde.visibles(case).items():
            if vue not in self.vues:
                self.vues.add(vue)
                for voisine in self.monde.sorties[vue].values():
                    for a, cible in self.monde.sorties[voisine].items():
                        if cible == vue and self.Q[voisine[0]][voisine[1]][a] == 0:
                            self.Q[voisine[0]][voisine[1]][a] = -prix

    def commencer(self):
        self.decouvrir(self.monde.depart)

    def choisir(self, case):
        possibles = list(self.monde.sorties[case])
        if self.rng.random() < self.epsilon:                    # explorer
            return self.rng.choice(possibles)
        meilleure = self.meilleure_note(case)                   # exploiter
        return self.rng.choice([a for a in possibles if self.Q[case[0]][case[1]][a] == meilleure])

    def retenir(self, case, action, suivante, prix):
        """Q(s,a) <- Q(s,a) + alpha * (r + gamma * max Q(s',.) - Q(s,a)), avec r = -prix."""
        suite = 0 if suivante == self.monde.arrivee else self.meilleure_note(suivante)
        notes = self.Q[case[0]][case[1]]
        notes[action] += self.alpha * (-prix + self.gamma * suite - notes[action])
        self.decouvrir(suivante)

    def politique(self):
        """{case: direction préférée}, ou None si rien ne distingue encore les directions."""
        resultat = {}
        for case, sorties in self.monde.sorties.items():
            notes = {a: self.Q[case[0]][case[1]][a] for a in sorties}
            meilleure = max(notes, key=notes.get)
            egales = len(set(notes.values())) == 1
            jamais_vue = notes[meilleure] == 0
            # une impasse n'a qu'une sortie : elle a une flèche dès qu'elle a une note
            resultat[case] = None if jamais_vue or (egales and len(notes) > 1) else meilleure
        return resultat


def trajet(monde, robot, rng):
    """Un épisode : du départ à l'arrivée. Renvoie (coût payé, nombre de pas, arrivé ou non)."""
    case, cout, pas = monde.depart, 0, 0
    robot.commencer()
    while case != monde.arrivee and pas < monde.limite_pas:
        action = robot.choisir(case)
        suivante = monde.avancer(case, action, rng)
        prix = monde.prix[suivante]                 # le prix se découvre en entrant
        robot.retenir(case, action, suivante, prix)
        case = suivante
        cout += prix
        pas += 1
    return cout, pas, case == monde.arrivee


def jouer(monde, robot, nb_episodes, rng):
    """Refait le même trajet nb_episodes fois. Le robot garde ce qu'il a appris."""
    return [trajet(monde, robot, rng) for _ in range(nb_episodes)]


def regret(cout, cout_oracle):
    """Ce que le robot paie en trop par rapport à l'oracle : 0,2 veut dire 20 % de plus."""
    return (cout - cout_oracle) / cout_oracle
