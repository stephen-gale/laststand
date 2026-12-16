// The walled towns, built from KayKit's Medieval Hexagon pack. Your city, the one you set out from (four times the first
// town's size), is a zone of its own, kept from run to run (its name, its roof colour, which buildings it has and where
// come from its seed, which only "New town" changes), so you get to know it: barracks and an archery range by its north
// wall, watchtowers along its walls, its gates shut (the flight master flies you out).
// Every zone out in the wild has a small settlement where you land: a few houses and buildings inside a wall with a gate
// open, and the flight master.
import type { Vec } from './types';
import { rand } from './rng';

/** How big the pack's pieces are drawn: a wall section 8 m long and 4.4 m high, a cottage about 3.7 m tall. */
export const TOWN_SCALE = 4;
/** The walls: a rectangle WIDE (x) by DEEP (z), in 8 m sections (8 along the north and south, 6 along the sides; four times the first town's 32 × 24). */
export const TOWN = { wide: 64, deep: 48, seg: 8 };

export type Side = 'n' | 's' | 'e' | 'w';
export const SIDE_OUT: Record<Side, Vec> = { n: { x: 0, z: -1 }, s: { x: 0, z: 1 }, w: { x: -1, z: 0 }, e: { x: 1, z: 0 } };

// (Not the world's own Prop, to keep this file free of world.ts: the same shape.)
interface Piece { kind: string; x: number; z: number; rot: number; scale: number; r: number; sy?: number }

/** How many quest givers stand in each settlement out in the wild (the zone's three quests, one each). The city has none. */
export const GIVER_SPOTS = 3;

export interface Town {
  name: string;
  wide: number; deep: number; // (its walls' size)
  colour: 'blue' | 'red' | 'green' | 'yellow';
  x: number; z: number; // the middle (the square)
  gates: { side: Side; at: Vec }[]; // the gates, the first the one you start by
  start: Vec; // just inside the first gate
  streets: [Vec, Vec][]; // (worn to soil)
  lanes: [Vec, Vec][]; // a narrower path from each building's door to the nearest street (worn to soil too)
  pieces: Piece[]; // walls, towers, buildings and clutter; kinds starting `_` are invisible (the walls' collision)
  /** The townsfolk (only for show: nothing in the game touches them): where each stands and faces, and for those who
   *  walk the streets, the points they walk between, back and forth. */
  folk: { kind: string; at: Vec; face: number; walk?: Vec[]; giver?: number; flight?: boolean }[];
  /** Where the quest givers stand (among the folk, `giver` their index): three in a settlement, none in the city. */
  givers: Vec[];
  /** Where the Hearthstone brings you: outside the tavern's door. */
  hearth: Vec;
  /** The flight master, near the gate you start by (a flag of the town's colour behind him): where he stands and faces,
   *  and where you land flying in. */
  flight: { at: Vec; face: number; land: Vec };
}

/** The townsfolk: Alliance folk (Steve, 2026-12-16), humans (Quaternius's villagers) and as many dwarves, gnomes and
 *  Nightwood Elves (the playable races' figures, light: `folk_<figure>_<race>`). */
export const FOLK = ['v_chef', 'v_elder', 'v_lady', 'v_worker', 'v_workwoman', 'v_man', 'v_woman', 'v_lass',
  'folk_knight_dwarf', 'folk_rogue_dwarf', 'folk_mage_dwarf', 'folk_knight_gnome', 'folk_rogue_gnome', 'folk_mage_gnome',
  'folk_rogue_nightelf', 'folk_mage_nightelf', 'folk_knight_nightelf'];

const NAMES = ['Ashford', 'Brindlemere', 'Cobble Hythe', 'Dunwick', 'Elderholt', 'Fallowmere', 'Greystone', 'Hollowbrook', 'Ivyreach',
  'Kestrel Cross', 'Larkspur', 'Millbridge', 'Northfold', 'Oakhollow', 'Pennycross', 'Quillford', 'Ravensmoor', 'Saltmarsh', 'Thornbury',
  'Underhill', 'Vale End', 'Westmere', 'Wyncombe', 'Yarrowby'];
/** The settlements' names (none the same as a city's). */
const HAMLETS = ['Alder Rest', 'Bramblegate', 'Cinderfold', 'Deepwatch', 'Emberstead', 'Fernhold', 'Gallows Hill', 'Hawksrest', 'Ironmoor',
  'Jackdaw Post', 'Kingsfoot', 'Lantern Hold', 'Mossbank', 'Nettlestead', 'Outwatch', 'Pikestaff', 'Redhollow', 'Stonewatch', 'Tallowby',
  'Wayfarer\'s Rest', 'Wolfsbane Post', 'Yew Hollow'];

/** Each building's footprint (a radius, in m, at TOWN_SCALE: how much room it wants and what you bump into). */
const SIZE: Record<string, number> = { home_a: 2.0, home_b: 2.3, tavern: 2.9, blacksmith: 2.9, church: 2.5, market: 3.8, well: 1.5, windmill: 2.4, lumbermill: 3.0, barracks: 4.7, archery: 5.2, sanctum: 3.5, hall: 2.8, grove: 3.4 };
/** The Wizard's Sanctum's size, drawn (its model is built 24 m tall; Steve found that huge beside the rest, then two thirds small beside the barracks). */
const SANCTUM_SCALE = 0.8;
/** The Shadowed Hall's (the Halloween pack's crypt, dark): just bigger than a house (Steve, 2026-12-16), about 4.5 by 6 m and 6 m tall. */
const HALL_SCALE = 0.75;
/** How far in front of the barracks' and archery range's doors nothing else is built (m), so their way in is clear. */
const APRON = 2.4;
/** How far from the garrison's middle an open spot for it may be (m) before a nearer home, mill or smithy makes way. */
const SANCTUM_NEAR = 18;
/** Buildings drawn bigger than the pack has them (its barracks and archery range are made to fit one hex, as small as a
 *  cottage): how much bigger, and a little taller again so they don't look squat. */
const GROW: Record<string, number> = { barracks: 1.6, archery: 1.6 };
const GROW_TALL = 1.15;
/** A settlement's walls (the first town's size). */
export const SETTLEMENT = { wide: 32, deep: 24 };
/** What's being laid out: your city, or a wild zone's settlement. */
export type TownKind = 'city' | 'settlement';

const segDist = (p: Vec, a: Vec, b: Vec) => {
  const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz, t = l2 ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l2)) : 0;
  return Math.hypot(p.x - (a.x + dx * t), p.z - (a.z + dz * t));
};

/** Is a point inside the town's walls (pad: metres beyond them)? */
export const inTown = (t: Town, p: Vec, pad = 0) => Math.abs(p.x - t.x) < t.wide / 2 + pad && Math.abs(p.z - t.z) < t.deep / 2 + pad;

/** Where on a side its gate goes: the section nearest `toward` (on the north and south, never a corner section if it
 *  can help it; the sides have a middle one). */
export function gateAt(c: Vec, side: Side, toward: Vec, wide = TOWN.wide, deep = TOWN.deep): Vec {
  const { seg } = TOWN;
  if (side === 'n' || side === 's') {
    const z = c.z + (side === 'n' ? -deep / 2 : deep / 2), k = Math.max(1, Math.min(wide / seg - 2, Math.floor((toward.x - (c.x - wide / 2)) / seg)));
    return { x: c.x - wide / 2 + seg / 2 + k * seg, z };
  }
  const k = Math.max(1, Math.min(deep / seg - 2, Math.floor((toward.z - (c.z - deep / 2)) / seg)));
  return { x: c.x + (side === 'w' ? -wide / 2 : wide / 2), z: c.z - deep / 2 + seg / 2 + k * seg };
}

/** Lay out a town round `c` with gates on `sides` (toward the given points; the first is where you start), `wide` by
 *  `deep`. The city: its gates shut (a wall across each, the south one no gap), barracks and an archery range by the
 *  north wall (where talents are learnt), watchtowers along the walls, more of everything, no quest givers. A settlement:
 *  its gates open, a well, a few homes and a building or two, and three quest givers about its square. */
export function layTown(r: () => number, mid: Vec, sides: { side: Side; toward: Vec }[], wide = TOWN.wide, deep = TOWN.deep, kind: TownKind = 'city'): Town {
  const shut = kind === 'city', city = kind === 'city';
  const pick = <T,>(list: T[]) => list[Math.min(list.length - 1, Math.floor(r() * list.length))];
  const colour = pick(['blue', 'red', 'green', 'yellow'] as const), name = pick(kind === 'city' ? NAMES : HAMLETS);
  const { seg } = TOWN, S = TOWN_SCALE, pieces: Piece[] = [], big = wide * deep / (32 * 24);
  const gates = sides.map(s => ({ side: s.side, at: gateAt(mid, s.side, s.toward, wide, deep) }));
  const x0 = mid.x - wide / 2, x1 = mid.x + wide / 2, z0 = mid.z - deep / 2, z1 = mid.z + deep / 2;
  // The square: the middle, or where the streets from gates on every side cross (a section off it, on an even wall).
  const gn = gates.find(g => g.side === 'n' || g.side === 's'), ge = gates.find(g => g.side === 'e' || g.side === 'w');
  const c = shut && gn && ge ? { x: gn.at.x, z: ge.at.z } : mid;
  // The walls, a section at a time (a gate where there's one), with a run of invisible posts along them to bump into.
  const wallRun = (side: Side) => {
    const ns = side === 'n' || side === 's', n = (ns ? wide : deep) / seg;
    for (let k = 0; k < n; k++) {
      const at = ns ? { x: x0 + seg / 2 + k * seg, z: side === 'n' ? z0 : z1 } : { x: side === 'w' ? x0 : x1, z: z0 + seg / 2 + k * seg };
      const gate = gates.find(g => g.side === side && Math.hypot(g.at.x - at.x, g.at.z - at.z) < 0.5);
      // (The south wall faces the camera: kept low, as the areas' south walls are, so it never hides the town; a gate in
      // it is a plain gap, so the way out shows from above.)
      if (gate && side === 's' && !shut) continue;
      pieces.push({ kind: gate && !(shut && side === 's') ? (shut ? 't_gate_shut' : 't_gate') : 't_wall', ...at, rot: ns ? 0 : Math.PI / 2, scale: S, r: 0, ...(side === 's' ? { sy: 0.4 } : {}) });
      for (let f = -seg / 2; f <= seg / 2; f += 1.6) {
        if (gate && !shut && Math.abs(f) < 2.4) continue; // (the way through)
        pieces.push({ kind: '_wall', x: ns ? at.x + f : at.x, z: ns ? at.z : at.z + f, rot: 0, scale: 1, r: 1 });
      }
    }
  };
  (['n', 's', 'w', 'e'] as Side[]).forEach(wallRun);
  // A tower at each corner, the south ones low; the north ones watchtowers (a settlement's: one of them); banners in the
  // town's colour either side of each gate.
  const watch = city ? [x0, x1] : [r() < 0.5 ? x0 : x1];
  for (const [x, z] of [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) pieces.push({ kind: z === z0 && watch.includes(x) ? `t_watch_${colour}` : `t_tower_${colour}`, x, z, rot: r() * 6.28, scale: S, r: 2, ...(z === z1 ? { sy: 0.45 } : {}) });
  // (The city: watchtowers along its north and side walls too, every other joint, clear of the gates.)
  if (city) for (const side of ['n', 'w', 'e'] as Side[]) {
    const ns = side === 'n', n = (ns ? wide : deep) / seg;
    for (let k = 2; k < n - 1; k += 2) {
      const at = ns ? { x: x0 + k * seg, z: z0 } : { x: side === 'w' ? x0 : x1, z: z0 + k * seg };
      if (gates.some(g => Math.hypot(g.at.x - at.x, g.at.z - at.z) < seg)) continue;
      pieces.push({ kind: `t_watch_${colour}`, ...at, rot: r() * 6.28, scale: S, r: 2.2 });
    }
  }
  for (const g of gates) {
    const o = SIDE_OUT[g.side], along = { x: -o.z, z: o.x };
    for (const s of [-1, 1]) pieces.push({ kind: `t_flag_${colour}`, x: g.at.x + along.x * 3.4 * s - o.x * 1.6, z: g.at.z + along.z * 3.4 * s - o.z * 1.6, rot: Math.atan2(o.x, o.z) + Math.PI / 2, scale: S * 2.2, r: 0 });
  }
  // The streets: from each gate in to the square in the middle.
  const inner = gates.map(g => ({ x: g.at.x - SIDE_OUT[g.side].x * 3, z: g.at.z - SIDE_OUT[g.side].z * 3 }));
  const streets: [Vec, Vec][] = gates.map((g, k) => [g.at, inner[k]] as [Vec, Vec]).concat(inner.map(p => [p, c] as [Vec, Vec]));
  // (A big town: lanes across it too, a quarter of the way in from each side, so its blocks fill with houses.)
  if (big > 8) for (const f of [-0.25, 0.25]) {
    streets.push([{ x: x0 + 6, z: c.z + deep * f }, { x: x1 - 6, z: c.z + deep * f }], [{ x: c.x + wide * f, z: z0 + 6 }, { x: c.x + wide * f, z: z1 - 6 }]);
  }
  const g0 = gates[0], inset = shut ? 10 : 4.5, start = { x: g0.at.x - SIDE_OUT[g0.side].x * inset, z: g0.at.z - SIDE_OUT[g0.side].z * inset };
  // The buildings: the well (or a market) by the square, a tavern, homes, perhaps a smithy, church, mill or windmill; set
  // down where they fit (clear of the streets, the walls and each other), facing the nearest street. Two homes go
  // first near the gate you start by, so the town's round you from the first moment.
  const placed: { x: number; z: number; rr: number }[] = [];
  const room = (p: Vec, rr: number) =>
    p.x - rr > x0 + 1.6 && p.x + rr < x1 - 1.6 && p.z - rr > z0 + 1.6 && p.z + rr < z1 - 1.6
    && streets.every(([a, b]) => segDist(p, a, b) > rr + 1.9)
    && Math.hypot(p.x - start.x, p.z - start.z) > rr + 1.8
    && placed.every(q => Math.hypot(q.x - p.x, q.z - p.z) > q.rr + rr + 0.8)
    && [[x0, z0], [x1, z0], [x0, z1], [x1, z1]].every(([x, z]) => Math.hypot(p.x - x, p.z - z) > rr + 3)
    && lanes.every(([a, b]) => segDist(p, a, b) > rr + 1);
  const lanes: [Vec, Vec][] = [];
  const face = (p: Vec) => {
    let best = c, bd = Infinity;
    for (const [a, b] of streets) {
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz, t = l2 ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l2)) : 0;
      const q = { x: a.x + dx * t, z: a.z + dz * t }, d = Math.hypot(q.x - p.x, q.z - p.z);
      if (d < bd) { bd = d; best = q; }
    }
    return Math.atan2(best.x - p.x, best.z - p.z);
  };
  const put = (kind: string, near: Vec | null, spread: number, tries = 60) => {
    const rr = SIZE[kind];
    for (let k = 0; k < tries; k++) {
      const p = near ? { x: near.x + (r() - 0.5) * spread * 2, z: near.z + (r() - 0.5) * spread * 2 } : { x: x0 + r() * wide, z: z0 + r() * deep };
      if (!room(p, rr)) continue;
      placed.push({ ...p, rr });
      pieces.push({ kind: `t_${kind}_${colour}`, ...p, rot: face(p), scale: S * (GROW[kind] ?? 1), r: rr * 0.85, ...(GROW[kind] ? { sy: GROW_TALL } : {}) });
      // Clutter by its door: a barrel, crates or sacks (nothing to bump into).
      const a = face(p) + (r() - 0.5) * 1.6, d = rr + 0.6;
      for (let n = 0; n < 1 + Math.floor(r() * 3); n++) {
        let b = a + (r() - 0.5) * 2.2; const kd = pick(['t_barrel', 't_crate', 't_crate_b', 't_sack', 't_bucket', 't_barrel']);
        const off = Math.atan2(Math.sin(b - face(p)), Math.cos(b - face(p))); // (kept off the path to the door)
        if (Math.abs(off) < 0.6) b = face(p) + (off < 0 ? -0.6 : 0.6);
        pieces.push({ kind: kd, x: p.x + Math.sin(b) * d, z: p.z + Math.cos(b) * d, rot: r() * 6.28, scale: S, r: 0 });
      }
      return true;
    }
    return false;
  };
  if (city) {
    // The garrison, by the north wall either side of the main street: barracks with weapon racks, an archery range with its targets out in front.
    const near = (kind: string, n: number, d: number, what: string[], sp = 1.6) => {
      const b = pieces.find(q => q.kind.startsWith(`t_${kind}_`));
      if (!b) return;
      for (let k = 0; k < n; k++) {
        const a = b.rot + (k - (n - 1) / 2) * sp / d, p = { x: b.x + Math.sin(a) * d, z: b.z + Math.cos(a) * d };
        if (!room(p, 0.6)) continue;
        pieces.push({ kind: what[k % what.length], ...p, rot: b.rot, scale: S, r: 0.5 });
      }
    };
    put('barracks', { x: c.x - 15, z: z0 + 8 }, 7, 160); near('barracks', 2, SIZE.barracks + 1.8, ['t_weaponrack'], 5.5); // (either side of its door)
    put('archery', { x: c.x + 15, z: z0 + 8 }, 7, 160); near('archery', 3, SIZE.archery + 3.5, ['t_target'], 2.2);
    // (Their doors kept clear: nothing built in front of them, Steve found the barracks' blocked.)
    for (const q of pieces.filter(b => /^t_(barracks|archery)_/.test(b.kind))) {
      const k = q.kind.split('_')[1], d = SIZE[k] + APRON;
      placed.push({ x: q.x + Math.sin(q.rot) * d, z: q.z + Math.cos(q.rot) * d, rr: APRON });
    }
    // The Shadowed Hall, where the Warlock learns his talents: a small dark crypt tucked into a north corner, by the
    // walls and behind the houses (Steve: not out in the open). No random numbers.
    const rr = SIZE.hall;
    let best: Vec | null = null, bd = Infinity;
    for (const cx of [x0, x1]) for (let x = Math.min(cx, cx + (cx === x0 ? 1 : -1) * 20); x <= Math.max(cx, cx + (cx === x0 ? 1 : -1) * 20); x += 0.5) {
      for (let z = z0; z < z0 + 16; z += 0.5) {
        const p = { x, z }, d = Math.hypot(x - cx, z - z0) + Math.abs(z - z0); // (as near the corner as fits, and right up to the north wall)
        if (d < bd && room(p, rr)) { best = p; bd = d; }
      }
    }
    if (best) {
      placed.push({ ...best, rr });
      pieces.push({ kind: 't_hall_dark', ...best, rot: face(best), scale: HALL_SCALE, r: rr * 0.85 });
    }
  }
  put(pick(['home_a', 'home_b']), start, 7); put(pick(['home_a', 'home_b']), start, 8);
  if (big >= 3) { put('market', c, 8); put('well', c, 7); } else put(city && r() < 0.25 ? 'market' : 'well', c, 5);
  if (city) put('tavern', big >= 3 ? c : null, big >= 3 ? 14 : 0);
  const extras = big >= 3
    ? ['blacksmith', 'church', 'lumbermill', 'windmill', ...Array.from({ length: Math.round(big * 4.5) }, (_, k) => (k % 2 ? 'home_a' : 'home_b'))]
    : city ? ['home_a', 'home_b', 'home_a', 'home_b', pick(['blacksmith', 'church', 'lumbermill', 'blacksmith']), 'home_a', r() < 0.4 ? 'windmill' : 'home_b', 'home_a', 'home_b']
      : [pick(['tavern', 'blacksmith', 'tavern']), 'home_a', 'home_b', pick(['church', 'lumbermill', 'windmill', 'blacksmith']), 'home_a'];
  for (const k of extras) put(k, null, 0, big >= 3 ? 120 : 30);
  // (The city: a catapult on each side of the main street, by the north wall.)
  if (city) for (const s of [-1, 1]) {
    for (let k = 0; k < 40; k++) {
      const p = { x: c.x + s * (3 + r() * 24), z: z0 + 3.2 + r() * 2 };
      if (!room(p, 1.6)) continue;
      placed.push({ ...p, rr: 1.6 }); pieces.push({ kind: `t_catapult_${colour}`, ...p, rot: Math.PI + (r() - 0.5) * 0.4, scale: S, r: 1.4 }); break;
    }
  }
  // (The city: the Wizard's Sanctum, the mage tower where the Mage learns her talents (scripts/blender/sanctum.py): the
  // open spot nearest the garrison; failing that, in place of the home nearest it. No random numbers, so adding it moved
  // nothing else.)
  const trainerHall = (kind: string, rr: number, scale: number) => {
    const gar = pieces.filter(q => /^t_(barracks|archery)_/.test(q.kind));
    const m = gar.length ? { x: gar.reduce((a, q) => a + q.x, 0) / gar.length, z: gar.reduce((a, q) => a + q.z, 0) / gar.length } : { x: c.x, z: z0 + 10 };
    let best: Vec | null = null, bd = Infinity;
    for (let x = x0 + rr; x < x1 - rr; x += 0.5) for (let z = z0 + rr; z < z1 - rr; z += 0.5) {
      const d = Math.hypot(x - m.x, z - m.z);
      if (d < bd && room({ x, z }, rr)) { best = { x, z }; bd = d; }
    }
    const open = best; // (an open spot far from the garrison only if nothing nearer can make way for it)
    if (!best || bd > SANCTUM_NEAR) {
      best = null;
      // (In place of the nearest home or mill, and any others of those in its way.)
      const spare = (q: Piece) => /^t_(home_a|home_b|lumbermill|windmill)_/.test(q.kind); // (never the smithy: transmog is there)
      const cands = pieces.filter(spare).sort((a, b) => Math.hypot(a.x - m.x, a.z - m.z) - Math.hypot(b.x - m.x, b.z - m.z));
      for (const h of cands) {
        const hit = placed.filter(q => Math.hypot(q.x - h.x, q.z - h.z) <= q.rr + rr + 0.8);
        const gone = hit.map(q => pieces.find(b => b.x === q.x && b.z === q.z && /^t_/.test(b.kind) && b.r > 0));
        if (gone.some(b => !b || !spare(b))) continue;
        const keep = placed.filter(q => !hit.includes(q));
        placed.length = 0; placed.push(...keep);
        if (!room(h, rr) || Math.hypot(h.x - m.x, h.z - m.z) > bd) { placed.push(...hit); continue; }
        best = { x: h.x, z: h.z };
        for (let n = pieces.length - 1; n >= 0; n--) {
          const q = pieces[n];
          if (gone.includes(q) || (q.r === 0 && gone.some(b => Math.hypot(q.x - b!.x, q.z - b!.z) < SIZE[b!.kind.split('_').slice(1, -1).join('_')] + 1.5))) pieces.splice(n, 1);
        }
        break;
      }
    }
    best ??= open;
    if (best) {
      placed.push({ ...best, rr });
      pieces.push({ kind, ...best, rot: face(best), scale, r: rr * 0.85 });
    }
  };
  if (city) trainerHall(`t_sanctum_${colour}`, SIZE.sanctum, SANCTUM_SCALE);
  // (The Tree Shrine, where the Druid learns her talents: a great old oak with a small altar under it, placed the same
  // way. It took the Moonwell Grove's place, and the Shaman's hide tent went with the Horde, Steve 2026-12-16.)
  if (city) trainerHall('t_grove_oak', SIZE.grove, 1);
  // A path from each building's door to the nearest street (it faces it), so every door is reached by one.
  for (const q of pieces) {
    const k = /^t_(home_a|home_b|tavern|blacksmith|church|windmill|lumbermill|barracks|archery|sanctum|hall|lodge)(?:_|$)/.exec(q.kind)?.[1];
    if (!k) continue;
    const door = { x: q.x + Math.sin(q.rot) * (SIZE[k] - 0.4), z: q.z + Math.cos(q.rot) * (SIZE[k] - 0.4) };
    let best = c, bd = Infinity;
    for (const [a, b] of streets) {
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz, t = l2 ? Math.max(0, Math.min(1, ((door.x - a.x) * dx + (door.z - a.z) * dz) / l2)) : 0;
      const e = { x: a.x + dx * t, z: a.z + dz * t }, d = Math.hypot(e.x - door.x, e.z - door.z);
      if (d < bd) { bd = d; best = e; }
    }
    lanes.push([door, best]);
  }
  // Stores by the walls: lumber, long crates and the odd wheelbarrow.
  for (let n = 0; n < 6 * Math.min(big, 8); n++) {
    const p = { x: x0 + 2 + r() * (wide - 4), z: z0 + 2 + r() * (deep - 4) };
    if (!room(p, 0.9)) continue;
    pieces.push({ kind: pick(['t_lumber', 't_crates_long', 't_wheelbarrow', 't_barrel']), ...p, rot: r() * 6.28, scale: S, r: 0 });
  }
  // The townsfolk: two guards inside the main gate, either side of the street; someone at a few of the doors; two
  // chatting by the square; two or three walking the streets between the gates and the square.
  const folk: Town['folk'] = [];
  // (The tavern's door: where the Hearthstone brings you.)
  const tav = pieces.find(q => q.kind.startsWith('t_tavern_')), hearth = tav ? { x: tav.x + Math.sin(tav.rot) * (SIZE.tavern + 1.6), z: tav.z + Math.cos(tav.rot) * (SIZE.tavern + 1.6) } : { ...c };
  const o0 = SIDE_OUT[g0.side], al = { x: -o0.z, z: o0.x };
  for (const s of [-1, 1]) {
    const at = { x: g0.at.x - o0.x * 1.4 + al.x * 2.6 * s, z: g0.at.z - o0.z * 1.4 + al.z * 2.6 * s };
    folk.push({ kind: 'v_guard', at, face: Math.atan2(-o0.x, -o0.z) });
  }
  for (const p of pieces.filter(q => /^t_(home|tavern|blacksmith|church|lumbermill)/.test(q.kind))) {
    if (r() > 0.45) continue;
    const rr = SIZE[p.kind.split('_').slice(1, -1).join('_')] ?? 2, at = { x: p.x + Math.sin(p.rot) * (rr + 1.1), z: p.z + Math.cos(p.rot) * (rr + 1.1) };
    if (Math.hypot(at.x - start.x, at.z - start.z) < 2.5) continue;
    folk.push({ kind: pick(FOLK), at, face: p.rot + (r() - 0.5) * 1.2 });
  }
  const a = r() * 6.28, sq = { x: c.x + Math.cos(a) * 3.2, z: c.z + Math.sin(a) * 3.2 };
  for (const s of [-1, 1]) {
    const at = { x: sq.x + Math.cos(a + Math.PI / 2) * 0.8 * s, z: sq.z + Math.sin(a + Math.PI / 2) * 0.8 * s };
    folk.push({ kind: pick(FOLK), at, face: Math.atan2(sq.x - at.x, sq.z - at.z) });
  }
  for (let n = 0; n < (2 + Math.floor(r() * 2)) * (big >= 3 ? 2 : 1) - (city ? 0 : 1); n++) {
    const from = inner[Math.floor(r() * inner.length)], other = inner.length > 1 ? inner.filter(p => p !== from)[Math.floor(r() * (inner.length - 1))] : null;
    const walk = other ? [from, c, other] : [from, c];
    folk.push({ kind: pick(FOLK), at: walk[0], face: 0, walk });
  }
  // The quest givers' spots (a settlement's): three about the square, a few steps apart, off the streets and clear of the
  // others, each facing the square. (Their own random numbers, from where the town is, so adding them changed nothing else.)
  // The flight master: near the gate you start by, off the street, a flag of the town's colour behind him.
  let fat = { x: start.x + 3, z: start.z };
  for (let k = 0; k < 300; k++) {
    const a = r() * 6.28, d = 3 + r() * (k < 150 ? 4 : 9), p = { x: start.x + Math.cos(a) * d, z: start.z + Math.sin(a) * d };
    if (!room(p, k < 150 ? 1.2 : 0.6) || Math.abs(p.x - mid.x) > wide / 2 - 5 || Math.abs(p.z - mid.z) > deep / 2 - 5 || folk.some(f => !f.walk && Math.hypot(f.at.x - p.x, f.at.z - p.z) < 2.5)) continue;
    fat = p; break;
  }
  const fface = Math.atan2(start.x - fat.x, start.z - fat.z), flight = { at: fat, face: fface, land: { x: fat.x + Math.sin(fface) * 1.8, z: fat.z + Math.cos(fface) * 1.8 } };
  placed.push({ ...fat, rr: 1.4 });
  pieces.push({ kind: `t_flag_${colour}`, x: fat.x - Math.sin(fface) * 1.1, z: fat.z - Math.cos(fface) * 1.1, rot: fface + Math.PI / 2, scale: S * 2.2, r: 0 });
  folk.push({ kind: 'v_man', at: fat, face: fface, flight: true });
  let gs = (Math.round(c.x * 7919 + c.z * 104729) >>> 0) || 1;
  const gr = () => { let v: number; [v, gs] = rand(gs); return v; };
  const givers: Vec[] = [], standing = folk.filter(f => !f.walk).map(f => f.at);
  for (let k = 0; k < 600 && !city && givers.length < GIVER_SPOTS; k++) {
    const a = gr() * 6.28, d = 2.5 + gr() * (k < 200 ? 4 : 6), p = { x: c.x + Math.cos(a) * d, z: c.z + Math.sin(a) * d };
    if (!room(p, k < 200 ? 0.7 : 0.2) || [...givers, ...standing].some(g => Math.hypot(g.x - p.x, g.z - p.z) < (givers.includes(g) ? 4 : 1.8))) continue;
    givers.push(p); placed.push({ ...p, rr: 1.2 });
  }
  for (let k = givers.length; !city && k < GIVER_SPOTS; k++) givers.push({ x: c.x + (k - 1) * 2.5, z: c.z + 2.5 }); // (never short of room, but just in case)
  const giverKinds = ['v_elder', 'v_lady', 'v_chef', 'folk_mage_dwarf', 'folk_rogue_gnome', 'v_man', 'folk_mage_nightelf', 'v_elder', 'folk_knight_dwarf'];
  givers.forEach((g, k) => folk.push({ kind: giverKinds.splice(Math.floor(gr() * giverKinds.length), 1)[0], at: g, face: Math.atan2(c.x - g.x, c.z - g.z), giver: k }));
  return { name, wide, deep, colour, x: mid.x, z: mid.z, gates, streets, lanes, start, pieces, folk, givers, hearth, flight };
}
