// The part of the set that never changes and that both sides of a comparison share:
// slab, painted floor, outer wall, loading dock, yard and lights.
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import type { SceneData } from "./data";
import { box, glow, merge, painted } from "./models";
import { C } from "./palette";
import { boxTexture, floorTextures, glowTexture, groundTexture, rng } from "./textures";

const WALL_H = 0.4;

export function buildHall(scene: THREE.Scene, data: SceneData, renderer: THREE.WebGLRenderer) {
  const { cols, rows } = data;
  scene.background = new THREE.Color(C.night);
  scene.fog = new THREE.Fog(C.night, 60, 220);

  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.22;
  pmrem.dispose();

  scene.add(new THREE.HemisphereLight(0xa9cfe0, 0x1a332f, 0.75));
  const key = new THREE.DirectionalLight(0xffcf94, 3.3);
  key.position.set(cols / 2 - 17, 19, rows / 2 + 11);
  key.target.position.set(cols / 2 + 1, 0, rows / 2);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -18, right: 18, top: 14, bottom: -14, near: 5, far: 55 });
  key.shadow.bias = -0.0006;
  key.shadow.normalBias = 0.02;
  key.shadow.radius = 3;
  scene.add(key, key.target);

  const add = (geometry: THREE.BufferGeometry, material: THREE.Material, cast = true) => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = cast;
    mesh.receiveShadow = true;
    scene.add(mesh);
    return mesh;
  };

  // Ground and slab: the warehouse reads as a scale model on a table.
  // Its light and shadow are painted: lighting that many pixels cost 2.5 ms on integrated graphics.
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90).rotateX(-Math.PI / 2).translate(cols / 2 + 2.6, -0.95, rows / 2),
    new THREE.MeshBasicMaterial({ map: groundTexture(C.night, (cols + 8.4) / 90, (rows + 3) / 90), fog: false }));
  scene.add(ground);
  add(new RoundedBoxGeometry(cols + 8.4, 0.9, rows + 3, 3, 0.16).translate(cols / 2 + 2.6, -0.46, rows / 2),
    new THREE.MeshLambertMaterial({ color: C.slab }));

  add(new THREE.PlaneGeometry(cols, rows).rotateX(-Math.PI / 2).translate(cols / 2, 0.002, rows / 2),
    new THREE.MeshStandardMaterial({ ...floorTextures(data), roughness: 1, metalness: 0 }), false);

  // Outer wall, cut low so the inside stays visible, with a gap at the dock.
  const [dockRow] = data.points[0].cell;
  const wall: [THREE.BufferGeometry, number][] = [];
  const run = (w: number, d: number, x: number, z: number) => {
    wall.push([box(w, WALL_H, d, x, WALL_H / 2, z), 0xc9ccc0], [box(w + 0.03, 0.035, d + 0.03, x, WALL_H, z), C.steel]);
  };
  run(cols + 0.3, 0.14, cols / 2, -0.09);
  run(cols + 0.3, 0.14, cols / 2, rows + 0.09);
  run(0.14, rows + 0.06, -0.09, rows / 2);
  run(0.14, dockRow, cols + 0.09, dockRow / 2);
  run(0.14, rows - dockRow - 1, cols + 0.09, (rows + dockRow + 1) / 2);
  add(merge(wall), painted());

  // Loading dock: frame, leveller plate and a trailer backed up to it.
  const z = dockRow + 0.5;
  const dock: [THREE.BufferGeometry, number][] = [
    [box(0.16, 1.3, 0.1, cols + 0.09, 0.65, dockRow - 0.02), C.beam],
    [box(0.16, 1.3, 0.1, cols + 0.09, 0.65, dockRow + 1.02), C.beam],
    [box(0.2, 0.2, 1.3, cols + 0.09, 1.38, z), C.beam],
    [box(0.62, 0.03, 0.86, cols + 0.42, 0.012, z), 0x4a5450],
  ];
  for (let i = 0; i < 4; i++) dock.push([box(0.62, 0.005, 0.07, cols + 0.42, 0.029, dockRow + 0.17 + i * 0.22), C.robot]);
  add(merge(dock), painted());
  add(merge([
    [box(3.1, 0.07, 1.04, cols + 2.32, 0.06, z), 0x33403c],
    [box(3.1, 1.05, 0.05, cols + 2.32, 0.6, z - 0.52), 0xe9e4d4],
    [box(3.1, 1.05, 0.05, cols + 2.32, 0.6, z + 0.52), 0xe9e4d4],
    [box(3.1, 0.05, 1.09, cols + 2.32, 1.14, z), 0xf4efdf],
    [box(0.05, 1.05, 1.04, cols + 3.85, 0.6, z), 0xe9e4d4],
    [box(3.1, 0.12, 0.012, cols + 2.32, 0.32, z + 0.55), C.steel],
    [new RoundedBoxGeometry(0.95, 1, 1, 3, 0.12).translate(cols + 4.5, 0.62, z), C.beam],
    [box(0.3, 0.32, 0.86, cols + 4.86, 0.82, z), 0x17302c],
    ...[1.5, 2, 4.5].flatMap((x) => [-0.47, 0.47].map((dz): [THREE.BufferGeometry, number] => [
      new THREE.CylinderGeometry(0.17, 0.17, 0.14, 18).rotateX(Math.PI / 2).translate(cols + x, 0.17, z + dz), 0x111817])),
  ]), painted());
  add(merge([
    [box(0.02, 0.08, 0.16, cols + 4.99, 0.42, z - 0.34), 0xffffff],
    [box(0.02, 0.08, 0.16, cols + 4.99, 0.42, z + 0.34), 0xffffff],
  ]), glow(0xffe9bd, 2.2), false);

  // Charging station: a post in the corner of its cell.
  const charger = data.points.find((p) => p.kind === "charger");
  if (charger) {
    const [r, c] = charger.cell;
    add(merge([[box(0.12, 0.62, 0.09, c + 0.84, 0.31, r + 0.17), 0xe9e4d4], [box(0.14, 0.04, 0.11, c + 0.84, 0.64, r + 0.17), C.steel]]), painted());
    add(box(0.06, 0.2, 0.01, c + 0.84, 0.46, r + 0.218), glow(C.mint, 2.2), false);
  }

  // Yard: pallets of boxes and cones.
  const random = rng(3);
  const crates: THREE.Matrix4[] = [];
  const pallets: [THREE.BufferGeometry, number][] = [];
  for (const [px, pz, layers] of [[1.4, 2.2, 3], [2.6, 2.4, 2], [1.5, 4, 1], [4.3, 1.6, 2], [1.4, 12.6, 3], [2.7, 13, 2], [4.4, 13.8, 1], [1.5, 14.4, 2]]) {
    pallets.push([box(0.8, 0.07, 0.8, cols + px, 0.03, pz), 0x9b6b3d]);
    for (let l = 0; l < layers; l++)
      for (const [dx, dz] of [[-0.19, -0.19], [0.19, -0.19], [-0.19, 0.19], [0.19, 0.19]])
        if (l < layers - 1 || random() < 0.7)
          crates.push(new THREE.Matrix4().makeRotationY((random() - 0.5) * 0.16).setPosition(cols + px + dx, 0.23 + l * 0.33, pz + dz));
  }
  for (const [px, pz] of [[1.1, 6.6], [2.2, 6.4], [1.1, 10.4], [2.2, 10.6]])
    pallets.push(
      [new THREE.ConeGeometry(0.09, 0.28, 12).translate(cols + px, 0.15, pz), C.beam],
      [box(0.22, 0.02, 0.22, cols + px, 0.01, pz), C.beam]);
  add(merge(pallets), painted());
  const stock = new THREE.InstancedMesh(new THREE.BoxGeometry(0.36, 0.32, 0.36),
    new THREE.MeshLambertMaterial({ map: boxTexture() }), crates.length);
  crates.forEach((m, i) => {
    stock.setMatrixAt(i, m);
    stock.setColorAt(i, new THREE.Color(C.kraft[Math.floor(random() * C.kraft.length)]));
  });
  stock.castShadow = stock.receiveShadow = true;
  scene.add(stock);

  // Warm pool of light at the dock door.
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(5, 5).rotateX(-Math.PI / 2).translate(cols - 0.6, 0.012, z),
    new THREE.MeshBasicMaterial({ map: glowTexture(), color: 0xffb35c, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false }));
  scene.add(pool);
}
