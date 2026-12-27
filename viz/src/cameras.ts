// Cameras: orbit (mouse), top-down (mouse, no tilt) and cinematic (automatic) look at the whole warehouse;
// BotCamera rides with the live robot.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { SceneData } from "./data";
import type { View } from "./view";

export type Mode = "orbit" | "top" | "cinematic";
/** What covers the picture: a panel on the left, a panel on top of each half, the list of robots on top
 * or on the left, or only the bar at the bottom. */
export type Frame = "panel" | "split" | "fleet" | "list" | "bare";
const SHOT = 7; // s before the cinematic camera changes angle
const MOVE = 0.9; // s to glide from one mode to the next

export class Cameras {
  readonly main = new THREE.PerspectiveCamera(32, 1, 0.1, 220);
  mode: Mode = "orbit";
  shelf = false; // frame the shelf of Part 4 instead of the warehouse
  private frame: Frame = "panel";
  private controls: OrbitControls;
  private center: THREE.Vector3;
  private glide: { k: number; from: THREE.Vector3; to: THREE.Vector3; look: THREE.Vector3; goal: THREE.Vector3 } | null = null;
  private film: { camera: THREE.PerspectiveCamera; look: THREE.Vector3; shot: number }[];

  constructor(private data: SceneData, dom: HTMLElement) {
    this.center = new THREE.Vector3(data.cols / 2, 0, data.rows / 2);
    this.controls = new OrbitControls(this.main, dom);
    this.controls.enableDamping = true;
    this.controls.minDistance = 4;
    this.controls.maxDistance = 130;
    this.film = [0, 1].map(() => ({ camera: this.main.clone(), look: this.center.clone(), shot: -1 }));
  }

  /** Closest spot from which the whole warehouse and its dock fit between the panel and the bar. */
  private home(mode: Mode) {
    const { cols, rows } = this.data;
    const beside = mode === "top" && this.frame === "panel" && this.main.aspect > 1.4; // keep the west side clear of the panel
    const look = this.center.clone().setX(cols / 2 + (this.shelf ? 0 : beside ? -2.6 : 0.8));
    const direction = mode === "top" ? new THREE.Vector3(0, 1, 0.0001) : new THREE.Vector3(-0.2, this.frame === "split" || this.main.aspect < 1.2 ? 1.1 : 0.84, 0.72);
    direction.normalize();
    const [xs, zs, ys] = this.shelf
      ? [[cols / 2 - 10, cols / 2 + 10], [rows / 2 - 2.5, rows / 2 + 3.5], [0, 3.4]]
      : [[0, cols + 3], [0, rows], [0, 1.4]];
    const corners = xs.flatMap((x) => zs.flatMap((z) => ys.map((y) => new THREE.Vector3(x, y, z))));
    const camera = this.main.clone();
    const at = new THREE.Vector3();
    for (let distance = 12; distance < 130; distance += 0.5) {
      at.copy(look).addScaledVector(direction, distance);
      camera.position.copy(at);
      camera.lookAt(look);
      camera.updateMatrixWorld();
      if (corners.every((corner) => {
        const p = corner.clone().project(camera);
        return p.x > (this.frame === "list" || (this.shelf && this.frame === "panel") ? -0.4 : beside ? -0.56 : -0.97) && p.x < 0.97 && p.y < { panel: 0.93, split: 0.5, fleet: 0.24, list: 0.84, bare: 0.84 }[this.frame] && p.y > -0.7;
      })) break;
    }
    return { look, at };
  }

  setMode(mode: Mode, instant = false) {
    const { look, at } = this.home(mode);
    this.controls.minPolarAngle = 0;
    this.controls.maxPolarAngle = mode === "top" ? 0.0001 : 1.45;
    this.controls.enableRotate = mode !== "top";
    if (mode !== "cinematic") {
      if (this.mode === "cinematic") {
        this.main.position.copy(this.film[0].camera.position);
        this.controls.target.copy(this.film[0].look);
      }
      this.glide = { k: instant ? 1 : 0, from: this.main.position.clone(), to: at, look: this.controls.target.clone(), goal: look };
    }
    for (const f of this.film) f.shot = -1;
    this.mode = mode;
  }

  /** w, h: size of one side in pixels. The picture shifts to leave room for the panel and the bar. */
  resize(w: number, h: number, frame: Frame) {
    this.frame = frame;
    for (const camera of [this.main, ...this.film.map((f) => f.camera)]) {
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    this.main.setViewOffset(w, h, w < 1000 ? 0 : -w * { panel: 0.055, list: 0.14, split: 0, fleet: 0, bare: 0 }[frame], h * { panel: 0.05, split: -0.05, fleet: -0.12, list: 0.05, bare: 0.05 }[frame], w, h);
  }

  /** Camera to use for one side this frame. */
  update(dt: number, views: View[], t: number, clock: number): THREE.Camera[] {
    if (this.mode === "cinematic") return views.map((view, i) => this.shoot(this.film[i], view, t, clock, dt));
    if (this.glide) {
      const g = this.glide;
      g.k = Math.min(1, g.k + dt / MOVE);
      const e = 1 - (1 - g.k) ** 4;
      this.main.position.lerpVectors(g.from, g.to, e);
      this.controls.target.lerpVectors(g.look, g.goal, e);
      this.main.lookAt(this.controls.target);
      this.controls.enabled = g.k === 1;
      if (g.k === 1) this.glide = null;
    }
    if (!this.glide) this.controls.update(dt);
    return views.map(() => this.main);
  }

  private shoot(film: (typeof this.film)[0], view: View, t: number, clock: number, dt: number) {
    const focus = view.focus(t, new THREE.Vector3());
    const track = view.timeline.track;
    const chasing = !!view.live || (!!track && t >= track.t[0] && view.timeline.run.family !== "csp");
    const shot = chasing ? 1 + (Math.floor(clock / SHOT) % 3) : 0;
    const want = new THREE.Vector3();
    const look = focus.clone();
    if (shot === 0) {
      const a = clock * 0.09 + 0.6;
      const wide = view.timeline.run.family === "csp" ? 21 : 15;
      const reach = wide * Math.max(1, 1.25 / this.main.aspect);
      look.lerp(this.center, 0.45);
      want.set(Math.sin(a) * reach * 0.8, reach * 0.62, Math.cos(a) * reach * 0.8).add(look);
    } else {
      const { yaw } = view.robotAt(t);
      const ahead = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw));
      if (shot === 1) {
        want.copy(focus).addScaledVector(ahead, -3.4).setY(2.6);
        look.addScaledVector(ahead, 0.35).setY(0.1);
      } else if (shot === 2) {
        const a = clock * 0.22;
        want.set(Math.sin(a) * 4.6, 5.4, Math.cos(a) * 4.6).add(focus);
      } else {
        want.copy(focus).add(new THREE.Vector3(-2.6, 3, 5.2));
      }
    }
    const cut = shot !== film.shot && (film.shot < 0 || shot !== 0);
    film.shot = shot;
    // Exponential smoothing; a new angle is a clean cut.
    const k = cut ? 1 : 1 - Math.exp(-dt * (shot === 1 ? 2.6 : 3.4));
    film.camera.position.lerp(want, k);
    film.look.lerp(look, cut ? 1 : 1 - Math.exp(-dt * 5));
    film.camera.lookAt(film.look);
    return film.camera;
  }
}

export type BotMode = "chase" | "driver";

/** Follows a heading like a critically damped spring: no overshoot, and no jolt when a turn starts or ends. */
class Heading {
  value = NaN;
  private rate = 0;
  constructor(private stiffness: number) {}
  follow(target: number, dt: number) {
    if (Number.isNaN(this.value)) this.value = target;
    const away = this.value - target;
    const push = (this.rate + this.stiffness * away) * dt;
    const fade = Math.exp(-this.stiffness * dt);
    this.rate = (this.rate - this.stiffness * push) * fade;
    this.value = target + (away + push) * fade;
  }
  reset() {
    this.value = NaN;
    this.rate = 0;
  }
}

/** Chase: behind and above the robot. Driver: from its mast. The position hangs from the smoothed heading, never lags behind. */
export class BotCamera {
  readonly camera = new THREE.PerspectiveCamera(56, 1, 0.03, 160);
  mode: BotMode = "chase";
  private behind = new Heading(4.2);
  private inside = new Heading(9);
  private mix = 0; // 0 chase, 1 driver

  /** wall: x of the dock door. */
  constructor(private wall: number) {}

  /** After the robot was moved by hand: no swing from the old place. */
  cut() {
    this.behind.reset();
    this.inside.reset();
  }

  /** dt: simulated time, so the view doesn't lag at 8x. real: for the switch between the two modes. */
  update(dt: number, real: number, { x, z, yaw }: { x: number; z: number; yaw: number }) {
    this.behind.follow(yaw, dt);
    this.inside.follow(yaw, dt);
    this.mix = THREE.MathUtils.clamp(this.mix + (this.mode === "driver" ? real : -real) / 0.55, 0, 1);
    const k = this.mix * this.mix * (3 - 2 * this.mix);
    const at = (heading: number, ahead: number, y: number) => new THREE.Vector3(x + Math.sin(heading) * ahead, y, z + Math.cos(heading) * ahead);
    const [far, near] = [this.behind.value, this.inside.value];
    const chase = at(far, -1.5, 1.22);
    // Backed against the dock: stay inside its frame and look from higher up. A soft stop, a hard one would jolt.
    const blocked = 0.25 * Math.log1p(Math.exp((chase.x - this.wall) / 0.25));
    chase.x -= blocked;
    chase.y += blocked * 0.5;
    this.camera.position.copy(chase).lerp(at(near, 0.07, 0.5), k);
    this.camera.lookAt(at(far, 0.75 - blocked * 0.55, 0.1).lerp(at(near, 2, 0.2), k));
    this.camera.fov = 56 + 14 * k;
    this.camera.updateProjectionMatrix();
  }
}
