// "Full day": the warehouse's working day, one recorded run after another, for the defense.
// Every number in the captions comes from the export.
import type { RunsData, SceneData } from "./data";
import { bestTour } from "./routes";
import type { Timeline } from "./timeline";

export interface Chapter {
  title: string;
  run: string;
  variant: string;
  window(tl: Timeline): [number, number]; // the part of the run's timeline this chapter plays
  caption: string;
}

const whole = (tl: Timeline): [number, number] => [0, tl.duration];

/** Chapters whose run is missing from the export are left out. */
export function chapters(scene: SceneData, data: RunsData): Chapter[] {
  const find = <F extends string>(id: string | undefined, family: F) =>
    data.runs.find((r) => r.id === id && r.family === family) as Extract<RunsData["runs"][number], { family: F }> | undefined;
  const maze = find("maze", "maze");
  const path = find("a_star", "search")?.trips.T1;
  const tour = find(bestTour(data), "tour");
  const shelf = find("csp", "csp")?.variants.first;
  const out: Chapter[] = [];
  if (maze) {
    out.push({
      title: "Build the maze", run: maze.id, variant: "",
      window: (tl) => [0, tl.phases[1].at - 0.05],
      caption: `generer_dfs carves a perfect maze: ${maze.carved} passages between ${scene.rows * scene.cols} cells.`,
    });
    out.push({
      title: "Open passages", run: maze.id, variant: "",
      window: (tl) => [tl.phases[1].at - 0.05, tl.duration],
      caption: `${maze.opened.length} more walls come down, so there is now more than one way: ${maze.carved + maze.opened.length} passages.`,
    });
  }
  if (path)
    out.push({
      title: "From the dock to zone A", run: "a_star", variant: "T1", window: whole,
      caption: `A* with Manhattan explores ${path.explored} cells and finds a path of ${path.path.length - 1} moves, cost ${path.cost}.`,
    });
  if (tour)
    out.push({
      title: `The round of the ${scene.points.length} points`, run: tour.id, variant: "", window: whole,
      caption: `${tour.label}: the robot drives the cheapest recorded tour and comes back to the dock, cost ${tour.cost}.`,
    });
  if (shelf)
    out.push({
      title: "Fill the shelf", run: "csp", variant: "first", window: whole,
      caption: `Backtracking places the pallets under the rules: ${shelf.nodes} nodes, ${shelf.backtracks} backtrack${shelf.backtracks === 1 ? "" : "s"}.`,
    });
  return out;
}
