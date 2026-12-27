// Turns a recorded run into a timeline. Everything on screen is a function of (timeline, t),
// so play, step, scrub and compare are the same operation: pick a t.
import { ac3, csp, type Row, type ShelfPlay } from "./csp";
import type { Cell, MazeRun, Run, SceneData, TourData, TourRun, Trip } from "./data";

export const NEVER = 1e9;
export const LEAD = 0.5; // s before the first step
export const TAIL = 0.8; // s after the last one
const CELL_RATE = 30; // cells expanded per second, the same for every search so a race is fair
const MAZE_RATE = 70;
const OPEN_RATE = 20;
const SEARCH_PACE = 0.16; // s of driving per unit of cost
const TOUR_PACE = 0.09;
const TURN = 0.3; // s to turn on the spot at a stop
const LANE = 0.1; // the robot keeps to the right of the aisle, so two passes stay readable

/** Robot trajectory: parallel arrays, sorted by time. */
export interface Track {
  t: number[];
  x: number[];
  z: number[];
  yaw: number[];
  steps: number[]; // cells travelled so far
  cost: number[]; // cost paid so far
}

export interface Sheet {
  button: string;
  title: string;
  head: string[];
  rows: { cells: string[]; current?: boolean; marked?: boolean[] }[]; // marked: one flag per cell after the first
  note?: string;
}

export interface Stat {
  label: string;
  value: string;
  of?: string;
  final?: number; // compared between the two sides, lower is better
}

/** Nothing playing: the warehouse of scene.json, ready for the live robots. */
interface Still { id: "still"; label: string; part: number; family: "still" }

export interface Timeline {
  run: Run | Still;
  trip?: Trip;
  duration: number;
  marks: number[]; // one time per algorithm step, for the step buttons
  phases: { name: string; at: number }[];
  seen: Float32Array; // per cell: enters the frontier
  visit: Float32Array; // per cell: expanded (or pushed)
  done: Float32Array; // per cell: popped (maze only)
  drops: Map<string, number>; // wall key -> time it goes down
  revealAt: number; // when the route starts to show
  track: Track | null;
  stops: { at: number; point: number }[];
  frames: { at: number; tour: number[]; cost: number; value?: number }[];
  points?: Cell[]; // the cells a tour's indices refer to
  seedsNote?: string;
  focusCells: { at: number; cell: Cell }[]; // where the action is, for the cinematic camera
  stats(t: number): Stat[];
  variant?: string; // which recording of the run is playing (CSP search, settings of a tour)
  shelf?: ShelfPlay; // Part 4
  caption?(t: number): string; // what is happening at t, in words
  sheet?: Sheet; // a table that goes with the run
  grid?(t: number): Row[]; // AC-3: the places each pallet may take at t
}

export const wallKey = (a: Cell, b: Cell) =>
  a[0] < b[0] || (a[0] === b[0] && a[1] < b[1]) ? `${a}|${b}` : `${b}|${a}`;

/** Index of the last element <= t, or -1. */
export function lastAt(times: ArrayLike<number>, t: number): number {
  let lo = 0;
  let hi = times.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (times[mid] <= t) lo = mid + 1;
    else hi = mid;
  }
  return lo - 1;
}

export const n = (v: number) => v.toLocaleString("en-US");
export const ms = (v: number): Stat => ({
  label: "Compute time",
  value: v >= 100 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toFixed(3),
  of: "ms",
  final: v,
});

export function blank(scene: SceneData, run: Timeline["run"]): Timeline {
  const cells = scene.rows * scene.cols;
  return {
    run,
    duration: 0,
    marks: [0],
    phases: [],
    seen: new Float32Array(cells).fill(NEVER),
    visit: new Float32Array(cells).fill(NEVER),
    done: new Float32Array(cells).fill(NEVER),
    drops: new Map(),
    revealAt: NEVER,
    track: null,
    stops: [],
    frames: [],
    focusCells: [],
    stats: () => [],
  };
}

/** Drives each leg through the cell centres, with rounded corners, easing in and out at the stops. */
function drive(scene: SceneData, legs: Cell[][], start: number, pace: number) {
  const track: Track = { t: [], x: [], z: [], yaw: [], steps: [], cost: [] };
  const arrivals: number[] = [];
  const enters: number[] = [];
  let now = start;
  let yaw = NaN;
  let steps = 0;
  let paid = 0;
  const push = (t: number, x: number, z: number, heading: number) => {
    track.t.push(t);
    track.x.push(x - Math.cos(heading) * LANE);
    track.z.push(z + Math.sin(heading) * LANE);
    track.yaw.push(heading);
    track.steps.push(steps);
    track.cost.push(paid);
  };
  const near = (from: number, to: number) => {
    const d = (to - from) % (2 * Math.PI);
    return from + (d > Math.PI ? d - 2 * Math.PI : d < -Math.PI ? d + 2 * Math.PI : d);
  };

  for (const path of legs) {
    if (path.length < 2) {
      arrivals.push(now);
      continue;
    }
    const at = path.map(([r, c]) => [c + 0.5, r + 0.5]);
    const mid = (i: number) => [(at[i][0] + at[i + 1][0]) / 2, (at[i][1] + at[i + 1][1]) / 2];
    const heading = Math.atan2(at[1][0] - at[0][0], at[1][1] - at[0][1]);

    if (Number.isNaN(yaw)) yaw = heading;
    const target = near(yaw, heading);
    for (let i = 0; i <= 8; i++) {
      const k = i / 8;
      push(now + k * TURN, at[0][0], at[0][1], yaw + (target - yaw) * k * k * (3 - 2 * k));
    }
    yaw = target;
    now += TURN;

    // One quadratic curve per cell, from the middle of its entry side to the middle of its exit side.
    const weight = path.map((cell, i) => (i === 0 ? 0.5 : scene.costs[cell[0]][cell[1]]));
    const total = weight.reduce((a, b) => a + b, 0);
    const time = total * pace;
    const ramp = Math.min(0.5, 0.35 / time); // share of the leg spent speeding up
    const peak = 1 / (1 - ramp);
    const clock = (s: number): number =>
      s > 0.5 ? 1 - clock(1 - s) : s < (peak * ramp) / 2 ? Math.sqrt((2 * ramp * s) / peak) : s / peak + ramp / 2;

    let before = 0;
    for (let i = 0; i < path.length; i++) {
      const a = i === 0 ? at[0] : mid(i - 1);
      const b = i === path.length - 1 ? at[i] : mid(i);
      const straight = i === 0 || i === path.length - 1;
      const c = straight ? [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] : at[i];
      if (i > 0) {
        steps++;
        paid += weight[i];
        enters.push(now + clock(before / total) * time);
      }
      for (let j = 1; j <= 8; j++) {
        const u = j / 8;
        const x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0];
        const z = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1];
        const dx = (1 - u) * (c[0] - a[0]) + u * (b[0] - c[0]);
        const dz = (1 - u) * (c[1] - a[1]) + u * (b[1] - c[1]);
        yaw = near(yaw, Math.atan2(dx, dz));
        push(now + clock((before + u * weight[i]) / total) * time, x, z, yaw);
      }
      before += weight[i];
    }
    now += time;
    arrivals.push(now);
  }
  return { track, arrivals, enters, end: now };
}

function routeStats(track: Track, t: number, steps: number, cost: number): Stat[] {
  const i = lastAt(track.t, t);
  return [
    { label: "Path length", value: n(i < 0 ? 0 : track.steps[i]), of: `/ ${n(steps)}`, final: steps },
    { label: "Total cost", value: n(i < 0 ? 0 : track.cost[i]), of: `/ ${n(cost)}`, final: cost },
  ];
}

function maze(scene: SceneData, run: MazeRun): Timeline {
  const tl = blank(scene, run);
  const stack: Cell[] = [];
  const depth: number[] = [];
  const pushes: number[] = [];
  tl.phases.push({ name: "Carving the maze", at: LEAD });
  run.steps.forEach((step, i) => {
    const at = LEAD + i / MAZE_RATE;
    if (step) {
      if (stack.length) tl.drops.set(wallKey(stack[stack.length - 1], step), at);
      stack.push(step);
      pushes.push(at);
      tl.visit[step[0] * scene.cols + step[1]] = at;
    } else {
      const cell = stack.pop()!;
      tl.done[cell[0] * scene.cols + cell[1]] = at;
    }
    depth.push(stack.length);
    if (stack.length) tl.focusCells.push({ at, cell: stack[stack.length - 1] });
    tl.marks.push(at);
  });
  const open = LEAD + run.steps.length / MAZE_RATE + 0.4;
  tl.phases.push({ name: "Opening shortcuts", at: open });
  const openings = run.opened.map(([a, b], i) => {
    const at = open + i / OPEN_RATE;
    tl.drops.set(wallKey(a, b), at);
    tl.marks.push(at);
    return at;
  });
  tl.duration = open + run.opened.length / OPEN_RATE + TAIL;
  tl.stats = (t) => {
    const i = lastAt(tl.marks, t) - 1;
    const cells = lastAt(pushes, t) + 1;
    const opened = lastAt(openings, t) + 1;
    return [
      { label: "Cells reached", value: n(cells), of: `/ ${n(pushes.length)}` },
      { label: "Passages open", value: n(Math.max(0, cells - 1) + opened), of: `/ ${n(run.carved + run.opened.length)}` },
      { label: "Stack depth", value: n(i < 0 ? 0 : (depth[Math.min(i, depth.length - 1)] ?? 0)) },
      ms(run.ms),
    ];
  };
  return tl;
}

function search(scene: SceneData, run: Run, trip: Trip): Timeline {
  const tl = blank(scene, run);
  tl.trip = trip;
  tl.phases.push({ name: "Exploring", at: LEAD });
  const visits: number[] = [];
  trip.steps.forEach(([cell, found], i) => {
    const at = LEAD + i / CELL_RATE;
    visits.push(at);
    const index = cell[0] * scene.cols + cell[1]; // weighted A* can expand a cell again: it keeps its first time
    tl.visit[index] = Math.min(tl.visit[index], at);
    for (const f of found) tl.seen[f[0] * scene.cols + f[1]] = at;
    tl.focusCells.push({ at, cell });
    tl.marks.push(at);
  });
  const found = LEAD + trip.steps.length / CELL_RATE;
  tl.duration = found + TAIL;
  if (trip.path.length > 1) {
    tl.revealAt = found + 0.2;
    tl.phases.push({ name: "Path found", at: tl.revealAt });
    const start = tl.revealAt + 1;
    const { track, enters, end } = drive(scene, [trip.path], start, SEARCH_PACE);
    tl.phases.push({ name: "Driving", at: start });
    tl.track = track;
    tl.marks.push(tl.revealAt, ...enters);
    tl.stops = [{ at: end, point: trip.to }];
    tl.duration = end + TAIL;
  }
  tl.stats = (t) => {
    const count = t >= found ? trip.explored : lastAt(visits, t) + 1;
    return [
      { label: "Cells explored", value: n(count), final: trip.explored },
      ...(tl.track && t >= tl.revealAt
        ? routeStats(tl.track, t, trip.path.length - 1, trip.cost ?? 0)
        : [
            { label: "Path length", value: "–", final: trip.path.length - 1 },
            { label: "Total cost", value: "–", final: trip.cost ?? undefined },
          ]),
      ms(trip.ms),
    ];
  };
  return tl;
}

function tour(scene: SceneData, run: TourRun, variant: string): Timeline {
  const tl = blank(scene, run);
  tl.variant = run.variants && (variant in run.variants ? variant : run.chosen!);
  const data: TourData = run.variants?.[tl.variant!] ?? run;
  tl.points = run.points ?? scene.points.map((p) => p.cell);
  const several = data.evolution.length > 1;
  const pace = several ? Math.min(0.3, 9 / data.evolution.length) : 0;
  if (several) tl.phases.push({ name: "Improving the tour", at: LEAD });
  tl.frames = data.evolution.map((frame, i) => ({ ...frame, at: several ? LEAD + i * pace : 0 }));
  if (several) tl.marks.push(...tl.frames.map((f) => f.at));
  tl.revealAt = LEAD + pace * data.evolution.length + (several ? 0.4 : 0);
  tl.phases.push({ name: "Final tour", at: tl.revealAt });
  const start = tl.revealAt + 2.2;
  const { track, arrivals, end } = drive(scene, data.legs.map((leg) => leg.path), start, TOUR_PACE);
  tl.phases.push({ name: "Driving", at: start });
  tl.track = track;
  tl.stops = arrivals.map((at, i) => ({ at, point: data.tour[(i + 1) % data.tour.length] }));
  tl.marks.push(tl.revealAt, start, ...arrivals);
  tl.duration = end + TAIL;
  const length = track.steps[track.steps.length - 1];
  const frameAt = tl.frames.map((f) => f.at);
  if (data.ms === null) tl.seedsNote = "The cheapest tour found by any method, setting or seed on this instance. Not proven optimal.";
  const gap = (100 * (data.cost - run.reference)) / run.reference;
  const percent = (v: number) => `${v.toLocaleString("en-US", { maximumFractionDigits: 2 })} %`;
  if (data.seeds)
    tl.seedsNote = `Over the journal's ${data.seeds.count} seeds: average cost ${data.seeds.cost}, average gap ${percent(data.seeds.gap)} (${percent(data.seeds.best)} to ${percent(data.seeds.worst)}).`;
  tl.stats = (t) => {
    const served = 1 + Math.min(tl.stops.filter((s) => s.at <= t).length, data.tour.length - 1);
    const route = routeStats(track, t, length, data.cost);
    if (t < tl.revealAt && several) {
      route[1] = { ...route[1], value: n(tl.frames[Math.max(0, lastAt(frameAt, t))].cost), of: "this try" };
    }
    return [
      { label: "Points served", value: n(t < start ? 0 : served), of: `/ ${data.tour.length}` },
      ...route,
      { label: run.instance ? "Gap to best known" : "Gap to optimum", value: t < tl.revealAt && several ? "–" : percent(gap), of: `of ${n(run.reference)}`, final: gap },
      ...(run.series ? [{ label: run.series, value: n(tl.frames[Math.max(0, lastAt(frameAt, t))].value ?? 0) }] : []),
      ...(data.ms === null ? [] : [ms(data.ms)]),
      ...(data.count ? [{ label: data.countLabel ?? "Steps", value: n(data.count) }] : []),
    ];
  };
  return tl;
}

/** variant: the trip of a search (T1, T2) or the recording of a CSP run; an unknown one means the first. */
export function compile(scene: SceneData, run: Run, variant = "T1"): Timeline {
  const tl =
    run.family === "maze" ? maze(scene, run)
    : run.family === "search" ? search(scene, run, run.trips[variant] ?? run.trips.T1)
    : run.family === "tour" ? tour(scene, run, variant)
    : run.family === "ac3" ? ac3(scene, run)
    : csp(scene, run, variant);
  tl.marks.push(tl.duration);
  return tl;
}

export const still = (scene: SceneData) => blank(scene, { id: "still", label: "", part: 0, family: "still" });
