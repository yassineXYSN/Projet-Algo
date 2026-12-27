// One side of the screen: racks, explored cells, route, robot and markers for one timeline.
// seek(t) puts everything in the state it has at time t, forwards or backwards.
import * as THREE from "three";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import type { Cell, SceneData } from "./data";
import type { Drive } from "./drive";
import { painted, postGeometry, RACK_H, rackGeometry, Robot } from "./models";
import { C } from "./palette";
import { Shelf } from "./shelf";
import { boxTexture, occlusionTexture, rng, signTexture } from "./textures";
import { lastAt, NEVER, wallKey, type Timeline } from "./timeline";

const SINK = 0.4; // s for a rack to go through the floor
const ARC_SEGMENTS = 22;
const ARC_TIME = 0.14; // s to draw one arc of the final tour
const hdr = (hex: number, k = 1) => new THREE.Color(hex).multiplyScalar(k);
const ease = (k: number) => k * k * (3 - 2 * k);

interface Wall { key: string; x: number; z: number; turned: boolean; closed: boolean; ends: [number, number] }

/** A set of instances that stand or sink with a wall (or post). Only the standing ones are drawn. */
interface Part {
  mesh: THREE.InstancedMesh;
  owner: (i: number) => number; // time instance i goes down
  matrices: Float32Array;
  colors?: Float32Array;
}

const cellShader = {
  vertexShader: /* glsl */ `
    attribute float aSeen, aVisit, aDone, aOrder;
    uniform float uT;
    varying float vWave, vState, vOrder, vUp, vAge;
    varying vec2 vP;
    void main() {
      float age = uT - aVisit;
      bool visited = age >= 0.0;
      vWave = visited ? exp(-age * 4.5) : 0.0;
      vState = visited ? (uT >= aDone ? 3.0 : 2.0) : (uT >= aSeen ? 1.0 : 0.0);
      vAge = vState == 3.0 ? uT - aDone : age;
      vOrder = aOrder;
      vUp = position.y;
      vP = position.xz;
      vec3 p = position;
      p.y *= vState == 0.0 ? 0.0 : 0.015 + 0.55 * vWave;
      p.xz *= vState == 0.0 ? 0.0 : 0.96;
      gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(p, 1.0);
    }`,
  fragmentShader: /* glsl */ `
    uniform vec3 uEarly, uLate, uFrontier;
    uniform float uFade, uStack;
    varying float vWave, vState, vOrder, vUp, vAge;
    varying vec2 vP;
    void main() {
      float edge = max(abs(vP.x), abs(vP.y));
      if (vState < 1.5) {
        float ring = smoothstep(0.38, 0.42, edge);
        gl_FragColor = vec4(uFrontier * 1.3, ring * 0.95 * uFade);
        return;
      }
      vec3 color = mix(uEarly, uLate, max(vOrder, vWave));
      float alpha = 0.42 + 0.2 * smoothstep(0.36, 0.5, edge);
      if (uStack > 0.5) {
        color = vState > 2.5 ? uEarly : uLate;
        alpha = vState > 2.5 ? mix(0.62, 0.16, min(1.0, vAge * 1.6)) : 0.62;
      }
      alpha = mix(alpha, 0.85, vWave) * mix(1.0, 0.25 + 0.75 * vUp, step(0.05, vWave));
      gl_FragColor = vec4(color * (1.0 + 2.2 * vWave * vWave), alpha * uFade);
    }`,
};

const routeShader = {
  vertexShader: /* glsl */ `
    attribute float aT, aS, aSide;
    varying float vT, vS, vSide;
    void main() {
      vT = aT; vS = aS; vSide = aSide;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */ `
    uniform float uT, uReveal, uPreview;
    uniform vec3 uColor;
    varying float vT, vS, vSide;
    void main() {
      float soft = 1.0 - smoothstep(0.55, 1.0, abs(vSide));
      float behind = uT - vT;
      if (behind >= 0.0) {
        float heat = exp(-behind * 1.6);
        gl_FragColor = vec4(mix(uColor, vec3(1.9, 1.35, 0.42), heat), soft);
      } else {
        if (uPreview < 0.5 || vS > uReveal) discard;
        float head = exp(-(uReveal - vS) * 0.5);
        float dash = step(0.45, fract(vS * 2.0));
        gl_FragColor = vec4(uColor * (0.9 + 2.0 * head), soft * max(dash * 0.75, head));
      }
    }`,
};

const beamShader = {
  vertexShader: /* glsl */ `
    varying float vY;
    void main() { vY = uv.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: /* glsl */ `
    uniform vec3 uColor; uniform float uPower, uShow; varying float vY;
    void main() { gl_FragColor = vec4(uColor * uPower, pow(1.0 - vY, 2.0) * 0.55 * uPower * uShow); }`,
};

/** Kept between runs and shared by both sides. */
function sharedAssets(data: SceneData) {
  const accents = { dock: "#ffa51f", sorting: "#d9f26b", charger: "#35e0a1", zone: "#f2ecdd" };
  return {
    rack: rackGeometry(),
    post: postGeometry(),
    painted: painted(),
    caster: new THREE.BoxGeometry(0.86, 0.4, 0.15).translate(0, 0.2, 0),
    unseen: new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }),
    boxes: new THREE.MeshLambertMaterial({ map: boxTexture() }),
    occlusion: occlusionTexture(data),
    accents,
    signs: data.points.map((p, i) => ({
      full: signTexture(String(i), p.name, accents[p.kind]),
      number: signTexture(String(i), "", accents[p.kind]),
    })),
  };
}
let shared: ReturnType<typeof sharedAssets> | undefined;

export class View {
  readonly group = new THREE.Group();
  readonly robot: Robot;
  timeline!: Timeline;
  live: Drive | null = null; // the live robot to look at, on the live screen
  private warehouse = new THREE.Group();
  private shelf?: Shelf;
  private walls: Wall[] = [];
  private parts: Part[] = [];
  private rackDrop: Float32Array; // time each rack goes down
  private postDrop: Float32Array;
  private sunk = "";
  private cells: THREE.InstancedMesh<THREE.BufferGeometry, THREE.ShaderMaterial>;
  private occlusion: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  private route: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>;
  private arcs: LineSegments2;
  private arcFrame = -2;
  private extras = new THREE.Group(); // the 18 cells the 30-point instance adds
  private markers: { ring: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>; beam: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; sign: THREE.Sprite; aspect: number; color: number }[] = [];

  constructor(private data: SceneData) {
    const kit = (shared ??= sharedAssets(data));
    const { rows, cols } = data;
    this.group.add(this.warehouse);

    // Walls between cells, then the posts at their ends.
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        if (c + 1 < cols)
          this.walls.push({ key: wallKey([r, c], [r, c + 1]), x: c + 1, z: r + 0.5, turned: true, closed: !!data.wallsV[r][c], ends: [r * (cols + 1) + c + 1, (r + 1) * (cols + 1) + c + 1] });
        if (r + 1 < rows)
          this.walls.push({ key: wallKey([r, c], [r + 1, c]), x: c + 0.5, z: r + 1, turned: false, closed: !!data.wallsH[r][c], ends: [(r + 1) * (cols + 1) + c, (r + 1) * (cols + 1) + c + 1] });
      }
    const part = (geometry: THREE.BufferGeometry, material: THREE.Material, count: number, owner: Part["owner"]) => {
      const mesh = new THREE.InstancedMesh(geometry, material, count);
      mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      this.warehouse.add(mesh);
      this.parts.push({ mesh, owner, matrices: mesh.instanceMatrix.array as Float32Array });
      return mesh;
    };
    const postCount = (rows + 1) * (cols + 1);
    this.rackDrop = new Float32Array(this.walls.length);
    this.postDrop = new Float32Array(postCount);
    const racks = part(kit.rack, kit.painted, this.walls.length, (i) => this.rackDrop[i]);
    const posts = part(kit.post, kit.painted, postCount, (i) => this.postDrop[i]);
    // Racks and boxes don't cast shadows themselves: one plain block per rack does, for a tenth of the triangles.
    const caster = part(kit.caster, kit.unseen, this.walls.length, (i) => this.rackDrop[i]);
    caster.castShadow = posts.castShadow = true;
    const m = new THREE.Matrix4();
    this.walls.forEach((w, i) => {
      m.makeRotationY(w.turned ? Math.PI / 2 : 0).setPosition(w.x, 0, w.z);
      racks.setMatrixAt(i, m);
      caster.setMatrixAt(i, m);
    });
    for (let i = 0; i < postCount; i++) posts.setMatrixAt(i, m.makeTranslation(i % (cols + 1), 0, Math.floor(i / (cols + 1))));

    // Boxes on the shelves.
    const random = rng(data.seed);
    const stock: { m: THREE.Matrix4; color: number; wall: number }[] = [];
    const scale = new THREE.Matrix4();
    this.walls.forEach((w, i) => {
      for (const shelf of [0.075, 0.325]) {
        let along = -0.4 + random() * 0.08;
        while (along < 0.3) {
          const width = 0.1 + random() * 0.13;
          const height = 0.08 + random() * 0.11;
          if (along + width > 0.41) break;
          if (random() < 0.82) {
            const matrix = new THREE.Matrix4().makeRotationY(w.turned ? Math.PI / 2 : 0).setPosition(w.x, 0, w.z);
            matrix.multiply(m.makeTranslation(along + width / 2, shelf + height / 2, (random() - 0.5) * 0.02));
            matrix.multiply(scale.makeScale(width, height, 0.13 + random() * 0.03));
            stock.push({ m: matrix, color: C.kraft[Math.floor(random() ** 1.4 * C.kraft.length)], wall: i });
          }
          along += width + 0.015 + random() * 0.04;
        }
      }
    });
    const boxes = part(new THREE.BoxGeometry(), kit.boxes, stock.length, (i) => this.rackDrop[stock[i].wall]);
    stock.forEach(({ m: matrix, color }, i) => {
      boxes.setMatrixAt(i, matrix);
      boxes.setColorAt(i, new THREE.Color(color));
    });
    for (const p of this.parts) {
      p.matrices = p.matrices.slice();
      p.colors = (p.mesh.instanceColor?.array as Float32Array | undefined)?.slice();
    }

    const plane = new THREE.PlaneGeometry(cols, rows).rotateX(-Math.PI / 2);
    this.occlusion = new THREE.Mesh(plane, new THREE.MeshBasicMaterial({ map: kit.occlusion, transparent: true, depthWrite: false }));
    this.occlusion.position.set(cols / 2, 0.006, rows / 2);
    this.warehouse.add(this.occlusion);

    // Explored cells.
    const cube = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
    this.cells = new THREE.InstancedMesh(cube, new THREE.ShaderMaterial({
      ...cellShader, transparent: true, depthWrite: false,
      uniforms: {
        uT: { value: 0 }, uFade: { value: 1 }, uStack: { value: 0 },
        uEarly: { value: hdr(0x12a37c) }, uLate: { value: hdr(C.lemon) }, uFrontier: { value: hdr(C.frontier) },
      },
    }), rows * cols);
    this.cells.frustumCulled = false;
    this.cells.renderOrder = 1;
    for (let i = 0; i < rows * cols; i++)
      this.cells.setMatrixAt(i, m.makeTranslation((i % cols) + 0.5, 0.01, Math.floor(i / cols) + 0.5));
    this.warehouse.add(this.cells);

    this.route = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({
      ...routeShader, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { uT: { value: 0 }, uReveal: { value: 0 }, uPreview: { value: 0 }, uColor: { value: hdr(C.amber) } },
    }));
    this.route.frustumCulled = false;
    this.route.renderOrder = 2;
    this.warehouse.add(this.route);

    this.arcs = new LineSegments2(new LineSegmentsGeometry(), new LineMaterial({ linewidth: 3.2, transparent: true, depthWrite: false }));
    this.arcs.frustumCulled = false;
    this.arcs.renderOrder = 4;
    this.warehouse.add(this.arcs);

    // Points of interest.
    const ring = new THREE.RingGeometry(0.29, 0.36, 40).rotateX(-Math.PI / 2);
    const beam = new THREE.CylinderGeometry(0.33, 0.33, 1.15, 32, 1, true).translate(0, 0.575, 0);
    data.points.forEach((p, i) => {
      const [r, c] = p.cell;
      const color = new THREE.Color(kit.accents[p.kind]).getHex();
      const marker = {
        ring: new THREE.Mesh(ring, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })),
        beam: new THREE.Mesh(beam, new THREE.ShaderMaterial({
          ...beamShader, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
          uniforms: { uColor: { value: new THREE.Color() }, uPower: { value: 1 }, uShow: { value: 1 } },
        })),
        sign: new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthTest: false, depthWrite: false })),
        aspect: 1,
        color,
      };
      marker.ring.position.set(c + 0.5, 0.034, r + 0.5);
      marker.beam.position.set(c + 0.5, 0, r + 0.5);
      marker.sign.position.set(c + 0.5, 1.42, r + 0.5);
      marker.ring.renderOrder = marker.beam.renderOrder = 3;
      marker.sign.renderOrder = 5;
      this.warehouse.add(marker.ring, marker.beam, marker.sign);
      this.markers.push(marker);
    });

    this.warehouse.add(this.extras);
    this.robot = new Robot(kit.boxes.map!);
    this.warehouse.add(this.robot.group);
  }

  setRun(tl: Timeline) {
    this.timeline = tl;
    this.sunk = "";
    this.arcFrame = -2;
    const { data } = this;
    const isCsp = !!tl.shelf;
    const isMaze = tl.run.family === "maze";
    this.warehouse.visible = !isCsp;
    if (isCsp) {
      if (!this.shelf) {
        this.shelf = new Shelf(tl.shelf!.slots, new THREE.Vector3(data.cols / 2, 0, data.rows / 2));
        this.group.add(this.shelf.group);
      }
      this.shelf.setRun(tl);
    }
    if (this.shelf) this.shelf.group.visible = isCsp;

    // Drop time of each rack: never, always down (before the start), or when the maze carves it.
    this.postDrop.fill(-NEVER);
    this.walls.forEach((w, i) => {
      const at = isMaze ? (tl.drops.get(w.key) ?? NEVER) : w.closed ? NEVER : -NEVER;
      this.rackDrop[i] = at;
      for (const end of w.ends) this.postDrop[end] = Math.max(this.postDrop[end], at);
    });

    const order = new Float32Array(tl.visit.length);
    const last = tl.visit.reduce((max, v) => (v < NEVER && v > max ? v : max), 0.001);
    tl.visit.forEach((v, i) => (order[i] = v < NEVER ? (v / last) ** 1.5 * 0.85 : 0));
    const g = this.cells.geometry;
    for (const [name, values] of [["aSeen", tl.seen], ["aVisit", tl.visit], ["aDone", tl.done], ["aOrder", order]] as const)
      g.setAttribute(name, new THREE.InstancedBufferAttribute(values, 1));
    this.cells.material.uniforms.uStack.value = +isMaze;

    this.showExtras(tl.points?.slice(data.points.length) ?? []);
    this.buildRoute(tl);
    this.route.material.uniforms.uPreview.value = +(tl.run.family === "search");

    const ends = tl.trip ? [tl.trip.from, tl.trip.to] : null;
    this.markers.forEach((marker, i) => {
      // A search shows the names of its two ends; the other points keep only their number.
      const shown = !ends || ends.includes(i);
      const sign = shared!.signs[i][shown ? "full" : "number"];
      marker.sign.material.map = sign.map;
      marker.sign.material.needsUpdate = true;
      marker.aspect = sign.aspect;
      marker.beam.visible = shown;
      marker.ring.material.opacity = shown ? 1 : 0.4;
    });
  }

  /** Points 12 to 29: a flat disc and its number. Reused from one run to the next. */
  private showExtras(cells: Cell[]) {
    while (this.extras.children.length < cells.length * 2) {
      const i = this.extras.children.length / 2 + this.data.points.length;
      const disc = new THREE.Mesh(new THREE.CircleGeometry(0.3, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
      const { map, aspect } = signTexture(String(i), "", "#f2ecdd");
      const sign = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthTest: false, depthWrite: false }));
      sign.scale.set(0.5 * aspect, 0.5, 1);
      disc.renderOrder = 3;
      sign.renderOrder = 5;
      this.extras.add(disc, sign);
    }
    this.extras.visible = cells.length > 0;
    cells.forEach(([r, c], i) => {
      this.extras.children[i * 2].position.set(c + 0.5, 0.036, r + 0.5);
      this.extras.children[i * 2 + 1].position.set(c + 0.5, 0.75, r + 0.5);
    });
  }

  private buildRoute(tl: Timeline) {
    const track = tl.track;
    this.route.visible = !!track;
    this.route.geometry.dispose();
    const geometry = (this.route.geometry = new THREE.BufferGeometry());
    if (!track) return;
    const count = track.t.length;
    const position = new Float32Array(count * 6);
    const aT = new Float32Array(count * 2);
    const aS = new Float32Array(count * 2);
    const aSide = new Float32Array(count * 2);
    const index: number[] = [];
    let s = 0;
    for (let i = 0; i < count; i++) {
      if (i) s += Math.hypot(track.x[i] - track.x[i - 1], track.z[i] - track.z[i - 1]);
      for (const side of [0, 1]) {
        const j = i * 2 + side;
        const offset = (side ? 1 : -1) * 0.075;
        position.set([track.x[i] + Math.cos(track.yaw[i]) * offset, 0.028, track.z[i] - Math.sin(track.yaw[i]) * offset], j * 3);
        aT[j] = track.t[i];
        aS[j] = s;
        aSide[j] = side ? 1 : -1;
      }
      if (i) index.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2);
    }
    geometry.setAttribute("position", new THREE.BufferAttribute(position, 3));
    geometry.setAttribute("aT", new THREE.BufferAttribute(aT, 1));
    geometry.setAttribute("aS", new THREE.BufferAttribute(aS, 1));
    geometry.setAttribute("aSide", new THREE.BufferAttribute(aSide, 1));
    geometry.setIndex(index);
    this.route.userData.length = s;
  }

  private sinkWalls(t: number) {
    // Skip the upload when nothing moved since the last frame.
    let down = 0;
    let moving = false;
    for (const at of this.rackDrop) {
      if (at + SINK <= t) down++;
      else if (at < t) moving = true;
    }
    const state = moving ? "" : String(down);
    if (state && state === this.sunk) return;
    this.sunk = state;
    for (const { mesh, owner, matrices, colors } of this.parts) {
      const to = mesh.instanceMatrix.array;
      let slot = 0;
      for (let i = 0; i < matrices.length / 16; i++) {
        const at = owner(i);
        if (at + SINK <= t) continue;
        for (let k = 0; k < 16; k++) to[slot * 16 + k] = matrices[i * 16 + k];
        if (at < t) to[slot * 16 + 13] -= ease((t - at) / SINK) * (RACK_H + 0.16);
        if (colors) for (let k = 0; k < 3; k++) mesh.instanceColor!.array[slot * 3 + k] = colors[i * 3 + k];
        slot++;
      }
      mesh.count = slot;
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    }
  }

  private drawArcs(t: number) {
    const { frames, revealAt, points: cells } = this.timeline;
    const frame = lastAt(frames.map((f) => f.at), t);
    this.arcs.visible = frame >= 0 && (frames.length > 1 || t >= revealAt);
    if (!this.arcs.visible) return;
    if (frame !== this.arcFrame) {
      this.arcFrame = frame;
      const { tour } = frames[frame];
      const points: number[] = [];
      tour.forEach((from, i) => {
        const [ar, ac] = cells![from];
        const [br, bc] = cells![tour[(i + 1) % tour.length]];
        const lift = 0.5 + Math.hypot(ar - br, ac - bc) * 0.16;
        const at = (k: number) => [ac + 0.5 + (bc - ac) * k, 1.05 + Math.sin(Math.PI * k) * lift, ar + 0.5 + (br - ar) * k];
        for (let s = 0; s < ARC_SEGMENTS; s++) points.push(...at(s / ARC_SEGMENTS), ...at((s + 1) / ARC_SEGMENTS));
      });
      this.arcs.geometry.dispose();
      this.arcs.geometry = new LineSegmentsGeometry().setPositions(points);
    }
    // The final tour is drawn point by point, then steps back once the robot is on its way.
    const count = cells?.length ?? 0;
    const drawn = t < revealAt ? 1 : Math.min(1, (t - revealAt) / (ARC_TIME * this.data.points.length));
    this.arcs.geometry.instanceCount = Math.ceil(drawn * count * ARC_SEGMENTS);
    const driving = this.timeline.track ? THREE.MathUtils.smoothstep(t, this.timeline.track.t[0], this.timeline.track.t[0] + 1.2) : 0;
    this.arcs.material.color.copy(hdr(t < revealAt ? C.mint : C.amber, t < revealAt ? 1.3 : 2.2 - 1.1 * driving));
    this.arcs.material.opacity = 1 - 0.72 * driving;
  }

  seek(t: number, clock: number) {
    const tl = this.timeline;
    if (tl.shelf) return this.shelf!.seek(t);
    this.sinkWalls(t);
    this.drawArcs(t);

    const isMaze = tl.run.family === "maze";
    const u = this.cells.material.uniforms;
    u.uT.value = t;
    const settle = isMaze ? 1 - THREE.MathUtils.smoothstep(t, tl.phases[1].at, tl.duration) : 1;
    u.uFade.value = settle;
    this.occlusion.material.opacity = 0.62 * (isMaze ? 1 - settle : 1);

    const r = this.route.material.uniforms;
    r.uT.value = t;
    r.uReveal.value = THREE.MathUtils.clamp((t - tl.revealAt) / 0.8, 0, 1) * (this.route.userData.length ?? 0) - (t < tl.revealAt ? 1 : 0);

    const served = tl.stops.filter((s) => s.at <= t);
    const pose = this.robotAt(t);
    const near = tl.stops.find((s) => Math.abs(s.at - t) < 0.3);
    const isTour = tl.run.family === "tour";
    const loads = isTour ? tl.stops.reduce((sum, s) => sum + (s.point === 0 ? 0 : THREE.MathUtils.clamp((t - s.at) / 0.25, 0, 1)), 0) : 0;
    this.robot.pose(pose.x, pose.z, pose.yaw, loads, near ? 1 - Math.abs(near.at - t) / 0.3 : 0, clock);

    this.extras.children.forEach((child, i) => {
      if (i % 2) return;
      const done = served.some((s) => s.point === i / 2 + this.data.points.length);
      ((child as THREE.Mesh).material as THREE.MeshBasicMaterial).color.copy(hdr(done ? C.mint : C.frontier, done ? 1.5 : 0.9));
    });

    this.markers.forEach((marker, i) => {
      const done = served.some((s) => s.point === i);
      const hit = tl.stops.reduce((max, s) => (s.point === i && t >= s.at ? Math.max(max, Math.exp((s.at - t) * 2.5)) : max), 0);
      const color = done ? C.mint : marker.color;
      const pulse = 1.5 + 0.25 * Math.sin(clock * 2.2 + i) + 3 * hit;
      marker.ring.material.color.copy(hdr(color, pulse));
      marker.ring.scale.setScalar(1 + 0.55 * hit);
      marker.beam.material.uniforms.uColor.value.setHex(color);
      marker.beam.material.uniforms.uPower.value = 0.75 + 0.1 * Math.sin(clock * 2.2 + i) + 1.4 * hit;
    });
  }

  /**
   * Keeps the signs about the same size on screen, whatever the camera distance.
   * reach is for a camera riding with a robot: signs further than that fade out, and so do the columns of light it drives through.
   */
  face(camera: THREE.Camera, reach = Infinity) {
    for (const { sign, beam, aspect } of this.markers) {
      const distance = sign.position.distanceTo(camera.position);
      const size = THREE.MathUtils.clamp(distance * (aspect === 1 ? 0.013 : 0.0175), 0.12, 0.95);
      sign.scale.set(size * aspect, size, 1);
      sign.material.opacity = THREE.MathUtils.clamp(Math.min((reach - distance) / 2, distance - 2.3), 0, 1); // and nothing right in front of the lens
      sign.visible = distance < reach;
      const across = Math.hypot(beam.position.x - camera.position.x, beam.position.z - camera.position.z);
      beam.material.uniforms.uShow.value = reach === Infinity ? 1 : THREE.MathUtils.smoothstep(across, 2, 3.2);
    }
  }

  robotAt(t: number): { x: number; z: number; yaw: number } {
    if (this.live) return this.live;
    const track = this.timeline.track;
    if (!track) {
      const [r, c] = this.data.points[0].cell; // parked at the dock, facing the aisles
      return { x: c + 0.5, z: r + 0.5, yaw: -Math.PI / 2 };
    }
    const i = Math.max(0, Math.min(lastAt(track.t, t), track.t.length - 2));
    const span = track.t[i + 1] - track.t[i];
    const k = span > 0 ? THREE.MathUtils.clamp((t - track.t[i]) / span, 0, 1) : 0;
    const mix = (a: number[]) => a[i] + (a[i + 1] - a[i]) * k;
    return { x: mix(track.x), z: mix(track.z), yaw: mix(track.yaw) };
  }

  /** What a camera operator would look at: the robot when it drives, else the active cells. */
  focus(t: number, out: THREE.Vector3) {
    const { track, focusCells, run } = this.timeline;
    if (this.timeline.shelf) return out.set(this.data.cols / 2, 1.2, this.data.rows / 2);
    if (this.live || (track && t >= track.t[0])) {
      const { x, z } = this.robotAt(t);
      return out.set(x, 0.25, z);
    }
    const last = lastAt(focusCells.map((f) => f.at), t);
    if (last < 0 || t > focusCells[focusCells.length - 1].at + 0.5) return out.set(this.data.cols / 2, 0, this.data.rows / 2);
    out.set(0, 0, 0);
    const from = Math.max(0, last - 24);
    for (let i = from; i <= last; i++) {
      const [r, c]: Cell = focusCells[i].cell;
      out.x += c + 0.5;
      out.z += r + 0.5;
    }
    return out.divideScalar(last - from + 1);
  }
}
