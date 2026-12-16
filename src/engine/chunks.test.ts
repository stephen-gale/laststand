import { describe, expect, it } from 'vitest';
import { CELL, standable, zone, zoneSeed, type ZoneKind } from './world';

// Every zone laid out from hand-built chunks (chunks.ts): you can walk from where you land to the boss's lair and to
// every camp, however the chunks fell.
describe('hand-built chunks', () => {
  it('every chunked zone\'s lair and camps can be walked to from the settlement', () => {
    for (const kind of ['forest', 'cave', 'swamp', 'snow', 'jungle', 'desert', 'peaks', 'haunted', 'plains', 'moonwood', 'cove', 'canyons', 'felwood'] as ZoneKind[]) for (let seed = 1; seed <= 4; seed++) {
      const z = zone(zoneSeed(seed * 53, kind)), key = (x: number, zz: number) => `${Math.floor(x / CELL)},${Math.floor(zz / CELL)}`;
      const ok = (cx: number, cz: number) => standable(z, { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL });
      const start = key(z.start.x, z.start.z), seen = new Set([start]), todo = [start];
      while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = `${x + dx},${y + dz}`; if (!seen.has(k) && ok(x + dx, y + dz)) { seen.add(k); todo.push(k); } } }
      const lair = z.lairs[kind]!;
      expect(seen.has(key(lair.x, lair.z)), `${kind} ${seed} lair`).toBe(true);
      for (const c of z.camps) expect(seen.has(key(c.x, c.z)), `${kind} ${seed} camp ${c.id}`).toBe(true);
    }
  }, 60000);
});
