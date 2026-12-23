// Draws the live robots, their boxes, the route of the followed one and the hints on difficult cells.
// Each part is one instanced mesh for the whole fleet, so a hundred robots cost as many draw calls as one.
import * as THREE from "three";
import type { SceneData } from "./data";
import { CARRY } from "./drive";
import { LANDING, LIMIT, type Bot, type Fleet } from "./fleet";
import { blink, robotParts, SCANNER } from "./models";
import { C } from "./palette";
import type { Loop } from "./routes";
import { boxTexture, dotTexture } from "./textures";

const MAX_BOXES = 100 + LIMIT * (CARRY + 1); // on the floor, then on the forks
const GHOST = 0.35; // opacity of a ghost
const GHOST_PAINT = 0.65; // and of its hull, so it keeps its colour
const NEAR = 12; // robots that can light up the floor hints at the same time

/** Slippery cells shine, with ripples around a robot. Crowded cells flash while one is inside. */
const hintShader = {
  vertexShader: /* glsl */ `
    attribute float aCrowd;
    varying float vCrowd;
    varying vec2 vP, vW;
    void main() {
      vCrowd = aCrowd;
      vP = position.xz;
      vec4 w = instanceMatrix * vec4(position, 1.0);
      vW = w.xz;
      gl_Position = projectionMatrix * modelViewMatrix * w;
    }`,
  fragmentShader: /* glsl */ `
    uniform vec2 uBots[NEAR];
    uniform float uTime;
    varying float vCrowd;
    varying vec2 vP, vW;
    void main() {
      float here = 0.0;
      float d = 9.0;
      for (int i = 0; i < NEAR; i++) {
        vec2 cell = abs(uBots[i] - (vW - vP));
        here = max(here, 1.0 - smoothstep(0.42, 0.62, max(cell.x, cell.y)));
        d = min(d, distance(vW, uBots[i]));
      }
      if (vCrowd > 0.5) {
        float edge = max(abs(vP.x), abs(vP.y));
        float border = smoothstep(0.36, 0.40, edge) * (1.0 - smoothstep(0.455, 0.47, edge));
        float pulse = 0.5 + 0.5 * sin(uTime * 7.0);
        gl_FragColor = vec4(0.85, 0.2, 0.0, border * (0.12 + here * (0.35 + 0.35 * pulse)) + 0.05 * here * pulse);
      } else {
        float puddle = 1.0 - smoothstep(0.3, 0.43, length(vP));
        float glint = pow(0.5 + 0.5 * sin((vW.x * 1.3 + vW.y) * 2.4 - uTime * 1.2), 14.0);
        float ripple = pow(0.5 + 0.5 * sin(d * 46.0 - uTime * 11.0), 3.0) * smoothstep(0.12, 0.2, d);
        gl_FragColor = vec4(0.75, 1.25, 1.45, puddle * (0.3 * glint + 0.75 * ripple * here));
      }
    }`,
};

/** Lets each instance of a mesh have its own opacity. */
function fading(mesh: THREE.InstancedMesh, alpha: THREE.InstancedBufferAttribute) {
  mesh.geometry.setAttribute("aAlpha", alpha);
  const material = mesh.material as THREE.Material;
  material.transparent = true;
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nattribute float aAlpha; varying float vAlpha;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvAlpha = aAlpha;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying float vAlpha;")
      .replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.a *= vAlpha;");
  };
  mesh.frustumCulled = false;
  return mesh;
}

/** Uploads only the first count items: the buffers are sized for a full board. */
function send(attribute: THREE.BufferAttribute, count: number) {
  attribute.addUpdateRange(0, count * attribute.itemSize);
  attribute.needsUpdate = true;
}

export class Live {
  readonly group = new THREE.Group();
  private parts: Record<keyof ReturnType<typeof robotParts>, THREE.InstancedMesh>;
  private alpha = new THREE.InstancedBufferAttribute(new Float32Array(LIMIT), 1);
  private paintAlpha = new THREE.InstancedBufferAttribute(new Float32Array(LIMIT), 1);
  private boxes: THREE.InstancedMesh;
  private boxAlpha = new THREE.InstancedBufferAttribute(new Float32Array(MAX_BOXES), 1);
  private pins: THREE.Points<THREE.BufferGeometry, THREE.PointsMaterial>;
  private lines: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  private drawn = ""; // what the route shows now
  private hints: THREE.InstancedMesh<THREE.BufferGeometry, THREE.ShaderMaterial>;

  constructor(data: SceneData, private fleet: Fleet, private routes: Record<string, Loop>) {
    const instanced = Object.entries(robotParts()).map(([name, { geometry, material }]) => {
      const mesh = fading(new THREE.InstancedMesh(geometry, material, LIMIT), name === "hull" ? this.paintAlpha : this.alpha);
      mesh.castShadow = name === "body" || name === "hull" || name === "forks";
      return [name, mesh];
    });
    this.parts = Object.fromEntries(instanced);
    for (const mesh of [this.parts.hull, this.parts.strip]) (mesh.material as THREE.MeshBasicMaterial).color.setHex(0xffffff); // coloured per robot

    this.boxes = fading(new THREE.InstancedMesh(new THREE.BoxGeometry(0.125, 0.1, 0.125).translate(0, 0.05, 0),
      new THREE.MeshLambertMaterial({ map: boxTexture() }), MAX_BOXES), this.boxAlpha);
    this.boxes.castShadow = this.boxes.receiveShadow = true;

    const pins = new THREE.BufferGeometry();
    for (const name of ["position", "color"]) pins.setAttribute(name, new THREE.BufferAttribute(new Float32Array(LIMIT * 3), 3));
    this.pins = new THREE.Points(pins, new THREE.PointsMaterial({
      map: dotTexture(), vertexColors: true, sizeAttenuation: false, transparent: true, depthTest: false, depthWrite: false,
    }));
    this.pins.frustumCulled = false;
    this.pins.renderOrder = 6;

    this.lines = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide }));
    this.lines.frustumCulled = false;
    this.lines.renderOrder = 2;

    const cells = data.costs.flatMap((row, r) => row.flatMap((cost, c) => (cost > 1 ? [{ r, c, cost }] : [])));
    const quad = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    quad.setAttribute("aCrowd", new THREE.InstancedBufferAttribute(Float32Array.from(cells, ({ cost }) => +(cost === 3)), 1));
    this.hints = new THREE.InstancedMesh(quad, new THREE.ShaderMaterial({
      ...hintShader, defines: { NEAR }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { uBots: { value: Array.from({ length: NEAR }, () => new THREE.Vector2()) }, uTime: { value: 0 } },
    }), cells.length);
    const m = new THREE.Matrix4();
    cells.forEach(({ r, c }, i) => this.hints.setMatrixAt(i, m.makeTranslation(c + 0.5, 0.014, r + 0.5)));
    this.hints.frustumCulled = false;
    this.hints.renderOrder = 1;
    this.group.add(...Object.values(this.parts), this.boxes, this.lines, this.pins, this.hints);
  }

  /** Call before drawing each view. pin: size in pixels of the dot above each robot, 0 for none. again: second view of the same moment. */
  show(camera: THREE.Camera, followed: Bot, clock: number, pin: number, again: boolean) {
    this.pins.visible = pin > 0;
    this.pins.material.size = pin;
    if (again && !this.fleet.bots.some((bot) => bot.ghost)) return; // the order only matters for ghosts
    // Farthest first, so a ghost shows what's behind it.
    const away = ({ drive: { x, z } }: Bot) => (x - camera.position.x) ** 2 + (z - camera.position.z) ** 2;
    const bots = this.fleet.bots.filter((bot) => bot.landed >= 0).sort((a, b) => away(b) - away(a));
    const { parts } = this;
    const [base, m] = [new THREE.Matrix4(), new THREE.Matrix4()];
    const color = new THREE.Color();
    const [position, tint] = [this.pins.geometry.attributes.position, this.pins.geometry.attributes.color];
    const near: THREE.Vector2[] = this.hints.material.uniforms.uBots.value;
    near.forEach((v) => v.set(-9, -9));
    let hinting = 0;
    let boxes = 0;
    const draw = (alpha: number) => (kraft: number, x: number, y: number, z: number, yaw: number, size: number) => {
      this.boxes.setMatrixAt(boxes, m.makeRotationY(yaw).scale(new THREE.Vector3().setScalar(Math.max(size, 1e-3))).setPosition(x, y, z));
      this.boxes.setColorAt(boxes, color.setHex(C.kraft[Math.floor(kraft * C.kraft.length)]));
      this.boxAlpha.setX(boxes++, alpha);
    };
    this.fleet.stock.boxes(draw(1));

    bots.forEach(({ drive, landed, ghost, color: paint }, i) => {
      const alpha = 1 - (1 - GHOST) * ghost;
      const k = Math.min(1, landed / LANDING);
      const y = 1.5 * (1 - k * k); // set down at the dock: it falls like an object, not like a slide
      base.makeRotationY(drive.yaw).setPosition(drive.x, y, drive.z);
      for (const mesh of Object.values(parts)) mesh.setMatrixAt(i, base);
      parts.forks.setMatrixAt(i, m.copy(base).setPosition(drive.x, y + drive.fork, drive.z));
      parts.scanner.setMatrixAt(i, m.makeRotationY(clock * 6).setPosition(SCANNER).premultiply(base));
      this.alpha.setX(i, alpha);
      this.paintAlpha.setX(i, 1 - (1 - GHOST_PAINT) * ghost);
      drive.boxes(draw(alpha));

      const cost = drive.costAt(drive.cell);
      parts.strip.setColorAt(i, color.setHex(cost === 2 ? C.wet : cost === 3 ? C.alert : C.mint).multiplyScalar(cost === 3 ? 1.3 : 2));
      parts.hull.setColorAt(i, color.set(paint));
      tint.setXYZ(i, color.r, color.g, color.b);
      position.setXYZ(i, drive.x, 0.75 + y, drive.z);
      if (cost > 1 && hinting < NEAR) near[hinting++].set(drive.x, drive.z);
    });

    for (const mesh of Object.values(parts)) {
      mesh.count = bots.length;
      send(mesh.instanceMatrix, bots.length);
      if (mesh.instanceColor) send(mesh.instanceColor, bots.length);
    }
    this.boxes.count = boxes;
    for (const attribute of [this.boxes.instanceMatrix, this.boxes.instanceColor!, this.boxAlpha]) send(attribute, boxes);
    for (const attribute of [this.alpha, this.paintAlpha, position, tint]) send(attribute as THREE.BufferAttribute, bots.length);
    this.pins.geometry.setDrawRange(0, bots.length);
    (parts.beacon.material as THREE.MeshBasicMaterial).color.setHex(C.amber).multiplyScalar(blink(clock));
    this.hints.material.uniforms.uTime.value = clock;
    this.drawRoute(followed);
  }

  /** Dashes along the route of one robot, in its colour. Drawing them all is unreadable: tours share most corridors. */
  private drawRoute({ mode, color }: Bot) {
    const key = mode + color;
    if (key === this.drawn) return;
    this.drawn = key;
    const cells = this.routes[mode]?.cells ?? [];
    const points: number[] = [];
    cells.forEach(([r, c], i) => {
      const [r1, c1] = cells[(i + 1) % cells.length];
      const [dx, dz] = [c1 - c, r1 - r];
      const [left, right] = [0.07, 0.12]; // to the right of the way it drives, so both passes stay readable
      const corner = (along: number, across: number) => points.push(c + 0.5 + dx * along - dz * across, 0.026, r + 0.5 + dz * along + dx * across);
      for (const a of [0.08, 0.58]) {
        const b = a + 0.34;
        for (const [along, across] of [[a, left], [a, right], [b, left], [a, right], [b, right], [b, left]]) corner(along, across);
      }
    });
    this.lines.geometry.dispose();
    this.lines.geometry = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
    this.lines.material.color.set(color);
    this.lines.visible = points.length > 0;
  }
}
