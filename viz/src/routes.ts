// Recorded runs that a live robot can follow, as closed loops of cells.
import type { Cell, RunsData } from "./data";

export interface Loop { cells: Cell[]; label: string; provisional: boolean }

/** By run id. Every loop starts and ends at the dock. */
export function loops({ runs }: Pick<RunsData, "runs">): Record<string, Loop> {
  const out: Record<string, Loop> = {};
  for (const run of runs) {
    if (run.family === "search") {
      const path = run.trips.T1?.path ?? []; // T1 starts at the dock: fetch a box and come back
      if (path.length > 1) out[run.id] = { cells: [...path, ...path.slice(1, -1).reverse()], label: run.label, provisional: false };
    }
    if (run.family === "tour" && !run.instance) // the live robots only serve the 12 points
      out[run.id] = { cells: run.legs.flatMap((leg) => leg.path.slice(0, -1)), label: run.label, provisional: run.provisional };
  }
  return out;
}

/** The cheapest tour; Held-Karp wins a tie because it's the exact method. */
export function bestTour({ runs }: Pick<RunsData, "runs">): string | undefined {
  const tours = runs.filter((run) => run.family === "tour").filter((run) => !run.instance);
  tours.sort((a, b) => a.cost - b.cost || +(b.id === "held_karp") - +(a.id === "held_karp"));
  return tours[0]?.id;
}
