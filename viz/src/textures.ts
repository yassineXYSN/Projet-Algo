// Every texture is drawn here at start-up: nothing to download, nothing copied.
import * as THREE from "three";
import type { SceneData } from "./data";
import { C } from "./palette";

/** Small seeded generator (mulberry32), so the warehouse looks the same on every load. */
export function rng(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function canvas(w: number, h: number) {
  const el = document.createElement("canvas");
  el.width = w;
  el.height = h;
  return el.getContext("2d")!;
}

function texture(ctx: CanvasRenderingContext2D, color = true) {
  const t = new THREE.CanvasTexture(ctx.canvas);
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

/** Floor colour and roughness: painted concrete, hatched where crowded, wet where slippery. */
export function floorTextures(scene: SceneData) {
  const S = 96;
  const map = canvas(scene.cols * S, scene.rows * S);
  const rough = canvas(scene.cols * S, scene.rows * S);
  const random = rng(7);

  for (let r = 0; r < scene.rows; r++) {
    for (let c = 0; c < scene.cols; c++) {
      const x = c * S;
      const y = r * S;
      const cost = scene.costs[r][c];
      map.fillStyle = cost === 3 ? C.crowded : C.concrete;
      map.fillRect(x, y, S, S);
      map.fillStyle = `rgba(${random() < 0.5 ? "255,250,235" : "10,30,25"},${random() * 0.07})`;
      map.fillRect(x, y, S, S);
      rough.fillStyle = cost === 3 ? "#b0b0b0" : "#c4c4c4";
      rough.fillRect(x, y, S, S);

      if (cost === 3) {
        map.save();
        map.beginPath();
        map.rect(x, y, S, S);
        map.clip();
        map.strokeStyle = "rgba(246,190,120,.34)";
        map.lineWidth = S / 11;
        for (let d = -S; d < S; d += S / 4) {
          map.beginPath();
          map.moveTo(x + d, y + S);
          map.lineTo(x + d + S, y);
          map.stroke();
        }
        map.restore();
      }
      if (cost === 2) {
        // A puddle: a wobbly closed curve, blue on the colour map and near-mirror on the roughness map.
        const phase = random() * 6;
        for (const [ctx, fill, grow] of [
          [map, C.slippery, 1],
          [map, "rgba(150,210,225,.35)", 0.72],
          [rough, "#141414", 0.98],
        ] as const) {
          ctx.fillStyle = fill;
          ctx.beginPath();
          for (let i = 0; i < 40; i++) {
            const a = (i / 40) * Math.PI * 2;
            const radius = S * grow * (0.41 + 0.045 * Math.sin(3 * a + phase) + 0.03 * Math.cos(5 * a - phase));
            ctx.lineTo(x + S / 2 + Math.cos(a) * radius, y + S / 2 + Math.sin(a) * radius);
          }
          ctx.fill();
        }
      }
    }
  }

  // Grain and scuffs.
  for (let i = 0; i < 26000; i++) {
    map.fillStyle = random() < 0.5 ? "rgba(255,255,245,.05)" : "rgba(0,20,15,.07)";
    const s = 1 + random() * 3;
    map.fillRect(random() * map.canvas.width, random() * map.canvas.height, s, s);
  }
  // Joints between tiles.
  map.strokeStyle = "rgba(20,40,35,.32)";
  map.lineWidth = 2;
  map.beginPath();
  for (let c = 0; c <= scene.cols; c++) map.moveTo(c * S, 0), map.lineTo(c * S, scene.rows * S);
  for (let r = 0; r <= scene.rows; r++) map.moveTo(0, r * S), map.lineTo(scene.cols * S, r * S);
  map.stroke();

  return { map: texture(map), roughnessMap: texture(rough, false) };
}

/** Soft contact shadow along every closed wall: ambient occlusion baked once, free per frame. */
export function occlusionTexture(scene: SceneData) {
  const S = 32;
  const ctx = canvas(scene.cols * S, scene.rows * S);
  ctx.strokeStyle = "#04110e";
  ctx.shadowColor = "#04110e";
  ctx.shadowBlur = S * 0.55;
  ctx.lineWidth = S * 0.16;
  ctx.beginPath();
  ctx.rect(0, 0, ctx.canvas.width, ctx.canvas.height);
  scene.wallsV.forEach((row, r) =>
    row.forEach((wall, c) => wall && (ctx.moveTo((c + 1) * S, r * S), ctx.lineTo((c + 1) * S, (r + 1) * S))));
  scene.wallsH.forEach((row, r) =>
    row.forEach((wall, c) => wall && (ctx.moveTo(c * S, (r + 1) * S), ctx.lineTo((c + 1) * S, (r + 1) * S))));
  ctx.stroke();
  return texture(ctx);
}

/** Cardboard: tape along the middle and a small shipping label. Tinted per box. */
export function boxTexture() {
  const ctx = canvas(64, 64);
  ctx.fillStyle = "#fff";
  ctx.fillRect(0, 0, 64, 64);
  ctx.fillStyle = "rgba(90,50,10,.28)";
  ctx.fillRect(27, 0, 10, 64);
  ctx.strokeStyle = "rgba(60,30,0,.35)";
  ctx.lineWidth = 3;
  ctx.strokeRect(0, 0, 64, 64);
  ctx.fillStyle = "rgba(255,255,255,.9)";
  ctx.fillRect(42, 38, 15, 14);
  ctx.fillStyle = "rgba(20,30,28,.75)";
  for (let i = 0; i < 4; i++) ctx.fillRect(44 + i * 3, 41, 1 + (i % 2), 8);
  return texture(ctx);
}

export const FONT = '"Archivo Variable"';

/** A sign: dark plate, number disc, name. Returns the texture and its aspect ratio. */
export function signTexture(number: string, name: string, accent: string) {
  const H = 72;
  const measure = canvas(1, 1);
  const font = `650 34px ${FONT}, sans-serif`;
  measure.font = font;
  const w = Math.ceil(name ? 82 + measure.measureText(name).width + 26 : H);
  const ctx = canvas(w, H);
  ctx.fillStyle = "#0e1f1c";
  ctx.beginPath();
  ctx.roundRect(1, 1, w - 2, H - 2, name ? 14 : H / 2);
  ctx.fill();
  ctx.fillStyle = accent;
  ctx.beginPath();
  if (name) ctx.roundRect(9, 9, 56, H - 18, 8);
  else ctx.arc(H / 2, H / 2, H / 2 - 7, 0, Math.PI * 2);
  ctx.fill();
  ctx.textBaseline = "middle";
  ctx.textAlign = "center";
  ctx.fillStyle = "#0e1f1c";
  ctx.font = `800 36px ${FONT}, sans-serif`;
  ctx.fillText(number, name ? 37 : H / 2, H / 2 + 3);
  ctx.textAlign = "left";
  ctx.fillStyle = "#f2ecdd";
  ctx.font = font;
  ctx.fillText(name, 80, H / 2 + 3);
  return { map: texture(ctx), aspect: w / H };
}

/** The table under the model: a pool of light fading to the background, and the slab's soft shadow. w, h: slab size, 0 to 1. */
export function groundTexture(night: number, w: number, h: number) {
  const S = 512;
  const ctx = canvas(S, S);
  const edge = `#${night.toString(16).padStart(6, "0")}`;
  const g = ctx.createRadialGradient(S / 2, S / 2, S * 0.1, S / 2, S / 2, S * 0.5);
  g.addColorStop(0, "#2a4f56");
  g.addColorStop(0.45, "#1a3840");
  g.addColorStop(1, edge);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, S, S);
  ctx.shadowColor = "rgba(2,8,10,.95)";
  ctx.shadowBlur = 26;
  ctx.shadowOffsetX = 9;
  ctx.shadowOffsetY = -5;
  ctx.fillStyle = "#061012";
  ctx.fillRect((S * (1 - w)) / 2, (S * (1 - h)) / 2, S * w, S * h);
  return texture(ctx);
}

/** Round, soft light pool used under the lamps and in front of the robot. */
export function glowTexture() {
  const ctx = canvas(128, 128);
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,255,255,1)");
  g.addColorStop(0.4, "rgba(255,255,255,.35)");
  g.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  return texture(ctx);
}

/** Dot shown above each live robot, tinted with its colour. */
export function dotTexture() {
  const ctx = canvas(64, 64);
  for (const [radius, color] of [[30, "#0e1f1c"], [23, "#fff"]] as const) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(32, 32, radius, 0, Math.PI * 2);
    ctx.fill();
  }
  return texture(ctx);
}
