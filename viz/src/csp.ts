// Part 4 timelines: what happens on the shelf, and when. Shelf draws it, the panel reads it.
import type { CspRun, CspSearch, CspStep, Problem, SceneData } from "./data";
import { blank, lastAt, LEAD, ms, n, TAIL, type Timeline } from "./timeline";

export interface ShelfPlay {
  variables: string[];
  slots: number;
  moves: { at: number; pallet: string; to: number; flight: number }[]; // to: place 1..slots, 0 = waiting row
  rejects: { at: number; until: number; place: number }[]; // a refused place, lit while it's explained
}

const PLACE = 0.9; // s per placement or removal, one search at reading speed
const REFUSE = 0.7; // s per refused place
const FAST = 25; // s for the whole search for all solutions

/** The sentence that explains a step. */
function say(problem: Problem, step: CspStep): string {
  if (step[0] === "reject") {
    const [, pallet, place, other, at, rule] = step;
    return `${pallet} can't go in place ${place}: ${other} is in place ${at}. Rule ${rule}: ${problem.rules[rule]}.`;
  }
  const [op, pallet, place] = step;
  return op === "assign" ? `${pallet} goes to place ${place}.` : `Back up: ${pallet} leaves place ${place}.`;
}

/** Counters after each step, as backtracking() counts them. */
function tally(steps: CspStep[], pallets: number) {
  let placed = 0;
  let nodes = 1; // the first call, before any pallet
  let backtracks = 0;
  let solutions = 0;
  let leaf = false; // nothing was placed since the last assign
  return steps.map(([op]) => {
    if (op === "assign") {
      placed++;
      nodes++;
      leaf = true;
      if (placed === pallets) solutions++;
    } else if (op === "unassign") {
      if (leaf && placed < pallets) backtracks++;
      placed--;
      leaf = false;
    }
    return { placed, nodes, backtracks, solutions };
  });
}

/** Adds one search to a shelf timeline from `start`; returns when it ends. */
export function playSearch(tl: Timeline, problem: Problem, search: CspSearch, start: number, fast: boolean) {
  const shelf = tl.shelf!;
  const step = fast ? FAST / search.steps.length : 0;
  let now = start;
  const times = search.steps.map((s) => {
    const at = now;
    const [op, pallet, place] = s;
    const took = fast ? step : op === "reject" ? REFUSE : PLACE;
    if (op === "reject") shelf.rejects.push({ at, until: at + took, place });
    else shelf.moves.push({ at, pallet, to: op === "assign" ? place : 0, flight: Math.min(0.6, took * 0.8) });
    tl.marks.push(at);
    now += took;
    return at;
  });
  return { times, end: now };
}

export function csp(scene: SceneData, run: CspRun, variant: string): Timeline {
  const tl = blank(scene, run);
  tl.variant = variant in run.variants ? variant : Object.keys(run.variants)[0];
  const search = run.variants[tl.variant];
  const fast = tl.variant === "all";
  tl.shelf = { variables: run.variables, slots: run.slots, moves: [], rejects: [] };
  tl.phases.push({ name: fast ? "Searching every solution, fast" : "Placing pallets", at: LEAD });
  const { times, end } = playSearch(tl, run, search, LEAD, fast);
  tl.duration = end + TAIL;
  const counts = tally(search.steps, run.variables.length);
  tl.stats = (t) => {
    const c = counts[lastAt(times, t)] ?? { placed: 0, nodes: 0, backtracks: 0, solutions: 0 };
    return [
      { label: "Pallets placed", value: n(c.placed), of: `/ ${run.variables.length}` },
      { label: "Nodes explored", value: n(c.nodes), of: `/ ${n(search.nodes)}`, final: search.nodes },
      { label: "Backtracks", value: n(c.backtracks), of: `/ ${n(search.backtracks)}`, final: search.backtracks },
      { label: "Solutions", value: n(c.solutions), of: `/ ${n(search.solutions)}` },
      ms(search.ms),
    ];
  };
  tl.caption = (t) => {
    const i = lastAt(times, t);
    if (i < 0) return "7 pallets, 9 places, 11 safety rules.";
    if (t >= end)
      return fast ? `Every possibility tried: ${n(search.solutions)} solutions.` : "First solution found: every pallet has a place.";
    return say(run, search.steps[i]);
  };
  return tl;
}
