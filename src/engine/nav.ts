// Finding the way: routes over the world's paths (and the areas' open cells), so the guide arrow points down the way
// you'd walk rather than straight at a target past a ridge or a wall. Pure: a graph per world, cached.
//
// In the forest, anything in a chunk can walk straight to any path point in that chunk (ridges and the areas' walls
// only run along chunk borders), and the paths join the chunks; inside an area, the way is a walk over its open cells,
// and its passages join it to the trails that end at its mouths.
import { CELL, CHUNKS, WORLD, dungeonAt, type Cave, type Zone } from './world';
import type { Vec } from './types';

interface Graph { pts: Vec[]; adj: [number, number][][]; byChunk: Map<string, number[]>; ends: Map<Cave, number[]> }
const graphs = new WeakMap<Zone, Graph>();

const chunkKey = (p: Vec, pad = 0): string[] => {
  // The chunk(s) a point is in (a border point is in both).
  const fx = (p.x + WORLD.hw) / CHUNKS.size, fz = (p.z + WORLD.hh) / CHUNKS.size, out = new Set<string>();
  for (const dx of [-pad, 0, pad]) for (const dz of [-pad, 0, pad]) out.add(`${Math.floor(fx + dx / CHUNKS.size)},${Math.floor(fz + dz / CHUNKS.size)}`);
  return [...out];
};
const dist = (a: Vec, b: Vec) => Math.hypot(a.x - b.x, a.z - b.z);

function graph(z: Zone): Graph {
  const hit = graphs.get(z);
  if (hit) return hit;
  const pts: Vec[] = [], adj: [number, number][][] = [], index = new Map<string, number>();
  const id = (p: Vec) => {
    const k = `${Math.round(p.x * 2)},${Math.round(p.z * 2)}`;
    let n = index.get(k);
    if (n === undefined) { n = pts.length; index.set(k, n); pts.push({ ...p }); adj.push([]); }
    return n;
  };
  for (const path of z.paths) for (let i = 0; i < path.length - 1; i++) {
    const a = id(path[i]), b = id(path[i + 1]), d = dist(path[i], path[i + 1]);
    adj[a].push([b, d]); adj[b].push([a, d]);
  }
  // Forest points by chunk (not those inside an area: the trails' last points, in the passages).
  const byChunk = new Map<string, number[]>(), ends = new Map<Cave, number[]>();
  pts.forEach((p, n) => {
    const dg = dungeonAt(z, p);
    if (dg) { ends.set(dg, [...(ends.get(dg) ?? []), n]); return; }
    for (const k of chunkKey(p, 1)) byChunk.set(k, [...(byChunk.get(k) ?? []), n]);
  });
  const g = { pts, adj, byChunk, ends };
  graphs.set(z, g);
  return g;
}

/** An area's open cells as a grid (1 = open), for walking over quickly. */
const grids = new WeakMap<Cave, { x0: number; z0: number; w: number; h: number; open: Uint8Array }>();
function gridOf(dg: Cave) {
  let g = grids.get(dg);
  if (g) return g;
  const b = dg.box, w = b.cx1 - b.cx0 + 1, h = b.cz1 - b.cz0 + 1, open = new Uint8Array(w * h);
  for (const k of dg.open) { const [cx, cz] = k.split(',').map(Number); if (cx >= b.cx0 && cx <= b.cx1 && cz >= b.cz0 && cz <= b.cz1) open[(cz - b.cz0) * w + cx - b.cx0] = 1; }
  g = { x0: b.cx0, z0: b.cz0, w, h, open };
  grids.set(dg, g);
  return g;
}

/** The walk over an area's open cells from one point to the others: each target's distance and the cell centres on the
 *  way there. (A breadth-first search over the cells, by index: a biome's zone has some ten thousand of them.) */
function cellWalk(dg: Cave, from: Vec) {
  const g = gridOf(dg), idx = (p: Vec) => { const cx = Math.floor(p.x / CELL) - g.x0, cz = Math.floor(p.z / CELL) - g.z0; return cx >= 0 && cx < g.w && cz >= 0 && cz < g.h ? cz * g.w + cx : -1; };
  const prev = new Int32Array(g.w * g.h).fill(-2), start = idx(from), todo = new Int32Array(g.w * g.h);
  let n = 0;
  if (start >= 0) { prev[start] = -1; todo[n++] = start; }
  for (let i = 0; i < n; i++) {
    const c = todo[i], cx = c % g.w, cz = (c - cx) / g.w;
    if (cx > 0 && g.open[c - 1] && prev[c - 1] === -2) { prev[c - 1] = c; todo[n++] = c - 1; }
    if (cx < g.w - 1 && g.open[c + 1] && prev[c + 1] === -2) { prev[c + 1] = c; todo[n++] = c + 1; }
    if (cz > 0 && g.open[c - g.w] && prev[c - g.w] === -2) { prev[c - g.w] = c; todo[n++] = c - g.w; }
    if (cz < g.h - 1 && g.open[c + g.w] && prev[c + g.w] === -2) { prev[c + g.w] = c; todo[n++] = c + g.w; }
  }
  return (to: Vec): { d: number; way: Vec[] } | null => {
    let k = idx(to);
    if (k < 0 || prev[k] === -2) return null;
    const way: Vec[] = [];
    while (k >= 0) { const cx = k % g.w, cz = (k - cx) / g.w; way.unshift({ x: (cx + g.x0 + 0.5) * CELL, z: (cz + g.z0 + 0.5) * CELL }); k = prev[k]; }
    way[way.length - 1] = { ...to };
    let d = 0; for (let i = 1; i < way.length; i++) d += dist(way[i - 1], way[i]);
    return { d, way };
  };
}

/** Where a point joins the graph: forest points in its chunk (walked straight to), or its area's passage ends (walked
 *  over the cells). Each with its cost and the way there. */
function anchors(z: Zone, g: Graph, p: Vec): { n: number; d: number; way: Vec[] }[] {
  const dg = areaAt(z, p);
  if (dg) {
    const walk = cellWalk(dg, p);
    return (g.ends.get(dg) ?? []).flatMap(n => { const w = walk(g.pts[n]); return w ? [{ n, d: w.d, way: w.way.slice(1) }] : []; });
  }
  // (and, at an area's mouth, the trail's points just inside it: else the way in would turn you back out to the trail's
  // last point in the forest first)
  const near = [...g.ends.values()].flat().filter(n => dist(p, g.pts[n]) < MOUTH_REACH);
  return [...(g.byChunk.get(chunkKey(p)[0]) ?? []), ...near].map(n => ({ n, d: dist(p, g.pts[n]), way: [g.pts[n]] }));
}
const MOUTH_REACH = 10;

/** Gloomwood laid out from chunks: its glades and the woods' edges (within 8 m of a glade) walked over as an area's
 *  open cells are, the whole zone one area. */
const glades = new WeakMap<Zone, Cave>();
function forestArea(z: Zone): Cave | undefined {
  const gl = z.glade;
  if (!gl) return undefined;
  let a = glades.get(z);
  if (a) return a;
  const open = new Set<string>();
  for (let j = 0; j < gl.h; j++) for (let i = 0; i < gl.w; i++) if (gl.d[j * gl.w + i] <= 8) open.add(`${gl.x0 + i},${gl.z0 + j}`);
  a = { box: { cx0: gl.x0, cx1: gl.x0 + gl.w - 1, cz0: gl.z0, cz1: gl.z0 + gl.h - 1 }, open } as unknown as Cave;
  glades.set(z, a);
  return a;
}
/** The area a point is in, for finding the way (Gloomwood's glades count as one). */
const areaAt = (z: Zone, p: Vec) => dungeonAt(z, p) ?? forestArea(z);

/** The way from one point to the nearest of some targets: the target reached and the points to walk through (ending at
 *  it), or null if none can be reached. */
export function route(z: Zone, from: Vec, targets: Vec[]): { target: Vec; way: Vec[]; d: number } | null {
  const g = graph(z), here = areaAt(z, from), walk = here ? cellWalk(here, from) : null;
  const sameChunk = (a: Vec, b: Vec) => chunkKey(a)[0] === chunkKey(b)[0];
  // Dijkstra from where you are.
  const best = new Map<number, number>(), prev = new Map<number, number>(), firstWay = new Map<number, Vec[]>();
  const open: [number, number][] = [];
  for (const a of anchors(z, g, from)) { if ((best.get(a.n) ?? Infinity) > a.d) { best.set(a.n, a.d); firstWay.set(a.n, a.way); open.push([a.d, a.n]); } }
  while (open.length) {
    open.sort((a, b) => a[0] - b[0]);
    const [d, n] = open.shift()!;
    if (d > (best.get(n) ?? Infinity)) continue;
    for (const [m, w] of g.adj[n]) if (d + w < (best.get(m) ?? Infinity)) { best.set(m, d + w); prev.set(m, n); open.push([d + w, m]); }
  }
  const chain = (n: number) => {
    const ns: number[] = []; let k: number | undefined = n;
    while (k !== undefined) { ns.unshift(k); k = prev.get(k); }
    return [...(firstWay.get(ns[0]) ?? []).slice(0, -1), ...ns.map(i => g.pts[i])];
  };
  let out: { target: Vec; way: Vec[]; d: number } | null = null;
  for (const t of targets) {
    const there = areaAt(z, t);
    // Straight there (same chunk of forest, or the same area over its cells)...
    if (!here && !there && sameChunk(from, t)) { const d = dist(from, t); if (!out || d < out.d) out = { target: t, way: [t], d }; continue; }
    if (here && there === here) { const w = walk!(t); if (w && (!out || w.d < out.d)) out = { target: t, way: w.way.slice(1), d: w.d }; continue; }
    // ...or over the graph to one of its anchors.
    for (const a of anchors(z, g, t)) {
      const d0 = best.get(a.n);
      if (d0 === undefined) continue;
      const d = d0 + a.d;
      if (!out || d < out.d) out = { target: t, way: [...chain(a.n), ...(there ? [...a.way].reverse().slice(1) : []), t], d };
    }
  }
  return out;
}

/** A point some way along a route (for the arrow to point at: down the way, not at a corner just behind you). */
export function along(from: Vec, way: Vec[], ahead: number): Vec {
  let left = ahead, at = from;
  for (const p of way) {
    const d = dist(at, p);
    if (d >= left) return { x: at.x + (p.x - at.x) * left / d, z: at.z + (p.z - at.z) * left / d };
    left -= d; at = p;
  }
  return at;
}
