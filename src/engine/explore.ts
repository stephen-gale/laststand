// Exploring a wild zone (Steve, 2026-12-16: "like in WoW, you have to visit a place for it to show on the map"): each
// of a zone's chunks is a place. Its name is its landmark's, if it holds one, or else its design's (a design laid
// twice in the same zone has the way it lies from the zone's middle put in front, so no two places share a name). You
// land with only the settlement's place known; walking into another shows it on the map and gives its discovery XP
// (DISCOVER in tuning.ts), once a visit (a zone is laid out afresh every flight). Every place found: the zone explored.
//
// Pure: no DOM, no randomness.
import { CHUNK_CELLS, CHUNK_GRID } from './chunks';
import { MARK_NAMES } from './landmarks';
import type { Vec } from './types';
import { CELL, type Zone } from './world';

/** A place: its chunk on the grid, its name and its box in metres. */
export interface Place { i: number; j: number; name: string; x0: number; z0: number; x1: number; z1: number }

const memo = new WeakMap<Zone, Place[]>();
const WAYS = ['Northern', 'North-Eastern', 'Eastern', 'South-Eastern', 'Southern', 'South-Western', 'Western', 'North-Western'];

/** A wild zone's places (none in the city), in a fixed order: their places in this list are what `State.seen` keeps. */
export function placesOf(z: Zone): Place[] {
  const hit = memo.get(z);
  if (hit) return hit;
  const d = z.dungeons[0], ch = d?.chunks, out: Place[] = [];
  if (z.kind !== 'town' && d && ch) {
    const S = CHUNK_CELLS * CELL, ox = ch.origin.cx * CELL, oz = ch.origin.cz * CELL;
    for (const p of [...ch.placed].sort((a, b) => a.j - b.j || a.i - b.i)) {
      const x0 = ox + p.i * S, z0 = oz + p.j * S, box = { x0, z0, x1: x0 + S, z1: z0 + S };
      // (A chunk with no ground to stand on isn't a place to find.)
      let open = false;
      for (let cx = ch.origin.cx + p.i * CHUNK_CELLS; cx < ch.origin.cx + (p.i + 1) * CHUNK_CELLS && !open; cx++)
        for (let cz = ch.origin.cz + p.j * CHUNK_CELLS; cz < ch.origin.cz + (p.j + 1) * CHUNK_CELLS && !open; cz++) open = d.open.has(`${cx},${cz}`);
      if (!open) continue;
      const mark = (z.marks ?? []).find(m => m.x >= box.x0 && m.x < box.x1 && m.z >= box.z0 && m.z < box.z1);
      out.push({ i: p.i, j: p.j, name: p.named || !mark ? p.name : MARK_NAMES[mark.kind], ...box }); // (a planned zone's own name for a pocket wins: plans.ts)
    }
    // (Two places of one name: each called by the way it lies from the zone's middle.)
    const mx = ox + CHUNK_GRID.w * S / 2, mz = oz + CHUNK_GRID.h * S / 2;
    const counts = new Map<string, number>();
    for (const p of out) counts.set(p.name, (counts.get(p.name) ?? 0) + 1);
    const taken = new Set(out.filter(p => counts.get(p.name) === 1).map(p => p.name));
    for (const p of out) {
      if (counts.get(p.name) === 1) continue;
      const a = Math.atan2((p.x0 + p.x1) / 2 - mx, -((p.z0 + p.z1) / 2 - mz)); // (0 = north, clockwise)
      const base = p.name.replace(/^The /, '');
      let name = `The ${WAYS[((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8]} ${base}`;
      for (let n = 2; taken.has(name); n++) name = `The ${WAYS[((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8]} ${base} ${'I'.repeat(n)}`;
      taken.add(name); p.name = name;
    }
  }
  memo.set(z, out);
  return out;
}

/** Which place a point is in (its index in `placesOf`), or -1 (the city, or off the grid). */
export function placeAt(z: Zone, p: Vec): number {
  return placesOf(z).findIndex(q => p.x >= q.x0 && p.x < q.x1 && p.z >= q.z0 && p.z < q.z1);
}

/** The place you land in (the flight master's): known from the start. */
export const landingPlace = (z: Zone) => placeAt(z, z.flight.at);
