// Point de départ du visualiseur 3D (tâches V1 à V9, voir docs/part1-tasks.md).
// V1 : dessiner l'entrepôt à partir de traces/world.json (écrit par `python -m tools.export_world`).
// Tant que ce fichier n'existe pas, on affiche une grille vide 16 x 24 pour vérifier la scène.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

type Case = [number, number];
interface Monde {
  G: number | null;
  P: number;
  Q: number;
  points: Case[];
  couts: number[][];
  passages: [Case, Case][];
}

const info = document.getElementById("info")!;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 500);
camera.position.set(12, 26, 30);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);
const controles = new OrbitControls(camera, renderer.domElement);
scene.add(new THREE.HemisphereLight(0xffffff, 0x334455, 1.2));
const soleil = new THREE.DirectionalLight(0xffffff, 1.5);
soleil.position.set(10, 30, 10);
scene.add(soleil);

const COULEUR_COUT: Record<number, number> = { 1: 0x3a3f47, 2: 0x2f6fb0, 3: 0xb0702f };

function dessinerSol(P: number, Q: number, couts?: number[][]) {
  const geo = new THREE.BoxGeometry(0.95, 0.1, 0.95);
  for (let l = 0; l < P; l++) {
    for (let c = 0; c < Q; c++) {
      const cout = couts ? couts[l][c] : 1;
      const mat = new THREE.MeshStandardMaterial({ color: COULEUR_COUT[cout] ?? 0x3a3f47 });
      const dalle = new THREE.Mesh(geo, mat);
      dalle.position.set(c - Q / 2, 0, l - P / 2);
      scene.add(dalle);
    }
  }
  controles.target.set(0, 0, 0);
}

function dessinerMurs(m: Monde) {
  // Un mur entre deux cases voisines qui ne sont pas reliées par un passage.
  const ouverts = new Set(m.passages.map(([a, b]) => `${a}|${b}`));
  const relie = (a: Case, b: Case) => ouverts.has(`${a}|${b}`) || ouverts.has(`${b}|${a}`);
  const mat = new THREE.MeshStandardMaterial({ color: 0xd9d9d9 });
  const murH = new THREE.BoxGeometry(1, 0.8, 0.08);
  const murV = new THREE.BoxGeometry(0.08, 0.8, 1);
  for (let l = 0; l < m.P; l++) {
    for (let c = 0; c < m.Q; c++) {
      const x = c - m.Q / 2, z = l - m.P / 2;
      if (l + 1 < m.P && !relie([l, c], [l + 1, c])) {
        const mur = new THREE.Mesh(murH, mat);
        mur.position.set(x, 0.4, z + 0.5);
        scene.add(mur);
      }
      if (c + 1 < m.Q && !relie([l, c], [l, c + 1])) {
        const mur = new THREE.Mesh(murV, mat);
        mur.position.set(x + 0.5, 0.4, z);
        scene.add(mur);
      }
    }
  }
}

function dessinerPoints(m: Monde) {
  const geo = new THREE.CylinderGeometry(0.3, 0.3, 0.6, 24);
  const mat = new THREE.MeshStandardMaterial({ color: 0x41c47a, emissive: 0x0c3a20 });
  m.points.forEach(([l, c]) => {
    const p = new THREE.Mesh(geo, mat);
    p.position.set(c - m.Q / 2, 0.35, l - m.P / 2);
    scene.add(p);
  });
}

async function charger() {
  try {
    const rep = await fetch("/world.json");
    if (!rep.ok) throw new Error(String(rep.status));
    const monde: Monde = await rep.json();
    dessinerSol(monde.P, monde.Q, monde.couts);
    dessinerMurs(monde);
    dessinerPoints(monde);
    info.textContent = `Entrepôt G = ${monde.G} — ${monde.passages.length} passages`;
  } catch {
    dessinerSol(16, 24);
    info.textContent = "Pas encore de traces/world.json : lancez « python -m tools.export_world » quand la Partie 1 est prête.";
  }
}

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

renderer.setAnimationLoop(() => {
  controles.update();
  renderer.render(scene, camera);
});

charger();
