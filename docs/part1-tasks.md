# Part 1 and the visualizer: Yassine's tasks

The team now follows the subject's own 4 parts. Yassine owns **Part 1 (Q1 to Q5, 14 points)**
plus the **3D visualizer and game-style demo**. The other parts belong to the rest of the team.

How to read the table:

- **Order:** do the tasks in this order. The first ones unblock the other parts.
- **Difficulty:** Easy (under an hour), Medium (a few hours), Hard (a day or more).
- **Importance:**
  - **Critical:** another part of the project can't run on the real warehouse without it.
  - **High:** graded, but nobody else waits on it.
  - **Medium:** helps the mark or the demo, not graded directly.
  - **Low:** nice to have.
- **Suggested by:** a target date that keeps the others unblocked, given the submission on Dec 26.

The rule stays the same: the graded code (all of `slp/structures.py` and `slp/entrepot.py`) is
written by you, without AI. AI may build the visualizer (`viz/`, `tools/`), explain, review and test.

## Who needs what from Part 1

| Your piece | Used by |
| --- | --- |
| `Pile` | Q7 `dfs` (Part 2) and your own `generer_dfs` |
| `File` | Q6 `bfs` (Part 2) |
| `Entrepot.voisins` | every search in Part 2, the cost matrix in Part 3 (Q12) |
| `Entrepot.cout` | uniform cost, A* and greedy (Part 2), the cost matrix (Part 3) |
| `generer_dfs` + `ouvrir_passages` | the real warehouse for the T1/T2 runs (Part 2) and the matrix (Part 3) |
| `afficher` | Q11 drawings of the BFS and A* paths (Part 2) |
| G in `slp/config.py` | k, the slippery cells, the 30-point instance: every number in the journal |

Part 4 (the shelf CSP) doesn't use the warehouse, so that team can start without you.
Until your warehouse is on `main`, the Part 2 team can test on the Annex B1 stand-in in
`tests/outils_test.py`.

## Part 1 tasks (graded, no AI code)

| Order | Task | Question | Difficulty | Importance | Suggested by |
| --- | --- | --- | --- | --- | --- |
| 1 | Compute G and set it | all | Easy | Critical | Dec 17 |
| 2 | `Pile` | Q1 (1 pt) | Easy | Critical | Dec 17 |
| 3 | `File` from two Piles | Q2 (2 pts) | Easy | Critical | Dec 17 |
| 4 | `Entrepot` base: `__init__`, walls, `voisins`, `nb_passages` | Q3 | Medium | Critical | Dec 18 |
| 5 | `generer_dfs` (perfect maze) | Q3 (4 pts) | Medium | Critical | Dec 18 |
| 6 | `ouvrir_passages(k)` | Q4 (3 pts) | Easy | Critical | Dec 18 |
| 7 | `cout(case)` | Q5 | Easy | Critical | Dec 19 |
| 8 | `afficher(chemins, explores)` | Q5 (4 pts with `cout`) | Medium | High | Dec 19 |
| 9 | Part 1 checks and figures (`experiences/partie1.py`) | Q3 to Q5 | Easy | High | Dec 20 |
| 10 | Analyses for Q2, Q3, Q4 in the journal and notebook | Q2 to Q4 | Easy | High | Dec 22 |

### 1. Compute G and set it
- **What:** G = sum of the members' Esprit registration numbers without the letters, mod 10 000.
- **Where:** `slp/config.py` (`G = ...`) and line 1 of `README.md`. Put only G in the repo, never the registration numbers.
- **Why first:** k = 40 + (G mod 31) and the 18 slippery cells depend on it. Until then, tests use G = 2026.

### 2. `Pile` (Q1)
- **What:** `empiler`, `depiler`, `sommet`, `est_vide`, `__len__` on a Python list. `depiler` and `sommet` raise `IndexError` when empty. No `collections.deque`.
- **Done when:** `python -m unittest tests.test_structures` passes for Pile, and you've added at least 3 tests of your own.
- **Push it to `main` as soon as it passes:** the Part 2 team needs it for `dfs`.

### 3. `File` from two Piles (Q2)
- **What:** `enfiler`, `defiler`, `est_vide`, `__len__` using only an input Pile and an output Pile.
- **Done when:** the File tests pass. The examples in the docstrings match.
- **Push it right away:** `bfs` needs it.

### 4. `Entrepot` base
- **What:** store P, Q, the graine and one `random.Random(graine)`; keep track of which walls are open; `voisins(case)` returns the open neighbours in **N, S, E, W** order; `nb_passages()` counts open walls.
- **Done when:** a fresh 16 x 24 warehouse has 0 passages and `voisins` is symmetric. The 2 x 2 and 3 x 3 examples in the docstrings match.

### 5. `generer_dfs` (Q3)
- **What:** the perfect maze with your Pile (random start, carve to a random unvisited neighbour, pop when stuck).
- **Done when:** 383 passages, every cell reachable from (0, 0), `voisins` symmetric.
- **Note:** the reachability test calls the Part 2 `bfs`, so it errors until `bfs` exists.

### 6. `ouvrir_passages(k)` (Q4)
- **What:** open k more interior walls chosen at random among the closed ones, with the same random generator, after `generer_dfs`.
- **Done when:** 383 + k passages (434 for G = 2026).
- **Push after this step:** the Part 2 and Part 3 teams can now run on the real warehouse.

### 7. `cout(case)` (Q5)
- **What:** cluttered zone = 3 (Manhattan distance up to 2 from point 0 or point 7), slippery = 2 (18 cells drawn with a new `random.Random(G)`), aisle = 1.
- **Done when:** 22 cells cost 3 and 18 cost 2.

### 8. `afficher` (Q5)
- **What:** matplotlib drawing of the walls, cells coloured by cost, the 12 points numbered, and optional paths and explored cells. Return the figure.
- **Done when:** it looks like Figure 2 of the subject, and it can draw a path given as a list of cells.

### 9. Part 1 checks and figures
- **What:** fill `experiences/partie1.py` so it prints the control values (383, k, 383 + k, 22, 18, 344) and saves `journal/figures/labyrinthe.png` and `entrepot.png`.
- **Done when:** `python -m experiences.partie1` runs from a clean clone and gives the same numbers twice.

### 10. Analyses
- **Q2:** why `defiler` is O(1) amortised.
- **Q3:** why 383 passages plus "all cells reachable" means no cycle (a tree).
- **Q4:** paths without detour before and after opening k walls; why Part 2 needs it. Run the Part 2 `bfs` and `dfs` on both versions, so this waits on that team.
- **Where:** the journal and the notebook. Be ready to explain every line at the oral: any member can be asked about any part.

## Visualizer and 3D demo (not graded, AI may build it)

It earns no points by itself, but it makes the 15-minute demo of "the whole day" much stronger.
Start it only once tasks 1 to 6 are on `main`, because the graded part comes first.

| Order | Task | Difficulty | Importance | Needs |
| --- | --- | --- | --- | --- |
| V1 | Export the warehouse to `traces/world.json` (`python -m tools.export_world`) | Easy | High | tasks 4 to 7 |
| V2 | 3D warehouse scene: floor coloured by cost, walls, the 12 points (starter in `viz/src/main.ts`) | Medium | High | V1 |
| V3 | Trace lines in Part 1 (`trace.emit` for `maze_push`, `maze_pop`, `carve`, `open`) and a replay of the maze being built | Medium | Medium | task 5, V2 |
| V4 | Game-style controls: play, pause, speed, step, a HUD with cost and explored count, a scenario picker | Medium | Medium | V2 |
| V5 | Robot replay of Part 2 searches (frontier, explored cells, final path) | Medium | Medium | Part 2 code and its `trace.emit` lines |
| V6 | Tour replay for Part 3 (robot follows the tour, cost curve for annealing and the genetic algorithm) | Hard | Medium | Part 3 code |
| V7 | Shelf replay for Part 4 (assignments, backtracks, pruned values) | Medium | Low | Part 4 code |
| V8 | "Whole day" demo mode that chains the 4 parts for the oral | Hard | High for the demo | V2 to V7 |
| V9 | Live mode (`tools/serve.py`) instead of replaying files | Hard | Low | V8 |

The `trace.emit` lines go inside graded files, so each part's owner adds their own. They do nothing
unless a recording is running, so they never change results or timings. Event names are listed at
the top of `slp/trace.py`.

## Commands

```
python -m unittest tests.test_structures     # tasks 2 and 3
python -m unittest tests.test_entrepot       # tasks 4 to 7
python -m experiences.partie1                # task 9
python -m tools.export_world                 # V1
cd viz && npm install && npm run dev         # V2 onwards
```
