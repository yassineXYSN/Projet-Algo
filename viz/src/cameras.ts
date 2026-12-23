// Three ways to look at the warehouse: orbit (mouse), top-down (mouse, no tilt), cinematic (automatic).
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { SceneData } from "./data";
import type { View } from "./view";

export type Mode = "orbit" | "top" | "cinematic";
const SHOT = 7; // s before the cinematic camera changes angle
const MOVE = 0.9; // s to glide from one mode to the next

export class Cameras {
  readonly main = new THREE.PerspectiveCamera(32, 1, 0.1, 220);
  mode: Mode = "orbit";
  shelf = false; // frame the shelf of Part 4 instead of the warehouse
  private split = false;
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
    const beside = mode === "top" && !this.split && this.main.aspect > 1.4; // keep the west side clear of the panel
    const look = this.center.clone().setX(cols / 2 + (this.shelf ? 0 : beside ? -2.6 : 0.8));
    const direction = mode === "top" ? new THREE.Vector3(0, 1, 0.0001) : new THREE.Vector3(-0.2, this.split ? 1.1 : 0.84, 0.72);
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
        return p.x > (beside ? -0.56 : -0.97) && p.x < 0.97 && p.y < (this.split ? 0.5 : 0.93) && p.y > -0.7;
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
  resize(w: number, h: number, split: boolean) {
    this.split = split;
    for (const camera of [this.main, ...this.film.map((f) => f.camera)]) {
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    this.main.setViewOffset(w, h, split || w < 1000 ? 0 : -w * 0.055, h * (split ? -0.05 : 0.05), w, h);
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
    const chasing = !!track && t >= track.t[0] && view.timeline.run.family !== "csp";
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
