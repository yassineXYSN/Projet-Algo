// Low-poly models built from primitives. Blender wasn't available, so there are no glTF files.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { REST } from "./drive";
import { C } from "./palette";
import { glowTexture } from "./textures";

export const RACK_H = 0.52;

/** Merges coloured parts into one geometry with vertex colours: one draw call per model. */
export function merge(parts: [THREE.BufferGeometry, number][]) {
  const color = new THREE.Color();
  return mergeGeometries(
    parts.map(([source, hex]) => {
      const g = source.index ? source.toNonIndexed() : source;
      g.deleteAttribute("uv");
      color.setHex(hex);
      const count = g.attributes.position.count;
      const colors = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) color.toArray(colors, i * 3);
      g.setAttribute("color", new THREE.BufferAttribute(colors, 3));
      return g;
    }),
  );
}

export const box = (w: number, h: number, d: number, x = 0, y = 0, z = 0) =>
  new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const round = (w: number, h: number, d: number, r: number, x: number, y: number, z: number) =>
  new RoundedBoxGeometry(w, h, d, 2, r).translate(x, y, z);
const tube = (r: number, h: number, x: number, y: number, z: number, sides = 16) =>
  new THREE.CylinderGeometry(r, r, h, sides).translate(x, y, z);

export const painted = () => new THREE.MeshLambertMaterial({ vertexColors: true });

export const glow = (hex: number, strength: number) =>
  new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(strength) });

/** One wall segment, along x, between two posts. */
export function rackGeometry() {
  const parts: [THREE.BufferGeometry, number][] = [];
  for (const y of [0.05, 0.3]) {
    parts.push([box(0.86, 0.015, 0.17, 0, y + 0.012, 0), C.deck]);
    for (const z of [-0.09, 0.09]) parts.push([box(0.86, 0.045, 0.016, 0, y, z), C.beam]);
  }
  return merge(parts);
}

export const postGeometry = () =>
  merge([
    [box(0.11, RACK_H, 0.11, 0, RACK_H / 2, 0), C.steel],
    [box(0.17, 0.03, 0.17, 0, 0.015, 0), C.dark],
  ]);

/**
 * Picking robot: a low electric tug with a lifting mast in front and a scanner on a pole.
 * Faces +z. Its origin is on the floor, at the centre it turns around. Nothing sticks out more than
 * 0.37 from there, so it can turn on the spot in a 1 x 1 cell without touching the racks.
 * One geometry and one material per part, so that a fleet can draw each part as a single batch.
 */
export function robotParts() {
  const pale = 0xe9e4d4;
  const metal = 0x6f7a75;
  const sides = [-0.118, 0.118];
  type Part = [THREE.BufferGeometry, number];
  const gloss = { roughness: 0.38, metalness: 0.1 };
  const lamp = (x: number) => new THREE.CylinderGeometry(0.02, 0.02, 0.01, 16).rotateX(Math.PI / 2).translate(x, 0.15, 0.107);
  const strip = [
    box(0.19, 0.016, 0.006, 0, 0.165, -0.226),
    box(0.005, 0.013, 0.21, -0.151, 0.165, -0.06),
    box(0.005, 0.013, 0.21, 0.151, 0.165, -0.06),
  ];
  return {
    body: new THREE.Mesh(merge([
      [round(0.33, 0.07, 0.38, 0.03, 0, 0.075, -0.05), C.dark], // bumper
      [round(0.24, 0.07, 0.17, 0.028, 0, 0.225, -0.125), pale], // battery
      [round(0.17, 0.012, 0.1, 0.005, 0, 0.262, -0.125), C.dark],
      ...[-1, 0, 1].map((k): Part => [box(0.13, 0.006, 0.012, 0, 0.27, -0.125 + k * 0.026), metal]),
      [tube(0.008, 0.19, 0.085, 0.33, -0.19), C.dark], // scanner pole
      ...sides.map((x): Part => [box(0.024, 0.37, 0.034, x, 0.225, 0.125), C.dark]), // mast
      ...sides.map((x): Part => [box(0.008, 0.34, 0.006, x, 0.225, 0.145), metal]),
      ...sides.map((x): Part => [tube(0.009, 0.3, x * 0.8, 0.24, 0.112), metal]), // lift cylinders
      [box(0.26, 0.022, 0.034, 0, 0.41, 0.125), C.dark],
      ...[-0.155, 0.155].flatMap((x) =>
        [-0.165, 0.065].flatMap((z): Part[] => [
          [new THREE.CylinderGeometry(0.058, 0.058, 0.04, 20).rotateZ(Math.PI / 2).translate(x, 0.058, z), 0x0c1211],
          [new THREE.CylinderGeometry(0.027, 0.027, 0.046, 12).rotateZ(Math.PI / 2).translate(x, 0.058, z), metal],
        ])),
    ]), new THREE.MeshStandardMaterial({ vertexColors: true, ...gloss })),
    // The painted parts: hull and hazard stripes on the bumper.
    hull: new THREE.Mesh(mergeGeometries([
      round(0.3, 0.12, 0.33, 0.04, 0, 0.155, -0.06),
      ...[-2, -1, 0, 1, 2].map((k) => new THREE.BoxGeometry(0.022, 0.05, 0.004).rotateZ(0.6).translate(k * 0.05, 0.075, -0.243)),
    ].map((g) => (g.index ? g.toNonIndexed() : g))), new THREE.MeshStandardMaterial({ color: C.robot, ...gloss })),
    lamps: new THREE.Mesh(mergeGeometries([lamp(-0.075), lamp(0.075)]), glow(0xfff1cf, 2.4)),
    strip: new THREE.Mesh(mergeGeometries(strip), glow(C.mint, 2)), // status: its colour says what the floor is like
    beacon: new THREE.Mesh(tube(0.017, 0.022, -0.085, 0.272, -0.19), glow(C.amber, 2)),
    scanner: new THREE.Mesh(merge([
      [tube(0.034, 0.03, 0, 0, 0, 24), C.dark],
      [tube(0.03, 0.012, 0, 0.02, 0, 24), pale],
      [box(0.02, 0.012, 0.004, 0, 0, 0.033), C.mint],
    ]), painted()),
    // A load on the forks sits on y = 0.
    forks: new THREE.Mesh(merge([
      ...[-0.066, 0.066].map((x): Part => [box(0.034, 0.014, 0.22, x, -0.007, 0.252), metal]),
      ...[0.012, 0.082].map((y): Part => [box(0.21, 0.02, 0.012, 0, y, 0.152), metal]),
      ...[-0.09, -0.03, 0.03, 0.09].map((x): Part => [box(0.012, 0.09, 0.01, x, 0.045, 0.152), metal]),
    ]), painted()),
    // Headlight pool: an additive decal costs nothing, a real spotlight per robot would.
    pool: new THREE.Mesh(
      new THREE.PlaneGeometry(1.1, 1.7).rotateX(-Math.PI / 2).translate(0, 0.022, 0.95),
      new THREE.MeshBasicMaterial({
        map: glowTexture(), color: 0xffe2a8, transparent: true, opacity: 0.42,
        blending: THREE.AdditiveBlending, depthWrite: false,
      })),
  };
}
/** Where the scanner turns. */
export const SCANNER = new THREE.Vector3(0.085, 0.435, -0.19);
export const blink = (t: number) => 0.4 + 1.1 * Math.max(0, Math.sin(t * 7)) ** 6;

const CARGO = 11;

/** The robot of a recorded run. The live ones are drawn by live.ts. */
export class Robot {
  readonly group = new THREE.Group();
  private parts = robotParts();
  private cargo: THREE.Mesh[] = [];

  constructor(boxes: THREE.Texture) {
    const { body, hull, forks, scanner } = this.parts;
    body.castShadow = hull.castShadow = forks.castShadow = true;
    scanner.position.copy(SCANNER);
    const crate = new THREE.MeshLambertMaterial({ map: boxes });
    for (let i = 0; i < CARGO; i++) {
      const material = crate.clone();
      material.color.setHex(C.kraft[i % C.kraft.length]);
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(0.094, 0.08, 0.094), material);
      mesh.position.set(((i % 4) % 2 ? 1 : -1) * 0.05, 0.04 + Math.floor(i / 4) * 0.082, 0.26 + ((i % 4) < 2 ? -0.05 : 0.05));
      mesh.castShadow = true;
      this.cargo.push(mesh);
      forks.add(mesh);
    }
    this.group.add(...Object.values(this.parts));
  }

  /** loads: crates on the forks. lift: 0 to 1, raised while loading. */
  pose(x: number, z: number, yaw: number, loads: number, lift: number, t: number) {
    this.group.position.set(x, 0, z);
    this.group.rotation.y = yaw;
    this.parts.forks.position.y = REST + lift * 0.16;
    this.cargo.forEach((mesh, i) => {
      mesh.visible = loads > i;
      mesh.scale.setScalar(Math.min(1, Math.max(0.001, loads - i)));
    });
    this.parts.scanner.rotation.y = t * 6;
    this.parts.beacon.material.color.setHex(C.amber).multiplyScalar(blink(t));
  }
}
