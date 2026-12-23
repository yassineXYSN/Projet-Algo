# 3D visualizer

A 3D warehouse that replays what the team's algorithms really did: the maze being carved, the cells a
search explores, the robot driving a path, a tour being improved. It isn't graded and contains no
graded algorithm. It only plays back what `tools/export_runs.py` recorded.

![The robot driving the Held-Karp tour](images/tour.jpg)

## Run it

From the project folder, record the runs (needs Python 3.11 or later, writes `scene.json` and `runs.json`):

```
python tools/export_runs.py
```

Then start the app (needs Node 18 or later) and open http://localhost:5173:

```
cd viz && npm install && npm run dev
```

In Windows PowerShell 5, run the three parts of that line one by one: it doesn't know `&&`.

After `npm install`, everything works offline. The last export is committed, so the app also runs
without Python. **Run the export again each time someone finishes an algorithm or changes G**, then
reload the page: new runs appear in the list by themselves.

| Command | What it does |
| --- | --- |
| `python tools/export_scene.py` | only the warehouse: walls, costs, points, G, seed, k |
| `python tools/export_runs.py` | the warehouse and every run (this is the one to use) |
| `python tools/check_exports.py` | checks the exports: no path crosses a wall, costs add up, tours visit all 12 points |

## Controls

| Control | Key | |
| --- | --- | --- |
| Play, pause | Space | restarts when the run is over |
| Step back, step forward | Left, Right | one algorithm step: a cell explored, a wall opened, a point reached |
| Timeline | | drag to any moment; the small ticks mark a change of phase |
| Speed | | 0.25× to 8× |
| Orbit, Top, Cinematic | 1, 2, 3 | drag to turn, scroll to zoom, right-drag to pan; Cinematic films by itself |
| Compare | C | two algorithms side by side, on the same clock |

In a comparison both searches explore 30 cells per second, so the one that explores fewer cells
visibly finishes first. At the end, the lower value of each pair is shown in green.

## What each view shows

**The warehouse.** Shelving racks are the closed walls. Plain floor costs 1, blue puddles are slippery
(2), hatched orange is crowded (3). The robot drives slower on expensive cells. Glowing signs mark the
12 points of `config.POINTS`, with the same numbers.

**Maze generation (Part 1).** Every rack is standing, then `generer_dfs` carves its way: yellow-green
cells are on the stack, dark green cells are done. Then the k walls of `ouvrir_passages` go down.

![Maze generation](images/maze.jpg)

**Searches (Part 2).** A wave of light follows the cells in the order they're explored, white outlines
are the frontier. When the path is found, it's drawn as a dashed line and the robot drives it.
T1 and T2 are the two trips of Question 11.

**Tours (Part 3).** For 2-opt, annealing and the genetic algorithm, green arcs show the tour changing,
with its cost curve in the panel. The final tour is then drawn in orange, point after point, and the
robot drives it, picking up one crate per point.

![Top view of a finished tour](images/top.jpg)
![Comparing simulated annealing with Held-Karp](images/compare.jpg)
![Cinematic camera](images/cinematic.jpg)

**Shelf (Part 4).** Crates fly to slots 1 to 9 when the solver assigns them, and come back when it
backtracks.

**The panel.** Cells explored, path length (in moves) and total cost count up as the run plays.
Compute time is the best of up to five Python runs, measured without recording.

## What was available at the last export

Export of December 23, 2026, with G = 9914 (k = 65, 448 passages).

| Algorithm | Status |
| --- | --- |
| Maze generation, opening passages | available |
| Nearest neighbour, 2-opt, simulated annealing, genetic algorithm, Held-Karp | available, on provisional routes |
| BFS, DFS, uniform cost, A*, greedy | not available yet (Part 2 stubs) |
| Branch and Bound | not available yet (bonus stub) |
| Shelf CSP, with and without MRV + forward checking | not available yet (Part 4 stubs) |
| `Entrepot.cout` | not available yet: floor costs come from `EntrepotExemple` |

**The tour numbers are provisional: don't copy them into the journal.** `matrice_couts` needs `a_star`,
which isn't written yet. Until then, the exporter measures distances along the corridors carved by
`generer_dfs`, where there is exactly one path between two points. Those routes are valid but ignore
the k shortcuts. They also explain why every tour costs 540: without loops, many visiting orders tie.
With `a_star` in place, the next export uses the real matrix and the note disappears.

## How runs are recorded

Nothing in `slp/` is modified. The exporter watches from outside:

- **Searches:** a wrapper around the warehouse notes each call to `voisins()`. That gives the order in
  which cells are explored. "Cells explored" is the number returned by the function itself; the export
  prints a note if the two differ.
- **Maze:** a recording `Pile` notes each `empiler` and `depiler`.
- **2-opt:** each strictly better tour passed to `cout_tournee` is kept.
- **Annealing, genetic algorithm, CSP:** the `trace.emit` events listed in `slp/trace.py`.

**For the Part 4 team:** emit `assign` and `unassign` in `backtracking`, as described in
`slp/trace.py`. Without them the shelf still shows the solution, but not the backtracking.

A function that raises `NotImplementedError` is listed in `runs.json` as "not available yet". Any other
error is written there too, and the export carries on.

## Performance

Measured on a laptop with integrated Intel UHD Graphics, in a 1440 × 810 window: about 60 fps at full
quality in the maze and tour views. When a view is too heavy, the app lowers the picture quality one
step at a time, about every two seconds. After that the cinematic and side-by-side views ran at 70 fps.

The models are built in Three.js code (`viz/src/models.ts`) because Blender wasn't available, so there
is no `viz/public/models/` folder.
