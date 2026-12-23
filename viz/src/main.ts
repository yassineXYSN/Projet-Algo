import "@fontsource-variable/archivo/standard.css";
import "./style.css";
import * as THREE from "three";
import { Cameras, type Mode } from "./cameras";
import { load } from "./data";
import { buildHall } from "./hall";
import { Post } from "./post";
import { FONT } from "./textures";
import { compile, type Timeline } from "./timeline";
import { Ui, type Choice } from "./ui";
import { View } from "./view";

const message = document.getElementById("message")!;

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
  const cameras = new Cameras(data, canvas);

  const post = new Post(renderer);

  // One view per side. The second one is only built when it's first used.
  const sides: View[] = [];
  const side = (i: number) => {
    if (!sides[i]) scene.add((sides[i] = new View(data)).group);
    return sides[i];
  };

  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let choices: Choice[] = [{ run: runs.runs[0].id, trip: "T1" }];
  let timelines: Timeline[] = [];
  let duration = 1;
  let t = 0;
  let clock = 0;
  let speed = 1;
  let playing = !calm;
  // Picture quality, best first: pixels per CSS pixel and MSAA samples.
  const quality = [[Math.min(devicePixelRatio, 1.5), 4], [Math.min(devicePixelRatio, 1), 4], [1, 2], [0.85, 2], [0.7, 2]];
  let level = 0;

  const resize = () => {
    const w = innerWidth / choices.length;
    const [ratio, samples] = quality[level];
    renderer.setPixelRatio(ratio);
    renderer.setSize(innerWidth, innerHeight, false);
    post.setSize(Math.floor(w * ratio), Math.floor(innerHeight * ratio), samples);
    cameras.resize(w, innerHeight, choices.length > 1);
  };

  const refresh = () => {
    timelines = choices.map((c) => compile(data, runs.runs.find((r) => r.id === c.run)!, c.trip));
    duration = Math.max(...timelines.map((tl) => tl.duration));
    timelines.forEach((tl, i) => side(i).setRun(tl));
    ui.layout(choices, timelines, duration);
    const shelf = timelines.every((tl) => tl.run.family === "csp");
    if (shelf !== cameras.shelf) {
      cameras.shelf = shelf;
      cameras.setMode(cameras.mode);
    }
  };

  const restart = () => {
    t = 0;
    playing = !calm;
  };

  const setCamera = (mode: Mode, instant = false) => {
    cameras.setMode(mode, instant);
    ui.camera(mode);
  };

  const ui = new Ui(data, runs, {
    choose(i, choice) {
      choices = choices.map((c, j) => (j === i ? choice : { ...c, trip: choice.trip })); // both sides race on the same trip
      refresh();
      restart();
    },
    toggle() {
      if (!playing && t >= duration) t = 0;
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
      if (choices.length > 1) choices = [choices[0]];
      else {
        // Pick a partner of the same kind: BFS with A* when both exist, else the next one in the list.
        const current = runs.runs.find((r) => r.id === choices[0].run)!;
        const peers = runs.runs.filter((r) => r.family === current.family && r.id !== current.id);
        const other = peers.find((r) => r.id === "a_star" || r.id === "held_karp") ?? peers[0] ?? runs.runs.find((r) => r.id !== current.id) ?? current;
        choices = [choices[0], { run: other.id, trip: choices[0].trip }];
      }
      refresh();
      resize();
      restart();
      setCamera(cameras.mode, true);
    },
  });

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

  refresh();
  resize();
  setCamera("orbit", true);
  addEventListener("resize", () => {
    resize();
    if (cameras.mode !== "cinematic") cameras.setMode(cameras.mode, true);
  });
  message.textContent = "";

  // Handle for measuring from the console in development; stripped from the build.
  if (import.meta.env.DEV) Object.assign(window, { viz: { THREE, quality: () => quality[level], renderer, scene, sides, cameras, post, seek: (v: number) => ((playing = false), (t = v)) } });

  let before = performance.now();
  renderer.setAnimationLoop((now) => {
    const dt = Math.min(0.1, (now - before) / 1000);
    adapt((now - before) / 1000);
    before = now;
    clock += dt;
    if (playing) {
      t = Math.min(duration, t + dt * speed);
      if (t >= duration) playing = false;
    }

    const views = choices.map((_, i) => side(i));
    views.forEach((view) => view.seek(t, calm ? 0 : clock));
    const shots = cameras.update(dt, views, t, clock);
    const w = innerWidth / views.length;
    renderer.setScissorTest(views.length > 1);
    views.forEach((view, i) => {
      for (const other of sides) other.group.visible = other === view;
      renderer.setViewport(i * w, 0, w, innerHeight);
      renderer.setScissor(i * w, 0, w, innerHeight);
      view.face(shots[i]);
      post.render(scene, shots[i]);
    });
    ui.update(t, duration, playing, timelines);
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
