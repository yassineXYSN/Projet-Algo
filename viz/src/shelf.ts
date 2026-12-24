// Part 4: the numbered shelf. Crates wait in front, fly to their slot when the solver assigns
// them and come back when it backtracks.
import * as THREE from "three";
import type { CspRun } from "./data";
import { box, merge, painted } from "./models";
import { C } from "./palette";
import type { Timeline } from "./timeline";
import { boxTexture, signTexture } from "./textures";

const BAY = 2.1;
const FLIGHT = 0.6;

export class Shelf {
  readonly group = new THREE.Group();
  private crates = new Map<string, { mesh: THREE.Group; home: THREE.Vector3; moves: { at: number; to: THREE.Vector3 }[] }>();
  private slots: THREE.Vector3[];
  private map = boxTexture();

  constructor(slots: number, center: THREE.Vector3) {
    this.group.position.copy(center);
    const x = (i: number) => (i - (slots - 1) / 2) * BAY;
    this.slots = Array.from({ length: slots }, (_, i) => new THREE.Vector3(x(i), 0.42, -1.5));
    const parts: [THREE.BufferGeometry, number][] = [];
    const width = slots * BAY;
    for (let i = 0; i <= slots; i++)
      for (const z of [-0.7, 0.7]) parts.push([box(0.12, 2.5, 0.12, (i - slots / 2) * BAY, 1.25, z - 1.5), C.steel]);
    for (const y of [0.32, 2.35])
      for (const z of [-0.7, 0.7]) parts.push([box(width, 0.16, 0.08, 0, y, z - 1.5), C.beam]);
    parts.push([box(width, 0.05, 1.4, 0, 0.38, -1.5), C.deck]);
    const rack = new THREE.Mesh(merge(parts), painted());
    rack.castShadow = rack.receiveShadow = true;
    this.group.add(rack);
    for (let i = 0; i < slots; i++) this.sign(String(i + 1), "", "#d9f26b", 0.62, new THREE.Vector3(x(i), 2.95, -0.8), this.group);
  }

  private sign(number: string, name: string, accent: string, size: number, at: THREE.Vector3, parent: THREE.Object3D) {
    const { map, aspect } = signTexture(number, name, accent);
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true }));
    sprite.scale.set(size * aspect, size, 1);
    sprite.position.copy(at);
    parent.add(sprite);
  }

  setRun(tl: Timeline) {
    for (const { mesh } of this.crates.values()) this.group.remove(mesh);
    this.crates.clear();
    const run = tl.run as CspRun;
    const names = [...new Set(run.steps.map(([, name]) => name))];
    names.forEach((name, i) => {
      const home = new THREE.Vector3((i - (names.length - 1) / 2) * 2, 0, 2.6);
      const mesh = new THREE.Group();
      const crate = new THREE.Mesh(new THREE.BoxGeometry(1.15, 1, 1.05).translate(0, 0.62, 0),
        new THREE.MeshStandardMaterial({ map: this.map, color: C.kraft[i % C.kraft.length], roughness: 0.85 }));
      const pallet = new THREE.Mesh(box(1.3, 0.12, 1.2, 0, 0.06, 0), new THREE.MeshStandardMaterial({ color: 0x9b6b3d }));
      crate.castShadow = pallet.castShadow = crate.receiveShadow = true;
      mesh.add(crate, pallet);
      this.sign(name, "", "#ffa51f", 0.72, new THREE.Vector3(0, 0.7, 0.75), mesh);
      this.group.add(mesh);
      this.crates.set(name, { mesh, home, moves: [] });
    });
    run.steps.forEach(([op, name, slot], i) => {
      const crate = this.crates.get(name)!;
      crate.moves.push({ at: tl.marks[i + 1], to: op === "assign" ? this.slots[slot - 1] : crate.home });
    });
  }

  seek(t: number) {
    for (const { mesh, home, moves } of this.crates.values()) {
      let from = home;
      let to = home;
      let k = 1;
      for (const move of moves) {
        if (move.at > t) break;
        from = to;
        to = move.to;
        k = Math.min(1, (t - move.at) / FLIGHT);
      }
      const e = k * k * (3 - 2 * k);
      mesh.position.lerpVectors(from, to, e);
      mesh.position.y += Math.sin(Math.PI * e) * 0.9 * Math.min(1, from.distanceTo(to));
    }
  }
}
