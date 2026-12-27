// Part 4 timelines: what happens on the shelf, and when. Shelf draws it, the panel reads it.
import type { Ac3Run, CspRun, CspSearch, CspStep, Problem, SceneData } from "./data";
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

const REMOVE = 1.6; // s per place removed by AC-3
const PAUSE = 2; // s to read AC-3's answer before the search starts

/** One row of the grid of places: a state per place. */
export interface Row {
  pallet: string;
  places: ("out" | "open" | "gone" | "now")[]; // out: one-pallet rules, gone: removed by AC-3
}

export function ac3(scene: SceneData, run: Ac3Run): Timeline {
  const tl = blank(scene, run);
  tl.shelf = { variables: run.variables, slots: run.slots, moves: [], rejects: [] };
  tl.phases.push({ name: "AC-3 removes places", at: LEAD });
  const times = run.removals.map(([, place], i) => {
    const at = LEAD + i * REMOVE;
    tl.shelf!.rejects.push({ at, until: at + REMOVE, place });
    tl.marks.push(at);
    return at;
  });
  const answered = LEAD + run.removals.length * REMOVE;
  tl.phases.push({ name: "AC-3 has finished", at: answered });
  tl.marks.push(answered);
  let end = answered;
  let searchTimes: number[] = [];
  if (run.search) {
    tl.phases.push({ name: "Backtracking tries everything", at: answered + PAUSE });
    ({ times: searchTimes, end } = playSearch(tl, run, run.search, answered + PAUSE, true));
  }
  tl.duration = end + (run.search ? TAIL : PAUSE);

  const counts = run.search ? tally(run.search.steps, run.variables.length) : [];
  const empty = run.variables.filter((v) => !run.after[v].length).length;
  tl.grid = (t) => {
    const done = lastAt(times, t) + 1;
    return run.variables.map((pallet) => ({
      pallet,
      places: Array.from({ length: run.slots }, (_, i) => {
        const at = run.removals.findIndex(([p, place]) => p === pallet && place === i + 1);
        if (!run.domains[pallet].includes(i + 1)) return "out";
        return at < 0 || at >= done ? "open" : at === done - 1 && t < times[at] + REMOVE ? "now" : "gone";
      }),
    }));
  };
  tl.stats = (t) => {
    const removed = lastAt(times, t) + 1;
    const c = counts[lastAt(searchTimes, t)];
    return [
      { label: "Places removed", value: n(removed), of: `/ ${run.removals.length}` },
      { label: "AC-3 answers", value: t < answered ? "–" : run.result ? "True" : "False", of: t < answered ? "" : `${empty} empty lists` },
      ...(run.search
        ? [
            { label: "Nodes explored", value: n(c?.nodes ?? 0), of: `/ ${n(run.search.nodes)}` },
            { label: "Backtracks", value: n(c?.backtracks ?? 0), of: `/ ${n(run.search.backtracks)}` },
            { label: "Solutions", value: t >= end ? n(run.search.solutions) : n(c?.solutions ?? 0) },
          ]
        : []),
      ms(run.ms),
    ];
  };
  tl.caption = (t) => {
    if (t < LEAD) return "Before any placement: the places each pallet may still take.";
    if (t < answered) {
      const [pallet, place, other, rule] = run.removals[lastAt(times, t)];
      return `${pallet} loses place ${place}: no place left for ${other} would respect rule ${rule}: ${run.rules[rule]}.`;
    }
    const verdict = `AC-3 removed ${run.removals.length} places and answers ${run.result ? "True" : "False"}: every pallet still has places.`;
    if (!run.search || t < answered + PAUSE) return run.search ? `${verdict} It sees no problem.` : verdict;
    if (t >= end) return `Every possibility tried: ${run.search.solutions} solutions. There is no way to place the pallets, and AC-3 alone didn't find that.`;
    return say(run, run.search.steps[lastAt(searchTimes, t)]);
  };
  if (run.table)
    tl.sheet = {
      button: "Table of Question 23",
      title: "Question 23: FR, UR and EL under the camera",
      head: ["Variant", "Solutions", "Nodes explored", "Backtracks"],
      rows: run.table.map(([variant, ...values], i) => ({ cells: [variant, ...values.map(n)], current: i === 0 })),
    };
  return tl;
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
    if (i < 0) return `${run.variables.length} pallets, ${run.slots} places, ${Object.keys(run.rules).length} safety rules.`;
    if (t >= end)
      return fast ? `Every possibility tried: ${n(search.solutions)} solutions.` : "First solution found: every pallet has a place.";
    return say(run, search.steps[i]);
  };
  return tl;
}
