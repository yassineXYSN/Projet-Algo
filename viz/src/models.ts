// Low-poly models built from primitives. Blender wasn't available, so there are no glTF files.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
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

const CARGO = 11;

/** Forklift robot. Faces +z. Its origin is on the floor, between the wheels. */
export class Robot {
  readonly group = new THREE.Group();
  private forks = new THREE.Group();
  private cargo: THREE.Mesh[] = [];
  private beacon: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;

  constructor(boxes: THREE.Texture) {
    const body = new THREE.Mesh(
      merge([
        [round(0.32, 0.13, 0.34, 0.035, 0, 0.125, -0.05), C.robot],
        [round(0.28, 0.1, 0.14, 0.03, 0, 0.225, -0.14), C.robot],
        [round(0.33, 0.05, 0.36, 0.015, 0, 0.065, -0.05), C.dark],
        [box(0.2, 0.012, 0.1, 0, 0.28, -0.14), C.dark],
        [box(0.025, 0.46, 0.03, -0.105, 0.27, 0.135), C.dark],
        [box(0.025, 0.46, 0.03, 0.105, 0.27, 0.135), C.dark],
        [box(0.235, 0.025, 0.03, 0, 0.49, 0.135), C.dark],
        [tube(0.045, 0.05, 0, 0.3, -0.14), C.dark],
        ...[-0.16, 0.16].flatMap((x) =>
          [-0.15, 0.07].map((z): [THREE.BufferGeometry, number] => [
            new THREE.CylinderGeometry(0.055, 0.055, 0.045, 14).rotateZ(Math.PI / 2).translate(x, 0.055, z),
            0x0c1211,
          ])),
      ]),
      new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.38, metalness: 0.1 }),
    );
    body.castShadow = true;

    const lights = new THREE.Mesh(
      mergeGeometries([
        box(0.045, 0.022, 0.01, -0.1, 0.14, 0.124),
        box(0.045, 0.022, 0.01, 0.1, 0.14, 0.124),
        box(0.006, 0.016, 0.26, -0.163, 0.13, -0.05),
        box(0.006, 0.016, 0.26, 0.163, 0.13, -0.05),
      ]),
      glow(0xfff1cf, 2.4),
    );
    this.beacon = new THREE.Mesh(tube(0.028, 0.035, 0, 0.34, -0.14), glow(C.beam, 2));

    const forks = new THREE.Mesh(
      merge([
        [box(0.035, 0.014, 0.26, -0.065, 0.03, 0.28), 0x6f7a75],
        [box(0.035, 0.014, 0.26, 0.065, 0.03, 0.28), 0x6f7a75],
        [box(0.2, 0.11, 0.014, 0, 0.08, 0.158), 0x6f7a75],
        [box(0.24, 0.016, 0.24, 0, 0.048, 0.29), 0x9b6b3d],
      ]),
      painted(),
    );
    forks.castShadow = true;
    this.forks.add(forks);
    const crate = new THREE.MeshLambertMaterial({ map: boxes });
    for (let i = 0; i < CARGO; i++) {
      const material = crate.clone();
      material.color.setHex(C.kraft[i % C.kraft.length]);
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.08, 0.1), material);
      mesh.position.set(((i % 4) % 2 ? 1 : -1) * 0.055, 0.097 + Math.floor(i / 4) * 0.082, 0.29 + ((i % 4) < 2 ? -0.055 : 0.055));
      mesh.castShadow = true;
      this.cargo.push(mesh);
      this.forks.add(mesh);
    }

    // Headlight pool: an additive decal costs nothing, a real spotlight per robot would.
    const pool = new THREE.Mesh(
      new THREE.PlaneGeometry(1.1, 1.7).rotateX(-Math.PI / 2).translate(0, 0.022, 0.95),
      new THREE.MeshBasicMaterial({
        map: glowTexture(), color: 0xffe2a8, transparent: true, opacity: 0.42,
        blending: THREE.AdditiveBlending, depthWrite: false,
      }),
    );
    this.group.add(body, lights, this.beacon, this.forks, pool);
  }

  /** loads: crates on the forks. lift: 0 to 1, raised while loading. */
  pose(x: number, z: number, yaw: number, loads: number, lift: number, t: number) {
    this.group.position.set(x, 0, z);
    this.group.rotation.y = yaw;
    this.forks.position.y = 0.02 + lift * 0.16;
    this.cargo.forEach((mesh, i) => mesh.scale.setScalar(Math.max(0.0001, Math.min(1, loads - i))));
    this.beacon.material.color.setHex(C.amber).multiplyScalar(0.5 + 1.6 * Math.max(0, Math.sin(t * 7)) ** 6);
  }
}
