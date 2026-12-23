# Visualiseur 3D (hors barème, construit avec l'IA)

Application Vite + TypeScript + Three.js avec deux écrans : des robots en direct dans l'entrepôt, et la
relecture des exécutions des algorithmes de l'équipe. Elle ne contient aucun algorithme noté : elle lit
seulement `public/scene.json` et `public/runs.json`. Le mode « Random » n'est qu'un comportement d'affichage.

```bash
python tools/export_runs.py   # depuis la racine : écrit les deux fichiers JSON
cd viz
npm install
npm run dev                   # http://localhost:5173
npm run check                 # vérifie les robots sans affichage (Node 22.18 ou plus)
```

Mode d'emploi, captures et algorithmes disponibles : [`docs/visualizer.md`](../docs/visualizer.md).

| Fichier | Rôle |
| --- | --- |
| `src/drive.ts`, `src/fleet.ts` | robots en direct, sans affichage : déplacement, caisses, fantômes |
| `src/routes.ts` | exécutions enregistrées qu'un robot peut suivre |
| `src/live.ts`, `src/hud.ts` | dessin des robots en direct ; vues, compteurs et liste des robots |
| `src/timeline.ts` | transforme une exécution en chronologie ; tout l'affichage est une fonction du temps |
| `src/view.ts` | un côté de l'écran : rayonnages, cases explorées, trajet, robot, repères |
| `src/hall.ts`, `src/models.ts`, `src/textures.ts` | décor, modèles et textures, dessinés en code |
| `src/shelf.ts` | le rayonnage de la Partie 4 |
| `src/cameras.ts`, `src/post.ts` | caméras ; halo lumineux et rendu final |
| `src/ui.ts` | écran des algorithmes : panneaux, légende et barre de lecture |
| `check_drive.mjs` | vérification des robots en direct |
