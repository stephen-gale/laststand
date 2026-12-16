// Hand-built chunks (Steve, 2026-12-16: "larger but fewer chunks, more intentionally designed with paths, landmarks,
// bridges"): a zone laid out from a deck of designed pieces, each a 22 × 22 cell map (88 m square), shuffled, turned and
// mirrored and fitted together afresh every flight on a 5 × 4 grid, so a zone keeps its places but never the same layout.
//
// A map's letters:
//   #  rock (solid)            .  open ground            =  road (open, drawn on the ground)
//   _  chasm (not walkable, drawn deep)                   b  bridge (open: the way over a chasm)
//   C  a camp                  L  the chunk's landmark (its `mark`), facing its nearest camp
//   B  the boss's lair         T  the settlement's yard (the settle chunk only: kept flat and clear)
//
// Each side of a chunk is read in thirds (7, 8 and 7 cells): a third that's mostly rock is closed, one with road or
// bridge in it is a way through; neighbouring chunks must match, third for third, and the zone's outer edge is closed.
// So roads and canyons run on across the joins whichever way each piece is turned.
//
// Pure: no DOM, randomness only from the stream it's handed.
import type { MarkKind } from './landmarks';
import type { Vec } from './types';

/** One designed chunk. `role`: the settlement where you land (on the zone's south edge, never turned), the boss's lair
 *  (in the far half), a set piece (once each, holding a landmark), or a link (as often as needed, between the rest). */
export interface ChunkDef { id: string; name: string; role: 'settle' | 'lair' | 'piece' | 'link'; mark?: MarkKind; alt?: boolean; map: string[]; max?: number } // max: a link used at most this often in a zone

/** Cells to a chunk's side, metres to a cell, and the grid of chunks in a zone. */
export const CHUNK_CELLS = 22, CHUNK_CELL = 4, CHUNK_GRID = { w: 5, h: 4 };
/** How deep a chasm is drawn (m). */
export const CHASM_DEPTH = 7;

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
  /** Each chunk's middle and box in cells (for shrines and the like), in `placed` order. */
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

/** A side's thirds: 'X' closed, 'R' a way through, 'V' chasm, 'O' open ground. Sides read west to east (north and
 *  south) or north to south (west and east), so facing sides of neighbours compare straight. */
const THIRDS = [[0, 7], [7, 15], [15, 22]] as const;
function third(s: string): string {
  if ([...s].filter(c => c === '#').length > s.length / 2) return 'X';
  if ([...s].filter(c => c === '_').length > s.length / 2) return 'V';
  return /[=b]/.test(s) ? 'R' : 'O';
}
const sides = new WeakMap<string[], { n: string; e: string; s: string; w: string }>();
export function sockets(m: string[]): { n: string; e: string; s: string; w: string } {
  const hit = sides.get(m);
  if (hit) return hit;
  const N = CHUNK_CELLS, col = (x: number) => m.map(r => r[x]).join('');
  const side = (line: string) => THIRDS.map(([a, b]) => third(line.slice(a, b))).join('');
  const out = { n: side(m[0]), s: side(m[N - 1]), w: side(col(0)), e: side(col(N - 1)) };
  sides.set(m, out);
  return out;
}

/** Fit a zone together from a deck. First the ways between chunks: a random tree joining every chunk (the settlement on
 *  the south edge, opening north only), with a few more ways for loops; that gives each chunk the sides it must be
 *  open on. Then the settlement, the lair (in the north half), every set piece (spread out: none beside another if it
 *  can be helped) and links go where their shape fits, each turned and mirrored to match; links least used first.
 *  Retried until everything fits (it takes a few tries at most). */
export function assemble(r: () => number, deck: ChunkDef[]): Placed[] {
  const W = CHUNK_GRID.w, H = CHUNK_GRID.h, CELLS = W * H, closed = 'XXX';
  const of = (role: ChunkDef['role']) => deck.filter(d => d.role === role);
  const settles = of('settle'), lairs = of('lair'), pieces = of('piece'), links = of('link');
  const shuffle = <T,>(a: T[]) => { for (let k = a.length - 1; k > 0; k--) { const q = Math.floor(r() * (k + 1)); [a[k], a[q]] = [a[q], a[k]]; } return a; };
  const ways = (def: ChunkDef): [number, boolean][] => def.role === 'settle' ? [[0, false], [0, true]] : [0, 1, 2, 3].flatMap(rot => [[rot, false], [rot, true]] as [number, boolean][]);
  const SIDES = ['n', 'e', 's', 'w'] as const, STEP = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  /** The ways of laying a design that are open on exactly these sides. */
  const lays = (def: ChunkDef, open: boolean[]) => ways(def).filter(([rot, flip]) => { const s = sockets(chunkMap(def, rot, flip)); return SIDES.every((d, k) => (s[d] !== closed) === open[k]); });
  for (let attempt = 0; attempt < 500; attempt++) {
    // The ways: a random tree from the settlement, then a few more.
    const si = 1 + Math.floor(r() * (W - 2)), start = (H - 1) * W + si;
    const open = Array.from({ length: CELLS }, () => [false, false, false, false]);
    const join = (k: number, d: number) => { const q = k + STEP[d][1] * W + STEP[d][0]; open[k][d] = true; open[q][(d + 2) % 4] = true; };
    const near = (k: number, d: number) => { const i = k % W + STEP[d][0], j = Math.floor(k / W) + STEP[d][1]; return i >= 0 && i < W && j >= 0 && j < H ? j * W + i : -1; };
    const inTree = new Set([start]), edge: [number, number][] = [];
    join(start, 0); inTree.add(start - W);
    const grow = (k: number) => { for (let d = 0; d < 4; d++) { const q = near(k, d); if (q >= 0 && q !== start && !inTree.has(q)) edge.push([k, d]); } };
    grow(start - W);
    while (edge.length) {
      const [k, d] = edge.splice(Math.floor(r() * edge.length), 1)[0], q = near(k, d);
      if (inTree.has(q)) continue;
      join(k, d); inTree.add(q); grow(q);
    }
    for (let k = 0; k < CELLS; k++) for (const d of [1, 2]) { const q = near(k, d); if (q >= 0 && k !== start && q !== start && !open[k][d] && r() < 0.22) join(k, d); }
    // What goes where: the settlement, the lair, the set pieces, then links.
    const want: (ChunkDef | null)[] = Array(CELLS).fill(null), lay: ([number, boolean] | null)[] = Array(CELLS).fill(null);
    const put = (k: number, def: ChunkDef) => { const l = lays(def, open[k]); if (!l.length) return false; want[k] = def; lay[k] = shuffle(l)[0]; return true; };
    if (!put(start, settles[Math.floor(r() * settles.length)])) continue;
    const north = shuffle(Array.from({ length: CELLS }, (_, k) => k).filter(k => Math.floor(k / W) < H / 2));
    if (!north.some(k => put(k, lairs[Math.floor(r() * lairs.length)]))) continue;
    let ok = true;
    for (const p of shuffle([...pieces])) {
      const free = shuffle(Array.from({ length: CELLS }, (_, k) => k).filter(k => !want[k] && lays(p, open[k]).length));
      const apart = free.find(k => [0, 1, 2, 3].every(d => { const q = near(k, d); return q < 0 || !want[q] || want[q]!.role === 'link'; }));
      const k = apart ?? free[0];
      if (k === undefined) { ok = false; break; }
      put(k, p);
    }
    if (!ok) continue;
    const used = new Map<string, number>();
    for (let k = 0; k < CELLS && ok; k++) {
      if (want[k]) continue;
      const fit = shuffle(links.filter(d => (used.get(d.id) ?? 0) < (d.max ?? 99) && lays(d, open[k]).length)).sort((a, b) => (used.get(a.id) ?? 0) - (used.get(b.id) ?? 0));
      if (!fit.length) { ok = false; break; }
      put(k, fit[0]); used.set(fit[0].id, (used.get(fit[0].id) ?? 0) + 1);
    }
    if (!ok) continue;
    const placed = want.map((def, k) => ({ def: def!, rot: lay[k]![0], flip: lay[k]![1], i: k % W, j: Math.floor(k / W) }));
    // (Neighbours' facing sides must match third for third: they do when every open side is the same kind of way.)
    const match = placed.every(p => {
      const s = sockets(chunkMap(p.def, p.rot, p.flip));
      return SIDES.every((d, n) => { const q = near(p.j * W + p.i, n); return q < 0 ? s[d] === closed : s[d] === sockets(chunkMap(placed[q].def, placed[q].rot, placed[q].flip))[SIDES[(n + 2) % 4]]; });
    });
    if (match) return placed;
  }
  throw new Error('chunks: no layout fits this deck');
}

/** Lay a zone out from its deck: the chunks fitted together, then read cell by cell. The grid sits in the middle of
 *  the zone's box (`box` in cells), whatever's round it rock. */
export function layChunks(r: () => number, deck: ChunkDef[], box: { cx0: number; cx1: number; cz0: number; cz1: number }): ChunkLayout {
  const N = CHUNK_CELLS, W = CHUNK_GRID.w, H = CHUNK_GRID.h, C = CHUNK_CELL;
  const placed = assemble(r, deck);
  const origin = { cx: Math.floor((box.cx0 + box.cx1 + 1 - W * N) / 2), cz: Math.floor((box.cz0 + box.cz1 + 1 - H * N) / 2) };
  const open = new Set<string>(), road = new Set<string>(), chasm = new Set<string>(), alt = new Set<string>(), bridgeCells = new Set<string>(), yardCells = new Set<string>();
  const camps: ChunkLayout['camps'] = [], marks: { kind: MarkKind; x: number; z: number; chunk: number }[] = [], rooms: ChunkLayout['rooms'] = [];
  let lair: Vec | null = null;
  const mid = (cx: number, cz: number) => ({ x: (cx + 0.5) * C, z: (cz + 0.5) * C });
  placed.forEach((p, n) => {
    const m = chunkMap(p.def, p.rot, p.flip), x0 = origin.cx + p.i * N, z0 = origin.cz + p.j * N;
    rooms.push({ x: x0 + 3, z: z0 + 3, w: N - 6, h: N - 6 });
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const ch = m[y][x], cx = x0 + x, cz = z0 + y, k = `${cx},${cz}`;
      if (p.def.alt) alt.add(k);
      if (ch === '#') continue;
      if (ch === '_') { chasm.add(k); continue; }
      open.add(k);
      if (ch === '=') road.add(k);
      else if (ch === 'b') bridgeCells.add(k);
      else if (ch === 'T') yardCells.add(k);
      else if (ch === 'C') camps.push({ ...mid(cx, cz), chunk: n, ...(p.def.mark ? { mark: p.def.mark } : {}) });
      else if (ch === 'L' && p.def.mark) marks.push({ kind: p.def.mark, ...mid(cx, cz), chunk: n });
      else if (ch === 'B') lair = mid(cx, cz);
    }
  });
  // The settlement's yard: the middle of its cells.
  const ys = [...yardCells].map(k => k.split(',').map(Number));
  const yard = { x: (Math.min(...ys.map(a => a[0])) + Math.max(...ys.map(a => a[0])) + 1) / 2 * C, z: (Math.min(...ys.map(a => a[1])) + Math.max(...ys.map(a => a[1])) + 1) / 2 * C };
  // Whatever can't be walked to from the settlement is rock.
  const startK = `${Math.floor(yard.x / C)},${Math.floor(yard.z / C)}`, seen = new Set([startK]), todo = [startK];
  while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = `${x + dx},${y + dz}`; if (open.has(k) && !seen.has(k)) { seen.add(k); todo.push(k); } } }
  for (const k of [...open]) if (!seen.has(k)) { open.delete(k); road.delete(k); }
  const reached = (p: Vec) => open.has(`${Math.floor(p.x / C)},${Math.floor(p.z / C)}`);
  // Each landmark faces its nearest camp in its own chunk.
  const anchors = marks.filter(reached).map(mk => {
    const near = camps.filter(c => c.chunk === mk.chunk).sort((a, b) => Math.hypot(a.x - mk.x, a.z - mk.z) - Math.hypot(b.x - mk.x, b.z - mk.z))[0];
    return { ...mk, rot: near ? Math.atan2(near.x - mk.x, near.z - mk.z) : 0 };
  });
  // The bridges: each run of bridge cells, along its longer side.
  const bridges: ChunkLayout['bridges'] = [], done = new Set<string>();
  for (const k of [...bridgeCells].sort()) {
    if (done.has(k)) continue;
    const run = [k], q = [k]; done.add(k);
    while (q.length) { const [x, y] = q.pop()!.split(',').map(Number); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const o = `${x + dx},${y + dz}`; if (bridgeCells.has(o) && !done.has(o)) { done.add(o); run.push(o); q.push(o); } } }
    const xs = run.map(o => Number(o.split(',')[0])), zs = run.map(o => Number(o.split(',')[1]));
    const sx = Math.max(...xs) - Math.min(...xs) + 1, sz = Math.max(...zs) - Math.min(...zs) + 1;
    bridges.push({ cells: run, x: (Math.min(...xs) + Math.max(...xs) + 1) / 2 * C, z: (Math.min(...zs) + Math.max(...zs) + 1) / 2 * C, rot: sz >= sx ? 0 : Math.PI / 2, len: Math.max(sx, sz) * C });
  }
  return { placed, origin, open, road, chasm, alt, bridges, camps: camps.filter(reached), anchors, lair: lair ?? yard, yard, yardCells, rooms };
}
