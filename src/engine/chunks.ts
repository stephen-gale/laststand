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
// Camps, landmarks, the lair and the yard stay where the map puts them, with clear ground round them.
//
// Pure: no DOM, randomness only from the stream it's handed.
import type { MarkKind } from './landmarks';
import type { Vec } from './types';

/** One designed chunk. `role`: the settlement where you land (on the zone's south edge, never turned), the boss's lair
 *  (in the north row), a set piece (once each, holding a landmark), or a link (as often as needed, between the rest;
 *  at most `max` times). */
export interface ChunkDef { id: string; name: string; role: 'settle' | 'lair' | 'piece' | 'link'; mark?: MarkKind; alt?: boolean; map: string[]; max?: number }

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
  open: Set<string>; road: Set<string>; chasm: Set<string>; alt: Set<string>;
  bridges: { cells: string[]; x: number; z: number; rot: number; len: number }[];
  camps: { x: number; z: number; chunk: number; mark?: MarkKind }[];
  anchors: { kind: MarkKind; x: number; z: number; rot: number; chunk: number }[];
  lair: Vec; yard: Vec; yardCells: Set<string>;
  /** Each chunk's box in cells, inset (for shrines and the like), in `placed` order. */
  rooms: { x: number; z: number; w: number; h: number }[];
}

/** A design's map turned and mirrored (memoised). */
const turned = new Map<string, string[]>();
export function chunkMap(def: ChunkDef, rot: number, flip: boolean): string[] {
  const key = `${def.id}:${rot}:${flip}`, hit = turned.get(key);
  if (hit) return hit;
  const N = CHUNK_CELLS, src = def.map;
  let m = flip ? src.map(r => [...r].reverse().join('')) : [...src];
  for (let k = 0; k < rot; k++) m = Array.from({ length: N }, (_, y) => Array.from({ length: N }, (_, x) => m[N - 1 - x][y]).join('')); // (a quarter turn clockwise)
  turned.set(key, m);
  return m;
}

/** Deal a zone's chunks: the settlement on the south edge (never turned), the lair in the north row, every set piece
 *  (spread out: none beside another), links for the rest (least used first); each turned and mirrored at random. */
export function assemble(r: () => number, deck: ChunkDef[]): Placed[] {
  const W = CHUNK_GRID.w, H = CHUNK_GRID.h, CELLS = W * H;
  const of = (role: ChunkDef['role']) => deck.filter(d => d.role === role);
  const settles = of('settle'), lairs = of('lair'), pieces = of('piece'), links = of('link');
  const shuffle = <T,>(a: T[]) => { for (let k = a.length - 1; k > 0; k--) { const q = Math.floor(r() * (k + 1)); [a[k], a[q]] = [a[q], a[k]]; } return a; };
  const any = <T,>(a: T[]) => a[Math.floor(r() * a.length)];
  for (let attempt = 0; ; attempt++) {
    const want: (ChunkDef | null)[] = Array(CELLS).fill(null);
    const beside = (k: number) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([di, dj]) => { const i = k % W + di, j = Math.floor(k / W) + dj; return i >= 0 && i < W && j >= 0 && j < H && want[j * W + i] && want[j * W + i]!.role !== 'link'; });
    want[(H - 1) * W + 1 + Math.floor(r() * (W - 2))] = any(settles);
    want[Math.floor(r() * W)] = any(lairs);
    let ok = true;
    for (const p of shuffle([...pieces])) {
      const free = shuffle(Array.from({ length: CELLS }, (_, k) => k).filter(k => !want[k] && !beside(k)));
      if (!free.length) { ok = false; break; }
      want[free[0]] = p;
    }
    if (!ok && attempt < 50) continue;
    const used = new Map<string, number>();
    return want.map((def, k) => {
      if (!def) {
        def = shuffle(links.filter(d => (used.get(d.id) ?? 0) < (d.max ?? 99))).sort((a, b) => (used.get(a.id) ?? 0) - (used.get(b.id) ?? 0))[0] ?? any(links);
        used.set(def.id, (used.get(def.id) ?? 0) + 1);
      }
      const still = def.role === 'settle';
      return { def, rot: still ? 0 : Math.floor(r() * 4), flip: r() < 0.5, i: k % W, j: Math.floor(k / W) };
    });
  }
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
export function layChunks(r: () => number, deck: ChunkDef[], box: { cx0: number; cx1: number; cz0: number; cz1: number }): ChunkLayout {
  const N = CHUNK_CELLS, W = CHUNK_GRID.w, H = CHUNK_GRID.h, C = CHUNK_CELL, GW = W * N, GH = H * N;
  const placed = assemble(r, deck), maps = placed.map(p => chunkMap(p.def, p.rot, p.flip));
  const origin = { cx: Math.floor((box.cx0 + box.cx1 + 1 - GW) / 2), cz: Math.floor((box.cz0 + box.cz1 + 1 - GH) / 2) };
  const seed = Math.floor(r() * 2147483647), wx = smooth(seed, 7), wz = smooth(seed ^ 0x5bd1e995, 7), wx2 = smooth(seed ^ 0x2545f491, 3), wz2 = smooth(seed ^ 0x6c078965, 3), rim = smooth(seed ^ 0x1b873593, 5);
  const key = (gx: number, gy: number) => `${origin.cx + gx},${origin.cz + gy}`;
  const at = (gx: number, gy: number) => { const p = Math.floor(gy / N) * W + Math.floor(gx / N); return { n: p, ch: maps[p][gy % N][gx % N] }; };
  const open = new Set<string>(), chasm = new Set<string>(), alt = new Set<string>(), bridgeCells = new Set<string>(), yardCells = new Set<string>();
  // Near a bridge the warp fades out, so the gorge meets the bridge square on.
  const spans: [number, number][] = [];
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) if (at(gx, gy).ch === 'b') spans.push([gx, gy]);
  const fade = (gx: number, gy: number) => { let d = 99; for (const [x, y] of spans) d = Math.min(d, Math.hypot(x - gx, y - gy)); return Math.max(0, Math.min(1, (d - 1.5) / 6)); };
  const altN = smooth(seed ^ 0x3c6ef372, 6), altMid = placed.filter(p => p.def.alt).map(p => [p.i * N + N / 2, p.j * N + N / 2]);
  const rock: boolean[] = new Array(GW * GH).fill(false), fixed: boolean[] = new Array(GW * GH).fill(false);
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
    const edge = Math.min(gx, gy, GW - 1 - gx, GH - 1 - gy), deep = RIM.min + (RIM.max - RIM.min) * (rim(gx, gy) * 0.5 + 0.5);
    rock[gy * GW + gx] = edge < deep || src.ch === '#';
  }
  // Tidy the warp's crumbs: a lone rock cell goes, a lone hole in rock fills (the rim kept).
  const near = (gx: number, gy: number) => { let n = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if ((dx || dy)) { const x = gx + dx, y = gy + dy; if (x < 0 || y < 0 || x >= GW || y >= GH || rock[y * GW + x]) n++; } return n; };
  const tidy = rock.map((v, n) => { if (fixed[n]) return v; const gx = n % GW, gy = Math.floor(n / GW), m = near(gx, gy); return v ? m >= 2 : m >= 7; });
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) { const n = gy * GW + gx, k = key(gx, gy); if (chasm.has(k)) continue; if (!tidy[n]) open.add(k); }
  // Clear ground round every camp, landmark and the lair, where the map put them (not warped), and the yard.
  const camps: ChunkLayout['camps'] = [], marks: { kind: MarkKind; x: number; z: number; chunk: number }[] = [], rooms: ChunkLayout['rooms'] = [];
  let lair: Vec | null = null;
  const mid = (gx: number, gy: number) => ({ x: (origin.cx + gx + 0.5) * C, z: (origin.cz + gy + 0.5) * C });
  const clear = (gx: number, gy: number, rad: number) => { for (let dy = -rad; dy <= rad; dy++) for (let dx = -rad; dx <= rad; dx++) if (dx * dx + dy * dy <= rad * rad + 1) { const x = gx + dx, y = gy + dy; if (x > 0 && y > 0 && x < GW - 1 && y < GH - 1 && !chasm.has(key(x, y))) open.add(key(x, y)); } };
  placed.forEach(p => rooms.push({ x: origin.cx + p.i * N + 3, z: origin.cz + p.j * N + 3, w: N - 6, h: N - 6 }));
  for (let gy = 0; gy < GH; gy++) for (let gx = 0; gx < GW; gx++) {
    const { n, ch } = at(gx, gy), def = placed[n].def;
    if (ch === 'C') { clear(gx, gy, 2); camps.push({ ...mid(gx, gy), chunk: n, ...(def.mark ? { mark: def.mark } : {}) }); }
    else if (ch === 'L' && def.mark) { clear(gx, gy, 3); marks.push({ kind: def.mark, ...mid(gx, gy), chunk: n }); }
    else if (ch === 'B') { clear(gx, gy, 3); lair = mid(gx, gy); }
    else if (ch === 'T') clear(gx, gy, 1);
  }
  // The settlement's yard: the middle of its cells.
  const ys = [...yardCells].map(k => k.split(',').map(Number));
  const yard = { x: (Math.min(...ys.map(a => a[0])) + Math.max(...ys.map(a => a[0])) + 1) / 2 * C, z: (Math.min(...ys.map(a => a[1])) + Math.max(...ys.map(a => a[1])) + 1) / 2 * C };
  // Whatever can't be walked to from the settlement is rock.
  const DIR = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const cellOf = (p: Vec) => `${Math.floor(p.x / C)},${Math.floor(p.z / C)}`, startK = cellOf(yard), seen = new Set([startK]), todo = [startK];
  while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of DIR) { const k = `${x + dx},${y + dz}`; if (open.has(k) && !seen.has(k)) { seen.add(k); todo.push(k); } } }
  for (const k of [...open]) if (!seen.has(k)) open.delete(k);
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
  const road = roads([{ x: yard.x, z: yard.z - (Math.max(...ys.map(a => a[1])) - Math.min(...ys.map(a => a[1])) + 1) / 2 * C - C }, ...anchors, ...(lair ? [lair] : [])], open, bridgeCells, smooth(seed ^ 0x7f4a7c15, 4));
  return { placed, origin, open, road, chasm, alt, bridges, camps: camps.filter(reached), anchors, lair: lair ?? yard, yard, yardCells, rooms };
}

/** The roads: from the first point (the settlement's gate) to each of the rest in turn, nearest first, each the
 *  cheapest walk over open ground (dear beside rock, a little wander from noise, cheap along a road already laid and
 *  over bridges), so they join into one network and keep to the middle of the ground; two cells wide. */
function roads(stops: Vec[], open: Set<string>, bridges: Set<string>, wander: (x: number, z: number) => number): Set<string> {
  const C = CHUNK_CELL, cell = (p: Vec) => [Math.floor(p.x / C), Math.floor(p.z / C)] as const, k = (x: number, z: number) => `${x},${z}`;
  const road = new Set<string>(), from = cell(stops[0]);
  const rocky = (x: number, z: number) => { let n = 0; for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) if (!open.has(k(x + dx, z + dz))) n++; return n; };
  const cost = new Map<string, number>();
  const step = (x: number, z: number) => { const kk = k(x, z); let c = cost.get(kk); if (c === undefined) { c = bridges.has(kk) ? 0.4 : 1 + rocky(x, z) * 0.6 + (wander(x, z) * 0.5 + 0.5) * 1.5; cost.set(kk, c); } return road.has(kk) ? Math.min(c, 0.35) : c; };
  const rest = stops.slice(1).sort((a, b) => Math.hypot(a.x - stops[0].x, a.z - stops[0].z) - Math.hypot(b.x - stops[0].x, b.z - stops[0].z));
  for (const goal of rest) {
    const g = cell(goal), gk = k(g[0], g[1]);
    if (!open.has(gk)) continue;
    // Dijkstra on a small binary heap.
    const dist = new Map<string, number>([[k(from[0], from[1]), 0]]), prev = new Map<string, string>(), heap: [number, number, number][] = [[0, from[0], from[1]]];
    const push = (e: [number, number, number]) => { heap.push(e); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
    const pop = () => { const top = heap[0], last = heap.pop()!; if (heap.length) { heap[0] = last; let i = 0; for (;;) { const a = 2 * i + 1, b = a + 1; let m = i; if (a < heap.length && heap[a][0] < heap[m][0]) m = a; if (b < heap.length && heap[b][0] < heap[m][0]) m = b; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; };
    while (heap.length) {
      const [d, x, z] = pop(), kk = k(x, z);
      if (d > (dist.get(kk) ?? Infinity)) continue;
      if (kk === gk) break;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
        const nx = x + dx, nz = z + dz, nk = k(nx, nz);
        if (!open.has(nk) || (dx && dz && (!open.has(k(x + dx, z)) || !open.has(k(x, z + dz))))) continue;
        const nd = d + step(nx, nz) * (dx && dz ? 1.414 : 1);
        if (nd < (dist.get(nk) ?? Infinity)) { dist.set(nk, nd); prev.set(nk, kk); push([nd, nx, nz]); }
      }
    }
    for (let at: string | undefined = gk; at; at = prev.get(at)) {
      const [x, z] = at.split(',').map(Number);
      road.add(at);
      // (Two cells wide: the neighbour on the side the noise leans to.)
      const side = wander(x * 3, z * 3) > 0 ? [1, 0] : [0, 1];
      if (open.has(k(x + side[0], z + side[1]))) road.add(k(x + side[0], z + side[1]));
    }
  }
  return road;
}
