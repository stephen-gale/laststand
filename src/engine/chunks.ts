// Hand-built chunks (Steve, 2026-12-16: "larger but fewer chunks, more intentionally designed with paths, landmarks,
// bridges"; then "an open world feel where it's not obvious it's made up by a grid ... not a labyrinth"): a zone laid
// out from a deck of designed pieces, each a 22 × 22 cell map (88 m square), shuffled, turned and mirrored afresh every
// flight on a 5 × 4 grid. The pieces are open country with their own rock, landmarks and camps, and sit next to anything:
// the ground is read through a smooth warp (up to WARP cells), so the seams and every straight edge bend away and
// a mesa can spill over into the next chunk; the roads aren't in the maps but found afterwards, across the whole zone,
// from the settlement to every landmark and the lair.
//
// A map's letters:
//   #  rock (solid)            .  open ground
//   _  chasm (not walkable, drawn deep; never warped)     b  bridge over it (open; never warped)
//   C  a camp                  L  the chunk's landmark (its `mark`), facing its nearest camp
//   B  the boss's lair         T  the settlement's yard (the settle chunk only: kept flat and clear)
//   ~  water, shallow (open: the swamp's pools, the cove's shallows)
//   v  deep water or lava (not walkable; drawn as the zone draws its `lava`: the peaks' lava, the cove's sea)
// Camps, landmarks, the lair and the yard stay where the map puts them, with clear ground round them.
//
// Pure: no DOM, randomness only from the stream it's handed.
import type { MarkKind } from './landmarks';
import { SIDE_STEP, type ZonePlan, type Side } from './plans';
import type { ZoneKind } from './world';
import type { Vec } from './types';
import { SETTLEMENT, SIDE_OUT, gateAt } from './town';

/** One designed chunk. `role`: the settlement where you land (on the zone's south edge, never turned), the boss's lair
 *  (in the north row), a set piece (once each, holding a landmark), or a link (as often as needed, between the rest;
 *  at most `max` times). */
export interface ChunkDef { id: string; name: string; role: 'settle' | 'lair' | 'piece' | 'link'; mark?: MarkKind | string; alt?: boolean; map: string[]; max?: number;
  /** A shore chunk (the cove's): drawn with its sea to the north, laid only along the zone's sea, turned to face it (a
   *  planned zone's `sea` sides; otherwise the north edge, never turned, only mirrored). When
   *  a deck has any, the north row is all shore and the lair goes in the row below. */
  edge?: 'north' }

/** Cells to a chunk's side, metres to a cell, and the grid of chunks in a zone. */
export const CHUNK_CELLS = 22, CHUNK_CELL = 4, CHUNK_GRID = { w: 5, h: 4 };
/** How deep a chasm is drawn (m); how far (cells) the ground is warped; how deep (cells) the rock round the zone runs. */
export const CHASM_DEPTH = 7, WARP = 3.5, RIM = { min: 1, max: 4 };

/** A chunk as laid: which design, turned `rot` quarter turns clockwise after mirroring east to west if `flip`. */
export interface Placed { def: ChunkDef; rot: number; flip: boolean; i: number; j: number }

/** What a chunked zone hands the rest of the world (all in cells "cx,cz" and metres). */
export interface ChunkLayout {
  placed: Placed[];
  /** The cells of the first chunk (its top-left, the grid's west and north edge). */
  origin: { cx: number; cz: number };
  open: Set<string>; road: Set<string>; chasm: Set<string>; alt: Set<string>; water: Set<string>; lava: Set<string>;
  /** The rock that is the maps' own (`#`), not the rim round the zone: a zone whose rock is woods may let you walk in it. */
  inner: Set<string>;
  bridges: { cells: string[]; x: number; z: number; rot: number; len: number }[];
  camps: { x: number; z: number; chunk: number; mark?: string }[];
  anchors: { kind: string; x: number; z: number; rot: number; chunk: number }[];
  /** The roads as walked: each a line of cell middles, from the settlement's gate out. */
  routes: Vec[][];
  lair: Vec; yard: Vec; yardCells: Set<string>;
  /** The settlement's gates: one on each side a pass lies toward (Steve, 2026-12-17: the gates face the way you walk in), `toward` the pass. */
  gates: { side: Side; toward: Vec; at: Vec }[];
  /** The ways out to the neighbouring zones (a planned zone's): `at` the mouth on the zone's edge, `land` where you
   *  arrive walking in from there, facing `face`. */
  exits: ChunkExit[];
  /** Each chunk's box in cells, inset (for shrines and the like), in `placed` order. */
  rooms: { x: number; z: number; w: number; h: number }[];
}

export interface ChunkExit { to: ZoneKind; side: Side; at: Vec; land: Vec; face: number; cells: string[] }
/** How wide (cells) the way out through the zone's edge is, and how far in (cells) you land walking in. */
export const EXIT = { wide: 3, land: 7 };

/** A design's map turned and mirrored (memoised per design: ids like 'lair' or 'round' recur from deck to deck, so keyed
 *  by id alone one zone's chunk would be drawn in another's and a seed's layout would hang on which zone was laid first). */
const turned = new WeakMap<ChunkDef, Map<string, string[]>>();
export function chunkMap(def: ChunkDef, rot: number, flip: boolean): string[] {
  let mine = turned.get(def);
  if (!mine) turned.set(def, mine = new Map());
  const key = `${rot}:${flip}`, hit = mine.get(key);
  if (hit) return hit;
  const N = CHUNK_CELLS, src = def.map;
  let m = flip ? src.map(r => [...r].reverse().join('')) : [...src];
  for (let k = 0; k < rot; k++) m = Array.from({ length: N }, (_, y) => Array.from({ length: N }, (_, x) => m[N - 1 - x][y]).join('')); // (a quarter turn clockwise)
  mine.set(key, m);
  return m;
}

/** Deal a zone's chunks: the settlement on the south edge (never turned), the lair in the north row, every set piece
 *  (spread out: none beside another), links for the rest (least used first); each turned and mirrored at random. */
export function assemble(r: () => number, deck: ChunkDef[], plan?: ZonePlan): Placed[] {
  const W = CHUNK_GRID.w, H = CHUNK_GRID.h, CELLS = W * H;
  // (A planned zone (plans.ts): every slot's chunk as the plan says, only turned and mirrored from the zone's own fixed stream.)
  if (plan) return plan.slots.map((slot, k) => {
    const def = deck.find(d => d.id === slot.id);
    if (!def) throw new Error(`no chunk "${slot.id}" in the deck`);
    const i = k % W, j = Math.floor(k / W), rot = def.role === 'settle' ? 0 : def.edge ? shoreTurn(plan.sea, i, j) : Math.floor(r() * 4);
    return { def, rot, flip: r() < 0.5, i, j };
  });
  const of = (role: ChunkDef['role']) => deck.filter(d => d.role === role);
  const settles = of('settle'), lairs = of('lair'), pieces = of('piece'), links = of('link').filter(d => !d.edge), shores = of('link').filter(d => d.edge);
  const shore = deck.some(d => d.edge), north = (k: number) => k < W; // (a shore deck's north row is all shore)
  const shuffle = <T,>(a: T[]) => { for (let k = a.length - 1; k > 0; k--) { const q = Math.floor(r() * (k + 1)); [a[k], a[q]] = [a[q], a[k]]; } return a; };
  const any = <T,>(a: T[]) => a[Math.floor(r() * a.length)];
  for (let attempt = 0; ; attempt++) {
    const want: (ChunkDef | null)[] = Array(CELLS).fill(null);
    const beside = (k: number) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([di, dj]) => { const i = k % W + di, j = Math.floor(k / W) + dj; return i >= 0 && i < W && j >= 0 && j < H && want[j * W + i] && want[j * W + i]!.role !== 'link'; });
    want[(H - 1) * W + 1 + Math.floor(r() * (W - 2))] = any(settles);
    want[(shore ? W : 0) + Math.floor(r() * W)] = any(lairs);
    let ok = true;
    // (Set pieces apart where they can be: none beside another, unless there are too many to keep apart.)
    for (const p of shuffle([...pieces])) {
      const fits = (k: number) => !want[k] && (!shore || north(k) === !!p.edge);
      const free = shuffle(Array.from({ length: CELLS }, (_, k) => k).filter(k => fits(k) && !beside(k)));
      const spot = free[0] ?? (attempt >= 30 ? shuffle(Array.from({ length: CELLS }, (_, k) => k).filter(fits))[0] : undefined);
      if (spot === undefined) { ok = false; break; }
      want[spot] = p;
    }
    if (!ok && attempt < 60) continue;
    const used = new Map<string, number>();
    return want.map((def, k) => {
      if (!def) {
        const from = shore && north(k) ? shores : links;
        def = shuffle(from.filter(d => (used.get(d.id) ?? 0) < (d.max ?? 99))).sort((a, b) => (used.get(a.id) ?? 0) - (used.get(b.id) ?? 0))[0] ?? any(from);
        used.set(def.id, (used.get(def.id) ?? 0) + 1);
      }
      const still = def.role === 'settle' || !!def.edge;
      return { def, rot: still ? 0 : Math.floor(r() * 4), flip: r() < 0.5, i: k % W, j: Math.floor(k / W) };
    });
  }
}

/** How far a shore chunk at slot (i, j) turns (quarter turns clockwise) to face its zone's sea: the first of the sea's
 *  sides that the slot lies on (the north, unturned, when there's none). */
function shoreTurn(sea: Side[] | undefined, i: number, j: number): number {
  const on: Record<Side, [boolean, number]> = { n: [j === 0, 0], e: [i === CHUNK_GRID.w - 1, 1], s: [j === CHUNK_GRID.h - 1, 2], w: [i === 0, 3] };
  for (const side of sea ?? []) if (on[side][0]) return on[side][1];
  return 0;
}

/** Smooth noise over cells (a value lattice every `g` cells, eased between), -1..1, from a seed. */
function smooth(seed: number, g: number) {
  const h = (i: number, j: number) => {
    let x = (Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(seed, 1274126177)) | 0;
    x = Math.imul(x ^ (x >>> 13), 1103515245); x ^= x >>> 16;
    return (x >>> 0) / 4294967296 * 2 - 1;
  };
  return (x: number, z: number) => {
    const fx = x / g, fz = z / g, i = Math.floor(fx), j = Math.floor(fz), u = fx - i, w = fz - j, su = u * u * (3 - 2 * u), sw = w * w * (3 - 2 * w);
    const a = h(i, j), b = h(i + 1, j), c = h(i, j + 1), d = h(i + 1, j + 1);
    return a + (b - a) * su + (c - a) * sw + (a - b - c + d) * su * sw;
  };
}

/** Lay a zone out from its deck: the chunks dealt, the ground read through the warp, the rock round the edge, the
 *  roads found. The grid sits in the middle of the zone's box (`box` in cells), whatever's round it rock. */
/** How many cells a settlement gate's road runs straight out before it may turn, and what a step through a wooded
 *  zone's woods costs a road on top of open ground's (it keeps to the glades where it can). */
const GATE_ROAD = 3, WOODS_ROAD = 4;

export function layChunks(r: () => number, deck: ChunkDef[], box: { cx0: number; cx1: number; cz0: number; cz1: number }, markR: (k: string) => number = () => 8, lairR = 3, plan?: ZonePlan, woodland = false): ChunkLayout {
  const N = CHUNK_CELLS, W = CHUNK_GRID.w, H = CHUNK_GRID.h, C = CHUNK_CELL, GW = W * N, GH = H * N;
  const placed = assemble(r, deck, plan), maps = placed.map(p => chunkMap(p.def, p.rot, p.flip));
  const origin = { cx: Math.floor((box.cx0 + box.cx1 + 1 - GW) / 2), cz: Math.floor((box.cz0 + box.cz1 + 1 - GH) / 2) };
  const seed = Math.floor(r() * 2147483647), wx = smooth(seed, 7), wz = smooth(seed ^ 0x5bd1e995, 7), wx2 = smooth(seed ^ 0x2545f491, 3), wz2 = smooth(seed ^ 0x6c078965, 3), rim = smooth(seed ^ 0x1b873593, 5);
  const key = (gx: number, gy: number) => `${origin.cx + gx},${origin.cz + gy}`;
  const at = (gx: number, gy: number) => { const p = Math.floor(gy / N) * W + Math.floor(gx / N); return { n: p, ch: maps[p][gy % N][gx % N] }; };
  const open = new Set<string>(), chasm = new Set<string>(), water = new Set<string>(), lava = new Set<string>(), alt = new Set<string>(), bridgeCells = new Set<string>(), yardCells = new Set<string>();
  // Near a bridge the warp fades out, so the gorge meets the bridge square on.
  const spans: [number, number][] = [];
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) if (at(gx, gy).ch === 'b') spans.push([gx, gy]);
  const fade = (gx: number, gy: number) => { let d = 99; for (const [x, y] of spans) d = Math.min(d, Math.hypot(x - gx, y - gy)); return Math.max(0, Math.min(1, (d - 1.5) / 6)); };
  const altN = smooth(seed ^ 0x3c6ef372, 6), altMid = placed.filter(p => p.def.alt).map(p => [p.i * N + N / 2, p.j * N + N / 2]);
  const rock: boolean[] = new Array(GW * GH).fill(false), fixed: boolean[] = new Array(GW * GH).fill(false), rimmed: boolean[] = new Array(GW * GH).fill(false);
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) {
    const k = key(gx, gy), here = at(gx, gy), f = fade(gx, gy);
    // (The ground as it lies under the warp; markers just where they're drawn.)
    const sx = Math.max(0, Math.min(GW - 1, Math.round(gx + (wx(gx, gy) * WARP + wx2(gx, gy) * 0.8) * f))), sy = Math.max(0, Math.min(GH - 1, Math.round(gy + (wz(gx, gy) * WARP + wz2(gx, gy) * 0.8) * f)));
    const src = at(sx, sy);
    // (Desolace country lies in a ragged round patch on its chunk, not the chunk's square.)
    if (altMid.some(([x, y]) => Math.hypot(x - gx, y - gy) < 12 + altN(gx, gy) * 5)) alt.add(k);
    if (here.ch === 'b') { bridgeCells.add(k); fixed[gy * GW + gx] = true; continue; }
    if (src.ch === '_' || src.ch === 'b') { if (!'CLBT'.includes(here.ch)) { chasm.add(k); fixed[gy * GW + gx] = true; continue; } }
    if (here.ch === 'T') yardCells.add(k);
    if ('CLBT'.includes(here.ch)) { fixed[gy * GW + gx] = true; continue; }
    // (Deep water or lava runs on to the zone's edge: the cove's sea meets the horizon, not a rim of rock.)
    if (src.ch === 'v') { lava.add(k); fixed[gy * GW + gx] = true; continue; }
    const edge = Math.min(gx, gy, GW - 1 - gx, GH - 1 - gy), deep = RIM.min + (RIM.max - RIM.min) * (rim(gx, gy) * 0.5 + 0.5);
    rock[gy * GW + gx] = edge < deep || src.ch === '#'; rimmed[gy * GW + gx] = edge < deep;
    if (src.ch === '~') water.add(k);
  }
  // Tidy the warp's crumbs: a lone rock cell goes, a lone hole in rock fills (the rim kept).
  const near = (gx: number, gy: number) => { let n = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if ((dx || dy)) { const x = gx + dx, y = gy + dy; if (x < 0 || y < 0 || x >= GW || y >= GH || rock[y * GW + x]) n++; } return n; };
  const tidy = rock.map((v, n) => { if (fixed[n]) return v; const gx = n % GW, gy = Math.floor(n / GW), m = near(gx, gy); return v ? m >= 2 : m >= 7; });
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) { const n = gy * GW + gx, k = key(gx, gy); if (chasm.has(k) || lava.has(k)) continue; if (!tidy[n]) open.add(k); else water.delete(k); }
  // Clear ground round every camp, landmark and the lair, where the map put them (not warped), and the yard.
  const camps: ChunkLayout['camps'] = [], marks: { kind: string; x: number; z: number; chunk: number }[] = [], rooms: ChunkLayout['rooms'] = [];
  let lair: Vec | null = null;
  const mid = (gx: number, gy: number) => ({ x: (origin.cx + gx + 0.5) * C, z: (origin.cz + gy + 0.5) * C });
  const clear = (gx: number, gy: number, rad: number, dry = true) => { for (let dy = -rad; dy <= rad; dy++) for (let dx = -rad; dx <= rad; dx++) if (dx * dx + dy * dy <= rad * rad + 1) { const x = gx + dx, y = gy + dy, k = key(x, y); if (x > 0 && y > 0 && x < GW - 1 && y < GH - 1 && !chasm.has(k) && !(lava.has(k) && !dry)) { open.add(k); lava.delete(k); if (dry) water.delete(k); } } };
  placed.forEach(p => rooms.push({ x: origin.cx + p.i * N + 3, z: origin.cz + p.j * N + 3, w: N - 6, h: N - 6 }));
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) {
    const { n, ch } = at(gx, gy), def = placed[n].def;
    if (ch === 'C') { clear(gx, gy, 1); clear(gx, gy, 2, false); camps.push({ ...mid(gx, gy), chunk: n, ...(def.mark ? { mark: def.mark } : {}) }); }
    else if (ch === 'L' && def.mark) { clear(gx, gy, Math.ceil(markR(def.mark) / C) + 1, false); marks.push({ kind: def.mark, ...mid(gx, gy), chunk: n }); }
    else if (ch === 'B') { clear(gx, gy, lairR); lair = mid(gx, gy); }
    else if (ch === 'T') clear(gx, gy, 1);
  }
  // The settlement's yard: the middle of its cells.
  const ys = [...yardCells].map(k => k.split(',').map(Number));
  const yard = { x: (Math.min(...ys.map(a => a[0])) + Math.max(...ys.map(a => a[0])) + 1) / 2 * C, z: (Math.min(...ys.map(a => a[1])) + Math.max(...ys.map(a => a[1])) + 1) / 2 * C };
  // The ways out (a planned zone's): from the middle of the slot's edge straight out through the rim to the zone's box
  // edge, EXIT.wide cells across, then on into the slot until open ground is met, so the road can reach it.
  const exits: ChunkExit[] = [], key2 = (cx: number, cz: number) => `${cx},${cz}`;
  for (const ex of plan?.exits ?? []) {
    const i = ex.slot % W, j = Math.floor(ex.slot / W), [dx, dz] = SIDE_STEP[ex.side];
    // (The mouth's middle on the box's edge, and the line in from it.)
    const midGx = dx ? (dx > 0 ? GW - 1 : 0) : i * N + Math.floor(N / 2), midGy = dz ? (dz > 0 ? GH - 1 : 0) : j * N + Math.floor(N / 2);
    const mcx = origin.cx + midGx, mcz = origin.cz + midGy;
    const ecx = dx > 0 ? box.cx1 : dx < 0 ? box.cx0 : mcx, ecz = dz > 0 ? box.cz1 : dz < 0 ? box.cz0 : mcz;
    const cells: string[] = [], half = Math.floor(EXIT.wide / 2);
    let reach = 0;
    for (let t = 0; ; t++) {
      const cx = ecx - dx * t, cz = ecz - dz * t;
      const inGrid = cx >= origin.cx && cz >= origin.cz && cx < origin.cx + GW && cz < origin.cz + GH;
      let opened = 0;
      for (let w = -half; w <= half; w++) { const k = key2(cx + (dz ? w : 0), cz + (dx ? w : 0)); if (open.has(k)) opened++; open.add(k); lava.delete(k); chasm.delete(k); water.delete(k); cells.push(k); }
      if (inGrid && opened === EXIT.wide) reach++;
      if (reach >= 2 || t > N) break;
    }
    const at = { x: (ecx + 0.5) * C, z: (ecz + 0.5) * C }, land = { x: (ecx - dx * EXIT.land + 0.5) * C, z: (ecz - dz * EXIT.land + 0.5) * C };
    const line: string[] = [];
    for (let t = 0; t <= EXIT.land + 1; t++) { const k = key2(ecx - dx * t, ecz - dz * t); open.add(k); lava.delete(k); chasm.delete(k); water.delete(k); line.push(k); }
    exits.push({ to: ex.to, side: ex.side, at, land, face: Math.atan2(-dx, -dz), cells: line });
  }
  // The settlement's gates (Steve, 2026-12-17: "Have the gates of the settlements to match the direction players will
  // walk to find it"): one on each side of its walls that a pass lies toward (the north when there's none), the way
  // out of each cut through whatever stands in front of it, and the roads leaving from them.
  // (Steve, 2026-12-19: "The map isn't designed well around the Ossuary now with all those roads in a circle": each gate
  // stands where the way to its pass really leaves the settlement, the cheapest walk out to the pass over the ground as
  // it lies (through woods, dearer, in a wooded zone), not merely on the side the pass lies toward.)
  const woodsAt = (k: string, gx: number, gy: number) => woodland && gx > 0 && gy > 0 && gx < GW - 1 && gy < GH - 1 && !rimmed[gy * GW + gx] && !open.has(k) && !chasm.has(k) && !lava.has(k);
  const leave = (to: Vec): { side: Side; toward: Vec } | null => {
    const n = GW * GH, at = (p: Vec) => { const x = Math.floor(p.x / C) - origin.cx, y = Math.floor(p.z / C) - origin.cz; return x < 0 || y < 0 || x >= GW || y >= GH ? -1 : y * GW + x; };
    const cost = new Float64Array(n);
    for (let i = 0; i < n; i++) { const gx = i % GW, gy = Math.floor(i / GW), k = key(gx, gy); cost[i] = open.has(k) && !lava.has(k) && !chasm.has(k) ? (water.has(k) ? 4 : 1) : woodsAt(k, gx, gy) ? 1 + WOODS_ROAD : -1; }
    const a = at(yard), b = at(to);
    if (a < 0 || b < 0) return null;
    const dist = new Float64Array(n).fill(Infinity), prev = new Int32Array(n).fill(-1), q: [number, number][] = [[0, a]];
    dist[a] = 0;
    while (q.length) {
      let m = 0; for (let j = 1; j < q.length; j++) if (q[j][0] < q[m][0]) m = j;
      const [d, i] = q[m]; q[m] = q[q.length - 1]; q.pop();
      if (d > dist[i]) continue;
      if (i === b) break;
      const x = i % GW, y = Math.floor(i / GW);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= GW || Y >= GH) continue; const j = Y * GW + X, c = j === b ? 1 : cost[j]; if (c < 0 || d + c >= dist[j]) continue; dist[j] = d + c; prev[j] = i; q.push([d + c, j]); }
    }
    if (dist[b] === Infinity) return null;
    const path: number[] = []; for (let i = b; i >= 0; i = prev[i]) path.unshift(i);
    const hw = SETTLEMENT.wide / 2 + C, hd = SETTLEMENT.deep / 2 + C;
    for (const i of path) {
      const p = { x: (origin.cx + i % GW + 0.5) * C, z: (origin.cz + Math.floor(i / GW) + 0.5) * C }, ox = (p.x - yard.x) / hw, oz = (p.z - yard.z) / hd;
      if (Math.abs(ox) < 1 && Math.abs(oz) < 1) continue;
      return { side: Math.abs(ox) >= Math.abs(oz) ? (ox > 0 ? 'e' : 'w') : oz > 0 ? 's' : 'n', toward: p };
    }
    return null;
  };
  const gates: ChunkLayout['gates'] = [], gateOf: number[] = []; // (gateOf: which gate each exit's road leaves by)
  for (const e of exits.length ? exits : [{ land: { x: yard.x, z: yard.z - 99 } }]) {
    const dx = (e.land.x - yard.x) / SETTLEMENT.wide, dz = (e.land.z - yard.z) / SETTLEMENT.deep;
    const out = exits.length ? leave(e.land) : null;
    const side: Side = out?.side ?? (Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 'e' : 'w') : dz > 0 ? 's' : 'n'), toward = out?.toward ?? e.land;
    const had = gates.findIndex(g => g.side === side);
    gateOf.push(had >= 0 ? had : gates.length);
    if (had >= 0) continue;
    const at = gateAt(yard, side, toward, SETTLEMENT.wide, SETTLEMENT.deep), o = SIDE_OUT[side];
    gates.push({ side, toward, at });
    for (let t = 0; t <= 5; t++) for (const w of [-1, 0]) {
      const cx = Math.floor((at.x + o.x * (t + 0.5) * C) / C) + (o.z ? w : 0), cz = Math.floor((at.z + o.z * (t + 0.5) * C) / C) + (o.x ? w : 0);
      if (cx <= origin.cx || cz <= origin.cz || cx >= origin.cx + GW - 1 || cz >= origin.cz + GH - 1) continue;
      const k = key2(cx, cz); if (chasm.has(k)) continue;
      open.add(k); lava.delete(k);
    }
  }
  // Whatever can't be walked to from the settlement is rock.
  const DIR = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const cellOf = (p: Vec) => `${Math.floor(p.x / C)},${Math.floor(p.z / C)}`, startK = cellOf(yard), seen = new Set([startK]), todo = [startK];
  const flood = () => { while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of DIR) { const k = `${x + dx},${y + dz}`; if (open.has(k) && !seen.has(k)) { seen.add(k); todo.push(k); } } } };
  flood();
  // (The lair must be reached: if the warp shut it in, a way two cells wide is cut to the nearest ground that is.)
  const lairAt = lair as Vec | null;
  if (lairAt && !seen.has(cellOf(lairAt))) {
    const [lx, lz] = cellOf(lairAt).split(',').map(Number);
    let best = startK, bd = Infinity;
    for (const k of seen) { const [x, z] = k.split(',').map(Number), d = Math.hypot(x - lx, z - lz); if (d < bd) { bd = d; best = k; } }
    const [bx, bz] = best.split(',').map(Number), n = Math.ceil(bd);
    for (let t = 0; t <= n; t++) { const x = Math.round(lx + (bx - lx) * t / n), z = Math.round(lz + (bz - lz) * t / n); for (const [dx, dz] of [[0, 0], [1, 0], [0, 1]]) { const k = `${x + dx},${z + dz}`; if (!chasm.has(k)) { open.add(k); lava.delete(k); if (!seen.has(k)) { seen.add(k); todo.push(k); } } } }
    flood();
  }
  for (const k of [...open]) if (!seen.has(k)) { open.delete(k); water.delete(k); } // (shallows cut off go with them)
  const reached = (p: Vec) => open.has(cellOf(p));
  // Each landmark faces its nearest camp in its own chunk.
  const anchors = marks.filter(reached).map(mk => {
    const near = camps.filter(c => c.chunk === mk.chunk).sort((a, b) => Math.hypot(a.x - mk.x, a.z - mk.z) - Math.hypot(b.x - mk.x, b.z - mk.z))[0];
    return { ...mk, rot: near ? Math.atan2(near.x - mk.x, near.z - mk.z) : 0 };
  });
  // The bridges: each run of bridge cells, along its longer side.
  const bridges: ChunkLayout['bridges'] = [], done = new Set<string>();
  for (const k of [...bridgeCells].sort()) {
    if (done.has(k) || !open.has(k)) continue;
    const run = [k], q = [k]; done.add(k);
    while (q.length) { const [x, y] = q.pop()!.split(',').map(Number); for (const [dx, dz] of DIR) { const o = `${x + dx},${y + dz}`; if (bridgeCells.has(o) && !done.has(o)) { done.add(o); run.push(o); q.push(o); } } }
    const xs = run.map(o => Number(o.split(',')[0])), zs = run.map(o => Number(o.split(',')[1]));
    const sx = Math.max(...xs) - Math.min(...xs) + 1, sz = Math.max(...zs) - Math.min(...zs) + 1;
    bridges.push({ cells: run, x: (Math.min(...xs) + Math.max(...xs) + 1) / 2 * C, z: (Math.min(...zs) + Math.max(...zs) + 1) / 2 * C, rot: sz >= sx ? 0 : Math.PI / 2, len: Math.max(sx, sz) * C });
  }
  // (In a wooded zone the roads may cut through the woods, dearer than open ground, as Duskwood's road runs under the
  // trees: the woods-to-be, every inner cell. Those they cut become open ground.)
  const through = new Set<string>();
  if (woodland) for (let gy = 1; gy < GH - 1; gy++) for (let gx = 1; gx < GW - 1; gx++) { const k = key(gx, gy); if (!rimmed[gy * GW + gx] && !open.has(k) && !chasm.has(k) && !lava.has(k)) through.add(k); }
  // (Each gate's road leaves it straight, GATE_ROAD cells out, before it turns.)
  const ahead = (g: { side: Side; at: Vec }, t: number) => { const o = SIDE_OUT[g.side]; return [-1, 0].map(w => key2(Math.floor((g.at.x + o.x * (t + 0.5) * C) / C) + (o.z ? w : 0), Math.floor((g.at.z + o.z * (t + 0.5) * C) / C) + (o.x ? w : 0))); };
  const reach = gates.map(g => { for (let u = 0; u <= GATE_ROAD; u++) for (const k of ahead(g, u)) if (through.has(k)) { through.delete(k); open.add(k); } return GATE_ROAD; });
  const fronts = gates.map((g, n) => ({ x: g.at.x + SIDE_OUT[g.side].x * C * (reach[n] + 0.5), z: g.at.z + SIDE_OUT[g.side].z * C * (reach[n] + 0.5) }));
  const { road, routes } = roads([...fronts, ...exits.map(e => e.land), ...anchors, ...(lair ? [lair] : [])], open, bridgeCells, water, smooth(seed ^ 0x7f4a7c15, 4), origin, GW, GH, fronts.length, exits.map((_, k) => gateOf[k]), through);
  for (const k of road) if (through.has(k)) open.add(k);
  gates.forEach((g, n) => { for (let t = 0; t <= reach[n]; t++) for (const k of ahead(g, t)) if (open.has(k)) road.add(k); });
  // (The road runs on from each exit's landing out through its mouth.)
  for (const e of exits) for (const k of e.cells) if (open.has(k)) road.add(k);
  const inner = new Set<string>();
  for (let gy = 1; gy < GH - 1; gy++) for (let gx = 1; gx < GW - 1; gx++) { const k = key(gx, gy); if (!rimmed[gy * GW + gx] && !open.has(k) && !chasm.has(k) && !lava.has(k)) inner.add(k); }
  return { placed, origin, open, road, routes, chasm, alt, water, lava, inner, bridges, camps: camps.filter(reached), anchors, lair: lair ?? yard, yard, yardCells, rooms, exits, gates };
}

/** The roads: from the first point (the settlement's gate) to each of the rest in turn, nearest first, each the
 *  cheapest walk over open ground (dear beside rock, a little wander from noise, cheap over bridges, dear through
 *  water), each walked back from its end to the nearest road already laid, so they join
 *  into one network and keep to the middle of the ground; two cells wide. (On flat arrays over the grid: it runs every flight.)
 *  The first stops after the gates are the passes, `tie` naming the gate each lies toward: each gate's first pass is
 *  walked back to that gate itself, so no gate's road out leads nowhere (Steve, 2026-12-19: "The path ... leads straight
 *  into nothing"). */
function roads(stops: Vec[], open: Set<string>, bridges: Set<string>, water: Set<string>, wander: (x: number, z: number) => number, origin: { cx: number; cz: number }, GW: number, GH: number, sources = 1, tie: number[] = [], through = new Set<string>()): { road: Set<string>; routes: Vec[][] } {
  const C = CHUNK_CELL, n = GW * GH, idx = (p: Vec) => { const x = Math.floor(p.x / C) - origin.cx, y = Math.floor(p.z / C) - origin.cz; return x < 0 || y < 0 || x >= GW || y >= GH ? -1 : y * GW + x; };
  const key = (i: number) => `${origin.cx + i % GW},${origin.cz + Math.floor(i / GW)}`;
  const ok = new Uint8Array(n);
  for (let i = 0; i < n; i++) if (open.has(key(i)) || through.has(key(i))) ok[i] = 1;
  // (What a step onto each cell costs: rock within two cells, water, the noise; a bridge cheap.)
  const base = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    if (!ok[i]) continue;
    const x = i % GW, y = Math.floor(i / GW), k = key(i);
    let rock = 0;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= GW || Y >= GH || !open.has(key(Y * GW + X))) rock++; }
    base[i] = bridges.has(k) ? 0.4 : 1 + rock * 0.6 + (water.has(k) ? 3 : 0) + (through.has(k) ? WOODS_ROAD : 0) + (wander(origin.cx + x, origin.cz + y) * 0.5 + 0.5) * 1.5;
  }
  // (The first `sources` stops are where the roads leave from: the settlement's gates.)
  const onRoad = new Uint8Array(n), from = idx(stops[0]);
  // (The passes first, nearest first, each from the gate that faces it: the zone's main roads, as WoW's run from its
  // town to its ways out (Steve, 2026-12-19: "major roads"); then the landmarks and the lair, nearest first, on narrower
  // tracks off the nearest road.)
  const far = (a: Vec) => Math.hypot(a.x - stops[0].x, a.z - stops[0].z), passes = stops.slice(sources, sources + tie.length);
  const rest = [...passes.sort((a, b) => far(a) - far(b)), ...stops.slice(sources + tie.length).sort((a, b) => far(a) - far(b))];
  const gateOf = new Map(stops.slice(sources, sources + tie.length).map((p, k) => [p, tie[k]]));
  const dist = new Float64Array(n), prev = new Int32Array(n), heapD: number[] = [], heapI: number[] = [];
  const push = (d: number, i: number) => { heapD.push(d); heapI.push(i); let c = heapD.length - 1; while (c > 0) { const p = (c - 1) >> 1; if (heapD[p] <= heapD[c]) break; [heapD[p], heapD[c]] = [heapD[c], heapD[p]]; [heapI[p], heapI[c]] = [heapI[c], heapI[p]]; c = p; } };
  const pop = () => { const d = heapD[0], i = heapI[0], ld = heapD.pop()!, li = heapI.pop()!; if (heapD.length) { heapD[0] = ld; heapI[0] = li; let c = 0; for (;;) { const a = 2 * c + 1, b = a + 1; let m = c; if (a < heapD.length && heapD[a] < heapD[m]) m = a; if (b < heapD.length && heapD[b] < heapD[m]) m = b; if (m === c) break; [heapD[m], heapD[c]] = [heapD[c], heapD[m]]; [heapI[m], heapI[c]] = [heapI[c], heapI[m]]; c = m; } } return [d, i]; };
  const STEP = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  const road = new Set<string>(), routes: Vec[][] = [], mid = (i: number): Vec => ({ x: (origin.cx + i % GW + 0.5) * C, z: (origin.cz + Math.floor(i / GW) + 0.5) * C });
  if (from < 0 || !ok[from]) return { road, routes };
  onRoad[from] = 1;
  for (const p of stops.slice(1, sources)) { const i = idx(p); if (i >= 0 && ok[i]) onRoad[i] = 1; }
  // (The cheapest walk from cell g back to the first cell that's `end`, or -1: `prev` then leads from it back to g.)
  const walk = (g: number, end: (i: number) => boolean) => {
    dist.fill(Infinity); prev.fill(-1); heapD.length = 0; heapI.length = 0;
    dist[g] = 0; push(0, g);
    while (heapD.length) {
      const [d, i] = pop();
      if (d > dist[i]) continue;
      if (end(i)) return i;
      const x = i % GW, y = Math.floor(i / GW);
      for (const [dx, dy] of STEP) {
        const X = x + dx, Y = y + dy;
        if (X < 0 || Y < 0 || X >= GW || Y >= GH) continue;
        const j = Y * GW + X;
        if (!ok[j] || (dx && dy && (!ok[y * GW + X] || !ok[Y * GW + x]))) continue;
        const nd = d + base[j] * (dx && dy ? 1.414 : 1);
        if (nd < dist[j]) { dist[j] = nd; prev[j] = i; push(nd, j); }
      }
    }
    return -1;
  };
  // (Lay the walk found, from `hit` back to g, two cells wide: the neighbour on the side the noise leans to.)
  const lay = (hit: number, g: number, wide = true) => {
    const line: Vec[] = [], cells: number[] = [];
    for (let i = hit, n = 0; i >= 0; i = prev[i], n++) {
      if (n % 2 === 0 || i === g) line.push(mid(i));
      onRoad[i] = 1; road.add(key(i)); cells.push(i);
      const x = i % GW, y = Math.floor(i / GW), sx = x + (wander((origin.cx + x) * 3, (origin.cz + y) * 3) > 0 ? 1 : 0), sy = y + (sx === x ? 1 : 0);
      if (wide && sx < GW && sy < GH && ok[sy * GW + sx]) { onRoad[sy * GW + sx] = 1; road.add(key(sy * GW + sx)); }
      if (i === g) break;
    }
    routes.push(line);
    return cells;
  };
  const cellsTo = new Map<Vec, number[]>();
  for (const goal of rest) {
    // (From the goal back to the nearest of the roads laid so far, the settlement's gate first: they join up.)
    const g = idx(goal);
    if (g < 0 || !ok[g]) continue;
    const gi = gateOf.get(goal), own = gi === undefined ? -1 : idx(stops[gi]);
    // (A pass to its own gate, unless another pass got there first or the gate's front is shut off.)
    let hit = own >= 0 && ok[own] && !road.has(key(own)) ? walk(g, i => i === own) : -1;
    if (hit < 0) hit = walk(g, i => onRoad[i] === 1);
    if (hit >= 0) cellsTo.set(goal, lay(hit, g, gi !== undefined));
  }
  // (Steve, 2026-12-19: "The path ... leads straight into nothing." A gate that no road left by, its pass's road having
  // joined another, gets its own: from the gate on to the road to the pass it faces (`tie`: each pass's gate), or to
  // the nearest road should that pass have none.)
  for (let gi = 0; gi < sources; gi++) {
    const g = idx(stops[gi]);
    if (g < 0 || !ok[g]) continue;
    const x = g % GW, y = Math.floor(g / GW);
    if ([-1, 0, 1].some(dy => [-1, 0, 1].some(dx => road.has(key((y + dy) * GW + x + dx))))) continue;
    const k = tie.indexOf(gi), mine = new Set(k >= 0 ? cellsTo.get(stops[sources + k]) ?? [] : []);
    const hit = walk(g, mine.size ? i => mine.has(i) : i => i !== g && road.has(key(i)));
    if (hit >= 0) lay(hit, g);
  }
  return { road, routes };
}
