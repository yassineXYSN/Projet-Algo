// Formats written by tools/export_scene.py and tools/export_runs.py.

export type Cell = [number, number]; // [row, col], row 0 at the north

export interface SceneData {
  rows: number;
  cols: number;
  G: number;
  seed: number;
  k: number;
  passages: number;
  sources: { walls: string; costs: string };
  wallsV: number[][]; // wall between (r, c) and (r, c + 1), 1 = closed
  wallsH: number[][]; // wall between (r, c) and (r + 1, c)
  costs: number[][];
  points: { cell: Cell; name: string; kind: "dock" | "zone" | "sorting" | "charger" }[];
}

interface Base {
  id: string;
  label: string;
  part: number;
}

export interface MazeRun extends Base {
  family: "maze";
  steps: (Cell | 0)[]; // a cell is pushed on the stack, 0 pops it
  opened: [Cell, Cell][];
  carved: number;
  ms: number;
}

export interface Trip {
  from: number;
  to: number;
  steps: [Cell, Cell[]][]; // expanded cell, cells it added to the frontier
  path: Cell[];
  cost: number | null;
  explored: number;
  ms: number;
}

export interface SearchRun extends Base {
  family: "search";
  trips: Record<string, Trip>;
}

/** One recorded tour: what one method found with one setting. */
export interface TourData {
  tour: number[];
  cost: number;
  ms: number | null; // null: the best known tour, which no single algorithm computed
  evolution: { tour: number[]; cost: number; value?: number }[]; // value: temperature or diversity
  legs: { path: Cell[]; cost: number }[];
  count?: number;
  countLabel?: string;
  seeds?: { count: number; cost: number; gap: number; best: number; worst: number }; // over the 10 seeds of the journal, gaps in %
}

export interface TourRun extends Base, TourData {
  family: "tour";
  provisional: boolean;
  reference: number; // optimum for 12 points, best known tour for 30
  pickers?: { label: string; options: [string, string][] }[];
  variants?: Record<string, TourData>; // key: the picked options joined with "|"
  chosen?: string; // the setting with the lowest average cost
  series?: "Temperature" | "Diversity";
  instance?: 30;
  points?: Cell[]; // 30-point instance only: the 12 points of interest, then 18 cells
}

/** ["assign" | "unassign", pallet, place] or ["reject", pallet, place, other pallet, its place, rule]. */
export type CspStep =
  | ["assign" | "unassign", string, number]
  | ["reject", string, number, string, number, number];

export interface CspSearch {
  label: string;
  steps: CspStep[];
  solution: Record<string, number> | null;
  nodes: number;
  backtracks: number;
  solutions: number;
  ms: number;
}

/** What describes the shelf problem before any search. */
export interface Problem {
  slots: number;
  variables: string[];
  domains: Record<string, number[]>; // after the one-pallet rules
  rules: Record<string, string>;
  unary: Record<string, number>; // pallet -> rule that limits its places
}

export interface CspRun extends Base, Problem {
  family: "csp";
  variants: Record<string, CspSearch>;
}

export interface Ac3Run extends Base, Problem {
  family: "ac3";
  removals: [string, number, string, number][]; // pallet loses a place, because of another pallet and a rule
  after: Record<string, number[]>;
  result: boolean;
  ms: number;
  search?: CspSearch; // camera case: what backtracking then finds
  table?: [string, number, number, number][]; // variant, solutions, nodes, backtracks
}

export type Run = MazeRun | SearchRun | TourRun | CspRun | Ac3Run;

export interface RunsData {
  G: number;
  provisionalLegs: boolean;
  matrix: number[][] | null; // Question 12: cost between the 12 points
  runs: Run[];
  unavailable: { id: string; label: string; part: number; status: string }[];
}

async function json<T>(name: string): Promise<T> {
  const response = await fetch(`${import.meta.env.BASE_URL}${name}`, { cache: "no-cache" });
  // Vite answers index.html for a missing file, so the content type is the real test.
  if (!response.ok || !response.headers.get("content-type")?.includes("json")) throw new Error(name);
  return response.json();
}

export const load = () => Promise.all([json<SceneData>("scene.json"), json<RunsData>("runs.json")]);
