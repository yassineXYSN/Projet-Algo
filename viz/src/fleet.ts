// Every robot on the board. They share the boxes, and become ghosts to pass through each other.
import type { SceneData } from "./data.ts";
import { Drive, Stock } from "./drive.ts";
import type { Loop } from "./routes.ts";

export const RANDOM = "random";
export const LIMIT = 200; // robots on the board: the size of the buffers in live.ts
export const LANDING = 0.9; // s for a robot to be set down at the dock
const STAGGER = 1; // s between two robots after a restart
const FORESIGHT = 0.6; // s: how early a robot sees a collision coming
const TOUCH = 0.95; // cells between two centres. Robots can touch below 0.74; two lanes with a wall in between are 1 apart
const BLUR = 0.05; // s to become a ghost: a robot picks its next cell late, so this has to be quick
const CLEAR = 0.3; // s to become solid again

export interface Bot {
  id: number;
  mode: string; // RANDOM, or the id of a run in runs.json
  color: string;
  drive: Drive;
  landed: number; // s since it reached the board, negative while it waits its turn
  ghost: number; // 0 solid, 1 ghost
}

/** Are these two about to occupy the same place? */
export function meeting(a: Drive, b: Drive) {
  if (Math.hypot(a.x - b.x, a.z - b.z) > 5) return false;
  for (let h = 0; h <= FORESIGHT + 1e-9; h += FORESIGHT / 6) {
    const [ax, az] = a.ahead(h);
    const [bx, bz] = b.ahead(h);
    if (Math.hypot(ax - bx, az - bz) < TOUCH) return true;
  }
  return false;
}

export class Fleet {
  bots: Bot[] = [];
  stock: Stock;
  private count = 0;
  private scene: SceneData;
  private routes: Record<string, Loop>;
  private random: () => number;

  constructor(scene: SceneData, routes: Record<string, Loop>, random = Math.random) {
    this.scene = scene;
    this.routes = routes;
    this.random = random;
    this.stock = new Stock(scene, random);
  }

  add(mode: string, color: string): Bot {
    const bot = { id: ++this.count, mode, color, drive: this.drive(mode), landed: 0, ghost: 0 };
    this.bots.push(bot);
    return bot;
  }

  remove(bot: Bot) {
    bot.drive.leave();
    this.bots = this.bots.filter((b) => b !== bot);
  }

  /** Changes how a robot chooses its way. It starts again from the dock. */
  assign(bot: Bot, mode: string) {
    bot.drive.leave();
    Object.assign(bot, { mode, drive: this.drive(mode), landed: 0 });
  }

  /** Everyone back to the dock, leaving one after the other, with fresh stacks. */
  restart() {
    this.stock = new Stock(this.scene, this.random);
    this.bots.forEach((bot, i) => Object.assign(bot, { drive: this.drive(bot.mode), landed: -i * STAGGER, ghost: 0 }));
  }

  update(dt: number) {
    if (!dt) return;
    this.stock.update(dt);
    for (const bot of this.bots) {
      bot.landed += dt;
      if (bot.landed > LANDING) bot.drive.update(dt);
    }
    const here = this.bots.filter((bot) => bot.landed >= 0);
    const close = new Set<Bot>();
    here.forEach((a, i) => {
      for (let j = i + 1; j < here.length; j++) if (meeting(a.drive, here[j].drive)) close.add(a).add(here[j]);
    });
    for (const bot of here) bot.ghost = Math.min(1, Math.max(0, bot.ghost + (close.has(bot) ? dt / BLUR : -dt / CLEAR)));
  }

  private drive(mode: string) {
    return new Drive(this.scene, this.stock, this.routes[mode]?.cells ?? null, this.random);
  }
}
