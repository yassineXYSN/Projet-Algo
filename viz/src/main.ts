import "@fontsource-variable/archivo/standard.css";
import "./style.css";
import * as THREE from "three";
import { BotCamera, Cameras, type Mode } from "./cameras";
import { load, type Run } from "./data";
import { Fleet, LANDING, RANDOM, type Bot } from "./fleet";
import { buildHall } from "./hall";
import { Hud, type Pane } from "./hud";
import { Live } from "./live";
import { Post } from "./post";
import { chapters } from "./story";
import { loops } from "./routes";
import { matrix, methods } from "./sheets";
import { FONT } from "./textures";
import { compile, still, type Timeline } from "./timeline";
import { Ui, type Choice } from "./ui";
import { View } from "./view";

const message = document.getElementById("message")!;
const INTRO = 5; // s to show the maze being carved before the robot arrives
const SIGNS = 9; // cells: signs further than that are hidden in the robot's view
const PAINT = ["#f7b51c", "#3fa7f5", "#f0506e", "#43c26b", "#b08cff", "#f2ecdd", "#ff8a3d", "#2ad1d1"]; // colours given to new robots

async function start() {
  const [data, runs] = await load();
  if (!runs.runs.length || runs.G !== data.G) throw new Error("runs.json"); // missing, or from another warehouse
  await Promise.all([document.fonts.load(`800 36px ${FONT}`), document.fonts.load(`650 34px ${FONT}`)]);

  const canvas = document.getElementById("stage") as HTMLCanvasElement;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  buildHall(scene, data, renderer);
  const cameras = new Cameras(data, document.querySelector<HTMLElement>("#free .surface")!);
  const botCamera = new BotCamera(data.cols - 0.1);

  const posts = [new Post(renderer), new Post(renderer)]; // one per view: their sizes can differ

  // One view per side. The second one is only built when it's first used.
  const sides: View[] = [];
  const side = (i: number) => {
    if (!sides[i]) scene.add((sides[i] = new View(data)).group);
    return sides[i];
  };

  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let choices: Choice[] = [{ run: runs.runs[0].id, variant: "T1" }];
  let timelines: Timeline[] = [];
  let duration = 1;
  let t = 0;
  let clock = 0;
  let speed = 1;
  let playing = !calm;
  // Picture quality, best first: pixels per CSS pixel and MSAA samples.
  const quality = [[Math.min(devicePixelRatio, 1.5), 4], [Math.min(devicePixelRatio, 1), 4], [1, 2], [0.85, 2], [0.7, 2]];
  let level = 0;

  // The live robots. The maze is shown first, then the first one is placed at the dock.
  const routes = loops(runs);
  const fleet = new Fleet(data, routes);
  let followed: Bot = fleet.add(RANDOM, PAINT[0]);
  followed.landed = -1; // hidden until the maze is ready
  let comparing = false;
  const live = new Live(data, fleet, routes);
  scene.add(live.group);
  let screen: "live" | "replay" = "live";
  const maze = runs.runs.find((r) => r.family === "maze");
  let intro = maze && !calm ? compile(data, maze) : null;
  let panes: Pane[] = [];

  // "Full day": one chapter at a time, stopped at its end until "Next step".
  const day = chapters(data, runs);
  let chapter = -1; // -1: not playing the day
  let limit: [number, number] = [0, 0];
  const card = document.getElementById("story")!;
  const leave = () => {
    chapter = -1;
    card.hidden = true;
  };
  const tell = (i: number) => {
    if (i < 0 || i >= day.length) return;
    if (screen !== "replay") show("replay");
    const next = day[i];
    chapter = i;
    choices = [{ run: next.run, variant: next.variant }];
    refresh();
    resize();
    rewind();
    limit = next.window(timelines[0]);
    t = limit[0];
    card.hidden = false;
    card.querySelector(".count")!.textContent = `Step ${i + 1} of ${day.length}`;
    card.querySelector("h2")!.textContent = next.title;
    card.querySelector(".text")!.textContent = next.caption;
    (document.getElementById("story-back") as HTMLButtonElement).disabled = i === 0;
    (document.getElementById("story-next") as HTMLButtonElement).disabled = i === day.length - 1;
    setCamera(cameras.mode, true);
  };
  document.getElementById("fullday")!.onclick = () => tell(0);
  document.getElementById("story-back")!.onclick = () => tell(chapter - 1);
  document.getElementById("story-next")!.onclick = () => tell(chapter + 1);
  document.getElementById("story-exit")!.onclick = leave;
  addEventListener("keydown", (e) => {
    if (chapter < 0 || e.ctrlKey || e.metaKey || e.altKey) return;
    const key = e.key.toLowerCase();
    if (key === "pagedown" || key === "n") tell(chapter + 1);
    else if (key === "pageup" || key === "p") tell(chapter - 1);
    else return;
    e.preventDefault();
  });

  const resize = () => {
    const [ratio, samples] = quality[level];
    renderer.setPixelRatio(ratio);
    renderer.setSize(innerWidth, innerHeight, false);
    const w = innerWidth / choices.length;
    panes = screen === "live" ? hud.panes(!!intro) : choices.map((_, i) => ({ name: "free", x: i * w, y: 0, w, h: innerHeight }));
    posts.forEach((post, i) => post.setSize(Math.floor((panes[i]?.w ?? 1) * ratio), Math.floor((panes[i]?.h ?? 1) * ratio), samples));
    for (const pane of panes) {
      if (pane.name === "bot") botCamera.camera.aspect = pane.w / pane.h;
      else cameras.resize(pane.w, pane.h, screen === "replay" ? (choices.length > 1 ? "split" : "panel") : !comparing ? "bare" : pane.w < 900 ? "fleet" : "list");
    }
  };

  /** Shows a change in the list of robots or in what they do. */
  const update = () => {
    side(0).live = intro ? null : followed.drive;
    hud.refresh(fleet, followed, comparing, !!intro);
  };

  const follow = (bot: Bot) => {
    followed = bot;
    botCamera.cut();
    update();
  };

  /** A new robot takes the first algorithm that isn't on the board yet, and the next colour. */
  const add = () => {
    const free = Object.keys(routes).find((id) => !fleet.bots.some((bot) => bot.mode === id));
    const color = PAINT.find((c) => !fleet.bots.some((bot) => bot.color === c)) ?? PAINT[fleet.bots.length % PAINT.length];
    return fleet.add(free ?? RANDOM, color);
  };

  /** Everyone starts again from the dock. */
  const restart = () => {
    const arriving = !!intro;
    intro = null;
    fleet.restart();
    if (arriving) side(0).setRun(still(data));
    playing = !calm;
    follow(followed);
    if (arriving) {
      resize();
      if (cameras.mode !== "cinematic") setCamera(cameras.mode);
    }
  };

  const show = (next: typeof screen) => {
    leave();
    screen = next;
    const isLive = next === "live";
    const root = document.getElementById("ui")!;
    root.dataset.screen = next;
    for (const b of document.querySelectorAll<HTMLElement>("#screens button[data-screen]")) b.setAttribute("aria-pressed", String(b.dataset.screen === next));
    hud.active = isLive;
    ui.active = !isLive;
    live.group.visible = isLive;
    cameras.shelf = false;
    if (isLive) {
      ui.legend(["cost"]);
      side(0).setRun(intro ?? still(data));
      follow(followed); // back from the other screen, the robots carry on where they were
    } else {
      intro = null;
      update(); // left during the intro: its restrictions on the controls end here
      const free = document.getElementById("free")!;
      free.hidden = false;
      free.classList.remove("inset");
      Object.assign(free.style, { left: "0", top: "0", width: "100%", height: "100%" });
      for (const view of sides) view.live = null;
      refresh();
      rewind();
    }
    for (const view of sides) view.robot.group.visible = !isLive;
    resize();
    setCamera(cameras.mode, true);
  };

  const refresh = () => {
    timelines = choices.map((c) => compile(data, runs.runs.find((r) => r.id === c.run)!, c.variant));
    duration = Math.max(...timelines.map((tl) => tl.duration));
    for (const tl of timelines) {
      if (tl.run.family === "search") tl.sheet = methods(runs, tl.run.id);
      if (tl.run.family === "tour" && !tl.run.instance && runs.matrix) tl.sheet = matrix(runs.matrix);
    }
    timelines.forEach((tl, i) => side(i).setRun(tl));
    ui.layout(choices, timelines, duration);
    const shelf = timelines.every((tl) => tl.shelf);
    if (shelf !== cameras.shelf) {
      cameras.shelf = shelf;
      cameras.setMode(cameras.mode);
    }
  };

  const rewind = () => {
    t = 0;
    playing = !calm;
  };

  const setCamera = (next: Mode, instant = false) => {
    cameras.setMode(next, instant);
    ui.camera(next);
  };

  const ui = new Ui(data, runs, {
    choose(i, choice) {
      leave();
      const trip = /^T\d$/.test(choice.variant); // both sides race on the same trip
      choices = choices.map((c, j) => (j === i ? choice : trip ? { ...c, variant: choice.variant } : c));
      refresh();
      rewind();
    },
    toggle() {
      if (screen === "replay" && !playing && t >= (chapter < 0 ? duration : limit[1])) t = chapter < 0 ? 0 : limit[0];
      playing = !playing;
    },
    step(direction) {
      playing = false;
      const marks = timelines.flatMap((tl) => tl.marks);
      t = direction > 0
        ? Math.min(duration, ...marks.filter((m) => m > t + 1e-3))
        : Math.max(0, ...marks.filter((m) => m < t - 1e-3));
    },
    scrub(value) {
      playing = false;
      t = value;
    },
    speed: (value) => (speed = value),
    camera: (mode) => setCamera(mode),
    compare() {
      if (screen === "live") {
        if (intro) return;
        comparing = !comparing;
        if (comparing) add();
        else fleet.bots.filter((bot) => bot !== followed).forEach((bot) => fleet.remove(bot));
        update();
        resize();
        return setCamera(cameras.mode);
      }
      leave();
      if (choices.length > 1) choices = [choices[0]];
      else {
        // Pick a partner of the same kind: BFS with A* when both exist, else the next one in the list.
        const current = runs.runs.find((r) => r.id === choices[0].run)!;
        const size = (r: Run) => (r.family === "tour" ? r.instance : undefined); // 30-point tours only race each other
        const peers = runs.runs.filter((r) => r.family === current.family && r.id !== current.id && size(r) === size(current));
        const other = peers.find((r) => ["a_star", "held_karp", "best30"].includes(r.id)) ?? peers[0] ?? runs.runs.find((r) => r.id !== current.id) ?? current;
        choices = [choices[0], { run: other.id, variant: choices[0].variant }];
      }
      refresh();
      resize();
      rewind();
      setCamera(cameras.mode, true);
    },
  });

  const hud = new Hud(routes, runs, {
    mode(bot, mode) {
      fleet.assign(bot ?? followed, mode);
      if (!bot || bot === followed) follow(followed);
      else update();
    },
    follow,
    remove(bot) {
      fleet.remove(bot);
      if (bot === followed) follow(fleet.bots[0]);
      else update();
    },
    add() {
      add();
      update();
    },
    view(next) {
      botCamera.mode = next;
      hud.view(next);
    },
    restart,
    skip: restart,
    layout() {
      resize();
      if (cameras.mode !== "cinematic") setCamera(cameras.mode, true);
    },
  });
  for (const b of document.querySelectorAll<HTMLElement>("#screens button[data-screen]"))
    b.onclick = () => b.dataset.screen !== screen && show(b.dataset.screen as typeof screen);

  // Lower the quality if the machine can't hold 60 fps. It never goes back up, to avoid flicker.
  let frames = 0;
  let spent = 0;
  const adapt = (dt: number) => {
    if (dt > 0.2) return; // the tab was hidden
    spent += dt;
    if (++frames < 90) return;
    if (spent / frames > 0.0175 && level < quality.length - 1) {
      level++;
      resize();
    }
    frames = spent = 0;
  };

  show("live");
  if (!intro) fleet.restart(), follow(followed);
  addEventListener("resize", () => {
    resize();
    if (cameras.mode !== "cinematic") cameras.setMode(cameras.mode, true);
  });
  message.textContent = "";

  // Handle for measuring from the console in development; stripped from the build.
  if (import.meta.env.DEV) Object.assign(window, { viz: { THREE, quality: () => quality[level], renderer, scene, sides, cameras, botCamera, live, fleet, panes: () => panes, seek: (v: number) => ((playing = false), (t = v)) } });

  let before = performance.now();
  renderer.setAnimationLoop((now) => {
    const dt = Math.min(0.1, (now - before) / 1000);
    adapt((now - before) / 1000);
    before = now;
    clock += dt;
    const pulse = calm ? 0 : clock;

    let views: View[];
    let shots: THREE.Camera[];
    if (screen === "live") {
      const view = side(0);
      const step = playing ? dt * speed : 0;
      if (intro) {
        if (playing) t += (dt * intro.duration) / INTRO;
        view.seek(t, pulse);
        if (t >= intro.duration) restart();
      } else {
        if (playing) fleet.update(step);
        else for (const bot of fleet.bots) if (bot.landed < LANDING) bot.landed += calm ? LANDING : dt; // added while paused
        view.seek(0, pulse);
        hud.update(fleet, followed, comparing);
      }
      botCamera.update(step, dt, followed.drive);
      const [free] = cameras.update(dt, [view], t, clock);
      views = panes.map(() => view);
      shots = panes.map((pane) => (pane.name === "bot" ? botCamera.camera : free));
      ui.playing(playing);
    } else {
      if (playing) {
        const end = chapter < 0 ? duration : limit[1];
        t = Math.min(end, t + dt * speed);
        if (t >= end) playing = false;
      }
      views = choices.map((_, i) => side(i));
      views.forEach((view) => view.seek(t, pulse));
      shots = cameras.update(dt, views, t, clock);
      ui.update(t, duration, playing, timelines);
    }

    // Both live views show the same moment, so the second one reuses the shadows of the first.
    renderer.shadowMap.autoUpdate = screen === "replay";
    renderer.shadowMap.needsUpdate = true;
    renderer.setScissorTest(panes.length > 1);
    panes.forEach(({ name, x, y, w, h }, i) => {
      for (const other of sides) other.group.visible = other === views[i];
      renderer.setViewport(x, innerHeight - y - h, w, h);
      renderer.setScissor(x, innerHeight - y - h, w, h);
      views[i].face(shots[i], name === "bot" ? SIGNS : Infinity);
      if (screen === "live") live.show(shots[i], followed, pulse, name === "free" ? 15 * quality[level][0] : 0, i > 0);
      posts[i].render(scene, shots[i]);
    });
  });
}

start().catch((error: Error) => {
  console.error(error);
  message.innerHTML = /\.json$/.test(error.message)
    ? `The warehouse data is missing or out of date. Run <code>python tools/export_runs.py</code> from the project folder, then reload this page.`
    : /webgl/i.test(error.message)
      ? `The 3D view needs WebGL 2. Try a recent Chrome, Edge or Firefox with hardware acceleration turned on.`
      : `The visualizer couldn't start. The browser console (F12) has the details.`;
});
