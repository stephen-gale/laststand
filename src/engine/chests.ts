// Treasure chests (Steve, 2026-12-18: "Have a chance of chests spawning in certain places. When one is opened there
// will be a cooldown and then it will spawn at another predetermined location. These will contain one green or blue
// item"). Each wild zone has CHEST.spots set places, the same every visit (the zone's one fixed map): open ground at the
// heart of a mob area (so a chest is guarded, as WoW's), off the roads, the water, the landmarks, the boss's lair, the
// passes and the settlement, kept well apart. Which of them has a chest just now is the character's (State.chests).
import { rand } from './rng';
import { CHEST } from './tuning';
import type { Vec } from './types';
import { CELL, nearRoad, obstaclesNear, zone } from './world';

const memo = new Map<number, Vec[]>(); // (by the zone's seed: its scenery, which they keep clear of, is the character's)

/** A zone's chest spots (none in the city). */
export function chestSpots(seed: number): Vec[] {
  const had = memo.get(seed);
  if (had) return had;
  const z = zone(seed), cave = z.dungeons[0], out: Vec[] = [];
  if (z.kind === 'town' || !cave) { memo.set(seed, out); return out; }
  const key = (p: Vec) => `${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`;
  const t = z.town, lair = Object.values(z.lairs)[0];
  const ok = (p: Vec) => {
    const k = key(p);
    if (!cave.open.has(k) || cave.lava.has(k) || cave.water.has(k) || cave.built.has(k) || cave.chasm?.has(k) || z.siteClear?.has(k)) return false;
    if (nearRoad(cave.road, p)) return false;
    if (t && Math.abs(p.x - t.x) < t.wide / 2 + 14 && Math.abs(p.z - t.z) < t.deep / 2 + 14) return false;
    if ((z.marks ?? []).some(m => Math.hypot(m.x - p.x, m.z - p.z) < m.r + 4)) return false;
    if (lair && Math.hypot(lair.x - p.x, lair.z - p.z) < 16) return false;
    if ((z.exits ?? []).some(e => Math.hypot(e.at.x - p.x, e.at.z - p.z) < 26 || Math.hypot(e.land.x - p.x, e.land.z - p.z) < 16)) return false;
    // (Room round it: nothing solid within reach, and every cell round it open, so it stands clear and can be walked up to.)
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (!cave.open.has(`${Math.floor(p.x / CELL) + i},${Math.floor(p.z / CELL) + j}`)) return false;
    return obstaclesNear(seed, p.x, p.z).every(o => Math.hypot(o.x - p.x, o.z - p.z) > o.r + 1.6);
  };
  // Each mob area's middle (its wanderers' mean), the spot near it that's clear.
  const areas = new Map<number, Vec[]>();
  for (const c of z.camps) if (c.area !== undefined && !c.boss) areas.set(c.area, [...(areas.get(c.area) ?? []), { x: c.x, z: c.z }]);
  let s = (seed ^ 0x2c1b3c6d) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const near: Vec[] = [];
  for (const [, ps] of [...areas].sort((a, b) => a[0] - b[0])) {
    const mid = { x: ps.reduce((a, p) => a + p.x, 0) / ps.length, z: ps.reduce((a, p) => a + p.z, 0) / ps.length };
    for (let n = 0; n < 40; n++) {
      const a = r() * Math.PI * 2, d = n < 1 ? 0 : 2 + r() * 14, p = { x: mid.x + Math.cos(a) * d, z: mid.z + Math.sin(a) * d };
      if (ok(p)) { near.push(p); break; }
    }
  }
  // As far apart as they'll go: each next the one furthest from those chosen (the first the one furthest from the settlement).
  const from = t ? { x: t.x, z: t.z } : z.start;
  const gap = (p: Vec) => Math.min(...(out.length ? out : [from]).map(o => Math.hypot(o.x - p.x, o.z - p.z)));
  while (out.length < CHEST.spots && near.length) {
    near.sort((a, b) => gap(b) - gap(a));
    if (out.length && gap(near[0]) < CHEST.gap) break;
    out.push(near.shift()!);
  }
  memo.set(seed, out);
  return out;
}
