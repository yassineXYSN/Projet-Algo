"""Met à jour les tableaux et les figures du journal (aucun algorithme noté ici).

Chaque question de journal/journal.md contient un bloc
    <!-- tableaux partie2 11 -->  ...  <!-- fin des tableaux -->
que ce script remplit avec la section « Question 11 » de journal/resultats/partie2.md.
Les analyses, écrites en dehors de ces blocs, ne sont jamais modifiées.

Lancement depuis la racine, après les scripts partie1 à partie4 :
    python -m experiences.journal
"""

JOURNAL = "journal/journal.md"
DEBUT, FIN = "<!-- tableaux ", "<!-- fin des tableaux -->"


def lire(chemin):
    with open(chemin, encoding="utf-8") as fichier:
        return fichier.read()


def section(partie, question):
    """Texte des résultats d'une question, sans son titre."""
    texte = lire(f"journal/resultats/{partie}.md")
    for morceau in texte.split("\n## ")[1:]:
        titre, _, corps = morceau.partition("\n")
        if titre.split()[:2] == ["Question", question]:
            corps = corps.replace("](../figures/", "](figures/")
            lignes = [f"**{x[4:]}**" if x.startswith("### ") else x for x in corps.strip().split("\n")]
            return "\n".join(lignes)
    raise ValueError(f"Question {question} introuvable dans journal/resultats/{partie}.md")


def main():
    morceaux = lire(JOURNAL).split(DEBUT)
    resultat = [morceaux[0]]
    for morceau in morceaux[1:]:
        repere = morceau[:morceau.index(" -->")]
        suite = morceau[morceau.index(FIN):]
        resultat.append(f"{repere} -->\n\n{section(*repere.split())}\n\n{suite}")
    with open(JOURNAL, "w", encoding="utf-8") as fichier:
        fichier.write(DEBUT.join(resultat))
    print(f"{len(morceaux) - 1} blocs de résultats mis à jour dans {JOURNAL}")


if __name__ == "__main__":
    main()
