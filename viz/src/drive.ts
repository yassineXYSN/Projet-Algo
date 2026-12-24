// A live robot: how it moves, which boxes it carries and which ones wait on the floor.
// No graphics here, so check_drive.mjs can run it for hours. Only a display behaviour, not a graded algorithm.
import type { Cell, SceneData } from "./data";

export const CARRY = 6; // boxes on the forks
const STOCK = 3; // boxes waiting at a pickup point
const PILE = 16; // boxes at a drop point before a shipment leaves
const RESTOCK = 20; // s before a missing box is replaced
export const FADE = 0.7; // s for a box to appear or leave

export const CRUISE = 3; // cells per second on normal floor; divided by the cost elsewhere
const GRIP = 8; // cells per second², speeding up and braking
const STEP = 1 / 120; // s, longest simulation step
export const REST = 0.06; // height of the forks while driving
const TALL = 0.1; // height of a box
const CORNER = 0.33; // boxes wait in the corners of a cell, out of the robot's way
const CORNERS = [[-1, -1], [-1, 1], [1, 1], [1, -1]]; // x, z

export interface Box { tint: number; born: number; flying?: boolean } // flying: between a stack and the forks
export type Draw = (tint: number, x: number, y: number, z: number, yaw: number, size: number) => void;
interface Spot { x: number; y: number; z: number; yaw: number }
type Task = Generator<void, void, number>; // yields once per simulation step, receives its duration

const ease = (k: number) => k * k * (3 - 2 * k);
const clamp = (k: number) => Math.min(1, Math.max(0, k));
const same = (a: Cell, b: Cell) => a[0] === b[0] && a[1] === b[1];
/** Signed angle in [-pi, pi]. */
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

/** Cells you can drive to from here: same rule as Entrepot.voisins (N, S, E, O, no wall in between). */
export function neighbours({ rows, cols, wallsV, wallsH }: SceneData, [r, c]: Cell): Cell[] {
  const out: Cell[] = [];
  if (r > 0 && !wallsH[r - 1][c]) out.push([r - 1, c]);
  if (r + 1 < rows && !wallsH[r][c]) out.push([r + 1, c]);
  if (c + 1 < cols && !wallsV[r][c]) out.push([r, c + 1]);
  if (c > 0 && !wallsV[r][c - 1]) out.push([r, c - 1]);
  return out;
}

const put = (draw: Draw, { tint }: Box, { x, y, z, yaw }: Spot, size = 1) => draw(tint, x, y, z, yaw, size);

/** The boxes waiting on the floor, shared by every robot. */
export class Stock {
  clock = 0;
  stacks: Box[][];
  private leaving: { spot: Spot; box: Box; at: number }[] = [];
  private taken: number[]; // when each stack was last full or refilled
  private scene: SceneData;
  private random: () => number;

  constructor(scene: SceneData, random = Math.random) {
    // Written out because Node runs this file as is, and can't strip `private` parameters.
    this.scene = scene;
    this.random = random;
    this.stacks = scene.points.map((_, p) => Array.from({ length: this.drops(p) ? 2 : STOCK }, () => this.box(-FADE)));
    this.taken = scene.points.map(() => 0);
  }

  update(dt: number) {
    this.clock += dt;
    this.stacks.forEach((stack, p) => {
      if (this.drops(p)) return;
      if (stack.length >= STOCK) this.taken[p] = this.clock;
      else if (this.clock - this.taken[p] > RESTOCK) {
        stack.push(this.box(this.clock));
        this.taken[p] = this.clock;
      }
    });
    this.leaving = this.leaving.filter(({ at }) => this.clock - at < FADE);
  }

  /** Is point p a place to drop boxes, rather than to take them? */
  drops(p: number) {
    const { kind } = this.scene.points[p];
    return kind === "dock" || kind === "sorting";
  }

  /** Where box i of a stack sits: columns of 4 in the corners of the cell. */
  slot(p: number, i: number): Spot {
    const [r, c] = this.scene.points[p].cell;
    const [dx, dz] = CORNERS[Math.floor(i / 4)];
    return { x: c + 0.5 + dx * CORNER, y: (i % 4) * TALL, z: r + 0.5 + dz * CORNER, yaw: 0.1 * Math.sin(p * 5 + i * 2.4) };
  }

  /** A full pile leaves as one shipment. False while another robot is still putting a box on it. */
  makeRoom(p: number) {
    const pile = this.stacks[p];
    if (pile.length < PILE) return true;
    if (pile.some((box) => box.flying)) return false;
    this.leaving.push(...pile.map((box, i) => ({ box, spot: this.slot(p, i), at: this.clock })));
    this.stacks[p] = [];
    return true;
  }

  boxes(draw: Draw) {
    this.stacks.forEach((stack, p) => stack.forEach((box, i) => {
      if (box.flying) return; // drawn by the robot
      const k = clamp((this.clock - box.born) / FADE);
      const spot = this.slot(p, i);
      put(draw, box, { ...spot, y: spot.y + 0.7 * (1 - k) ** 2 }, ease(clamp(k * 3)));
    }));
    for (const { spot, box, at } of this.leaving) {
      const k = clamp((this.clock - at) / FADE);
      put(draw, box, { ...spot, y: spot.y + 0.5 * k * k }, 1 - ease(k));
    }
  }

  private box(born: number): Box {
    return { tint: this.random(), born };
  }
}

export class Drive {
  x = 0;
  z = 0;
  yaw = -Math.PI / 2;
  speed = 0;
  fork = REST; // height of the forks
  cell: Cell;
  distance = 0; // cells entered
  cost = 0; // sum of their costs
  delivered = 0;
  carried: Box[] = [];
  status = "Ready";
  private aim: Cell | null = null; // last cell it's sure to reach in a straight line, null when it stands still
  private air: { box: Box; from: Spot; seat: number; k: number } | null = null; // box in motion, k = 1 on the forks
  private came: Cell | null = null;
  private plan: Cell | null = null;
  private over = 0; // distance already driven past the last cell centre
  private index = 0;
  private life: Task;
  private scene: SceneData;
  private stock: Stock;
  private route: Cell[] | null;
  private random: () => number;

  /** route: closed loop of cells to follow. Without one, the robot wanders. */
  constructor(scene: SceneData, stock: Stock, route: Cell[] | null = null, random = Math.random) {
    this.scene = scene;
    this.stock = stock;
    this.route = route;
    this.random = random;
    this.cell = route?.[0] ?? scene.points[0].cell;
    [this.z, this.x] = [this.cell[0] + 0.5, this.cell[1] + 0.5];
    this.life = this.live();
    this.life.next();
  }

  update(dt: number) {
    const count = Math.ceil(dt / STEP);
    for (let i = 0; i < count; i++) this.life.next(dt / count);
  }

  /** The boxes on the forks, and the one on its way. */
  boxes(draw: Draw) {
    this.carried.forEach((box, i) => put(draw, box, this.seat(i)));
    if (!this.air) return;
    const { box, from, seat, k } = this.air;
    const to = this.seat(seat);
    const turn = wrap((to.yaw - from.yaw) * 4) / 4; // a square box looks the same every quarter turn: take the short way
    const mix = (a: number, b: number) => a + (b - a) * k;
    put(draw, box, {
      x: mix(from.x, to.x), z: mix(from.z, to.z), yaw: from.yaw + turn * k,
      y: mix(from.y, to.y) + 0.09 * Math.sin(Math.PI * k),
    });
  }

  /** Call before taking the robot off the board: a box it was putting down lands, so nobody waits for it. */
  leave() {
    if (this.air) this.air.box.flying = false;
  }

  costAt([r, c]: Cell) {
    return this.scene.costs[r][c];
  }

  /** Where the robot will be in h seconds, as far as it's sure. */
  ahead(h: number): [number, number] {
    if (!this.aim) return [this.x, this.z];
    const [dx, dz] = [this.aim[1] + 0.5 - this.x, this.aim[0] + 0.5 - this.z];
    const k = Math.min(1, (h * CRUISE) / this.costAt(this.cell) / (Math.hypot(dx, dz) || 1));
    return [this.x + dx * k, this.z + dz * k];
  }

  private *live(): Task {
    yield;
    for (;;) {
      yield* this.serve();
      const to = this.plan ?? this.choose(this.cell, this.came);
      yield* this.face(Math.atan2(to[1] - this.cell[1], to[0] - this.cell[0]));
      yield* this.roll(to);
    }
  }

  /** Next cell: the route's, or a random open neighbour. Always one of neighbours(), so never through a wall. */
  private choose(at: Cell, came: Cell | null): Cell {
    const ways = neighbours(this.scene, at);
    if (this.route) {
      this.index = (this.index + 1) % this.route.length;
      const next = this.route[this.index];
      if (!ways.some((w) => same(w, next))) throw new Error(`The route goes through a wall at ${at}`);
      return next;
    }
    const ahead = ways.filter((w) => !came || !same(w, came));
    const from = ahead.length ? ahead : ways; // dead end: turn back
    return from[Math.floor(this.random() * from.length)];
  }

  /** Turns on the spot. */
  private *face(target: number): Task {
    const from = this.yaw;
    const turn = wrap(target - from);
    if (Math.abs(turn) < 1e-6) return;
    this.over = 0;
    const time = 0.12 + 0.21 * Math.abs(turn);
    for (let t = 0; t < time; ) {
      t += yield;
      this.yaw = from + turn * ease(clamp(t / time));
    }
  }

  /** Drives to the centre of the next cell, and straight through it when there's no reason to stop. */
  private *roll(to: Cell): Task {
    const from = this.cell;
    const [dz, dx] = [to[0] - from[0], to[1] - from[1]];
    const point = this.pointAt(to);
    this.plan = point >= 0 && this.wants(point) ? null : this.choose(to, from);
    const through = !!this.plan && this.plan[0] - to[0] === dz && this.plan[1] - to[1] === dx;
    this.aim = through ? this.plan : to;

    const limit = (cell: Cell) => CRUISE / this.costAt(cell);
    // Fastest speed that still leaves room to brake to v within d.
    const braking = (v: number, d: number) => Math.sqrt(v * v + 2 * GRIP * Math.max(0, d));
    let s = this.over;
    while (s < 1) {
      const dt = yield;
      const inside = s >= 0.5;
      const top = Math.min(
        limit(inside ? to : from),
        inside ? Infinity : braking(limit(to), 0.5 - s),
        through ? braking(limit(this.plan!), 1.5 - s) : braking(0, 1 - s));
      this.speed = Math.max(0.04, Math.min(top, this.speed + GRIP * dt));
      s += this.speed * dt;
      if (s >= 0.5 && !same(this.cell, to)) {
        this.cell = to;
        this.distance++;
        this.cost += this.costAt(to);
      }
      const k = through ? s : Math.min(1, s);
      this.x = from[1] + 0.5 + dx * k;
      this.z = from[0] + 0.5 + dz * k;
      const cost = this.costAt(this.cell);
      this.status = cost === 2 ? "Slippery floor, half speed" : cost === 3 ? "Crowded, slowing to a third" : this.route ? "Following the path" : "Wandering";
    }
    this.over = through ? s - 1 : 0;
    if (!through) {
      this.speed = 0;
      this.aim = null;
    }
    this.came = from;
  }

  /** At a point of interest: drops everything at the dock and the sorting zone, takes one box elsewhere. */
  private *serve(): Task {
    const p = this.pointAt(this.cell);
    if (p < 0 || !this.wants(p)) return;
    const { name } = this.scene.points[p];
    const action = this.stock.drops(p) ? "Dropping off" : "Picking up a box";
    do {
      this.status = `${action}: ${name}`;
      yield* this.handle(p);
    } while (this.stock.drops(p) && this.carried.length);
  }

  /** Moves one box between the stack of point p and the forks. */
  private *handle(p: number): Task {
    const { stock } = this;
    const up = !stock.drops(p);
    while (!up && !stock.makeRoom(p)) yield;
    const facing = stock.slot(p, stock.stacks[p].length - (up ? 1 : 0));
    yield* this.face(Math.atan2(facing.x - this.x, facing.z - this.z));
    // Another robot may have used the stack during the turn.
    while (!up && !stock.makeRoom(p)) yield;
    const stack = stock.stacks[p];
    if (up && !stack.length) return;
    const box = up ? stack.pop()! : this.carried.pop()!;
    if (!up) stack.push(box);
    box.flying = true;
    const from = stock.slot(p, up ? stack.length : stack.length - 1);
    const air = (this.air = { box, from, seat: this.carried.length, k: up ? 0 : 1 });
    const time = up ? 1.25 : 0.95;
    for (let t = 0; t < time; ) {
      t += yield;
      const k = t / time;
      this.fork = REST + (Math.max(REST, from.y) - REST) * ease(clamp(k / 0.3)) * (1 - ease(clamp((k - 0.7) / 0.3)));
      const moved = ease(clamp((k - 0.25) / 0.45));
      air.k = up ? moved : 1 - moved;
    }
    this.fork = REST;
    this.air = null;
    box.flying = false;
    if (up) this.carried.push(box);
    else this.delivered++;
  }

  private wants(p: number) {
    return this.stock.drops(p) ? this.carried.length > 0 : this.stock.stacks[p].length > 0 && this.carried.length < CARRY;
  }

  private pointAt(cell: Cell) {
    return this.scene.points.findIndex((p) => same(p.cell, cell));
  }

  /** Where box i sits on the forks: two columns, side by side. */
  private seat(i: number): Spot {
    const [side, ahead] = [i % 2 ? 0.066 : -0.066, 0.265];
    const [sin, cos] = [Math.sin(this.yaw), Math.cos(this.yaw)];
    return { x: this.x + side * cos + ahead * sin, z: this.z - side * sin + ahead * cos, y: this.fork + Math.floor(i / 2) * TALL, yaw: this.yaw };
  }
}
