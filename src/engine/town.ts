// The walled towns, built from KayKit's Medieval Hexagon pack. Your city, the one you set out from (four times the first
// town's size), is a zone of its own, kept from run to run (its name, its roof colour, which buildings it has and where
// come from its seed, which only "New town" changes), so you get to know it: barracks and an archery range by its north
// wall, watchtowers along its walls, its south, east and west gates walled up, the north one open onto the road to the Goldmeadows.
// Every zone out in the wild has a small settlement where you land: a few houses and buildings inside a wall with a gate
// open, and the flight master.
import type { Vec } from './types';
import { rand } from './rng';
import { OVERLOOK } from './tuning';

/** How big the pack's pieces are drawn: a wall section 8 m long and 4.4 m high, a cottage about 3.7 m tall. */
export const TOWN_SCALE = 4;
/** How much bigger than the pack has them the buildings are drawn (houses, tavern, smithy, church, market, mill, the
 *  trainers' halls; not the walls, towers or clutter): Steve, 2026-12-17, "scale the buildings up". */
export const BUILDING = 1.3;
/** The city's walls: a rectangle WIDE (x) by DEEP (z), in 8 m sections (12 along the north and south, 8 along the sides;
 *  grown from 64 × 48 with the buildings, 2026-12-17). */
export const TOWN = { wide: 96, deep: 64, seg: 8 };
/** How far CITY_PLAN's metres are stretched to fit the bigger buildings (about the square, plan (-4, 4), where the gates' streets cross). */
const CITY_STRETCH = { x: 1.4, z: 4 / 3 };

export type Side = 'n' | 's' | 'e' | 'w';
/** The city's grand north gate (lm_city_gate, scripts/blender/city_gate.py): how big it's drawn, its towers' offset and
 *  bulk (to bump into), and the statues out along the road: how many pairs, how far either side, the first's distance
 *  out and between them. */
/** The gate warden (Steve 2026-12-18): just inside the grand north gate, `side` m east of the avenue and `in` m in: he
 *  sends a new character, back from their trainer, on to Lionsford. */
export const HERALD = { side: 3.4, in: 5.5 };
/** Each class's trainer in the city: the start of its building's kind (the UI's CLASS_UI uses these too). */
export const TRAINER_PIECE: Record<string, string> = { knight: 't_barracks_', archer: 't_archery_', mage: 't_sanctum', rogue: 't_barracks_', priest: 't_church_', warlock: 't_hall_', paladin: 't_church_', shaman: 't_grove_', druid: 't_grove_' };
export const GRAND = { scale: 1.12, tower: 6.05, towerR: 3.0, statues: 3, across: 5, first: 8, apart: 6.5 };
export const SIDE_OUT: Record<Side, Vec> = { n: { x: 0, z: -1 }, s: { x: 0, z: 1 }, w: { x: -1, z: 0 }, e: { x: 1, z: 0 } };

// (Not the world's own Prop, to keep this file free of world.ts: the same shape.)
interface Piece { kind: string; x: number; z: number; rot: number; scale: number; r: number; sy?: number }

/** How many quest givers stand in each settlement out in the wild (the zone's three quests, one each). The city has one,
 *  the gate warden (HERALD). */
export const GIVER_SPOTS = 3;

export interface Town {
  name: string;
  wide: number; deep: number; // (its walls' size)
  colour: 'blue' | 'red' | 'green' | 'yellow';
  x: number; z: number; // the middle (the square)
  gates: { side: Side; at: Vec }[]; // the gates, the first the one you start by (the city: its walled-up south one, left out, marked where you land)
  start: Vec; // just inside the first gate
  streets: [Vec, Vec][]; // (worn to soil)
  lanes: [Vec, Vec][]; // a narrower path from each building's door to the nearest street (worn to soil too)
  pieces: Piece[]; // walls, towers, buildings and clutter; kinds starting `_` are invisible (the walls' collision)
  /** The townsfolk (only for show: nothing in the game touches them): where each stands and faces, and for those who
   *  walk the streets, the points they walk between, back and forth. */
  folk: { kind: string; at: Vec; face: number; walk?: Vec[]; giver?: number; flight?: boolean }[];
  /** Where the quest givers stand (among the folk, `giver` their index): three in a settlement, the gate warden in the city. */
  givers: Vec[];
  /** Where the Hearthstone brings you: outside the tavern's door. */
  hearth: Vec;
  /** The flight master, near the gate you start by (a flag of the town's colour behind him): where he stands and faces,
   *  and where you land flying in. */
  flight: { at: Vec; face: number; land: Vec; roost?: { at: Vec; face: number } };
}

/** The flight master's gryphon roost: how far from him its middle is, the room it takes, how wide it's solid. */
/** How far in front of the flight master and his gryphon must be clear of houses and walls (metres). */
const OUTWARD = 5;
const ROOST = { gap: 3, r: 1.5, solid: 1.3 };

/** The townsfolk: Alliance folk (Steve, 2026-12-16), humans and as many dwarves, gnomes and Nightwood Elves, all in
 *  medieval clothes (Steve, 2026-12-18: `folk_<outfit>_<race>`, scripts/blender/townsfolk.py). The races' heroes in their
 *  adventuring gear (`folk_<figure>_<race>`) are left to the quest givers who'd wear it (wardens, sergeants, sentinels). */
export const FOLK = ['folk_cook_human', 'folk_elder_human', 'folk_lady_human', 'folk_worker_human', 'folk_goodwife_human', 'folk_man_human', 'folk_woman_human', 'folk_lass_human',
  'folk_worker_dwarf', 'folk_man_dwarf', 'folk_goodwife_dwarf', 'folk_woman_dwarf', 'folk_man_gnome', 'folk_cook_gnome', 'folk_lass_gnome',
  'folk_woman_gnome', 'folk_elder_nightelf', 'folk_man_nightelf', 'folk_lady_nightelf', 'folk_woman_nightelf'];

/** The city's name (it's one city, the same for everyone: Steve, 2026-12-16). */
export const CITY_NAME = 'Kingsreach';
const NAMES = ['Ashford', 'Brindlemere', 'Cobble Hythe', 'Dunwick', 'Elderholt', 'Fallowmere', 'Greystone', 'Hollowbrook', 'Ivyreach',
  'Kestrel Cross', 'Larkspur', 'Millbridge', 'Northfold', 'Oakhollow', 'Pennycross', 'Quillford', 'Ravensmoor', 'Saltmarsh', 'Thornbury',
  'Underhill', 'Vale End', 'Westmere', 'Wyncombe', 'Yarrowby'];
/** The settlements' names (none the same as a city's). */
const HAMLETS = ['Alder Rest', 'Bramblegate', 'Cinderfold', 'Deepwatch', 'Emberstead', 'Fernhold', 'Gallows Hill', 'Hawksrest', 'Ironmoor',
  'Jackdaw Post', 'Kingsfoot', 'Lantern Hold', 'Mossbank', 'Nettlestead', 'Outwatch', 'Pikestaff', 'Redhollow', 'Stonewatch', 'Tallowby',
  'Wayfarer\'s Rest', 'Wolfsbane Post', 'Yew Hollow'];

/** Each building's footprint (a radius, in m, at TOWN_SCALE: how much room it wants and what you bump into). */
const SIZE: Record<string, number> = Object.fromEntries(Object.entries({ home_a: 2.0, home_b: 2.3, tavern: 2.9, blacksmith: 2.9, church: 2.5, market: 3.8, well: 1.5, windmill: 2.4, lumbermill: 3.0, barracks: 4.7, archery: 5.2, sanctum: 3.5, hall: 2.8, grove: 3.4 }).map(([k, v]) => [k, v * BUILDING]));
/** The homes' and the tavern's footprints (half across, half deep, the door on the front), solid as invisible posts down
 *  the long way (`solid` in layTown), not just a circle round the middle. */
const FOOT: Record<string, [number, number]> = { home_a: [1.8 * BUILDING, 1.8 * BUILDING], home_b: [2.0 * BUILDING, 2.0 * BUILDING], tavern: [2.6 * BUILDING, 2.6 * BUILDING] };
/** The Wizard's Sanctum's size, drawn (its model is built 24 m tall; Steve found that huge beside the rest, then two thirds small beside the barracks). */
const SANCTUM_SCALE = 0.8;
/** The Shadowed Hall's (the Halloween pack's crypt, dark): just bigger than a house (Steve, 2026-12-16), about 4.5 by 6 m and 6 m tall. */
const HALL_SCALE = 0.75;
/** Buildings drawn bigger than the pack has them (its barracks and archery range are made to fit one hex, as small as a
 *  cottage): how much bigger, and a little taller again so they don't look squat. */
const GROW: Record<string, number> = { barracks: 1.6, archery: 1.6 };
const GROW_TALL = 1.15;
/** A settlement's walls (Steve, 2026-12-17: roomier, the same buildings; was 32 × 24). The settle chunks' `T` yard
 *  (chunks/*.ts, scripts/chunk-decks.py YARD) is this and a cell all round. */
export const SETTLEMENT = { wide: 48, deep: 32 };
/** Which zones' settlements stand inside walls (Steve, 2026-12-17: "Not every settlement needs walls and gates though.
 *  Match the vibe of the zone"): those whose WoW town is a walled or fortified one (the Crossroads' palisade, Menethil's
 *  keep, Feathermoon Stronghold, Gadgetzan, Everlook, Light's Hope). The rest are open villages and camps, banners on
 *  posts where their gates would be. */
export const WALLED: Record<string, boolean> = { barrens: true, swamp: true, forest: true, desert: true, snow: true, plague: true };
/** What's being laid out: your city, or a wild zone's settlement. */
export type TownKind = 'city' | 'settlement';

/** Which way a building's door faces: south (toward the camera), north, east or west. */
const DOOR = { s: 0, n: Math.PI, e: Math.PI / 2, w: -Math.PI / 2 } as const;
/** The city's own streets beyond the gates' (in plan metres from the walls' middle, x mirrored: the plan has its main
 *  avenue at x -4, the game's south gate at +4): the square, the avenue on north through the garrison to the grand north
 *  gate in the middle of the north wall (Steve 2026-12-17), the street along the garrison's front, a lane down each side
 *  and a street along the south. */
const CITY_STREETS: [[number, number], [number, number]][] = [
  [[-4, 4], [-4, -23]], [[-29, -7], [26, -7]], [[-9, 1.5], [1, 1.5]], [[-9, 4.5], [1, 4.5]], [[-9, 7], [1, 7]], // (the square: its well in the middle)
  [[-20, -7], [-20, 15]], [[16, -7], [16, 15]], [[-29, 15], [29, 15]],
  [[-29, 4], [-9, 4]], [[1, 4], [29, 4]], // (the street across, either side of the square: its gates walled up, Steve 2026-12-18)
];
/** The city, building by building (Steve, 2026-12-16: hand-built, one city for everyone). In plan metres (see
 *  CITY_STREETS) and the way each door faces. North (the top): the garrison either side of the avenue on to the north
 *  gate: the barracks and the archery range, the Wizard's Sanctum in the north-east corner with catapults by it, the
 *  Shadowed Hall tucked into the north-west one. Between the garrison street and the gates' street: the market by the square, the tavern, the smithy, the
 *  lumber mill and houses. South of it: the church facing the square, the Tree Shrine by the west wall, and rows of
 *  houses facing their streets. */
const CITY_PLAN: [string, number, number, keyof typeof DOOR][] = [
  // The garrison.
  ['t_sanctum_colour', 24, -15, 's'], ['t_barracks_colour', -18, -15.5, 's'], ['t_archery_colour', 10, -16.5, 's'],
  ['t_weaponrack', -21, -9.6, 's'], ['t_weaponrack', -15, -9.6, 's'], ['t_target', 7, -9.6, 's'], ['t_target', 10, -9.6, 's'], ['t_target', 13, -9.6, 's'],
  ['t_catapult_colour', 30, -19.5, 'n'], ['t_catapult_colour', 30, -12, 'n'], ['t_hall_dark', -27.5, -18, 's'],
  ['tree_b', -10.5, -14, 's'], ['tree_a', -10.5, -19.5, 's'], ['tree_a', 1.5, -12.5, 's'], ['tree_b', 2, -18.5, 's'],
  // Between the garrison street and the gates' street.
  ['t_market_colour', -13, -1.5, 's'], ['t_tavern_colour', 4, -1.5, 's'], ['t_blacksmith_colour', 12, -1.5, 's'],
  ['t_lumbermill_colour', 22.5, -1.5, 's'], ['t_home_a_colour', 28.2, -1.5, 's'], ['t_home_b_colour', -25.5, -4, 'e'], ['t_home_a_colour', -25.5, 1, 'e'],
  ['t_well_colour', -4, 4, 's'],
  // South of the gates' street: the church on the square, the Tree Shrine by the west wall, a row of houses.
  ['t_church_colour', -13, 8.8, 'n'], ['t_grove_oak', -25, 10, 'e'], ['tree_a', -8.5, 10.6, 's'], ['tree_b', 0.5, 10.6, 's'],
  ['t_home_a_colour', 5.2, 8.2, 'n'], ['t_home_b_colour', 10.6, 8.2, 'n'],
  ['t_home_b_colour', 20.4, 8.2, 'n'], ['t_home_a_colour', 25.8, 8.2, 'n'],
  ['tree_a', 13.5, 11.5, 's'], ['tree_b', -17, 12, 's'],
  // Along the south street.
  ['t_home_b_colour', -27, 19.4, 'n'], ['t_home_a_colour', -21.6, 19.4, 'n'], ['t_home_b_colour', -16.2, 19.4, 'n'], ['t_home_a_colour', -10.8, 19.4, 'n'],
  ['t_home_a_colour', 1.4, 19.4, 'n'], ['t_home_b_colour', 6.8, 19.4, 'n'], ['t_home_a_colour', 12.2, 19.4, 'n'],
  ['t_home_b_colour', 17.6, 19.4, 'n'], ['t_home_a_colour', 23, 19.4, 'n'], ['t_home_b_colour', 28.4, 19.4, 'n'],
];

/** A CITY_PLAN spot (plan metres) in the game, about the walls' middle `mid`: x mirrored, stretched about the square. */
const cityAt = (mid: Vec, dx: number, dz: number): Vec => ({ x: mid.x - (-4 + (dx + 4) * CITY_STRETCH.x), z: mid.z + 4 + (dz - 4) * CITY_STRETCH.z });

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
 *  `deep`. The city: only its grand north gate (the others walled up), barracks and an archery range by the
 *  north wall (where talents are learnt), watchtowers along the walls, more of everything, no quest givers. A settlement:
 *  its gates open, a well, a few homes and a building or two, and three quest givers about its square. */
export function layTown(r: () => number, mid: Vec, sides: { side: Side; toward: Vec }[], wide = TOWN.wide, deep = TOWN.deep, kind: TownKind = 'city', looks?: string[], walled = true): Town {
  const shut = kind === 'city', city = kind === 'city', walls = city || walled;
  const pick = <T,>(list: T[]) => list[Math.min(list.length - 1, Math.floor(r() * list.length))];
  const picked = pick(['blue', 'red', 'green', 'yellow'] as const), hamlet = pick(kind === 'city' ? NAMES : HAMLETS);
  const colour = kind === 'city' ? 'blue' : picked, name = kind === 'city' ? CITY_NAME : hamlet; // (the city's own: always the same)
  const { seg } = TOWN, S = TOWN_SCALE, pieces: Piece[] = [], big = wide * deep / (32 * 24);
  const gates = sides.map(s => ({ side: s.side, at: gateAt(mid, s.side, s.toward, wide, deep) }));
  const x0 = mid.x - wide / 2, x1 = mid.x + wide / 2, z0 = mid.z - deep / 2, z1 = mid.z + deep / 2;
  // The square: the middle, or where the streets from gates on every side cross (a section off it, on an even wall).
  const gn = gates.find(g => g.side === 'n' || g.side === 's'), ge = gates.find(g => g.side === 'e' || g.side === 'w');
  const c = shut && gn && ge ? { x: gn.at.x, z: ge.at.z } : mid;
  // (The city's old south, east and west gates are walled up for good, Steve 2026-12-18: no gates, banners, guards or
  // streets to them, only the grand north gate. The south one's place still marks where the flight master stands, and
  // so where you land.)
  const shown = city ? gates.filter(g => g.side === 'n') : gates;
  // The walls, a section at a time (a gate where there's one), with a run of invisible posts along them to bump into.
  const wallRun = (side: Side) => {
    const ns = side === 'n' || side === 's', n = (ns ? wide : deep) / seg;
    for (let k = 0; k < n; k++) {
      const at = ns ? { x: x0 + seg / 2 + k * seg, z: side === 'n' ? z0 : z1 } : { x: side === 'w' ? x0 : x1, z: z0 + seg / 2 + k * seg };
      const gate = shown.find(g => g.side === side && Math.hypot(g.at.x - at.x, g.at.z - at.z) < 0.5);
      // (The south wall faces the camera: kept low, as the areas' south walls are, so it never hides the town; a gate in
      // it is a plain gap, so the way out shows from above.)
      // (The city's north gate stands open: the road on to the Goldmeadows, forwards, Steve 2026-12-17.)
      const open = gate && (!shut || side === 'n');
      if (gate && side === 's' && !shut) continue;
      pieces.push({ kind: gate && !(shut && side === 's') ? (open ? 't_gate' : 't_gate_shut') : 't_wall', ...at, rot: ns ? 0 : Math.PI / 2, scale: S, r: 0, ...(side === 's' ? { sy: 0.4 } : {}) });
      for (let f = -seg / 2; f <= seg / 2; f += 1.6) {
        if (open && Math.abs(f) < 2.4) continue; // (the way through)
        pieces.push({ kind: '_wall', x: ns ? at.x + f : at.x, z: ns ? at.z : at.z + f, rot: 0, scale: 1, r: 1 });
      }
    }
  };
  if (walls) (['n', 's', 'w', 'e'] as Side[]).forEach(wallRun);
  // (The city's north gate a grand one, Steve 2026-12-17: "Like stormwind, have a grander exit also": a gatehouse of
  // twin blue-roofed towers over the wall's gate section and its neighbours, and heroes in stone lining the road out.)
  const grand = city ? gates.find(g => g.side === 'n') : undefined;
  if (grand) {
    const gp = pieces.find(q => q.kind === 't_gate' && Math.hypot(q.x - grand.at.x, q.z - grand.at.z) < 0.5)!;
    Object.assign(gp, { kind: 'lm_city_gate', rot: Math.PI, scale: GRAND.scale });
    for (const q of pieces) if (q.kind === 't_wall' && Math.abs(q.z - grand.at.z) < 0.5 && Math.abs(q.x - grand.at.x) < seg * 1.5) q.kind = '_gone';
    for (const sx of [-1, 1]) pieces.push({ kind: '_wall', x: grand.at.x + sx * GRAND.tower, z: grand.at.z, rot: 0, scale: 1, r: GRAND.towerR });
    for (let k = 0; k < GRAND.statues; k++) for (const sx of [-1, 1]) {
      const at = { x: grand.at.x + sx * GRAND.across, z: grand.at.z - GRAND.first - k * GRAND.apart };
      pieces.push({ kind: 'lm_hero_statue', ...at, rot: -sx * Math.PI / 2, scale: 1, r: 1.3 });
    }
  }
  // A tower at each corner, the south ones low; the north ones watchtowers (a settlement's: one of them); banners in the
  // town's colour either side of each gate.
  const watch = city ? [x0, x1] : [r() < 0.5 ? x0 : x1];
  // (The watchtowers set square to the walls, facing in.)
  const square = (x: number, z: number) => { r(); return Math.abs(x - mid.x) / wide > Math.abs(z - mid.z) / deep ? (x < mid.x ? Math.PI / 2 : -Math.PI / 2) : z < mid.z ? 0 : Math.PI; }; // (r(): as many draws as before)
  for (const [x, z] of [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) {
    if (!walls) { r(); continue; } // (an open settlement: no towers)
    const w = z === z0 && watch.includes(x);
    pieces.push(w ? { kind: `t_watch_${colour}`, x, z, rot: square(x, z), scale: S, r: 2.2 } : { kind: `t_tower_${colour}`, x, z, rot: r() * 6.28, scale: S, r: 2, ...(z === z1 ? { sy: 0.45 } : {}) });
  }
  // (The city: watchtowers along its north and side walls too, every other joint, clear of the gates.)
  if (city) for (const side of ['n', 'w', 'e'] as Side[]) {
    const ns = side === 'n', n = (ns ? wide : deep) / seg;
    for (let k = 2; k < n - 1; k += 2) {
      const at = ns ? { x: x0 + k * seg, z: z0 } : { x: side === 'w' ? x0 : x1, z: z0 + k * seg };
      if (shown.some(g => Math.hypot(g.at.x - at.x, g.at.z - at.z) < seg)) continue;
      pieces.push({ kind: `t_watch_${colour}`, ...at, rot: square(at.x, at.z), scale: S, r: 2.2 });
    }
  }
  for (const g of shown) {
    const o = SIDE_OUT[g.side], along = { x: -o.z, z: o.x };
    for (const s of [-1, 1]) pieces.push({ kind: `t_flag_${colour}`, x: g.at.x + along.x * 3.4 * s - o.x * 1.6, z: g.at.z + along.z * 3.4 * s - o.z * 1.6, rot: Math.atan2(o.x, o.z) + Math.PI / 2, scale: S * 2.2, r: 0 });
  }
  // The streets: from each gate in to the square in the middle.
  const inner = shown.map(g => ({ x: g.at.x - SIDE_OUT[g.side].x * 3, z: g.at.z - SIDE_OUT[g.side].z * 3 }));
  // (The city's north gate joins the main avenue instead: CITY_STREETS.)
  const streets: [Vec, Vec][] = shown.map((g, k) => [g.at, inner[k]] as [Vec, Vec]).concat(inner.filter((_, k) => !(city && shown[k].side === 'n')).map(p => [p, c] as [Vec, Vec]));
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
  // The village buildings' walls, solid: invisible posts down the middle of the long way, each as wide as the short way.
  const solid = (kind: string, p: Vec, rot: number) => {
    const f = FOOT[kind];
    if (!f) return;
    const [hw, hd] = f, along = hw > hd, half = along ? hw : hd, rad = Math.min(hw, hd) * 0.92, n = Math.max(1, Math.ceil((half - rad) / rad * 1.4) + 1);
    for (let k = 0; k < n; k++) {
      const t = n === 1 ? 0 : -(half - rad) + (2 * (half - rad)) * k / (n - 1);
      const lx = along ? t : 0, lz = along ? 0 : t; // (in the building's own frame: x across, z toward its door)
      pieces.push({ kind: '_wall', x: p.x + lx * Math.cos(rot) + lz * Math.sin(rot), z: p.z - lx * Math.sin(rot) + lz * Math.cos(rot), rot: 0, scale: 1, r: rad });
    }
  };
  // Clutter by a door: a barrel, crates or sacks (nothing to bump into).
  const clutter = (p: Vec, rot: number, rr: number) => {
    const a = rot + (r() - 0.5) * 1.6, d = rr + 0.6;
    for (let n = 0; n < 1 + Math.floor(r() * 3); n++) {
      let b = a + (r() - 0.5) * 2.2; const kd = pick(['t_barrel', 't_crate', 't_crate_b', 't_sack', 't_bucket', 't_barrel']);
      const off = Math.atan2(Math.sin(b - rot), Math.cos(b - rot)); // (kept off the path to the door)
      if (Math.abs(off) < 0.6) b = rot + (off < 0 ? -0.6 : 0.6);
      pieces.push({ kind: kd, x: p.x + Math.sin(b) * d, z: p.z + Math.cos(b) * d, rot: r() * 6.28, scale: S, r: 0 });
    }
  };
  const put = (kind: string, near: Vec | null, spread: number, tries = 60) => {
    const rr = SIZE[kind];
    for (let k = 0; k < tries; k++) {
      const p = near ? { x: near.x + (r() - 0.5) * spread * 2, z: near.z + (r() - 0.5) * spread * 2 } : { x: x0 + r() * wide, z: z0 + r() * deep };
      if (!room(p, rr)) continue;
      placed.push({ ...p, rr });
      // (Square to the walls: facing the nearest street, to the nearest quarter turn; Steve 2026-12-18: none askew.)
      const rot = Math.round(face(p) / (Math.PI / 2)) * (Math.PI / 2);
      pieces.push({ kind: `t_${kind}_${colour}`, ...p, rot, scale: S * BUILDING * (GROW[kind] ?? 1), r: FOOT[kind] ? 0 : rr * 0.85, ...(GROW[kind] ? { sy: GROW_TALL } : {}) });
      solid(kind, p, rot);
      clutter(p, rot, rr);
      return true;
    }
    return false;
  };
  if (city) {
    // The city is hand-built (Steve, 2026-12-16: one fixed city, the same for everyone, like Stormwind): CITY_PLAN's
    // streets and buildings, drawn with the main avenue west of the middle and mirrored onto the gates.
    const at = (dx: number, dz: number): Vec => cityAt(mid, dx, dz);
    for (const [a, b] of CITY_STREETS) streets.push([at(a[0], a[1]), at(b[0], b[1])]);
    for (const [kind, dx, dz, door] of CITY_PLAN) {
      const p = at(dx, dz), rot = -DOOR[door], k = kind.replace(/^t_/, '').replace(/_(colour|dark|oak)$/, '');
      const rr = SIZE[k] ?? (kind.startsWith('tree') ? 0.7 : kind === 't_catapult' ? 1.6 : 0.5);
      const scale = SIZE[k] ? (k === 'sanctum' ? SANCTUM_SCALE : k === 'hall' ? HALL_SCALE : k === 'grove' ? 1 : S * (GROW[k] ?? 1)) * BUILDING : S * (GROW[k] ?? 1);
      if (rr > 0.6) placed.push({ ...p, rr });
      pieces.push({ kind: kind.replace('_colour', `_${colour}`), ...p, rot, scale, r: FOOT[k] ? 0 : SIZE[k] ? rr * 0.85 : kind === 't_target' || kind === 't_weaponrack' ? 0.5 : rr, ...(GROW[k] ? { sy: GROW_TALL } : {}) });
      solid(k, p, rot);
      if (/^t_(home|tavern|blacksmith|lumbermill|market)/.test(kind)) clutter(p, rot, rr);
    }
  } else {
    put(pick(['home_a', 'home_b']), start, 7); put(pick(['home_a', 'home_b']), start, 8);
    if (big >= 3) { put('market', c, 8); put('well', c, 7); } else put(city && r() < 0.25 ? 'market' : 'well', c, 5);
    if (city) put('tavern', big >= 3 ? c : null, big >= 3 ? 14 : 0);
    const extras = big >= 3
      ? ['blacksmith', 'church', 'lumbermill', 'windmill', ...Array.from({ length: Math.round(big * 4.5) }, (_, k) => (k % 2 ? 'home_a' : 'home_b'))]
      : city ? ['home_a', 'home_b', 'home_a', 'home_b', pick(['blacksmith', 'church', 'lumbermill', 'blacksmith']), 'home_a', r() < 0.4 ? 'windmill' : 'home_b', 'home_a', 'home_b']
        : ['market', 'tavern', 'home_a', 'home_b', pick(['church', 'lumbermill', 'windmill', 'blacksmith', 'blacksmith']), 'home_a'];
    // (A settlement's first two, its market (the only place to sell) and its tavern (its inn, to set your Hearthstone
    // at), Steve 2026-12-18: given every chance to fit.)
    extras.forEach((k, n) => put(k, null, 0, big >= 3 ? 120 : !city && n < 2 ? 400 : 30));
  }
  // A path from each building's door to the nearest street (it faces it), so every door is reached by one.
  for (const q of pieces) {
    const k = /^t_(home_a|home_b|tavern|blacksmith|church|windmill|lumbermill|barracks|archery|sanctum|hall|lodge)(?:_|$)/.exec(q.kind)?.[1];
    if (!k) continue;
    const dd = FOOT[k] ? FOOT[k][1] : SIZE[k] - 0.4, door = { x: q.x + Math.sin(q.rot) * dd, z: q.z + Math.cos(q.rot) * dd };
    let best = c, bd = Infinity;
    for (const [a, b] of streets) {
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz, t = l2 ? Math.max(0, Math.min(1, ((door.x - a.x) * dx + (door.z - a.z) * dz) / l2)) : 0;
      const e = { x: a.x + dx * t, z: a.z + dz * t }, d = Math.hypot(e.x - door.x, e.z - door.z);
      if (d < bd) { bd = d; best = e; }
    }
    lanes.push([door, best]);
  }
  // Stores by the walls: lumber, long crates and the odd wheelbarrow.
  for (let n = 0; n < (city ? 6 * Math.min(big, 8) : 6); n++) {
    const p = { x: x0 + 2 + r() * (wide - 4), z: z0 + 2 + r() * (deep - 4) };
    if (!room(p, 0.9)) continue;
    pieces.push({ kind: pick(['t_lumber', 't_crates_long', 't_wheelbarrow', 't_barrel']), ...p, rot: r() * 6.28, scale: S, r: 0 });
  }
  // The townsfolk: two guards inside the main gate (a settlement's: the city's gate warden stands at its north gate), either side of the street; someone at a few of the doors; two
  // chatting by the square; two or three walking the streets between the gates and the square.
  const folk: Town['folk'] = [];
  // (The tavern's door: where the Hearthstone brings you.)
  const tav = pieces.find(q => q.kind.startsWith('t_tavern_')), hearth = tav ? { x: tav.x + Math.sin(tav.rot) * (FOOT.tavern[1] + 1.8), z: tav.z + Math.cos(tav.rot) * (FOOT.tavern[1] + 1.8) } : { ...c };
  const o0 = SIDE_OUT[g0.side], al = { x: -o0.z, z: o0.x };
  for (const s of city ? [] : [-1, 1]) {
    const at = { x: g0.at.x - o0.x * 1.4 + al.x * 2.6 * s, z: g0.at.z - o0.z * 1.4 + al.z * 2.6 * s };
    folk.push({ kind: 'folk_guard_human', at, face: Math.atan2(-o0.x, -o0.z) });
  }
  for (const p of pieces.filter(q => /^t_(home|tavern|blacksmith|church|lumbermill)/.test(q.kind))) {
    if (r() > 0.45) continue;
    const fk = p.kind.split('_').slice(1, -1).join('_'), rr = FOOT[fk]?.[1] ?? SIZE[fk] ?? 2, at = { x: p.x + Math.sin(p.rot) * (rr + 1.1), z: p.z + Math.cos(p.rot) * (rr + 1.1) };
    if (Math.hypot(at.x - start.x, at.z - start.z) < 2.5) continue;
    folk.push({ kind: pick(FOLK), at, face: p.rot + (r() - 0.5) * 1.2 });
  }
  const a = r() * 6.28, sq = { x: c.x + Math.cos(a) * 3.2, z: c.z + Math.sin(a) * 3.2 };
  for (const s of [-1, 1]) {
    const at = { x: sq.x + Math.cos(a + Math.PI / 2) * 0.8 * s, z: sq.z + Math.sin(a + Math.PI / 2) * 0.8 * s };
    folk.push({ kind: pick(FOLK), at, face: Math.atan2(sq.x - at.x, sq.z - at.z) });
  }
  for (let n = 0; n < (2 + Math.floor(r() * 2)) * (big >= 3 ? 2 : 1) - (city ? 0 : 1); n++) {
    // (The city's: between its north gate and the ends of the street across it, where the east and west gates were.)
    const ends = city ? [...inner, cityAt(mid, -29, 4), cityAt(mid, 29, 4)] : inner;
    const from = ends[Math.floor(r() * ends.length)], other = ends.length > 1 ? ends.filter(p => p !== from)[Math.floor(r() * (ends.length - 1))] : null;
    const walk = other ? [from, c, other] : [from, c];
    folk.push({ kind: pick(FOLK), at: walk[0], face: 0, walk });
  }
  // The quest givers' spots (a settlement's): three about the square, a few steps apart, off the streets and clear of the
  // others, each facing the square. (Their own random numbers, from where the town is, so adding them changed nothing else.)
  // The flight master: near the gate you start by, off the street, his gryphon beside him perched in a bed of hay (Steve,
  // 2026-12-17), on the gate's side of him where there's room, a flag of the town's colour behind him.
  const gate = g0.at;
  // (Of the spots near the gate with room for him and, ROOST.gap from him, his gryphon's bed, the pair nearest the gate.)
  const clear = (p: Vec, rr: number, by: number) => room(p, rr) && Math.abs(p.x - mid.x) <= wide / 2 - 5 && Math.abs(p.z - mid.z) <= deep / 2 - 5
    && folk.every(f => f.walk || Math.hypot(f.at.x - p.x, f.at.z - p.z) >= by);
  const toGate = (p: Vec) => Math.hypot(p.x - gate.x, p.z - gate.z);
  let fat = null as Vec | null, nest = null as Vec | null, score = Infinity;
  // (A cramped settlement: a second look, the bed let a little nearer the street and the houses.)
  for (const [rr, tries] of [[ROOST.r, 300], [ROOST.r - 0.5, 600]] as const) {
    for (let k = 0; k < tries; k++) {
      const a = r() * 6.28, d = 3 + r() * (k < 200 ? 6 : 12), p = { x: start.x + Math.cos(a) * d, z: start.z + Math.sin(a) * d };
      if (!clear(p, 1.2, 2.5)) continue;
      for (let j = 0; j < 12; j++) {
        const b = j / 12 * Math.PI * 2, q = { x: p.x + Math.cos(b) * ROOST.gap, z: p.z + Math.sin(b) * ROOST.gap }, sc = toGate(p) + toGate(q) * 0.5;
        if (sc < score && clear(q, rr, ROOST.r + 1)) { fat = p; nest = q; score = sc; }
      }
    }
    if (nest) break;
  }
  // (Never without room for him, but just in case: by the gate, without the gryphon.)
  for (let k = 0; k < 300 && !fat; k++) {
    const a = r() * 6.28, d = 3 + r() * 9, p = { x: start.x + Math.cos(a) * d, z: start.z + Math.sin(a) * d };
    if (clear(p, 0.6, 2.5)) fat = p;
  }
  fat ??= { x: start.x + 3, z: start.z };
  // (He and his gryphon face the nearest street, their backs to the houses (Steve, 2026-12-18): or, where a house or wall
  // stands between, the nearest way round to it that's clear for a few steps.)
  const outward = (p: Vec) => {
    const want = face(p);
    for (let k = 0; k <= 18; k++) for (const sg of k ? [1, -1] : [1]) {
      const a = want + sg * k * Math.PI / 18, e = { x: p.x + Math.sin(a) * OUTWARD, z: p.z + Math.cos(a) * OUTWARD };
      if (pieces.every(q => q.r < 0.5 || segDist({ x: q.x, z: q.z }, p, e) > q.r + 0.3)) return a;
    }
    return want;
  };
  const fface = outward(fat);
  const roost = nest ? { at: nest, face: outward(nest) } : undefined;
  const flight = { at: fat, face: fface, land: { x: fat.x + Math.sin(fface) * 1.8, z: fat.z + Math.cos(fface) * 1.8 }, roost };
  placed.push({ ...fat, rr: 1.4 });
  if (roost) {
    placed.push({ ...roost.at, rr: ROOST.r });
    // (The hay, turned so its bale is at the gryphon's back; solid, so you walk round the gryphon, not through it.)
    pieces.push({ kind: 'lm_hay_roost', x: roost.at.x, z: roost.at.z, rot: roost.face, scale: 1, r: ROOST.solid });
  }
  pieces.push({ kind: `t_flag_${colour}`, x: fat.x - Math.sin(fface) * 1.1, z: fat.z - Math.cos(fface) * 1.1, rot: fface + Math.PI / 2, scale: S * 2.2, r: 0 });
  folk.push({ kind: 'folk_man_human', at: fat, face: fface, flight: true });
  let gs = (Math.round(c.x * 7919 + c.z * 104729) >>> 0) || 1;
  const gr = () => { let v: number; [v, gs] = rand(gs); return v; };
  const givers: Vec[] = [], standing = folk.filter(f => !f.walk).map(f => f.at);
  for (let k = 0; k < 600 && !city && givers.length < GIVER_SPOTS; k++) {
    const a = gr() * 6.28, d = 2.5 + gr() * (k < 200 ? 4 : 6), p = { x: c.x + Math.cos(a) * d, z: c.z + Math.sin(a) * d };
    if (!room(p, k < 200 ? 0.7 : 0.2) || [...givers, ...standing].some(g => Math.hypot(g.x - p.x, g.z - p.z) < (givers.includes(g) ? 4 : 1.8))) continue;
    givers.push(p); placed.push({ ...p, rr: 1.2 });
  }
  for (let k = givers.length; !city && k < GIVER_SPOTS; k++) givers.push({ x: c.x + (k - 1) * 2.5, z: c.z + 2.5 }); // (never short of room, but just in case)
  const giverKinds = ['folk_elder_human', 'folk_lady_human', 'folk_cook_human', 'folk_man_dwarf', 'folk_lass_gnome', 'folk_man_human', 'folk_elder_nightelf', 'folk_elder_human', 'folk_knight_dwarf'];
  // (Each settlement's givers are the same people every visit, drawn as themselves: story.ts, `looks`.)
  givers.forEach((g, k) => { const any = giverKinds.splice(Math.floor(gr() * giverKinds.length), 1)[0]; folk.push({ kind: looks?.[k] ?? any, at: g, face: Math.atan2(c.x - g.x, c.z - g.z), giver: k }); });
  // The city's one quest giver, the gate warden (HERALD): just inside the grand north gate, a guard who sends a new
  // character, back from their trainer, on to Lionsford (by the road through the gate, or by gryphon). (No random
  // numbers: the rest of the city as it was.)
  if (grand) {
    const at = { x: grand.at.x + HERALD.side, z: grand.at.z + HERALD.in };
    givers.push(at);
    folk.push({ kind: 'folk_guard_human', at, face: Math.atan2(-HERALD.side, 4), giver: 0 });
  }
  return { name, wide, deep, colour, x: mid.x, z: mid.z, gates: shown, streets, lanes, start, pieces, folk, givers, hearth, flight };
}

/** Where a new character first stands in a settlement (Steve 2026-12-19): at its back, as far from every gate as can
 *  be, facing the square with all three quest givers in view (each in sight past the buildings, ahead of you, all within
 *  OVERLOOK.cone of the way you face as the camera, `back` behind you, sees them, none further than `far`), so the first thing seen
 *  is the quests, not the way out. Null if no spot will do. */
const LOW = /^(t_well|lm_hay)/;
export function overlook(t: Town): { at: Vec; face: number } | null {
  const O = OVERLOOK, gs = t.givers.slice(0, GIVER_SPOTS), solid = t.pieces.filter(q => q.r >= 0.5);
  const tall = solid.filter(q => !LOW.test(q.kind)); // (the camera sees over a well or a gryphon's hay)
  let best: { at: Vec; face: number } | null = null, score = -Infinity;
  for (let x = t.x - t.wide / 2 + O.pad; x <= t.x + t.wide / 2 - O.pad; x += 0.5) for (let z = t.z - t.deep / 2 + O.pad; z <= t.z + t.deep / 2 - O.pad; z += 0.5) {
    const p = { x, z };
    if (!solid.every(q => Math.hypot(q.x - p.x, q.z - p.z) > q.r + O.room)) continue;
    if (gs.some(g => { const d = Math.hypot(g.x - p.x, g.z - p.z); return d < O.near || d > O.far; })) continue;
    if (!gs.every(g => tall.every(q => segDist({ x: q.x, z: q.z }, p, g) > q.r + 0.2))) continue;
    // (Faced at the middle of the three as the camera sees them, from behind you.)
    const mid = { x: gs.reduce((a, g) => a + g.x, 0) / gs.length, z: gs.reduce((a, g) => a + g.z, 0) / gs.length };
    const f0 = Math.atan2(mid.x - p.x, mid.z - p.z), cam = { x: p.x - Math.sin(f0) * O.back, z: p.z - Math.cos(f0) * O.back };
    const off = gs.map(g => Math.atan2(Math.sin(Math.atan2(g.x - cam.x, g.z - cam.z) - f0), Math.cos(Math.atan2(g.x - cam.x, g.z - cam.z) - f0)));
    const lo = Math.min(...off), hi = Math.max(...off);
    const face = f0 + (lo + hi) / 2;
    if (hi - lo > O.cone * 2 || gs.some(g => Math.abs(Math.atan2(Math.sin(Math.atan2(g.x - p.x, g.z - p.z) - face), Math.cos(Math.atan2(g.x - p.x, g.z - p.z) - face))) > O.ahead)) continue; // (each ahead of the way you'll face)
    if (!gs.every(g => tall.every(q => segDist({ x: q.x, z: q.z }, cam, g) > q.r * O.over))) continue; // (nor hidden from the camera by a roof)
    const sc = Math.min(...t.gates.map(g => Math.hypot(g.at.x - p.x, g.at.z - p.z))) - (hi - lo) * 4;
    if (sc > score) { score = sc; best = { at: p, face }; }
  }
  return best;
}

/** In front of a building's door (it faces its street): where to walk up to it. */
export function doorOf(q: { kind: string; x: number; z: number; rot: number }, out = 1.5): Vec {
  const k = /^t_([a-z]+?)(?:_[a-z]+)?$/.exec(q.kind)?.[1] ?? '', dd = (FOOT[k] ? FOOT[k][1] : SIZE[k] ?? 3) + out;
  return { x: q.x + Math.sin(q.rot) * dd, z: q.z + Math.cos(q.rot) * dd };
}
