# 3D visualizer

A 3D warehouse with three screens:

- **Live robots:** robots drive around, pick up boxes and deliver them. You watch from a free camera and
  from the robot at the same time, and you can put as many robots as you like on the board.
- **Algorithms:** replays what the team's algorithms really did: the maze being carved, the cells a search
  explores, a tour being improved, pallets going on and off the shelf.
- **Full day:** one guided story through the four parts, for the defense.

It isn't graded and contains no graded algorithm. Every path, tour and number comes from what
`tools/export_runs.py` recorded by calling the functions of `slp/`, with the settings and seeds of
`experiences/`, so the app agrees with the journal. The Random mode is only a display behaviour, written in the app.

![Free camera and robot camera side by side](images/live.jpg)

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
| `python tools/check_exports.py` | checks a fresh export: walls, costs, tours and pallet rules, then that the numbers are those of `journal/resultats/` |
| `npm run check` (in `viz/`, Node 22.18 or later) | drives the live robots for hours without graphics: never through a wall, never off the grid, ghosts before they touch |

## Live robots

When the app opens, the recorded maze generation plays in about 5 seconds, then a robot is set down at
the dock, point 0. "Skip to the robot" jumps ahead.

| Control | Key | |
| --- | --- | --- |
| Play, pause | Space | |
| Restart | R | every robot back to the dock, with fresh stacks of boxes |
| Random, BFS, A*, TSP tour | | how the robot chooses its way; greyed out until the export finds a run |
| Compare robots | C | opens the list of robots |
| Chase, Driver | V | robot camera: behind and above it, or from its mast |
| Swap | X | exchanges the two views |
| Full screen | F | robot camera alone, then free camera alone, then both; each view also has its button |
| Orbit, Top, Cinematic | 1, 2, 3 | free camera |
| Speed | | 0.25× to 8× |

Under 900 pixels wide, the second view becomes a small picture in the corner.

**How it drives.** The robot goes from cell to cell through open passages only, with the walls of
`scene.json` and the rule of `Entrepot.voisins`. It turns to face the next cell, then drives. Its speed is
divided by the cost of the cell: half on slippery floor, with ripples in the puddle, and a third in crowded
zones, where the cell flashes orange. The strip on its hull changes colour too.

**Boxes.** Each point starts with a small stack. The robot takes one box when it reaches a pickup point and
carries up to 6. At the dock and the sorting zone it puts them all down. A missing box is replaced after
20 seconds, and a pile of 16 leaves as a shipment, so this never runs out.

**Modes.** *Random* picks any open neighbour at each cell and only turns back at a dead end. *BFS* and *A\**
follow the recorded path from the dock to point 1 (trip T1) and back. *TSP tour* follows the cheapest
recorded tour, over and over. The route is drawn on the floor in the robot's colour.

**Robot view.** It shows the current cell, boxes carried and delivered, distance in cells, and total cost,
which adds the cost of each cell entered.

![The driver's view, with a box on the forks](images/driver.jpg)

### Comparing robots

"Compare robots" opens a list with one row per robot. Pick its colour, its algorithm (Random or any
recorded path or tour), follow it with the eye button, or remove it. "Add a robot" puts one more at the
dock, up to 200. Closing the list keeps only the robot you're following.

Robots don't block each other. When two are about to collide, both turn into ghosts, pass through each
other and become solid again.

"Cost / box" is the total cost divided by the boxes delivered, and the lowest is shown in green. The robots
share the same boxes, so one that arrives second at a point may find it empty. Use this number for the
show, not for the journal.

![Several robots on the board, with a ghost in the robot view](images/robots.jpg)

## Algorithms

| Control | Key | |
| --- | --- | --- |
| Play, pause | Space | restarts when the run is over |
| Step back, step forward | Left, Right | one algorithm step: a cell explored, a wall opened, a point reached |
| Timeline | | drag to any moment; the small ticks mark a change of phase |
| Speed | | 0.25× to 8× |
| Orbit, Top, Cinematic | 1, 2, 3 | drag to turn, scroll to zoom, right-drag to pan; Cinematic films by itself |
| Side by side | C | two algorithms side by side, on the same clock |

Side by side, both searches explore 30 cells per second, so the one that explores fewer cells
visibly finishes first. At the end, the lower value of each pair is shown in green.

### What each view shows

**The warehouse.** Shelving racks are the closed walls. Plain floor costs 1, blue puddles are slippery
(2), hatched orange is crowded (3). The robot drives slower on expensive cells. Glowing signs mark the
12 points of `config.POINTS`, with the same numbers.

**Maze generation (Part 1).** Every rack is standing, then `generer_dfs` carves its way: yellow-green
cells are on the stack, dark green cells are done. Then the k walls of `ouvrir_passages` go down.

![Maze generation](images/maze.jpg)

**Searches (Part 2).** A wave of light follows the cells in the order they're explored, white outlines
are the frontier. When the path is found, it's drawn as a dashed line and the robot drives it.
T1 and T2 are the two trips of Question 11.

The list under a search also has a **trip** switch (T1, T2), and a button for the table of Question 11:
the nine methods (BFS, DFS, uniform cost, greedy, A* with h = 0, Chebyshev, Euclidean, Manhattan, and
weighted A* with w = 2), with moves, cost and cells explored on both trips. Weighted A* can expand a cell
again when it finds a cheaper way to it; those repeats are replayed too.

**Tours (Part 3).** For 2-opt, annealing and the genetic algorithm, green arcs show the tour changing,
with its cost curve in the panel. The final tour is then drawn in orange, point after point, and the
robot drives it, picking up one crate per point.

- **Annealing:** pick the neighbourhood (swap or 2-opt) and alpha (0.8, 0.95, 0.995). The temperature is
  shown and plotted, one picture per temperature step.
- **Genetic algorithm:** pick the mutation rate (0.01, 0.1, 0.3, 0.8). The diversity is shown and plotted,
  one picture per generation.
- The setting selected at first is the one with the lowest average cost over the journal's 10 seeds.
  The replay is the run of seed G; the panel also gives the average and the range over the 10 seeds.
- **Cost matrix (Question 12):** a button on the 12-point tours. Coloured cells differ from their mirror.
- **30 points (Question 18):** the last tour entries add 18 numbered discs on the floor. The panel shows the
  gap to the best known tour, which is the cheapest found by any method, setting or seed, and not a proven
  optimum. The live robots keep to the 12 points.

![The robot driving the Held-Karp tour](images/tour.jpg)
![Top view of a finished tour](images/top.jpg)
![Comparing simulated annealing with Held-Karp](images/compare.jpg)
![Cinematic camera](images/cinematic.jpg)

**Shelf (Part 4).** The camera moves to the shelf.

- **Backtracking:** crates fly to places 1 to 9 and go back when the search backtracks. A refused place
  lights up red and the panel names the rule that blocks it. The panel counts nodes, backtracks and
  solutions. *First solution* stops there; *All solutions* plays the whole search, fast (239 solutions).
  A second entry runs the same with MRV and forward checking.
- **AC-3 (Question 22):** a table of the possible places of each pallet, removed one by one, with the rule
  that removes them.
- **Camera case (Question 23):** FR, UR and EL are limited to places 1 and 2. AC-3 alone leaves every
  pallet with a place, so it doesn't see the problem; backtracking then proves there is no solution. A
  button shows the table of the variants.

**The panel.** Cells explored, path length (in moves) and total cost count up as the run plays.
Compute time is the best of a few Python runs (up to five), measured without recording. It depends on
the computer that made the export, so it differs from the times in the journal.

## Full day

The "Full day" button tells five steps in a row: build the maze, open the passages, A* from the dock to
zone A (trip T1), the robot driving the cheapest recorded tour, then the shelf. Each step has a short
caption and stops at its end; it waits for you.

| Control | Key | |
| --- | --- | --- |
| Next, Back | N or Page Down, P or Page Up | a presentation clicker sends Page Down and Page Up |
| Play, pause | Space | |
| Exit | | back to the Algorithms screen |

At 1× speed the five steps play in about a minute and a half, which leaves room to talk within a
15-minute defense.

## What was available at the last export

Export of December 27, 2026, with G = 5332 (k = 40, 423 passages). G is provisional: one registration
number is still missing in `slp/config.py`. Run `python tools/export_runs.py` again when it is final,
then `python tools/check_exports.py`, which needs `journal/resultats/` regenerated with the same G
(`experiences/`).

| Algorithm | Status |
| --- | --- |
| Maze generation, opening passages | available |
| The nine searches of Question 11 | available |
| Nearest neighbour, 2-opt, simulated annealing, genetic algorithm, Held-Karp, 12 points | available |
| Nearest neighbour, 2-opt, simulated annealing, genetic algorithm, 30 points | available |
| Branch and Bound (Question 24) | not available yet (bonus stub) |
| Shelf CSP, with and without MRV + forward checking, AC-3, camera case | available |

## How runs are recorded

The exporter watches from outside; no algorithm is rewritten or copied.

- **Searches:** a wrapper around the warehouse notes each call to `voisins()`. That gives the order in
  which cells are explored. "Cells explored" is the number returned by the function itself; the export
  prints a note if the two differ.
- **Maze:** a recording `Pile` notes each `empiler` and `depiler`.
- **2-opt:** each strictly better tour passed to `cout_tournee` is kept.
- **Annealing, genetic algorithm:** the `trace.emit` events listed in `slp/trace.py`.
- **Backtracking:** the `assign` and `unassign` events of `backtracking` (`slp/csp.py`). Refused places
  come from wrapping the problem's `compatible` method.
- **AC-3:** `csp.reviser` is wrapped during the export, to note each value it removes.

A function that raises `NotImplementedError` is listed in `runs.json` as "not available yet". Any other
error is written there too, and the export carries on. `tools/export_runs.py` records the warehouse,
maze and searches, `tools/export_tours.py` the tours, `tools/export_csp.py` the shelf.

## Performance

Measured on a laptop with integrated Intel UHD Graphics, in a 1440 × 810 window. When a view is too heavy,
the app lowers the picture quality one step at a time, about every two seconds.

| View | Frames per second |
| --- | --- |
| Maze and tour replays, full quality | about 60 |
| Cinematic and side-by-side replays, after the quality settled | 70 |
| Live robots, both views, 1 to 50 robots, after the quality settled | 60 to 70 |
| Live robots, both views, 100 robots, lowest quality | 43 to 51 |

These figures predate the tour settings, the 30-point instance and the new shelf views. Those were only
checked on a desktop with an NVIDIA RTX 5070, where none of them was slow; try them on the laptop you
will present with.

Keep one copy of the app open: a second one on the same graphics chip brought the live views down to 31 to 40.

The models are built in Three.js code (`viz/src/models.ts`) because Blender wasn't available, so there
is no `viz/public/models/` folder.
