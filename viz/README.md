# Visualiseur 3D (hors barème, construit avec l'IA)

Application Vite + TypeScript + Three.js qui rejoue les traces JSON produites par le code de l'équipe.
Elle ne contient aucun algorithme noté : elle lit seulement `traces/world.json` et les fichiers de `traces/`.

```bash
cd viz
npm install
npm run dev          # http://localhost:5173
```

Données :
- `python -m tools.export_world` écrit `traces/world.json` (murs, coûts, points d'intérêt).
- `python -m tools.record a_star 0 5` écrit une trace d'exécution dans `traces/`.

Tâches V1 à V9 : voir [`docs/part1-tasks.md`](../docs/part1-tasks.md).
