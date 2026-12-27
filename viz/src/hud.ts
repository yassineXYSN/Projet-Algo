// Interface of the live screen: the two panes, the counters of the followed robot, and the list of robots.
import type { BotMode } from "./cameras";
import type { RunsData } from "./data";
import { CARRY } from "./drive";
import { LIMIT, RANDOM, type Bot, type Fleet } from "./fleet";
import { bestTour, type Loop } from "./routes";
import { write } from "./ui";

export type PaneName = "free" | "bot";
export interface Pane { name: PaneName; x: number; y: number; w: number; h: number }

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const n = (v: number) => v.toLocaleString("en-US");
const icon = (path: string) => `<svg viewBox="0 0 20 20"><path fill="none" d="${path}" /></svg>`;
const EYE = icon("M2.5 10S5.3 5 10 5s7.5 5 7.5 5-2.8 5-7.5 5S2.5 10 2.5 10M12 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0");
const CROSS = icon("M5.5 5.5l9 9M14.5 5.5l-9 9");
const SWAP = icon("M3.5 7h11.5M12 3.8 15.2 7 12 10.2M16.5 13H5M8 9.8 4.8 13 8 16.2");
const GROW = icon("M12 3.5h4.5V8M16 4l-5 5M8 16.5H3.5V12M4 16l5-5");
const SHRINK = icon("M16.5 8H12V3.5M12.5 7.5l4-4M3.5 12H8v4.5M7.5 12.5l-4 4");

export class Hud {
  /** full: the pane that fills the window, null for both. swapped: robot first. */
  full: PaneName | null = null;
  swapped = false;
  active = true;
  private rows = new Map<Bot, HTMLElement>();
  private buttons: { button: HTMLButtonElement; mode?: string }[];

  constructor(
    private loops: Record<string, Loop>,
    private runs: RunsData,
    private on: {
      mode(bot: Bot | null, mode: string): void; // null: the followed one
      follow(bot: Bot): void;
      remove(bot: Bot): void;
      add(): void;
      view(mode: BotMode): void;
      restart(): void;
      skip(): void;
      layout(): void;
    },
  ) {
    for (const name of ["free", "bot"] as const) {
      const tools = $(name).querySelector(".tools")!;
      const swap = document.createElement("button");
      swap.className = "swap";
      swap.innerHTML = SWAP;
      swap.title = "Swap the two views (X)";
      swap.setAttribute("aria-label", "Swap the two views");
      swap.onclick = () => this.swap();
      const grow = document.createElement("button");
      grow.className = "grow";
      grow.onclick = () => this.fill(this.full ? null : name);
      tools.append(swap, grow);
    }
    // "TSP tour" stands for the cheapest tour; the list of robots offers each algorithm by name.
    const modes: Record<string, string | undefined> = { random: RANDOM, bfs: "bfs", a_star: "a_star", tour: bestTour(runs) };
    this.buttons = [...$("modes").querySelectorAll("button")].map((button) => {
      const mode = modes[button.dataset.drive!];
      button.disabled = mode !== RANDOM && !loops[mode ?? ""];
      if (button.disabled) button.title = "Not available yet: waiting for the team's code";
      button.onclick = () => on.mode(null, mode!);
      return { button, mode };
    });
    $("add").onclick = on.add;
    for (const button of $("views").querySelectorAll("button")) button.onclick = () => on.view(button.dataset.view as BotMode);
    $("restart").onclick = on.restart;
    $("skip").onclick = on.skip;
    addEventListener("keydown", (e) => {
      const tag = (e.target as HTMLElement).tagName;
      if (!this.active || e.ctrlKey || e.metaKey || e.altKey || tag === "SELECT" || tag === "INPUT") return;
      const key = e.key.toLowerCase();
      if (key === "v") on.view($("views").querySelector<HTMLElement>("[aria-pressed=false]")!.dataset.view as BotMode);
      else if (key === "x") this.swap();
      else if (key === "f") this.fill(this.full === null ? "bot" : this.full === "bot" ? "free" : null);
      else if (key === "r") on.restart();
    });
    this.view("chase");
  }

  private swap() {
    // With one view on screen, swapping shows the other one.
    if (this.full) this.full = this.full === "bot" ? "free" : "bot";
    else this.swapped = !this.swapped;
    this.on.layout();
  }

  private fill(name: PaneName | null) {
    this.full = name;
    this.on.layout();
  }

  /** Where each view goes, main one first: side by side, or picture-in-picture on narrow windows. */
  panes(intro: boolean): Pane[] {
    const [w, h] = [innerWidth, innerHeight];
    const full = intro ? "free" : this.full;
    const order: PaneName[] = full ? [full] : this.swapped ? ["bot", "free"] : ["free", "bot"];
    const small = !full && w < 900;
    const half = Math.round(w / 2);
    const inset = Math.round(Math.min(w * 0.46, 300));
    const panes = order.map((name, i): Pane =>
      full || (small && i === 0) ? { name, x: 0, y: 0, w, h }
      : small ? { name, x: w - inset - 10, y: Math.round($("dock").getBoundingClientRect().top - inset * 0.8 - 10), w: inset, h: Math.round(inset * 0.8) }
      : { name, x: i ? half : 0, y: 0, w: i ? w - half : half, h });
    $("ui").classList.toggle("narrow", w < 900);
    $("ui").classList.toggle("wide", !!full && w >= 900);
    for (const name of ["free", "bot"] as const) {
      const pane = panes.find((p) => p.name === name);
      const element = $(name);
      element.hidden = !pane;
      element.classList.toggle("inset", small && pane === panes[1]);
      if (pane) Object.assign(element.style, { left: `${pane.x}px`, top: `${pane.y}px`, width: `${pane.w}px`, height: `${pane.h}px` });
      const grow = element.querySelector<HTMLElement>(".grow")!;
      grow.innerHTML = full ? SHRINK : GROW;
      grow.title = full ? "Show both views (F)" : "Full screen (F)";
      grow.setAttribute("aria-label", full ? "Show both views" : name === "bot" ? "Robot camera full screen" : "Free camera full screen");
    }
    return panes;
  }

  view(mode: BotMode) {
    for (const b of $("views").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.view === mode));
  }

  /** After any change of mode, robot or screen. */
  refresh(fleet: Fleet, followed: Bot, comparing: boolean, intro: boolean) {
    const loop = this.loops[followed.mode];
    const shown = loop && !this.buttons.some(({ mode }) => mode === followed.mode) && this.runs.runs.find((r) => r.id === followed.mode)?.family === "tour";
    for (const { button, mode } of this.buttons)
      button.setAttribute("aria-pressed", String(mode === followed.mode || (!!shown && button.dataset.drive === "tour")));
    const root = $("ui");
    root.toggleAttribute("data-intro", intro);
    root.toggleAttribute("data-comparing", comparing && !intro);
    if (this.active) $("compare").setAttribute("aria-pressed", String(comparing));
    write($("hint"),
      intro ? "The maze as generer_dfs carved it, sped up."
      : comparing ? `Robots turn into ghosts when they're about to collide.${fleet.bots.some((bot) => this.loops[bot.mode]?.provisional) ? " Tours follow the maze corridors until A* is written." : ""}`
      : !loop ? `Random: any open neighbour at each cell, back only at dead ends.${this.loops.bfs && this.loops.a_star ? "" : " BFS and A* unlock once they're written and exported."}`
      : loop.provisional ? `${loop.label}: until A* is written, this tour follows the maze corridors, so it isn't the shortest.`
      : `${loop.label}: the robot follows the recorded path.`);

    // Rows are kept, so the colour picker stays open and the focus isn't lost while robots come and go.
    for (const [bot, row] of this.rows)
      if (!fleet.bots.includes(bot)) {
        row.remove();
        this.rows.delete(bot);
      }
    for (const bot of fleet.bots) {
      let row = this.rows.get(bot);
      if (!row) {
        this.rows.set(bot, (row = this.row(bot)));
        $("fleet").querySelector("ul")!.append(row);
        if (comparing) row.scrollIntoView({ block: "nearest" });
      }
      row.querySelector("select")!.value = bot.mode;
      row.querySelector(".follow")!.setAttribute("aria-pressed", String(bot === followed));
      row.querySelector<HTMLButtonElement>(".remove")!.disabled = fleet.bots.length === 1;
    }
    const add = $<HTMLButtonElement>("add");
    add.disabled = fleet.bots.length >= LIMIT;
    write(add, add.disabled ? `${LIMIT} robots, the board is full` : "Add a robot");
  }

  private row(bot: Bot) {
    const row = document.createElement("li");
    row.innerHTML = `
      <input type="color" value="${bot.color}" title="Colour" aria-label="Colour of robot ${bot.id}" />
      <select aria-label="Algorithm of robot ${bot.id}">${this.options()}</select>
      <output></output><output></output>
      <button class="follow" title="Follow with the robot camera" aria-label="Follow robot ${bot.id}">${EYE}</button>
      <button class="remove" title="Remove" aria-label="Remove robot ${bot.id}">${CROSS}</button>`;
    const color = row.querySelector("input")!;
    color.oninput = () => (bot.color = color.value);
    const select = row.querySelector("select")!;
    select.onchange = () => this.on.mode(bot, select.value);
    row.querySelector<HTMLElement>(".follow")!.onclick = () => this.on.follow(bot);
    row.querySelector<HTMLElement>(".remove")!.onclick = () => this.on.remove(bot);
    return row;
  }

  private options() {
    const all = [...this.runs.runs, ...this.runs.unavailable].filter((r) => (r.part === 2 || r.part === 3) && !r.id.endsWith("30"));
    const group = (title: string, part: number) => `<optgroup label="${title}">${all.filter((r) => r.part === part).map((r) =>
      `<option value="${r.id}" ${this.loops[r.id] ? "" : "disabled"}>${r.label}${this.loops[r.id] ? "" : " (not available yet)"}</option>`).join("")}</optgroup>`;
    return `<option value="${RANDOM}">Random</option>${group("Fetch a box at point 1", 2)}${group("Tour of the 12 points", 3)}`;
  }

  /** Called every frame. */
  update(fleet: Fleet, followed: Bot, comparing: boolean) {
    const { drive } = followed;
    const list = $("hud").querySelector(".stats")!;
    const rows = [
      ["Cell (row, column)", drive.cell.join(", "), ""],
      ["Carried", String(drive.carried.length), `/ ${CARRY}`],
      ["Delivered", n(drive.delivered), ""],
      ["Distance", n(drive.distance), "cells"],
      ["Total cost", n(drive.cost), ""],
    ];
    if (!list.children.length) list.innerHTML = "<div><dt></dt><dd><span></span><small></small></dd></div>".repeat(rows.length);
    rows.forEach(([label, value, unit], i) => {
      const row = list.children[i];
      write(row.querySelector("dt")!, label);
      write(row.querySelector("span")!, value);
      write(row.querySelector("small")!, unit);
    });
    const phase = $("hud").querySelector<HTMLElement>(".phase")!;
    write(phase, followed.ghost > 0.5 ? "Ghost: another robot is too close" : drive.status);
    phase.dataset.floor = String(drive.costAt(drive.cell));
    const who = $("hud").querySelector<HTMLElement>(".who")!;
    write(who, comparing ? (this.loops[followed.mode]?.label ?? "Random") : "");
    who.style.setProperty("--c", followed.color);

    if (!comparing) return;
    const rate = ({ drive: d }: Bot) => (d.delivered ? Math.round(d.cost / d.delivered) : Infinity);
    const best = Math.min(...fleet.bots.map(rate));
    for (const [bot, row] of this.rows) {
      const [boxes, cost] = row.querySelectorAll("output");
      write(boxes, n(bot.drive.delivered));
      write(cost, bot.drive.delivered ? n(rate(bot)) : "–");
      cost.classList.toggle("best", fleet.bots.length > 1 && rate(bot) === best && best < Infinity);
    }
  }
}
