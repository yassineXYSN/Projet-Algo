// Drives the live robots for hours without graphics and checks every step. Run: npm run check (Node 22.18 or later).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { CARRY, CRUISE, Drive, neighbours, Stock } from "./src/drive.ts";
import { Fleet, meeting, RANDOM } from "./src/fleet.ts";
import { bestTour, loops } from "./src/routes.ts";

const read = (name) => JSON.parse(readFileSync(new URL(`public/${name}.json`, import.meta.url)));
const scene = read("scene");
const { rows, cols, wallsV, wallsH, costs, points } = scene;
const seeded = (seed) => () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 2 ** 32;

// Closed walls and the outside of the grid, as segments [x0, z0, x1, z1], built without using neighbours().
const walls = [[0, 0, cols, 0], [0, rows, cols, rows], [0, 0, 0, rows], [cols, 0, cols, rows]];
wallsV.forEach((row, r) => row.forEach((closed, c) => closed && walls.push([c + 1, r, c + 1, r + 1])));
wallsH.forEach((row, r) => row.forEach((closed, c) => closed && walls.push([c, r + 1, c + 1, r + 1])));
const nearby = costs.map((row, r) => row.map((_, c) =>
  walls.filter(([x0, z0, x1, z1]) => x0 <= c + 2 && x1 >= c - 1 && z0 <= r + 2 && z1 >= r - 1)));
// Half a cell is the distance from the centre of a lane to its walls, so any smaller gap means a crossing.
function checkWalls({ x, z }) {
  for (const [x0, z0, x1, z1] of nearby[Math.floor(z)]?.[Math.floor(x)] ?? walls)
    assert(Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(z0 - z, 0, z - z1)) > 0.4999, `too close to a wall at ${x}, ${z}`);
}

function alone(route, seed, hours, dt) {
  const random = seeded(seed);
  const stock = new Stock(scene, random);
  const drive = new Drive(scene, stock, route, random);
  const seen = new Set();
  let [x, z, cell, cells, cost, carried] = [drive.x, drive.z, drive.cell, 0, 0, 0];
  let [backwards, slow] = [0, { 2: 0, 3: 0 }];
  let came = null;
  for (let t = 0; t < hours * 3600; t += dt) {
    stock.update(dt);
    drive.update(dt);
    checkWalls(drive);
    const moved = Math.hypot(drive.x - x, drive.z - z);
    assert(moved <= CRUISE * dt + 0.01, `jumped ${moved}`);
    if (moved > 1e-3 && dt < 0.02 && Math.floor(x) === Math.floor(drive.x) && Math.floor(z) === Math.floor(drive.z) && drive.speed)
      assert(Math.sin(drive.yaw) * (drive.x - x) + Math.cos(drive.yaw) * (drive.z - z) > 0.9 * moved, "drives sideways");
    if (drive.cell !== cell) {
      const [r, c] = drive.cell;
      assert(neighbours(scene, cell).some((n) => n[0] === r && n[1] === c), `no passage from ${cell} to ${r},${c}`);
      cells++;
      cost += costs[r][c];
      if (came && came[0] === r && came[1] === c && !route) assert(++backwards && neighbours(scene, cell).length === 1, "turned back outside a dead end");
      [came, cell] = [cell, drive.cell];
      seen.add(`${r},${c}`);
    }
    // Well inside an expensive cell, the robot has slowed down.
    const here = costs[cell[0]][cell[1]];
    if (here > 1 && Math.hypot(drive.x - cell[1] - 0.5, drive.z - cell[0] - 0.5) < 0.45) {
      assert(drive.speed <= CRUISE / here + 1e-9);
      slow[here]++;
    }
    assert(drive.carried.length <= CARRY && Math.abs(drive.carried.length - carried) <= 1);
    carried = drive.carried.length;
    [x, z] = [drive.x, drive.z];
  }
  assert.equal(drive.distance, cells);
  assert.equal(drive.cost, cost);
  return { drive, seen: seen.size, backwards, slow };
}

for (const [seed, dt, hours] of [[1, 1 / 60, 1], [2, 1 / 60, 1], [3, 1 / 144, 0.3], [4, 0.1, 3], [5, 8 / 60, 3]]) {
  const { drive, seen, backwards, slow } = alone(null, seed, hours, dt);
  assert(drive.delivered > 0 && slow[2] && slow[3] && backwards);
  console.log(`Random, ${hours} h at ${dt.toFixed(4)} s per frame: ${drive.distance} cells, ${seen}/${rows * cols} visited, ${drive.delivered} boxes delivered, ${backwards} dead ends`);
}

const runs = read("runs");
const routes = loops(runs);
for (const [id, { cells }] of Object.entries(routes)) {
  const { drive, seen } = alone(cells, 1, 0.3, 1 / 60);
  assert.equal(seen, new Set(cells.map(String)).size, "left the route");
  console.log(`${id}: loop of ${cells.length} cells, ${drive.delivered} boxes delivered`);
}

// The searches are still stubs, so check their mode with a plain corridor as the recorded path.
const corridor = [points[0].cell];
while (corridor.length < 12) corridor.push(neighbours(scene, corridor.at(-1)).find((n) => !corridor.some((p) => String(p) === String(n))) ?? corridor.at(-2));
const { bfs } = loops({ runs: [{ id: "bfs", label: "BFS", family: "search", trips: { T1: { from: 0, to: 1, path: corridor } } }] });
assert.equal(bfs.cells.length, 22);
alone(bfs.cells, 1, 0.1, 1 / 60);
assert.deepEqual(loops({ runs: [] }), {});
assert.equal(bestTour({ runs: [] }), undefined);

// Many robots on one board: ghosts before they touch, solid when a wall separates them, and no box lost.
const EDGE = 0.74; // two robots can touch below this distance between centres
for (const [count, minutes, dt] of [[2, 30, 1 / 60], [12, 10, 1 / 60], [60, 2, 1 / 60], [12, 20, 8 / 60]]) {
  const fleet = new Fleet(scene, routes, seeded(count));
  const modes = [RANDOM, ...Object.keys(routes)];
  for (let i = 0; i < count; i++) fleet.add(i % 3 ? RANDOM : modes[(i / 3) % modes.length], "#ffffff");
  fleet.restart();
  let [touching, ghosts, solid] = [0, 0, 0];
  for (let t = 0; t < minutes * 60; t += dt) {
    fleet.update(dt);
    const here = fleet.bots.filter((bot) => bot.landed > 1.5); // past the landing at the dock, where they appear on top of each other
    here.forEach((a, i) => {
      checkWalls(a.drive);
      for (const b of here.slice(i + 1)) {
        const d = Math.hypot(a.drive.x - b.drive.x, a.drive.z - b.drive.z);
        if (d < EDGE) {
          touching++;
          assert(a.ghost > 0.99 && b.ghost > 0.99, `solid robots ${d.toFixed(2)} apart (${a.ghost.toFixed(2)}, ${b.ghost.toFixed(2)})`);
        }
      }
      a.ghost ? ghosts++ : solid++;
      if (a.ghost === 1 && count === 2 && here.length === 2) assert(Math.hypot(here[0].drive.x - here[1].drive.x, here[0].drive.z - here[1].drive.z) < 5);
    });
    for (const [p, stack] of fleet.stock.stacks.entries()) assert(stack.length <= (fleet.stock.drops(p) ? 16 : 3), "stack overflow");
  }
  assert(touching && ghosts && solid);
  let drawn = 0;
  const draw = (...numbers) => (drawn++, assert(numbers.every(Number.isFinite)));
  fleet.stock.boxes(draw);
  for (const { drive } of fleet.bots) drive.boxes(draw);
  const carried = fleet.bots.reduce((sum, { drive }) => sum + drive.carried.length, 0);
  assert(drawn >= carried);
  console.log(`${count} robots, ${minutes} min at ${dt.toFixed(4)} s per frame: a ghost ${((100 * ghosts) / (ghosts + solid)).toFixed(0)}% of the time, ${touching} overlaps, all as ghosts`);
}

// Robots taken off or reassigned at any moment never leave a box behind that others would wait for.
{
  const random = seeded(9);
  const fleet = new Fleet(scene, routes, random);
  let changes = 0;
  for (let t = 0; t < 1200; t += 1 / 20) {
    if (fleet.bots.length < 30) fleet.add(random() < 0.7 ? RANDOM : "held_karp", "#ffffff");
    const busy = fleet.bots.find(({ drive }) => drive.status.startsWith("Dropping"));
    if (busy && random() < 0.05) random() < 0.5 ? fleet.remove(busy) : fleet.assign(busy, RANDOM), changes++;
    fleet.update(1 / 20);
    const flying = fleet.stock.stacks.flat().filter((box) => box.flying).length;
    assert(flying <= fleet.bots.filter(({ drive }) => drive.status.startsWith("Dropping")).length, "a box was left in the air");
  }
  assert(changes > 20);
  console.log(`${changes} robots removed or reassigned while dropping a box, none left in the air`);
}

// Two lanes on either side of a closed wall are never a collision.
const wall = wallsH.flatMap((row, r) => row.flatMap((closed, c) => (closed ? [[r, c]] : [])))[0];
const stand = (r, c) => Object.assign(new Drive(scene, new Stock(scene)), { x: c + 0.5, z: r + 0.5 });
assert(!meeting(stand(...wall), stand(wall[0] + 1, wall[1])));
assert(meeting(stand(3, 3), stand(3, 3)));
console.log("Every check passed.");
