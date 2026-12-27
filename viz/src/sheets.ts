// Tables that go with a run, shown over the warehouse. Every value comes from the export.
import type { RunsData, SearchRun } from "./data";
import { n, type Sheet } from "./timeline";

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
