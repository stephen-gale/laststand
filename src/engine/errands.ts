// Where a quest's things lie in the world (gather and use quests: crates by their camps, herbs about the open country,
// waymarkers by the landmarks) and where the someone out in the zone stands that a delivery is carried to (by one of
// its landmarks). Pure: laid out from the zone and a seed.
import { rand } from './rng';
import { inTown } from './town';
import { NODE } from './tuning';
import { markMobs, type MarkKind } from './landmarks';
import type { QuestDef } from './talents';
import type { Vec } from './types';
import { WORLD, obstaclesNear, standable, zone, type Zone } from './world';
import { placesOf, landingPlace } from './explore';

/** Whether something of radius `r` can stand at a point: open ground, clear of the scenery, out of the settlement and
 *  in from the world's edge. */
export function clearAt(seed: number, p: Vec, r = 0.8): boolean {
  const z = zone(seed);
  if (Math.abs(p.x) > WORLD.hw - 8 || Math.abs(p.z) > WORLD.hh - 8) return false;
  if (z.town && inTown(z.town, p, 6)) return false;
  if (!standable(z, p)) return false;
  return obstaclesNear(seed, p.x, p.z).every(o => Math.hypot(o.x - p.x, o.z - p.z) > o.r + r);
}

/** Where whoever's out at a landmark stands (a delivery's someone, and the quests they give): at its edge on the side
 *  towards the settlement, on open ground, and out of reach of every camp (Steve, 2026-12-18: not stood in the middle
 *  of a load of murlocs), stepping further out for that if need be (NODE.safe). The landmark missing from this layout:
 *  the first there is. Kept per layout and landmark (asked for every frame). */
const contacts = new Map<string, Vec>();
export function contactAt(seed: number, kind: MarkKind): Vec {
  const key = `${seed}:${kind}`, had = contacts.get(key);
  if (had) return { ...had };
  const z = zone(seed), marks = z.marks ?? [];
  const m = marks.find(o => o.kind === kind) ?? marks[0];
  if (!m) return { ...z.flight.at };
  const a0 = Math.atan2(z.flight.at.z - m.z, z.flight.at.x - m.x);
  const campGap = (p: Vec) => z.camps.reduce((d, c) => Math.min(d, Math.hypot(c.x - p.x, c.z - p.z)), Infinity);
  let best: Vec | null = null, bestGap = -1;
  for (const d of [1.5, 3, 5, 8, ...NODE.out].map(o => m.r + o)) {
    for (let k = 0; k < 14; k++) {
      const a = a0 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.45, p = { x: m.x + Math.cos(a) * d, z: m.z + Math.sin(a) * d };
      if (!clearAt(seed, p, 0.9)) continue;
      const gap = campGap(p);
      if (gap >= NODE.safe) { best = p; bestGap = Infinity; break; }
      if (gap > bestGap) { best = p; bestGap = gap; } // (no spot out of reach: the one furthest from them)
    }
    if (bestGap === Infinity) break;
  }
  const out = best ?? { x: m.x + Math.cos(a0) * (m.r + 2), z: m.z + Math.sin(a0) * (m.r + 2) };
  contacts.set(key, out);
  return { ...out };
}

/** The landmark a delivery goes to: one well away from where it's given (`from`), and not `not` (where the giver is). */
export function destFor(seed: number, from: Vec, r: number, not?: MarkKind): MarkKind | null {
  const marks = (zone(seed).marks ?? []).filter(m => m.kind !== not);
  if (!marks.length) return null;
  // (Somewhere well away, and where they'd be safe to stand: a landmark nobody hostile keeps, and out of reach of every
  // camp, if there's one.)
  const z = zone(seed), safe = (m: { kind: MarkKind }) => { const p = contactAt(seed, m.kind); return z.camps.every(c => Math.hypot(c.x - p.x, c.z - p.z) >= NODE.safe); };
  const far = marks.filter(m => Math.hypot(m.x - from.x, m.z - from.z) >= NODE.far), calm = (m: { kind: MarkKind }) => !markMobs(m.kind).length;
  const pool = [far.filter(m => calm(m) && safe(m)), far.filter(safe), far.filter(calm), far].find(p => p.length) ?? marks;
  return pool[Math.floor(r * pool.length)].kind;
}

/** Lay out `n` of a quest's things in this layout of its zone (`seed`), away from `avoid` (those already out): round
 *  the camps of its mobs, about the open country (the places but the one you land in), or one by each of as many
 *  landmarks. Fewer if there's no room. Returns them and the generator's seed moved on. */
export function layNodes(seed: number, q: QuestDef, n: number, avoid: Vec[], rs: number): [Vec[], number] {
  const z = zone(seed), out: Vec[] = [], taken = [...avoid];
  const r = () => { let v: number; [v, rs] = rand(rs); return v; };
  const ok = (p: Vec) => clearAt(seed, p) && taken.every(o => Math.hypot(o.x - p.x, o.z - p.z) > NODE.gap);
  if (q.lie === 'marks') {
    // (A landmark to scout is one well out from where you land, if the zone has one.)
    const all = [...(z.marks ?? [])], far = all.filter(m => Math.hypot(m.x - z.flight.at.x, m.z - z.flight.at.z) >= NODE.far);
    const marks = q.kind === 'explore' && far.length ? far : all;
    while (out.length < n && marks.length) {
      const m = marks.splice(Math.floor(r() * marks.length), 1)[0];
      for (let k = 0; k < 16; k++) {
        const a = r() * 6.28, d = m.r + 1.5 + r() * 3, p = { x: m.x + Math.cos(a) * d, z: m.z + Math.sin(a) * d };
        if (ok(p)) { out.push(p); taken.push(p); break; }
      }
    }
    return [out, rs];
  }
  const camps = q.lie === 'camps' ? z.camps.filter(c => !c.boss && c.enemies.some(e => q.from.includes(e))) : [];
  const places = q.lie === 'open' ? placesOf(z).filter((_, k) => k !== landingPlace(z)) : [];
  if (!camps.length && !places.length) return [out, rs];
  for (let tries = 0; out.length < n && tries < n * 40; tries++) {
    let p: Vec;
    if (camps.length) {
      // (Round the camps in turn, so they're spread over several, a few steps out from each.)
      const c = camps[(out.length + Math.floor(tries / 10)) % camps.length], a = r() * 6.28, d = NODE.ring[0] + r() * (NODE.ring[1] - NODE.ring[0]);
      p = { x: c.x + Math.cos(a) * d, z: c.z + Math.sin(a) * d };
    } else {
      const pl = places[Math.floor(r() * places.length)];
      p = { x: pl.x0 + 6 + r() * (pl.x1 - pl.x0 - 12), z: pl.z0 + 6 + r() * (pl.z1 - pl.z0 - 12) };
      if (z.camps.some(c => Math.hypot(c.x - p.x, c.z - p.z) < NODE.campGap)) continue; // (herbs grow away from the camps)
    }
    if (ok(p)) { out.push(p); taken.push(p); }
  }
  return [out, rs];
}

export type { Zone };
