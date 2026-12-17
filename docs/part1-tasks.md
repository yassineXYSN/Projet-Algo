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

## Types you'll use everywhere

| Name | Python type | Example |
| --- | --- | --- |
| a cell (`case`) | tuple of 2 ints `(ligne, colonne)`, row 0 at the north, column 0 at the west | `(8, 23)` |
| a path (`chemin`) | list of cells, from start to arrival | `[(8, 23), (8, 22), (7, 22)]` |
| explored cells (`explores`) | set (or list) of cells | `{(8, 23), (8, 22)}` |
| the 12 points | `config.POINTS`, a list of 12 cells; `POINTS[i]` is point i | `POINTS[0] == (8, 23)` |
| G | int, set once in `slp/config.py` | `2026` |
| k | int, `config.nb_passages_a_ouvrir(G)` = 40 + (G mod 31) | `51` for G = 2026 |
| a random generator | `random.Random(seed)` object, never `random.seed()` | `random.Random(2026)` |

## Files you work in

All of these files already exist in the repo. You only replace the `raise NotImplementedError` lines and add tests.

| File | What's in it | Kind |
| --- | --- | --- |
| `slp/config.py` | `G` (you set it), `P`, `Q`, `POINTS`, `nb_passages_a_ouvrir(g)`, `graine()` | constants and 2 small functions (already written) |
| `slp/structures.py` | `Pile`, `File` | 2 classes |
| `slp/entrepot.py` | `Entrepot` | 1 class, 7 methods |
| `tests/test_structures.py` | tests for `Pile` and `File` | `unittest` classes; you add at least 3 Pile tests |
| `tests/test_entrepot.py` | tests for `Entrepot` | already written, you run them |
| `experiences/partie1.py` | `construire_entrepot`, `controles_partie1`, `figures_partie1` | 3 helper functions (not graded algorithms) |
| `journal/journal.md`, `notebook/smart_logistics_planner.ipynb` | your Q1 to Q5 sections | text and cells |
| `README.md` | line 1: `G = ...` | text |

## Task details

Each task lists the file, what you write, every function with its signature, one example input and the expected output, and how you know it's done. The examples are the same as in the docstrings of the files.

### 1. Compute G and set it

- **File:** `slp/config.py` and line 1 of `README.md`.
- **What:** one int. G = sum of the members' Esprit registration numbers without the letters, mod 10 000. Only G goes in the repo, never the registration numbers.

| Item | Input | Output |
| --- | --- | --- |
| `G = ...` in `slp/config.py` | | an int, for example `2026` |
| `config.graine()` (already written) | | `2026` once set; before that it raises `RuntimeError` |
| `config.nb_passages_a_ouvrir(2026)` (already written) | `2026` | `51` |

- **Done when:** `python -c "from slp import config; print(config.graine())"` prints your G.

### 2. `Pile` (Q1, 1 pt)

- **File:** `slp/structures.py`.
- **What:** a class. Its one attribute is a Python `list` that holds the items. `collections.deque` is not allowed.

| Method | Example input | Expected output |
| --- | --- | --- |
| `Pile()` | | an empty stack: `len(p) == 0`, `p.est_vide() == True` |
| `empiler(x)` | `p.empiler('a'); p.empiler('b')` | returns `None`; then `p.sommet() == 'b'` and `len(p) == 2` |
| `depiler()` | after `empiler(1)`, `empiler(2)` | `2`, then `1`, then raises `IndexError` |
| `sommet()` | after `empiler((0, 0))`, `empiler((0, 1))` | `(0, 1)`, and `len(p)` stays `2`; on an empty stack: `IndexError` |
| `est_vide()` | `Pile()` / after `empiler(5)` | `True` / `False` |
| `__len__()` | after 3 `empiler` and 1 `depiler` | `len(p) == 2` |

Full sequence: `empiler(1)`, `empiler(2)`, `empiler(3)` → `len == 3`, `sommet() == 3`, `depiler() == 3`, `depiler() == 2`, `len == 1`.

- **Your tests:** add at least 3 in `tests/test_structures.py` (for example LIFO order, `IndexError` on an empty `depiler`, `len` after a mix of calls).
- **Done when:** `python -m unittest tests.test_structures` passes for Pile. Push it to `main`.

### 3. `File` from two Piles (Q2, 2 pts)

- **File:** `slp/structures.py`.
- **What:** a class. Its only attributes are 2 `Pile` objects: an input stack and an output stack. No list of its own.

| Method | Example input | Expected output |
| --- | --- | --- |
| `File()` | | an empty queue: `len(f) == 0`, `f.est_vide() == True` |
| `enfiler(x)` | `enfiler('a')`, `enfiler('b')`, `enfiler('c')` | returns `None`; `len(f) == 3`; the next `defiler()` calls give `'a'`, `'b'`, `'c'` |
| `defiler()` | after `enfiler(10)`, `enfiler(20)` | `10`; then after `enfiler(30)`: `20`, then `30`, then raises `IndexError` |
| `est_vide()` | `File()` / after `enfiler(1)` | `True` / `False` |
| `__len__()` | `enfiler(1)`, `enfiler(2)`, `defiler()`, `enfiler(3)` | `len(f) == 2` |

Mixed sequence (the one that catches mistakes): `enfiler(1)`, `enfiler(2)`, `defiler()` → `1`; `enfiler(3)`, `enfiler(4)` → `len == 3`; then `defiler()` three times → `2`, `3`, `4`; `est_vide() == True`.

- **Done when:** the File tests pass (`test_fifo_melange`, `test_defiler_vide`). Push it to `main`: `bfs` needs it.

### 4. `Entrepot` base

- **File:** `slp/entrepot.py`.
- **Methods in this task:** `__init__`, `voisins`, `nb_passages`. (`generer_dfs` is task 5, `ouvrir_passages` task 6.)
- **What:** a class. Attributes you need at least:
  - `self.P`, `self.Q`: ints (16 and 24 for the real warehouse);
  - `self.graine`: int (G);
  - one `random.Random(graine)` object, kept for `generer_dfs` and then `ouvrir_passages`;
  - the open passages. How you store them is your choice. Two common options: a `set` of pairs of cells (store each pair once, for example the smaller cell first), or a `dict` from each cell to the `set` of cells it opens onto. The other parts only call `voisins()` and `cout()`, so they don't depend on it.

#### 4.1 The grid and its walls

A cell is `(ligne, colonne)`. Row 0 is the **north** edge (top), column 0 the **west** edge (left). Rows go from `0` to `P - 1`, columns from `0` to `Q - 1`.

The 4 directions, in the order `voisins` uses:

| Direction | Neighbour of `(l, c)` | Doesn't exist when |
| --- | --- | --- |
| North | `(l - 1, c)` | `l == 0` (first row: nothing above) |
| South | `(l + 1, c)` | `l == P - 1` (last row: nothing below) |
| East | `(l, c + 1)` | `c == Q - 1` (last column: nothing to the right) |
| West | `(l, c - 1)` | `c == 0` (first column: nothing to the left) |

A **wall** sits between two cells that touch on one side: same row and columns 1 apart, or same column and rows 1 apart. Diagonal cells like `(0, 0)` and `(1, 1)` never share a wall. A **passage** is a wall that has been knocked down. The outer border is not a wall you can open: it stays closed forever.

Number of interior walls in a `P x Q` grid: `P x (Q - 1)` between columns plus `(P - 1) x Q` between rows.

| Grid | Interior walls | Perfect maze (task 5) |
| --- | --- | --- |
| 2 x 2 | 2 + 2 = 4 | 3 passages |
| 3 x 3 | 6 + 6 = 12 | 8 passages |
| 16 x 24 | 368 + 360 = 728 | 383 passages |

**A fresh 2 x 2** (`Entrepot(2, 2, 2026)`, every wall closed):

```
+-------+-------+
| (0,0) | (0,1) |        the 4 interior walls:
+-------+-------+          (0,0)-(0,1)   (1,0)-(1,1)   between columns
| (1,0) | (1,1) |          (0,0)-(1,0)   (0,1)-(1,1)   between rows
+-------+-------+
```

**The same 2 x 2 with one passage open, `(0,0)-(0,1)`:**

```
+-------+-------+
| (0,0)   (0,1) |        no line between (0,0) and (0,1): the robot can cross
+-------+-------+
| (1,0) | (1,1) |
+-------+-------+
```

**A 3 x 3, all 12 interior walls open** (the border stays closed):

```
          north
    +-------------------+
    | (0,0) (0,1) (0,2) |
west| (1,0) (1,1) (1,2) |east
    | (2,0) (2,1) (2,2) |
    +-------------------+
          south
```

#### 4.2 `__init__(P, Q, graine)`

Builds the grid with **every** interior wall closed: no passage at all. Returns nothing (it's a constructor).

| Call | Then | Expected |
| --- | --- | --- |
| `e = Entrepot(2, 2, 2026)` | `e.P, e.Q, e.graine` | `(2, 2, 2026)` |
| same | `e.nb_passages()` | `0` |
| same | `e.voisins((0, 0))`, `e.voisins((1, 1))` | `[]`, `[]` |
| `e = Entrepot(16, 24, G)` | `e.nb_passages()` | `0` |
| same | `e.voisins((8, 23))` | `[]` |
| `Entrepot(2, 2, 7)` twice | the two generators | give the same numbers in the same order (same seed) |

#### 4.3 `voisins(case)`

Returns a **list** (not a set) of the cells you can step into from `case`: the 4 directions in the order **north, south, east, west**, keeping only the ones that exist in the grid **and** have an open passage. The order matters: the search algorithms of Part 2 and their tests depend on it.

**2 x 2, fresh** (all walls closed): every call returns `[]`.

**2 x 2, only `(0,0)-(0,1)` open** (the drawing above):

| Call | Expected | Why |
| --- | --- | --- |
| `voisins((0, 0))` | `[(0, 1)]` | north and west are outside; south is a wall; east is open |
| `voisins((0, 1))` | `[(0, 0)]` | north and east are outside; south is a wall; west is open |
| `voisins((1, 0))` | `[]` | north and east are walls; south and west are outside |
| `voisins((1, 1))` | `[]` | north and west are walls; south and east are outside |

**2 x 2, all 4 passages open:**

| Call | Expected | Direction |
| --- | --- | --- |
| `voisins((0, 0))` | `[(1, 0), (0, 1)]` | south, then east |
| `voisins((0, 1))` | `[(1, 1), (0, 0)]` | south, then west |
| `voisins((1, 0))` | `[(0, 0), (1, 1)]` | north, then east |
| `voisins((1, 1))` | `[(0, 1), (1, 0)]` | north, then west |

**3 x 3, all 12 passages open:** every kind of cell.

| Cell | Kind | Expected |
| --- | --- | --- |
| `(0, 0)` | top-left corner | `[(1, 0), (0, 1)]` |
| `(0, 1)` | top edge | `[(1, 1), (0, 2), (0, 0)]` |
| `(0, 2)` | top-right corner | `[(1, 2), (0, 1)]` |
| `(1, 0)` | left edge | `[(0, 0), (2, 0), (1, 1)]` |
| `(1, 1)` | middle | `[(0, 1), (2, 1), (1, 2), (1, 0)]` |
| `(1, 2)` | right edge | `[(0, 2), (2, 2), (1, 1)]` |
| `(2, 0)` | bottom-left corner | `[(1, 0), (2, 1)]` |
| `(2, 1)` | bottom edge | `[(1, 1), (2, 2), (2, 0)]` |
| `(2, 2)` | bottom-right corner | `[(1, 2), (2, 1)]` |

So a corner has at most 2 neighbours, an edge cell at most 3, a middle cell at most 4.

**3 x 3 with only 2 passages open, `(1,1)-(0,1)` and `(1,1)-(1,2)`:**

```
+-------+-------+-------+
| (0,0) | (0,1) | (0,2) |
+-------+       +-------+
| (1,0) | (1,1)   (1,2) |
+-------+-------+-------+
| (2,0) | (2,1) | (2,2) |
+-------+-------+-------+
```

| Call | Expected |
| --- | --- |
| `voisins((1, 1))` | `[(0, 1), (1, 2)]` (north, then east) |
| `voisins((0, 1))` | `[(1, 1)]` |
| `voisins((1, 2))` | `[(1, 1)]` |
| `voisins((0, 0))`, `voisins((2, 2))` | `[]`, `[]` |

**On the real 16 x 24 warehouse**, whatever the maze, these are the only cells that can ever show up:

| Cell | Possible neighbours (if the passage is open) |
| --- | --- |
| `(0, 0)` | `(1, 0)`, `(0, 1)` |
| `(0, 23)` | `(1, 23)`, `(0, 22)` |
| `(15, 0)` | `(14, 0)`, `(15, 1)` |
| `(8, 23)` (the quay, east edge) | `(7, 23)`, `(9, 23)`, `(8, 22)`: never anything to the east |
| `(10, 10)` (sorting zone, middle) | `(9, 10)`, `(11, 10)`, `(10, 11)`, `(10, 9)` |

**Symmetry:** if `b` is in `voisins(a)`, then `a` is in `voisins(b)`. A passage opens in both directions.

#### 4.4 `nb_passages()`

Returns an `int`: how many interior walls are open. Each passage counts **once**: `(0,0)-(0,1)` and `(0,1)-(0,0)` are the same passage.

| Grid state | Expected |
| --- | --- |
| fresh 2 x 2 | `0` |
| 2 x 2, only `(0,0)-(0,1)` open | `1` |
| 2 x 2, all 4 open | `4` |
| 3 x 3, only `(1,1)-(0,1)` and `(1,1)-(1,2)` open | `2` |
| 3 x 3, all 12 open | `12` |
| fresh 16 x 24 | `0` |

A check that always holds: adding up `len(voisins(case))` over every cell gives exactly `2 x nb_passages()`, because each passage shows up once from each side. For the 3 x 3 all open: 4 corners x 2 + 4 edges x 3 + 1 middle x 4 = 24 = 2 x 12.

#### 4.5 How to check it before tasks 5 and 6

`generer_dfs` and `ouvrir_passages` don't exist yet, so nothing opens walls for you. To try the examples above, open one or two passages by hand in a quick check script, directly in whatever storage you chose (that's fine for a check, not for the graded code), then call `voisins` and `nb_passages`.

- **Done when:** the fresh 2 x 2 and 16 x 24 give `0` and `[]`, and the 2 x 2 and 3 x 3 tables above match. The repo tests that cover `voisins` (`test_symetrie_voisins`, `test_383_passages`) need `generer_dfs`, so they pass at task 5.

### 5. `generer_dfs` (Q3, 4 pts)

- **File:** `slp/entrepot.py`.
- **What:** a method with no input other than `self`. It returns `None` and changes the stored passages. It uses your `Pile` and the warehouse's own random generator. The method is described in the subject, Q3 a and b.
- **What you can check** (the maze itself depends on G, so there is no fixed picture to compare with):

| Call | Expected result |
| --- | --- |
| `Entrepot(2, 2, g)`, then `generer_dfs()` | `nb_passages() == 3`: one wall of the 4 stays closed |
| `Entrepot(3, 3, g)`, then `generer_dfs()` | `nb_passages() == 8` (out of 12 interior walls) |
| `Entrepot(16, 24, G)`, then `generer_dfs()` | `nb_passages() == 383` (out of 728 interior walls) |
| the same G twice | exactly the same `voisins()` for every cell |
| any G | every cell reachable from `(0, 0)`; no passage through the outer border |

- **Done when:** `test_383_passages`, `test_symetrie_voisins` and `test_reproductible` pass. `test_toutes_atteignables` calls the Part 2 `bfs`, so it errors until that exists.

### 6. `ouvrir_passages(k)` (Q4, 3 pts)

- **File:** `slp/entrepot.py`.
- **What:** a method. Input `k` is an int; it returns `None`. It opens k more interior walls among the closed ones, with the same random generator, after `generer_dfs`.

| Call | Expected result |
| --- | --- |
| 2 x 2 after `generer_dfs()` (3 passages), `ouvrir_passages(1)` | `nb_passages() == 4`, and then `voisins((0, 0)) == [(1, 0), (0, 1)]` |
| 16 x 24 after `generer_dfs()`, `ouvrir_passages(k)` | `nb_passages() == 383 + k` |
| G = 2026, so k = 51 | `nb_passages() == 434` |

After the maze, 728 − 383 = 345 interior walls are still closed, so any k from 40 to 70 fits.

- **Done when:** `test_ouvrir_passages` and `test_bord_ferme` pass. Push to `main`: Parts 2 and 3 can now run on the real warehouse.

### 7. `cout(case)` (Q5)

- **File:** `slp/entrepot.py`.
- **What:** a method. Input: a cell. Output: an int, `3`, `2` or `1`, the cost of entering that cell.
  - `3`: cluttered zone, Manhattan distance up to 2 from point 0 `(8, 23)` or point 7 `(10, 10)`. That's 22 cells.
  - `2`: slippery floor. 18 cells, drawn with a new `random.Random(G)` among the 352 ordinary cells that aren't points of interest, sorted row by row. Store them once, for example as a `set` of 18 cells.
  - `1`: everything else.

| Input | Output | Why |
| --- | --- | --- |
| `cout((8, 23))` | `3` | the dock itself |
| `cout((9, 22))` | `3` | distance 2 from the dock |
| `cout((6, 23))` | `3` | distance 2 from the dock |
| `cout((10, 10))` | `3` | the sorting zone |
| `cout((10, 12))` | `3` | distance 2 from the sorting zone |
| `cout((11, 11))` | `3` | distance 2 from the sorting zone |
| `cout((1, 3))` | `1` | point 1, far from both zones; points are never slippery |
| `cout((4, 22))` | `1` | point 11, distance 5 from the dock |
| `cout((10, 13))` | `1` or `2` | an ordinary cell: depends on G |

- **Done when:** over the 384 cells, exactly 22 give `3`, 18 give `2` and 344 give `1`; none of the 12 points gives `2` (`test_valeurs_de_controle`, `test_points_jamais_glissants`).

### 8. `afficher(chemins=None, explores=None)` (Q5, 4 pts with `cout`)

- **File:** `slp/entrepot.py`.
- **What:** a method that draws with matplotlib and returns the figure (a `matplotlib.figure.Figure`), so you can call `fig.savefig(...)`.
  - `chemins`: `None`, or a list of paths (each path a list of cells).
  - `explores`: `None`, or a set or list of cells.
  - The drawing shows: the 16 x 24 grid with row 0 at the top; walls in black, border included; each cell coloured by `cout()` with a legend; the 12 points numbered 0 to 11; each path as a line through cell centres; explored cells shaded.

| Example call | Expected output |
| --- | --- |
| `e.afficher()` | a figure of the warehouse alone, like Figure 2 of the subject |
| `e.afficher(chemins=[[(8, 23), (8, 22), (7, 22)]])` | the same, plus one 2-step path |
| `e.afficher(chemins=[c1, c2], explores={(8, 23), (8, 22)})` | two paths and 2 shaded cells |

- **Done when:** all three calls run without error and the first one looks like Figure 2.

### 9. Part 1 checks and figures

- **File:** `experiences/partie1.py`. These are helpers that call your code, not graded algorithms.

| Function | Example input | Expected output |
| --- | --- | --- |
| `construire_entrepot(g, ouvrir=True)` | `construire_entrepot(2026, ouvrir=False)` | an `Entrepot` with `nb_passages() == 383` |
| `construire_entrepot(g, ouvrir=True)` | `construire_entrepot(2026)` | an `Entrepot` with `nb_passages() == 434` |
| `controles_partie1(g)` | `2026` | a dict: `{"passages_labyrinthe": 383, "k": 51, "passages_entrepot": 434, "cases_cout_3": 22, "cases_cout_2": 18, "cases_cout_1": 344}` |
| `figures_partie1(g)` | `2026` | a list of the 2 files written: `["journal/figures/labyrinthe.png", "journal/figures/entrepot.png"]` |

- **Done when:** `python -m experiences.partie1` runs from a clean clone and gives the same numbers twice.

### 10. Analyses

- **Files:** `journal/journal.md` and the notebook, sections Q2 to Q5.
- **Q2:** why `defiler` is O(1) amortised although one call can cost O(n).
- **Q3:** why "383 passages" plus "every cell reachable" together prove there is no loop (think of the definition of a tree).
- **Q4:** how many paths without detour link two cells in the perfect maze, then after opening k walls; why Part 2 needs this. Run the Part 2 `bfs` and `dfs` on both versions, so this waits on that team.
- **Q5:** show the two figures and the control values from task 9.
- Be ready to explain every line at the oral: any member can be asked about any part.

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
