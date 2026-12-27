// Tables that go with a run, shown over the warehouse. Every value comes from the export.
import type { RunsData, SearchRun } from "./data";
import { n, type Sheet } from "./timeline";

/** Question 12: the cost matrix. The cells that differ from their mirror are marked. */
export function matrix(M: number[][]): Sheet {
  return {
    button: "Cost matrix (Question 12)",
    title: "Question 12: cost from point i to point j",
    head: ["i \\ j", ...M.map((_, j) => String(j))],
    rows: M.map((row, i) => ({
      cells: [String(i), ...row.map(n)],
      marked: row.map((cost, j) => cost !== M[j][i]),
    })),
    note: "Cost of the A* path (Manhattan). In colour: M[i][j] differs from M[j][i], because entering a cell is what costs.",
  };
}

/** Question 11: every search on both trips. */
export function methods(data: RunsData, current: string): Sheet {
  const searches = data.runs.filter((r): r is SearchRun => r.family === "search");
  const trips = Object.keys(searches[0].trips);
  const best = trips.map((t) => Math.min(...searches.map((r) => r.trips[t].cost ?? Infinity)));
  return {
    button: `Table of the ${searches.length} methods`,
    title: `Question 11: the ${searches.length} methods`,
    head: ["Method", ...trips.flatMap((t) => [`${t} moves`, `${t} cost`, `${t} cells explored`]), "Cheapest on both?"],
    rows: searches.map((run) => ({
      current: run.id === current,
      cells: [
        run.label,
        ...trips.flatMap((t) => {
          const trip = run.trips[t];
          return [n(trip.path.length - 1), trip.cost === null ? "–" : n(trip.cost), n(trip.explored)];
        }),
        trips.every((t, i) => run.trips[t].cost === best[i]) ? "yes" : "no",
      ],
    })),
    note: trips.map((t) => `${t}: point ${searches[0].trips[t].from} to point ${searches[0].trips[t].to}.`).join(" "),
  };
}
