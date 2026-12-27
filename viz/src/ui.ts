// The interface over the 3D view: one panel per side, legend and playback bar.
import type { RunsData, SceneData, TourRun } from "./data";
import type { Mode } from "./cameras";
import { lastAt, type Sheet, type Stat, type Timeline } from "./timeline";

export interface Choice {
  run: string;
  variant: string; // trip of a search, or which recording of a run
}

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const PARTS: Record<number, string> = { 1: "Build the warehouse", 2: "Find a path", 3: "Plan the tour", 4: "Fill the shelf" };

const SWATCHES = {
  cost: [["Normal floor, cost 1", "#8b918a"], ["Slippery, cost 2", "#3f8fb3"], ["Crowded, cost 3", "#b8623f"]],
  search: [["Frontier", "#f2ecdd", "outline"], ["Explored", "#35e0a1"], ["Route", "#ffa51f"]],
  maze: [["On the stack", "#d9f26b"], ["Done", "#1c8f6c"]],
  tour: [["Tour", "#ffa51f"], ["Point served", "#35e0a1"]],
  csp: [],
  ac3: [],
} as Record<string, string[][]>;

export class Ui {
  active = true; // the arrows belong to this screen
  private panels: HTMLElement[] = [];

  constructor(
    private scene: SceneData,
    private data: RunsData,
    private on: {
      choose(side: number, choice: Choice): void;
      toggle(): void;
      step(direction: 1 | -1): void;
      scrub(t: number): void;
      speed(value: number): void;
      camera(mode: Mode): void;
      compare(): void;
    },
  ) {
    $("play").onclick = on.toggle;
    $("back").onclick = () => on.step(-1);
    $("next").onclick = () => on.step(1);
    $("compare").onclick = on.compare;
    const time = $<HTMLInputElement>("time");
    time.oninput = () => on.scrub(time.valueAsNumber);
    const speed = $<HTMLSelectElement>("speed");
    speed.onchange = () => on.speed(Number(speed.value));
    const cameras = [...$("cameras").querySelectorAll("button")];
    for (const b of cameras) b.onclick = () => on.camera(b.dataset.mode as Mode);
    addEventListener("keydown", (e) => {
      const tag = (e.target as HTMLElement).tagName;
      if (e.ctrlKey || e.metaKey || e.altKey || tag === "SELECT") return;
      if (e.key === " " && tag !== "BUTTON") on.toggle();
      else if (this.active && e.key === "ArrowLeft" && tag !== "INPUT") on.step(-1);
      else if (this.active && e.key === "ArrowRight" && tag !== "INPUT") on.step(1);
      else if (e.key >= "1" && e.key <= "3") on.camera((["orbit", "top", "cinematic"] as const)[Number(e.key) - 1]);
      else if (e.key.toLowerCase() === "c") on.compare();
      else return;
      e.preventDefault();
    });
    $("ui").hidden = false;
  }

  /** Rebuilds the panels, the legend and the ticks after a change of algorithm or layout. */
  layout(choices: Choice[], timelines: Timeline[], duration: number) {
    const focused = document.activeElement?.id;
    const host = $("sides");
    host.replaceChildren();
    host.classList.toggle("split", choices.length > 1);
    this.panels = choices.map((choice, side) => {
      const element = document.createElement("section");
      element.className = "side";
      element.setAttribute("aria-label", choices.length > 1 ? (side ? "Right side" : "Left side") : "Algorithm");
      const tl = timelines[side];
      const run = tl.run;
      element.innerHTML = `
        <div class="panel">
          <select id="run${side}" aria-label="Algorithm">${this.options(choice.run)}</select>
          ${variants(run).length ? `<div class="segments trips" role="group" aria-label="${run.family === "search" ? "Trip" : "Recording"}"></div>` : ""}
          ${run.family === "tour" ? pickers(run, tl.variant, side) : ""}
          <p class="phase"></p>
          <dl class="stats${run.family === "tour" ? " dense" : ""}"></dl>
          ${tl.frames.length > 1 ? chart("cost", "Tour cost") : ""}
          ${tl.frames.length > 1 && run.family === "tour" && run.series ? chart("value", run.series) : ""}
          ${tl.grid ? grid(tl) : ""}
          <p class="caption" aria-live="polite"></p>
          <p class="note"></p>
          ${tl.sheet ? `<button class="open" id="open${side}">${tl.sheet.button}</button>` : ""}
        </div>`;
      const select = element.querySelector("select")!;
      // The trip is kept from one search to the next; a setting of one method isn't carried to another.
      select.onchange = () => this.on.choose(side, { run: select.value, variant: /^T\d$/.test(choice.variant) ? choice.variant : "" });
      const playing = tl.variant ?? (run.family === "search" && !(choice.variant in run.trips) ? "T1" : choice.variant);
      for (const { key, label, title } of variants(run, this.scene)) {
        const button = document.createElement("button");
        button.id = `variant${side}${key}`;
        button.textContent = label;
        button.title = title;
        button.setAttribute("aria-pressed", String(key === playing));
        button.onclick = () => this.on.choose(side, { ...choice, variant: key });
        element.querySelector(".trips")!.append(button);
      }
      for (const picker of element.querySelectorAll<HTMLElement>(".picker button"))
        picker.onclick = () => {
          const keys = tl.variant!.split("|");
          keys[Number(picker.dataset.part)] = picker.dataset.key!;
          this.on.choose(side, { ...choice, variant: keys.join("|") });
        };
      element.querySelector(".note")!.textContent = this.note(tl);
      const open = element.querySelector<HTMLElement>(".open");
      if (open) open.onclick = () => show(tl.sheet!);
      for (const svg of element.querySelectorAll<SVGElement>(".curve"))
        svg.querySelector("path")!.setAttribute("d", curve(tl, svg.dataset.of as "cost" | "value", tl.frames.length));
      host.append(element);
      return element;
    });
    if (focused) document.getElementById(focused)?.focus();

    const families = new Set(timelines.map((tl) => tl.run.family));
    const shelves = [...families].every((f) => f === "csp" || f === "ac3");
    this.legend([...(shelves ? [] : ["cost"]), ...families]);
    $("ticks").replaceChildren(
      ...timelines.flatMap((tl) => tl.phases.slice(1)).map((phase) => {
        const tick = document.createElement("i");
        tick.style.left = `${(phase.at / duration) * 100}%`;
        return tick;
      }),
    );
    $<HTMLInputElement>("time").max = String(duration);
    $("compare").setAttribute("aria-pressed", String(choices.length > 1));
  }

  legend(names: string[]) {
    $("legend").replaceChildren(
      ...names.flatMap((name) => SWATCHES[name] ?? []).map(([label, color, kind]) => {
        const item = document.createElement("span");
        const swatch = document.createElement("i");
        swatch.style.setProperty("--c", color);
        if (kind) swatch.className = kind;
        item.append(swatch, label);
        return item;
      }),
    );
  }

  playing(on: boolean) {
    $("play").classList.toggle("on", on);
    $("play").setAttribute("aria-label", on ? "Pause" : "Play");
  }

  private options(selected: string) {
    const all = [
      ...this.data.runs.map((r) => ({ ...r, off: "" })),
      ...this.data.unavailable.map((r) => ({ ...r, off: r.status.startsWith("error") ? "error" : r.status })),
    ];
    return Object.entries(PARTS).map(([part, title]) => {
      const options = all.filter((r) => r.part === Number(part)).map((r) =>
        `<option value="${r.id}" ${r.off ? "disabled" : ""} ${r.id === selected ? "selected" : ""}>${r.label}${r.off ? ` (${r.off})` : ""}</option>`);
      return options.length ? `<optgroup label="${title}">${options.join("")}</optgroup>` : "";
    }).join("");
  }

  private note(tl: Timeline) {
    const { run } = tl;
    const notes: string[] = [];
    if (run.family === "tour" && run.provisional)
      notes.push("The robot follows the maze corridors until A* is written, so the route is valid but not the shortest.");
    if (this.scene.sources.costs !== "Entrepot" && run.family !== "maze" && run.family !== "csp")
      notes.push("Floor costs are example data until Entrepot.cout is written.");
    if (tl.trip && !tl.trip.path.length) notes.push("No path was found.");
    if (tl.seedsNote) notes.push(tl.seedsNote);
    return notes.join(" ");
  }

  /** Called every frame. */
  update(t: number, duration: number, playing: boolean, timelines: Timeline[]) {
    const time = $<HTMLInputElement>("time");
    time.value = String(t);
    time.style.setProperty("--done", `${(t / duration) * 100}%`);
    $("clock").textContent = `${t.toFixed(1)} / ${duration.toFixed(1)} s`;
    this.playing(playing);

    const stats = timelines.map((tl) => tl.stats(t));
    const comparable = timelines.length === 2 && timelines[0].run.family === timelines[1].run.family;
    timelines.forEach((tl, side) => {
      const panel = this.panels[side];
      const over = t >= tl.duration - 0.8;
      const phase = panel.querySelector(".phase")!;
      const current = tl.phases[Math.max(0, lastAt(tl.phases.map((p) => p.at), t))];
      write(phase, over ? "Finished" : t === 0 ? "Ready" : current.name);
      phase.classList.toggle("over", over);
      write(panel.querySelector(".caption")!, tl.caption?.(t) ?? "");
      tl.grid?.(t).forEach(({ places }, r) => {
        const cells = panel.querySelectorAll<HTMLElement>(`.places tbody tr:nth-child(${r + 1}) td`);
        places.forEach((state, i) => (cells[i].className = state));
      });

      const list = panel.querySelector(".stats")!;
      const rows = stats[side];
      while (list.children.length < rows.length) list.insertAdjacentHTML("beforeend", "<div><dt></dt><dd><span></span><small></small></dd></div>");
      while (list.children.length > rows.length) list.lastElementChild!.remove();
      rows.forEach((stat, i) => {
        const row = list.children[i];
        write(row.querySelector("dt")!, stat.label);
        write(row.querySelector("span")!, stat.value);
        write(row.querySelector("small")!, stat.of ?? "");
        row.classList.toggle("best", comparable && t >= duration - 0.8 && beats(stat, stats[1 - side]));
      });
      for (const svg of panel.querySelectorAll<SVGElement>(".curve"))
        svg.querySelector(".done")!.setAttribute("d", curve(tl, svg.dataset.of as "cost" | "value", lastAt(tl.frames.map((f) => f.at), t) + 1));
    });
  }

  camera(mode: Mode) {
    for (const b of $("cameras").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.mode === mode));
  }
}

function variants(run: Timeline["run"], scene?: SceneData) {
  if (run.family === "search")
    return Object.entries(run.trips).map(([key, trip]) => ({
      key,
      label: `${key}: ${trip.from} to ${trip.to}`,
      title: scene ? `${scene.points[trip.from].name} to ${scene.points[trip.to].name}` : "",
    }));
  if (run.family === "csp") return Object.entries(run.variants).map(([key, v]) => ({ key, label: v.label, title: "" }));
  return [];
}

function show(sheet: Sheet) {
  const dialog = document.getElementById("sheet") as HTMLDialogElement;
  dialog.querySelector("h2")!.textContent = sheet.title;
  const row = (tag: "th" | "td", cells: string[]) => {
    const tr = document.createElement("tr");
    for (const text of cells) tr.append(Object.assign(document.createElement(tag), { textContent: text }));
    return tr;
  };
  dialog.querySelector("thead")!.replaceChildren(row("th", sheet.head));
  dialog.querySelector("tbody")!.replaceChildren(...sheet.rows.map(({ cells, current, marked }) => {
    const tr = row("td", cells);
    if (current) tr.className = "current";
    marked?.forEach((on, i) => tr.children[i + 1].classList.toggle("marked", on));
    return tr;
  }));
  dialog.querySelector("p")!.textContent = sheet.note ?? "";
  dialog.showModal();
}

/** The empty grid of places; update() colours it. */
function grid(tl: Timeline) {
  const rows = tl.grid!(0);
  const head = rows[0].places.map((_, i) => `<th>${i + 1}</th>`).join("");
  const body = rows.map(({ pallet, places }) => `<tr><th>${pallet}</th>${places.map((_, i) => `<td>${i + 1}</td>`).join("")}</tr>`).join("");
  return `<table class="places" aria-label="Possible places of each pallet"><thead><tr><th></th>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

export function write(element: Element, text: string) {
  if (element.textContent !== text) element.textContent = text;
}

function beats(stat: Stat, others: Stat[]) {
  const other = others.find((o) => o.label === stat.label);
  return stat.final !== undefined && other?.final !== undefined && stat.final < other.final;
}

function chart(of: "cost" | "value", label: string) {
  return `<figure><figcaption>${label}</figcaption><svg class="curve" data-of="${of}" viewBox="0 0 100 40" preserveAspectRatio="none" role="img" aria-label="${label} at each try"><path/><path class="done"/></svg></figure>`;
}

/** One row of buttons per setting of a tour method. */
function pickers(run: TourRun, variant: string | undefined, side: number) {
  const keys = variant?.split("|") ?? [];
  return (run.pickers ?? []).map(({ label, options }, part) =>
    `<div class="segments picker" role="group" aria-label="${label}">${options.map(([key, text]) =>
      `<button id="pick${side}${part}${key}" data-part="${part}" data-key="${key}" aria-pressed="${keys[part] === key}">${text}</button>`).join("")}</div>`).join("");
}

function curve(tl: Timeline, of: "cost" | "value", count: number) {
  const costs = tl.frames.map((f) => f[of] ?? 0);
  const low = Math.min(...costs);
  const span = Math.max(...costs) - low || 1;
  return costs.slice(0, count).map((c, i) =>
    `${i ? "L" : "M"}${((i / (costs.length - 1)) * 100).toFixed(2)} ${(37 - ((c - low) / span) * 34).toFixed(2)}`).join("");
}
