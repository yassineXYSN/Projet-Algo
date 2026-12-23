# Visualiseur 3D (hors barème, construit avec l'IA)

Application Vite + TypeScript + Three.js qui rejoue les exécutions des algorithmes de l'équipe.
Elle ne contient aucun algorithme noté : elle lit seulement `public/scene.json` et `public/runs.json`.

```bash
python tools/export_runs.py   # depuis la racine : écrit les deux fichiers JSON
cd viz
npm install
npm run dev                   # http://localhost:5173
```

Mode d'emploi, captures et algorithmes disponibles : [`docs/visualizer.md`](../docs/visualizer.md).

| Fichier | Rôle |
| --- | --- |
| `src/timeline.ts` | transforme une exécution en chronologie ; tout l'affichage est une fonction du temps |
| `src/view.ts` | un côté de l'écran : rayonnages, cases explorées, trajet, robot, repères |
| `src/hall.ts`, `src/models.ts`, `src/textures.ts` | décor, modèles et textures, dessinés en code |
| `src/shelf.ts` | le rayonnage de la Partie 4 |
| `src/cameras.ts`, `src/post.ts` | caméras ; halo lumineux et rendu final |
| `src/ui.ts` | panneaux, légende et barre de lecture |
