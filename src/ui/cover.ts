// Ground cover: the small things underfoot that make the wild feel alive (Steve, 2026-12-14: "more floor level foliage"):
// grass, ferns, flowers, clover, pebbles, twigs and fallen leaves, each zone its own (the plains thick with grass and
// wildflowers, Moonwood's ferns and glowing flowers, the haunted woods' dead grass and leaf litter, the canyons' dry scrub,
// the snowfields' tufts poking through drifts, the peaks' cinders, the cove's dune grass and shells...).
//
// It's only for show (nothing collides with it), so it lives here rather than in the engine: placed by a hash of the
// zone's seed and the cell, so it's the same every time you pass. The pieces are built here from a handful of triangles
// each, hand-painted in vertex colours (dark at the root, light at the tip), and every chunk's cover is merged into one
// mesh: one draw call a chunk, drawn thick near the warrior and thinned further off, no shadows cast. Grass
// and ferns sway a little in the wind; the glowing things (Moonwood's flowers, the cave's crystals, the peaks' cinders)
// light themselves.
import * as THREE from 'three';
import { CELL, cellProps, dungeonAt, openness, zone, type Zone } from '../engine/world';
import { inTown } from '../engine/town';
import { COVER_DENSITY, GFX } from './gfx';

const CHUNK = 24, LOAD = 38, PER_FRAME = 2;
/** Past LOAD, out to FAR (by the Ground cover setting), a thinned ring of it drawn bigger (Steve 2026-12-19, matching
 *  WoW: a meadow reads as grassy to the trees, not only round your feet). */
const FAR: Record<string, number> = { off: 0, low: LOAD, medium: 60, full: 76 }, FAR_SHARE = 0.28, FAR_SCALE = 1.5;
const farOut = () => Math.max(LOAD, FAR[GFX.cover] ?? LOAD);

// ---- the pieces ----

/** A piece: loose triangles (drawn from both sides, lit as if facing up, so a blade looks the same from either side). */
interface Piece { pos: number[]; nrm: number[]; col: number[]; sway: number[]; glow: number[] }
type V3 = [number, number, number];
const lin = (hex: string): V3 => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
const mixc = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

class Build {
  p: Piece = { pos: [], nrm: [], col: [], sway: [], glow: [] };
  private s: number;
  constructor(seed: number, private h = 0.5, private glowing = 0, private stiff = false) { this.s = seed * 7919 + 13; }
  r() { this.s = (this.s * 16807) % 2147483647; return (this.s - 1) / 2147483646; }
  /** A triangle; `up` 1 lights it as if facing straight up (foliage), 0 by its own face (stones). */
  tri(a: V3, b: V3, c: V3, ca: V3, cb: V3, cc: V3, up = 0.8, glow = this.glowing) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    let l = Math.hypot(n[0], n[1], n[2]) || 1; n = n.map(x => x / l);
    if (n[1] < 0) n = n.map(x => -x);
    n = [n[0] * (1 - up), n[1] * (1 - up) + up, n[2] * (1 - up)]; l = Math.hypot(n[0], n[1], n[2]); n = n.map(x => x / l);
    for (const [q, cq] of [[a, ca], [b, cb], [c, cc]] as [V3, V3][]) {
      this.p.pos.push(...q); this.p.nrm.push(...n); this.p.col.push(...cq);
      this.p.sway.push(this.stiff ? 0 : Math.min(1, Math.max(0, q[1] / this.h)) ** 1.5); this.p.glow.push(glow);
    }
  }
  /** A blade from `root`, leaning along `dir` (unit, xz), `h` tall, `w` wide at the root, bent `bend`. */
  blade(root: V3, dir: [number, number], h: number, w: number, bend: number, c0: V3, c1: V3) {
    // (One triangle: cheap enough to have thousands in view.)
    const px = -dir[1] * w, pz = dir[0] * w;
    const t: V3 = [root[0] + dir[0] * bend * h, root[1] + h * (1 - bend * 0.25), root[2] + dir[1] * bend * h];
    this.tri([root[0] - px, root[1], root[2] - pz], [root[0] + px, root[1], root[2] + pz], t, c0, c0, c1);
  }
  around(rad: number): [V3, [number, number]] {
    const a = this.r() * 6.283, d = Math.sqrt(this.r()) * rad, b = this.r() * 6.283;
    return [[Math.cos(a) * d, 0, Math.sin(a) * d], [Math.cos(b), Math.sin(b)]];
  }
}

/** A tuft of grass: `n` blades up to `h` tall. */
function grass(seed: number, n: number, h: number, base: string, tip: string, spread = 0.22, w = 0.06): Piece {
  const g = new Build(seed, h), c0 = lin(base), c1 = lin(tip);
  for (let k = 0; k < n; k++) {
    const [root, dir] = g.around(spread), hh = h * (0.5 + g.r() * 0.5);
    // (each blade a shade of its own)
    const s = 0.85 + g.r() * 0.3;
    g.blade(root, dir, hh, w * (0.8 + g.r() * 0.4), 0.25 + g.r() * 0.45, c0.map(x => x * s) as V3, c1.map(x => x * s) as V3);
  }
  return g.p;
}

/** A few flowers on stems over a couple of leaves: star-shaped heads, `petal` round a `centre`. */
function flowers(seed: number, n: number, h: number, petal: string, centre: string, stem = '#3d6b2a', glow = 0): Piece {
  const g = new Build(seed, h), cs = lin(stem), cp = lin(petal), cc = lin(centre), cl = mixc(cs, lin('#9bd070'), 0.3);
  for (let k = 0; k < 2; k++) { const [root, dir] = g.around(0.08); g.blade(root, dir, h * 0.45, 0.05, 0.6, cs, cl); }
  for (let k = 0; k < n; k++) {
    const [root, dir] = g.around(0.14), hh = h * (0.7 + g.r() * 0.3), lean = 0.12 * hh;
    const top: V3 = [root[0] + dir[0] * lean, hh, root[2] + dir[1] * lean];
    g.tri([root[0] - 0.012, 0, root[2]], [root[0] + 0.012, 0, root[2]], top, cs, cs, cs);
    const r = 0.065 + g.r() * 0.03, a0 = g.r() * 6.28; // (five petals, a triangle each)
    for (let i = 0; i < 5; i++) {
      const a = a0 + i / 5 * 6.283, at = (b: number): V3 => [top[0] + Math.cos(b) * r, top[1] + 0.012, top[2] + Math.sin(b) * r];
      g.tri(top, at(a - 0.42), at(a + 0.42), cc, cp, cp, 1, glow);
    }
  }
  return g.p;
}

/** A fern: fronds arching out from the middle, broad in the middle and pointed at the tip, with a rib down each. */
function fern(seed: number, n: number, len: number, dark: string, light: string, glow = 0): Piece {
  const g = new Build(seed, len * 0.45, glow), c0 = lin(dark), c1 = lin(light);
  for (let k = 0; k < n; k++) {
    const a = (k + g.r() * 0.5) / n * 6.283, d: [number, number] = [Math.cos(a), Math.sin(a)], L = len * (0.75 + g.r() * 0.35);
    const px = -d[1], pz = d[0], S = 3, spine: V3[] = [];
    for (let i = 0; i <= S; i++) { const t = i / S; spine.push([d[0] * L * t, L * (0.55 * Math.sin(t * 2.6)) * 0.75 + 0.02, d[1] * L * t]); }
    for (let i = 0; i < S; i++) {
      const t0 = i / S, t1 = (i + 1) / S, w0 = L * 0.2 * Math.sin(Math.PI * (0.15 + t0 * 0.85)), w1 = i === S - 1 ? 0 : L * 0.2 * Math.sin(Math.PI * (0.15 + t1 * 0.85));
      const a0 = spine[i], a1 = spine[i + 1], ca = mixc(c0, c1, t0), cb = mixc(c0, c1, t1);
      const l0: V3 = [a0[0] + px * w0, a0[1] - w0 * 0.25, a0[2] + pz * w0], r0: V3 = [a0[0] - px * w0, a0[1] - w0 * 0.25, a0[2] - pz * w0];
      const l1: V3 = [a1[0] + px * w1, a1[1] - w1 * 0.25, a1[2] + pz * w1], r1: V3 = [a1[0] - px * w1, a1[1] - w1 * 0.25, a1[2] - pz * w1];
      const dk = ca.map(x => x * 0.7) as V3;
      g.tri(a0, l0, a1, dk, ca, cb); if (w1) g.tri(l0, l1, a1, ca, cb, cb); else g.tri(l0, a1, a1, ca, cb, cb);
      g.tri(a0, a1, r0, dk, cb, ca); if (w1) g.tri(r0, a1, r1, ca, cb, cb);
    }
  }
  return g.p;
}

/** Big leaves on short stalks (the jungle's floor), each folded along its midrib. */
function broadleaf(seed: number, n: number, len: number, dark: string, light: string): Piece {
  const g = new Build(seed, len * 0.5), c0 = lin(dark), c1 = lin(light);
  for (let k = 0; k < n; k++) {
    const a = (k + g.r() * 0.6) / n * 6.283, d = [Math.cos(a), Math.sin(a)], L = len * (0.7 + g.r() * 0.4), px = -d[1], pz = d[0];
    const base: V3 = [d[0] * L * 0.15, L * 0.35, d[1] * L * 0.15], tip: V3 = [d[0] * L, L * 0.22, d[1] * L];
    const mid: V3 = [d[0] * L * 0.55, L * 0.42, d[1] * L * 0.55], w = L * 0.24;
    const l: V3 = [mid[0] + px * w, mid[1] - w * 0.35, mid[2] + pz * w], r: V3 = [mid[0] - px * w, mid[1] - w * 0.35, mid[2] - pz * w];
    g.tri([0, 0, 0], [d[0] * 0.02 + px * 0.015, 0, d[1] * 0.02 + pz * 0.015], base, c0, c0, c0);
    g.tri(base, l, mid, c0, c1, mixc(c0, c1, 0.6)); g.tri(base, mid, r, c0, mixc(c0, c1, 0.6), c1);
    g.tri(mid, l, tip, mixc(c0, c1, 0.6), c1, c1); g.tri(mid, tip, r, mixc(c0, c1, 0.6), c1, c1);
  }
  return g.p;
}

/** A low rosette of round leaves (clover, moss): flat on the ground. */
function rosette(seed: number, n: number, rad: number, dark: string, light: string, spots = 3): Piece {
  const g = new Build(seed, 1, 0, true), c0 = lin(dark), c1 = lin(light);
  for (let s = 0; s < spots; s++) {
    const [o] = g.around(0.22);
    for (let k = 0; k < n; k++) {
      const a = (k + g.r() * 0.4) / n * 6.283, R = rad * (0.7 + g.r() * 0.5), y = 0.025 + g.r() * 0.02;
      const c: V3 = [o[0], 0.015, o[2]], p: V3[] = [];
      for (let i = 0; i <= 3; i++) { const b = a - 0.5 + i / 3; p.push([o[0] + Math.cos(b) * R * (i % 3 ? 1 : 0.8), y + (i % 3 ? 0.01 : 0), o[2] + Math.sin(b) * R * (i % 3 ? 1 : 0.8)]); }
      for (let i = 0; i < 3; i++) g.tri(c, p[i], p[i + 1], c0, c1, c1, 1);
    }
  }
  return g.p;
}

/** A few stones half sunk in the ground, lighter on top (`cap`: snow or ash on them; `glow`: cinders glowing in the cracks). */
function pebbles(seed: number, n: number, size: number, dark: string, light: string, cap?: string, glow?: string): Piece {
  const g = new Build(seed, 1, 0, true), c0 = lin(dark), c1 = lin(light), cc = cap ? lin(cap) : c1, cg = glow ? lin(glow) : c0;
  for (let k = 0; k < n; k++) {
    const [o] = g.around(0.3), R = size * (0.5 + g.r() * 0.7), H = R * (0.45 + g.r() * 0.4), S = 5, a0 = g.r() * 6.28;
    const ring: V3[] = [], top: V3 = [o[0] + (g.r() - 0.5) * R * 0.3, H, o[2] + (g.r() - 0.5) * R * 0.3];
    for (let i = 0; i < S; i++) { const a = a0 + i / S * 6.283, rr = R * (0.75 + g.r() * 0.45); ring.push([o[0] + Math.cos(a) * rr, H * (0.2 + g.r() * 0.2), o[2] + Math.sin(a) * rr]); }
    const foot = ring.map(q => [o[0] + (q[0] - o[0]) * 1.15, -0.02, o[2] + (q[2] - o[2]) * 1.15] as V3);
    const hot = !!glow && g.r() < 0.6;
    for (let i = 0; i < S; i++) {
      const j = (i + 1) % S;
      g.tri(top, ring[i], ring[j], cc, c1, c1, 0.2);
      g.tri(ring[i], foot[i], foot[j], c1, hot ? cg : c0, hot ? cg : c0, 0.2, hot ? 1 : 0);
      g.tri(ring[i], foot[j], ring[j], c1, hot ? cg : c0, c1, 0.2, hot ? 0.5 : 0);
    }
  }
  return g.p;
}

/** Sticks lying about (`up`: twigs standing up out of a dry shrub instead). */
function twigs(seed: number, n: number, len: number, dark: string, light: string, shrub = false): Piece {
  const g = new Build(seed, len, 0, !shrub), c0 = lin(dark), c1 = lin(light);
  for (let k = 0; k < n; k++) {
    const [o, d] = g.around(shrub ? 0.05 : 0.3), L = len * (0.6 + g.r() * 0.5), w = 0.018;
    const a: V3 = shrub ? [o[0], 0, o[2]] : [o[0], 0.02, o[2]];
    const rise = shrub ? 0.5 + g.r() * 0.5 : 0.05;
    const b: V3 = [a[0] + d[0] * L * (shrub ? 0.7 : 1), a[1] + L * rise, a[2] + d[1] * L * (shrub ? 0.7 : 1)];
    const px = -d[1] * w, pz = d[0] * w;
    g.tri([a[0] - px, a[1], a[2] - pz], [a[0] + px, a[1] + w, a[2] + pz], b, c0, c0, c1, 0.6);
    g.tri([a[0] + px, a[1] + w, a[2] + pz], [a[0] + px * 2, a[1], a[2] + pz * 2], b, c0, c0, c1, 0.6);
    if (shrub) { // (a side shoot)
      const m: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], e: V3 = [m[0] + d[1] * L * 0.3, m[1] + L * 0.25, m[2] - d[0] * L * 0.3];
      g.tri([m[0] - px, m[1], m[2] - pz], [m[0] + px, m[1], m[2] + pz], e, c0, c0, c1, 0.6);
    }
  }
  return g.p;
}

/** Fallen leaves (or seaweed) flat on the ground, each a colour from `cols`. */
function litter(seed: number, n: number, size: number, cols: string[], spread = 0.35): Piece {
  const g = new Build(seed, 1, 0, true), cs = cols.map(lin);
  for (let k = 0; k < n; k++) {
    const [o, d] = g.around(spread), L = size * (0.6 + g.r() * 0.6), w = L * 0.45, y = 0.02 + g.r() * 0.03, c = cs[Math.floor(g.r() * cs.length)];
    const dk = c.map(x => x * 0.75) as V3;
    const a: V3 = [o[0] - d[0] * L / 2, y, o[2] - d[1] * L / 2], b: V3 = [o[0] + d[0] * L / 2, y + 0.015, o[2] + d[1] * L / 2];
    const l: V3 = [o[0] - d[1] * w, y + 0.01, o[2] + d[0] * w], r: V3 = [o[0] + d[1] * w, y, o[2] - d[0] * w];
    g.tri(a, l, b, dk, c, c, 1); g.tri(a, b, r, dk, c, c, 1);
  }
  return g.p;
}

/** Toadstools: a stalk and a cap (lit from within when `glow`). */
function mushrooms(seed: number, n: number, h: number, cap: string, stalk: string, glow = 0): Piece {
  const g = new Build(seed, 1, 0, true), cc = lin(cap), cs = lin(stalk), cu = mixc(cs, cc, 0.3).map(x => x * 0.7) as V3;
  for (let k = 0; k < n; k++) {
    const [o] = g.around(0.15), H = h * (0.5 + g.r() * 0.6), R = H * (0.55 + g.r() * 0.3), w = H * 0.14, S = 6;
    for (let i = 0; i < 3; i++) { const a = i / 3 * 6.283, b = (i + 1) / 3 * 6.283; g.tri([o[0] + Math.cos(a) * w, 0, o[2] + Math.sin(a) * w], [o[0] + Math.cos(b) * w, 0, o[2] + Math.sin(b) * w], [o[0], H, o[2]], cs, cs, cs, 0.5); }
    const top: V3 = [o[0], H + R * 0.6, o[2]];
    for (let i = 0; i < S; i++) {
      const a = i / S * 6.283, b = (i + 1) / S * 6.283;
      const pa: V3 = [o[0] + Math.cos(a) * R, H, o[2] + Math.sin(a) * R], pb: V3 = [o[0] + Math.cos(b) * R, H, o[2] + Math.sin(b) * R];
      g.tri(top, pa, pb, cc.map(x => x * 1.15) as V3, cc, cc, 0.4, glow);
      g.tri([o[0], H + 0.01, o[2]], pb, pa, cu, cu, cu, 0, glow * 0.5);
    }
  }
  return g.p;
}

/** Crystals growing out of the cave floor, glowing. */
function crystals(seed: number, n: number, h: number, dark: string, light: string): Piece {
  const g = new Build(seed, 1, 1, true), c0 = lin(dark), c1 = lin(light);
  for (let k = 0; k < n; k++) {
    const [o, d] = g.around(0.12), H = h * (0.5 + g.r() * 0.6), R = H * 0.18, S = 5, tilt = 0.25 * g.r();
    const tip: V3 = [o[0] + d[0] * H * tilt, H, o[2] + d[1] * H * tilt], sh: V3 = [d[0] * H * tilt * 0.7, H * 0.7, d[1] * H * tilt * 0.7];
    for (let i = 0; i < S; i++) {
      const a = i / S * 6.283, b = (i + 1) / S * 6.283;
      const pa: V3 = [o[0] + Math.cos(a) * R, 0, o[2] + Math.sin(a) * R], pb: V3 = [o[0] + Math.cos(b) * R, 0, o[2] + Math.sin(b) * R];
      const qa: V3 = [pa[0] + sh[0], sh[1], pa[2] + sh[2]], qb: V3 = [pb[0] + sh[0], sh[1], pb[2] + sh[2]];
      g.tri(pa, pb, qb, c0, c0, c1, 0.3); g.tri(pa, qb, qa, c0, c1, c1, 0.3); g.tri(qa, qb, tip, c1, c1, c1.map(x => Math.min(1, x * 1.4)) as V3, 0.3);
    }
  }
  return g.p;
}

/** A low drift of snow with dry grass poking out of it. */
function snowTuft(seed: number): Piece {
  const g = new Build(seed, 0.4), s0 = lin('#b8c4d4'), s1 = lin('#f4f8ff'), S = 7, R = 0.32 + 0.1 * (seed % 3);
  const top: V3 = [0, 0.09, 0], ring: V3[] = [];
  for (let i = 0; i < S; i++) { const a = i / S * 6.283; ring.push([Math.cos(a) * R * (0.8 + 0.3 * Math.sin(a * 3 + seed)), 0.045, Math.sin(a) * R * 0.75]); }
  for (let i = 0; i < S; i++) {
    const j = (i + 1) % S;
    g.tri(top, ring[i], ring[j], s1, s1, s1, 0.7, 0);
    g.tri(ring[i], [ring[i][0] * 1.35, -0.01, ring[i][2] * 1.35], [ring[j][0] * 1.35, -0.01, ring[j][2] * 1.35], s1, s0, s0, 0.5, 0);
    g.tri(ring[i], [ring[j][0] * 1.35, -0.01, ring[j][2] * 1.35], ring[j], s1, s0, s1, 0.5, 0);
  }
  const c0 = lin('#4a4028'), c1 = lin('#c8a860');
  for (let k = 0; k < 9; k++) { const [root, dir] = g.around(0.2); g.blade([root[0], 0.05, root[2]], dir, 0.3 + g.r() * 0.2, 0.05, 0.5, c0, c1); }
  g.p.sway = g.p.sway.map((s, i) => (g.p.pos[i * 3 + 1] > 0.1 ? s : 0));
  return g.p;
}

/** Lily pads on the swamp's water, the odd one in flower. */
function lilies(seed: number): Piece {
  const g = new Build(seed, 1, 0, true), c0 = lin('#2e5a22'), c1 = lin('#5f9a3a');
  for (let k = 0; k < 3; k++) {
    const [o] = g.around(0.35), R = 0.14 + g.r() * 0.1, S = 9, notch = g.r() * 6.28, y = 0.075;
    for (let i = 0; i < S - 1; i++) {
      const a = notch + (i + 0.5) / S * 6.283, b = notch + (i + 1.5) / S * 6.283;
      g.tri([o[0], y, o[2]], [o[0] + Math.cos(a) * R, y, o[2] + Math.sin(a) * R], [o[0] + Math.cos(b) * R, y, o[2] + Math.sin(b) * R], c0, c1, c1, 1);
    }
    if (k === 0 && seed % 2) { const f = flowers(seed + 5, 1, 0.08, '#f4d8e8', '#f0d040'); for (let i = 0; i < f.pos.length; i += 3) f.pos[i + 1] += y; f.pos = f.pos.map((v, i) => (i % 3 === 0 ? v + o[0] : i % 3 === 2 ? v + o[2] : v)); Object.assign(g.p, merge([g.p, f])); }
  }
  return g.p;
}

/** Shells and a starfish on the sand. */
function shells(seed: number): Piece {
  const g = new Build(seed, 1, 0, true), cols = ['#f0e0d0', '#e8b8a0', '#f4d0c8', '#d8c0a0'].map(lin);
  for (let k = 0; k < 3; k++) {
    const [o, d] = g.around(0.3), R = 0.06 + g.r() * 0.04, c = cols[Math.floor(g.r() * cols.length)], base = Math.atan2(d[1], d[0]);
    for (let i = 0; i < 5; i++) { const a = base - 1.1 + i * 0.44, b = a + 0.44; g.tri([o[0], 0.02, o[2]], [o[0] + Math.cos(a) * R, 0.03 + (i % 2) * 0.01, o[2] + Math.sin(a) * R], [o[0] + Math.cos(b) * R, 0.03 + ((i + 1) % 2) * 0.01, o[2] + Math.sin(b) * R], c.map(x => x * 0.8) as V3, c, c, 0.8); }
  }
  if (seed % 2) { // a starfish
    const [o] = g.around(0.25), c = lin('#e07040'), pts: V3[] = [];
    for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, rr = i % 2 ? 0.035 : 0.09; pts.push([o[0] + Math.cos(a) * rr, 0.025, o[2] + Math.sin(a) * rr]); }
    for (let i = 0; i < 10; i++) g.tri([o[0], 0.035, o[2]], pts[i], pts[(i + 1) % 10], c.map(x => x * 1.1) as V3, c, c, 1);
  }
  return g.p;
}

const merge = (ps: Piece[]): Piece => ({ pos: ps.flatMap(p => p.pos), nrm: ps.flatMap(p => p.nrm), col: ps.flatMap(p => p.col), sway: ps.flatMap(p => p.sway), glow: ps.flatMap(p => p.glow) });

// ---- each zone's cover ----

/** What grows in each zone: its pieces (each a few variants), how often each is picked, how many pieces to a 4 m cell on
 *  average (patchy: thick in drifts, thin between), and which pieces come in clusters (flowers in drifts). */
interface Cover { pieces: Record<string, (v: number) => Piece>; weights: Record<string, number>; perCell: number; cluster?: string[] }
const COVER: Partial<Record<string, Cover>> = {
  // Highbough (Feralas): lush grass, big ferns, moss and clover under the trees, the odd flower, pebble, twig, fallen leaves and red toadstool.
  forest: {
    pieces: { grass: v => grass(v, 11, 0.5, '#12300f', '#3f7a2a'), tall: v => grass(v + 9, 14, 0.75, '#102c0e', '#4a8430', 0.28),
      fern: v => fern(v, 7, 0.7, '#0e300e', '#3a7426'), bigfern: v => fern(v + 5, 9, 1.2, '#0c2c0c', '#357022'), clover: v => rosette(v, 4, 0.08, '#2a5c20', '#66a83e'),
      moss: v => rosette(v + 2, 5, 0.1, '#163c10', '#3e7a24'),
      white: v => flowers(v, 3, 0.26, '#f4f2e8', '#f0c830'), yellow: v => flowers(v, 3, 0.24, '#f2cc30', '#c07818'),
      pebbles: v => pebbles(v, 3, 0.09, '#4e5a40', '#8c9a70'), twigs: v => twigs(v, 3, 0.4, '#3a2a1c', '#6a5038'),
      leaves: v => litter(v, 7, 0.15, ['#5a6a24', '#6a7a2c', '#4a5a20']), toadstool: v => mushrooms(v, 3, 0.12, '#b83020', '#e8e0d0') },
    weights: { grass: 4, tall: 2.2, fern: 3.6, bigfern: 2.4, clover: 1.2, moss: 1.4, white: 0.3, yellow: 0.3, pebbles: 0.2, twigs: 0.3, leaves: 0.3, toadstool: 0.2 },
    perCell: 12, cluster: ['white', 'yellow', 'fern', 'bigfern'],
  },

  // The wild plains: the grassy zone, thick with tall grass and drifts of wildflowers.
  plains: {
    pieces: { grass: v => grass(v, 12, 0.5, '#4a6a22', '#b4d060'), tall: v => grass(v + 9, 15, 0.72, '#4a6420', '#c8d870', 0.28),
      yellow: v => flowers(v, 4, 0.3, '#f6d430', '#d08a18', '#4a7a2a'), white: v => flowers(v, 4, 0.28, '#fafaf0', '#f0c830', '#4a7a2a'),
      purple: v => flowers(v, 3, 0.34, '#9a60d0', '#f0e080', '#4a7a2a'), poppy: v => flowers(v, 3, 0.32, '#d83a28', '#301818', '#4a7a2a'),
      clover: v => rosette(v, 4, 0.09, '#3a6a24', '#7ab048'), pebbles: v => pebbles(v, 2, 0.08, '#5e5a50', '#9c988a') },
    weights: { grass: 5, tall: 3.5, yellow: 1, white: 0.8, purple: 0.6, poppy: 0.5, clover: 1, pebbles: 0.3 },
    perCell: 11, cluster: ['yellow', 'white', 'purple', 'poppy'],
  },
  // Moonwood: blue-green grass, teal and violet ferns, and flowers and toadstools glowing pale in the night.
  moonwood: {
    pieces: { grass: v => grass(v, 7, 0.44, '#14302e', '#3e8a7a'), fern: v => fern(v, 6, 0.6, '#0e2c30', '#2e7a80'),
      violetfern: v => fern(v + 3, 5, 0.5, '#1e1236', '#6a3aa0'), blue: v => flowers(v, 3, 0.28, '#7ad8ff', '#e0f8ff', '#1e4a48', 0.9),
      violet: v => flowers(v, 3, 0.26, '#c890ff', '#f8e8ff', '#1e4a48', 0.9), glowcap: v => mushrooms(v, 3, 0.14, '#80e0f0', '#c8d8e0', 0.8),
      leaves: v => litter(v, 7, 0.15, ['#3a2660', '#2a4a5a', '#4a2a6a']), moss: v => rosette(v, 4, 0.08, '#123a34', '#2e7a6a') },
    weights: { grass: 4, fern: 2, violetfern: 1, blue: 0.8, violet: 0.6, glowcap: 0.45, leaves: 0.7, moss: 0.8 },
    perCell: 6, cluster: ['blue', 'violet', 'glowcap'],
  },
  // The crater (Un'Goro): lush yellow-green grass, big ferns, bright tropical flowers, black volcanic pebbles.
  crater: {
    pieces: { grass: v => grass(v, 10, 0.5, '#3a5a1a', '#a8c848'), tall: v => grass(v + 9, 13, 0.68, '#3a5418', '#b8d050', 0.28),
      fern: v => fern(v, 6, 0.5, '#1e4a18', '#6aaa30'), red: v => flowers(v, 3, 0.32, '#e8402a', '#f8d040', '#3a6a22'),
      orange: v => flowers(v, 3, 0.3, '#f09020', '#f8e060', '#3a6a22'), pebbles: v => pebbles(v, 3, 0.1, '#1e1814', '#4a3a30'),
      moss: v => rosette(v, 4, 0.09, '#2a4a18', '#6a9a30') },
    weights: { grass: 4, tall: 2, fern: 2.4, red: 0.6, orange: 0.5, pebbles: 0.8, moss: 0.8 },
    perCell: 8, cluster: ['red', 'orange', 'fern'],
  },
  // The Jadeblight Weald: sickly olive grass, black twigs and ash-grey leaf litter, fel-green toadstools and flowers glowing.
  felwood: {
    pieces: { grass: v => grass(v, 7, 0.42, '#1e2a10', '#6a7a28'), twigs: v => twigs(v, 4, 0.45, '#100e10', '#2a2628'),
      leaves: v => litter(v, 8, 0.15, ['#3a3a22', '#2a2a20', '#4a4426', '#1e2416']), felcap: v => mushrooms(v, 3, 0.14, '#7aff3a', '#c8e0a0', 0.85),
      jade: v => flowers(v, 3, 0.27, '#80ff50', '#f0ffd0', '#1e2a12', 0.9), moss: v => rosette(v, 4, 0.08, '#1a2a10', '#4a6a20') },
    weights: { grass: 3.5, twigs: 1.4, leaves: 1.6, felcap: 0.5, jade: 0.5, moss: 0.8 },
    perCell: 5, cluster: ['felcap', 'jade'],
  },
  // The haunted woods: dead grey grass, drifts of fallen leaves, twigs and pale toadstools.
  haunted: {
    pieces: { grass: v => grass(v, 7, 0.4, '#3a3428', '#8a7a5a'), leaves: v => litter(v, 9, 0.16, ['#8a4a1c', '#a8661e', '#6a3418', '#7a2a1a', '#5a4a2a']),
      twigs: v => twigs(v, 4, 0.45, '#2a2018', '#5a4a3a'), pale: v => mushrooms(v, 3, 0.13, '#c8c0b0', '#d8d0c0'),
      pebbles: v => pebbles(v, 2, 0.09, '#3a3640', '#6a6670') },
    weights: { grass: 3.5, leaves: 3, twigs: 1.2, pale: 0.5, pebbles: 0.4 },
    perCell: 6, cluster: ['pale'],
  },
  // The Plaguelands: the blight's dead yellow-grey grass, sickly tufts, twigs, grey pebbles and the odd pale toadstool.
  plague: {
    pieces: { grass: v => grass(v, 6, 0.38, '#3a3624', '#8a8250'), tall: v => grass(v + 9, 8, 0.55, '#3e3a22', '#9a9050', 0.24),
      twigs: v => twigs(v, 4, 0.45, '#2a2418', '#5a5040'), pale: v => mushrooms(v, 3, 0.13, '#b8c090', '#d0d0b0'),
      leaves: v => litter(v, 6, 0.14, ['#5a5030', '#6a5a2a', '#4a4228']), pebbles: v => pebbles(v, 2, 0.09, '#3e3c34', '#6e6c60') },
    weights: { grass: 3.5, tall: 1.2, twigs: 1.2, pale: 0.4, leaves: 1.2, pebbles: 0.6 },
    perCell: 5, cluster: ['pale'],
  },
  // The swamp: dark sedge, ferns and moss on the mud, brown toadstools; lily pads out on the water (below).
  swamp: {
    pieces: { sedge: v => grass(v, 8, 0.5, '#1e2a12', '#6a7a32', 0.16, 0.03), fern: v => fern(v, 5, 0.5, '#1a3016', '#4a6a2a'),
      moss: v => rosette(v, 5, 0.09, '#203818', '#4a6a28'), cap: v => mushrooms(v, 3, 0.12, '#7a5030', '#c0b090'),
      twigs: v => twigs(v, 3, 0.4, '#2a2014', '#4a3a24') },
    weights: { sedge: 4, fern: 1.4, moss: 1.4, cap: 0.5, twigs: 0.4 },
    perCell: 5, cluster: ['cap'],
  },
  // The jungle: big leaves, bright ferns, lush grass and hot-coloured flowers.
  jungle: {
    pieces: { leaf: v => broadleaf(v, 5, 0.6, '#1a4a14', '#4ea030'), fern: v => fern(v, 7, 0.65, '#164a18', '#58b040'),
      grass: v => grass(v, 8, 0.5, '#1e4a14', '#6ab038'), red: v => flowers(v, 3, 0.3, '#e83028', '#f8d040', '#2a6a20'),
      pink: v => flowers(v, 3, 0.3, '#f070b0', '#fff0a0', '#2a6a20'), orange: v => flowers(v, 3, 0.32, '#f89020', '#8a2010', '#2a6a20') },
    weights: { leaf: 2.5, fern: 2.5, grass: 3, red: 0.5, pink: 0.5, orange: 0.4 },
    perCell: 7, cluster: ['red', 'pink', 'orange'],
  },
  // The desert: little but dry tufts, dead shrubs and stones.
  desert: {
    pieces: { dry: v => grass(v, 11, 0.45, '#7a5a2c', '#e8d090', 0.24), shrub: v => twigs(v, 8, 0.32, '#5a4030', '#a08060', true),
      stones: v => pebbles(v, 3, 0.1, '#9a7a50', '#d8b884') },
    weights: { dry: 2, shrub: 1, stones: 1.2 },
    perCell: 4,
  },
  // The plains' highlands (`Cave.alt`): shorter moorland grass, heather, bracken and grey stones.
  plains_alt: {
    pieces: { grass: v => grass(v, 10, 0.4, '#34481e', '#8aa050'), heather: v => flowers(v, 5, 0.22, '#8a4a90', '#c080c0', '#3a4a24'),
      bracken: v => fern(v, 6, 0.55, '#3a4a1c', '#8a8a3a'), stones: v => pebbles(v, 3, 0.1, '#5a5a56', '#9a9890'),
      white: v => flowers(v, 3, 0.24, '#f4f2e8', '#f0c830', '#3a5a24') },
    weights: { grass: 5, heather: 1.6, bracken: 1.4, stones: 0.7, white: 0.4 },
    perCell: 8, cluster: ['heather', 'bracken'],
  },
  // The Hinterlands (the Verdant Fells): a fresher, longer green than the plains, heather and bracken on the slopes, harebells
  // and white daisies, grey stones.
  hinterlands: {
    pieces: { grass: v => grass(v, 11, 0.48, '#2e4a1c', '#7aa04a'), tall: v => grass(v + 5, 13, 0.66, '#34501e', '#9ab858', 0.24),
      heather: v => flowers(v, 5, 0.22, '#8a4a90', '#c080c0', '#3a4a24'), bracken: v => fern(v, 6, 0.55, '#3a4a1c', '#8a8a3a'),
      bell: v => flowers(v, 3, 0.26, '#6a80e0', '#e0e8ff', '#3a5a24'), white: v => flowers(v, 3, 0.24, '#f4f2e8', '#f0c830', '#3a5a24'),
      stones: v => pebbles(v, 3, 0.1, '#5a5a56', '#9a9890') },
    weights: { grass: 5, tall: 2.5, heather: 1.2, bracken: 1.2, bell: 0.6, white: 0.6, stones: 0.5 },
    perCell: 10, cluster: ['heather', 'bracken', 'bell'],
  },
  // The plains' farmland (`Cave.farm`, Westfall): short dry yellowed grass, stubble, dusty stones, a few dull weeds.
  plains_farm: {
    pieces: { grass: v => grass(v, 9, 0.36, '#5a5a2a', '#a8a060', 0.2), stubble: v => grass(v, 7, 0.2, '#6a5a34', '#b8a070', 0.26),
      stones: v => pebbles(v, 3, 0.09, '#7a6a50', '#b0a080'), weed: v => flowers(v, 3, 0.2, '#c8b850', '#e0d070', '#5a5a2a') },
    weights: { grass: 4, stubble: 2, stones: 0.8, weed: 0.4 },
    perCell: 6, cluster: ['weed'],
  },
  // The red canyons' Desolace (`Cave.alt`): dead grey grass, grey stones, bleached twigs.
  canyons_alt: {
    pieces: { dry: v => grass(v, 9, 0.42, '#4a463e', '#a8a090', 0.2), stones: v => pebbles(v, 3, 0.1, '#5a5856', '#a09c94'),
      twigs: v => twigs(v, 4, 0.4, '#6a6660', '#b0aaa0') },
    weights: { dry: 2, stones: 1.4, twigs: 0.6 },
    perCell: 4,
  },
  // The Barrens: the savanna, tall straw-gold grass in drifts, dry tufts, thorn scrub, tan stones, the odd dull flower.
  barrens: {
    pieces: { grass: v => grass(v, 12, 0.6, '#6a5a24', '#e0c870', 0.26), tall: v => grass(v + 9, 15, 0.85, '#6a5420', '#ecd488', 0.3),
      tuft: v => grass(v + 4, 8, 0.32, '#5a4a20', '#c8a858', 0.18), shrub: v => twigs(v, 8, 0.34, '#4a3420', '#8a6a44', true),
      stones: v => pebbles(v, 3, 0.1, '#7a6a48', '#c8b488'), weed: v => flowers(v, 3, 0.26, '#e8b040', '#a06018', '#6a5a24') },
    weights: { grass: 4, tall: 3, tuft: 1.4, shrub: 0.6, stones: 0.6, weed: 0.3 },
    perCell: 9, cluster: ['tall', 'weed'],
  },
  // The red canyons: the rugged one (minimal foliage): golden dry grass, thorny scrub, red stones.
  canyons: {
    pieces: { dry: v => grass(v, 12, 0.5, '#6a4418', '#e8c060', 0.24), shrub: v => twigs(v, 9, 0.36, '#4a2a1c', '#8a5a3a', true),
      stones: v => pebbles(v, 3, 0.1, '#7a3a22', '#c07850'), twigs: v => twigs(v, 3, 0.4, '#4a2a1c', '#8a6040') },
    weights: { dry: 2.6, shrub: 1, stones: 1.2, twigs: 0.3 },
    perCell: 5,
  },
  // The snowfields: dry grass poking through little drifts, snow-capped stones, dark twigs.
  snow: {
    pieces: { tuft: v => snowTuft(v), stones: v => pebbles(v, 3, 0.13, '#3a4048', '#6a727c', '#f0f4fa'), twigs: v => twigs(v, 3, 0.4, '#2a2420', '#5a4e44') },
    weights: { tuft: 2.4, stones: 1, twigs: 0.5 },
    perCell: 4.5,
  },
  // The dragon peaks: black stone and cinders still glowing, charred grass and twigs.
  peaks: {
    pieces: { cinders: v => pebbles(v, 4, 0.12, '#1a1210', '#3a2e2a', undefined, '#ff7a20'), stones: v => pebbles(v, 3, 0.1, '#1e1a1a', '#4a4040'),
      grass: v => grass(v, 10, 0.42, '#1a1410', '#7a6048'), twigs: v => twigs(v, 3, 0.4, '#100c0a', '#3a2a20') },
    weights: { cinders: 1.2, stones: 1.4, grass: 2, twigs: 0.5 },
    perCell: 4.5,
  },
  // The pirate cove: dune grass, shells, a starfish and drying seaweed on the sand.
  cove: {
    pieces: { dune: v => grass(v, 12, 0.65, '#5a6a2a', '#d8d890', 0.24, 0.035), shells: v => shells(v),
      weed: v => litter(v, 7, 0.14, ['#2a4a2a', '#4a5a24', '#3a3a1a'], 0.3), stones: v => pebbles(v, 2, 0.09, '#8a7a60', '#d8cca8') },
    weights: { dune: 2.6, shells: 1, weed: 0.7, stones: 0.6 },
    perCell: 4.5,
  },
  // The cave: stones, moss, pale glowing toadstools and blue crystals.
  cave: {
    pieces: { stones: v => pebbles(v, 4, 0.1, '#2a2218', '#5a4a3a'), moss: v => rosette(v, 4, 0.08, '#1e2a14', '#465a2a'),
      glowcap: v => mushrooms(v, 3, 0.13, '#90f0d0', '#c0d0c0', 0.7), crystal: v => crystals(v, 3, 0.35, '#1a3a7a', '#70c0ff') },
    weights: { stones: 2, moss: 1, glowcap: 0.5, crystal: 0.35 },
    perCell: 4, cluster: ['glowcap'],
  },
};
const VARIANTS = 3;
const built = new Map<string, Piece>();
function piece(kind: string, name: string, v: number) {
  const key = `${kind}:${name}:${v}`;
  let p = built.get(key);
  if (!p) { p = COVER[kind]!.pieces[name](v * 101 + name.length * 7 + 1); built.set(key, p); }
  return p;
}

// ---- where it grows ----

const hash = (seed: number, a: number, b: number, c = 0) => {
  let h = (seed ^ Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 2147483647)) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
};
/** Smooth noise (0..1) over the ground, in patches about `size` m across: where the cover grows thick and where thin. */
function patch(seed: number, x: number, z: number, size: number) {
  const gx = x / size, gz = z / size, ix = Math.floor(gx), iz = Math.floor(gz), fx = gx - ix, fz = gz - iz;
  const sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
  const a = hash(seed, ix, iz, 9), b = hash(seed, ix + 1, iz, 9), c = hash(seed, ix, iz + 1, 9), d = hash(seed, ix + 1, iz + 1, 9);
  return a + (b - a) * sx + (c - a) * sz + (a - b - c + d) * sx * sz;
}

export interface Placed { kind: string; name: string; v: number; x: number; z: number; rot: number; scale: number; tint: number }

/** The ground cover in one 4 m cell (none in towns, on paths, landmarks' ground, water but the swamp's, or under scenery). */
export function coverIn(seed: number, z: Zone, cx: number, cz: number): Placed[] {
  const out: Placed[] = [], x0 = cx * CELL, z0 = cz * CELL, mid = { x: x0 + CELL / 2, z: z0 + CELL / 2 }, k = `${cx},${cz}`;
  if (z.kind === 'town' || (z.town && inTown(z.town, mid, 4))) return out;
  if (z.siteClear?.has(k) || z.siteCells.has(k)) return out;
  const dg = dungeonAt(z, mid), kind = dg ? (dg.farm?.cells.has(k) && COVER[`${dg.kind}_farm`] ? `${dg.kind}_farm` : dg.alt?.has(k) && COVER[`${dg.kind}_alt`] ? `${dg.kind}_alt` : dg.kind) : 'forest', C = COVER[kind];
  if (!C) return out;
  if (dg && (!dg.open.has(k) || dg.lava.has(k) || dg.built.has(k) || dg.road?.has(k) || dg.bridges?.some(b => b.cells.includes(k)))) return out; // (nor on a chunked zone's roads and bridges)
  let n = 0;
  const r = () => hash(seed, cx, cz, n++);
  if (dg?.water.has(k)) {
    if (kind === 'swamp' && r() < 0.45) out.push({ kind: 'swamp', name: '_lily', v: Math.floor(r() * VARIANTS), x: x0 + 0.5 + r() * 3, z: z0 + 0.5 + r() * 3, rot: r() * 6.28, scale: 0.9 + r() * 0.4, tint: 0.9 + r() * 0.2 });
    return out;
  }
  if (z.ruins.r && Math.hypot(mid.x - z.ruins.x, mid.z - z.ruins.z) < z.ruins.r + 2) return out;
  const solid = cellProps(seed, cx, cz).filter(p => p.r > 0);
  const names = Object.keys(C.weights), total = names.reduce((s, m) => s + C.weights[m], 0);
  const thick = patch(seed, mid.x, mid.z, 11) * 1.6 + patch(seed + 5, mid.x, mid.z, 4) * 0.4; // (0..2)
  const count = Math.floor(C.perCell * thick * (0.6 + r() * 0.4) + r());
  for (let i = 0; i < count; i++) {
    let w = r() * total, name = names[0];
    for (const m of names) { w -= C.weights[m]; if (w <= 0) { name = m; break; } }
    const v = Math.floor(r() * VARIANTS), many = C.cluster?.includes(name) ? 2 + Math.floor(r() * 3) : 1;
    const cx0 = x0 + 0.3 + r() * (CELL - 0.6), cz0 = z0 + 0.3 + r() * (CELL - 0.6);
    for (let j = 0; j < many; j++) {
      const x = j ? cx0 + (r() - 0.5) * 1.4 : cx0, zz = j ? cz0 + (r() - 0.5) * 1.4 : cz0;
      // (In the forest, only off the paths and clearings, thinning towards them; never inside a prop that stands solid.)
      if (!dg && openness(z, { x, z: zz }) < 0.4 + r() * 0.8) continue;
      if (dg && !dg.open.has(`${Math.floor(x / CELL)},${Math.floor(zz / CELL)}`)) continue;
      if (solid.some(p => Math.hypot(p.x - x, p.z - zz) < p.r + 0.25)) continue;
      out.push({ kind, name, v, x, z: zz, rot: r() * 6.283, scale: 1.1 + r() * 0.6, tint: 0.88 + r() * 0.24 });
    }
  }
  return out;
}

// ---- drawing it ----

const TIME = { value: 0 };
let material: THREE.MeshStandardMaterial | null = null;
function coverMaterial() {
  if (material) return material;
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide });
  const before = m.onBeforeCompile.bind(m);
  m.onBeforeCompile = (sh, r) => {
    sh.uniforms.uTime = TIME;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aSG;\nvarying float vGlow;\nuniform float uTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
  vGlow = aSG.y;
  { float ph = uTime * 1.3 + position.x * 0.31 + position.z * 0.23;
    float gust = 0.6 + 0.4 * sin(uTime * 0.37 + position.x * 0.05);
    transformed.x += aSG.x * gust * (0.055 * sin(ph) + 0.02 * sin(ph * 2.7));
    transformed.z += aSG.x * gust * 0.035 * cos(ph * 1.1); }`);
    // (Lit from either side alike: a blade's back is no darker than its front.)
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vGlow;')
      .replace('#include <normal_fragment_begin>', 'float faceDirection = 1.0;\nvec3 normal = normalize( vNormal );\nvec3 nonPerturbedNormal = normal;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vGlow * 1.1;');
    before(sh, r); // (then the hills: terrain.ts)
  };
  const base = m.customProgramCacheKey.bind(m);
  m.customProgramCacheKey = () => base() + 'cover';
  material = m;
  return m;
}

/** One chunk's cover, merged into one mesh. */
function chunkMesh(seed: number, z: Zone, ci: number, cj: number, far = false): THREE.Mesh | null {
  const per = CHUNK / CELL, list: Placed[] = [];
  const dense = COVER_DENSITY[GFX.cover]; // (Settings → Graphics → Ground cover: a share of it, the same share each time)
  if (!dense) return null;
  const share = far ? dense * FAR_SHARE : dense;
  for (let i = 0; i < per; i++) for (let j = 0; j < per; j++) list.push(...coverIn(seed, z, ci * per + i, cj * per + j).filter(p => share >= 1 || hash(seed, Math.round(p.x * 10), Math.round(p.z * 10), 77) < share));
  if (far) for (const p of list) p.scale *= FAR_SCALE;
  if (!list.length) return null;
  const pieces = list.map(p => (p.name === '_lily' ? lily(p.v) : piece(p.kind, p.name, p.v)));
  const nv = pieces.reduce((s, p) => s + p.pos.length / 3, 0);
  const pos = new Float32Array(nv * 3), nrm = new Int8Array(nv * 3), col = new Float32Array(nv * 3), sg = new Uint8Array(nv * 2);
  let o = 0;
  list.forEach((pl, n) => {
    const p = pieces[n], c = Math.cos(pl.rot), s = Math.sin(pl.rot), S = pl.scale;
    for (let k = 0; k < p.pos.length / 3; k++, o++) {
      const x = p.pos[k * 3], y = p.pos[k * 3 + 1], zz = p.pos[k * 3 + 2];
      pos[o * 3] = pl.x + (x * c - zz * s) * S; pos[o * 3 + 1] = y * S; pos[o * 3 + 2] = pl.z + (x * s + zz * c) * S;
      const nx = p.nrm[k * 3], ny = p.nrm[k * 3 + 1], nz = p.nrm[k * 3 + 2];
      nrm[o * 3] = Math.round((nx * c - nz * s) * 127); nrm[o * 3 + 1] = Math.round(ny * 127); nrm[o * 3 + 2] = Math.round((nx * s + nz * c) * 127);
      for (let ch = 0; ch < 3; ch++) col[o * 3 + ch] = p.col[k * 3 + ch] * pl.tint;
      sg[o * 2] = Math.round(p.sway[k] * Math.min(1.3, S) / 1.3 * 255); sg[o * 2 + 1] = Math.round(p.glow[k] * 255);
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nrm, 3, true));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('aSG', new THREE.BufferAttribute(sg, 2, true));
  g.computeBoundingSphere();
  const mesh = new THREE.Mesh(g, coverMaterial());
  mesh.receiveShadow = true; mesh.castShadow = false; mesh.name = 'cover';
  return mesh;
}
const lilyCache: Piece[] = [];
const lily = (v: number) => (lilyCache[v] ??= lilies(v * 13 + 1));

/** The cover round the warrior, built a couple of chunks a frame as he moves and dropped once he's well past. */
export class CoverView {
  readonly group = new THREE.Group();
  private chunks = new Map<string, THREE.Mesh | null>();
  private farKeys = new Set<string>(); // (the chunks built thinned, for the far ring)
  private queue: [number, number, string, boolean][] = [];
  private last = '';
  private z: Zone;
  /** Whether a chunk (by its middle) is drawn: not past the seam to the zone next door (world.ts). */
  keep: (x: number, z: number) => boolean = () => true;
  constructor(private seed: number) { this.z = zone(seed); }
  /** Drop the chunks the seam has moved over (they're built again, kept or not, as you come near). */
  drop(near: (x: number, z: number) => boolean) {
    for (const k of [...this.chunks.keys()]) { const [ci, cj] = k.split(':').map(Number); if (near((ci + 0.5) * CHUNK, (cj + 0.5) * CHUNK)) this.unload(k); }
    this.last = '';
  }

  update(x: number, z: number, now: number) {
    TIME.value = now / 1000;
    const key = `${Math.floor(x / CHUNK)}:${Math.floor(z / CHUNK)}`;
    if (key !== this.last) {
      this.last = key;
      const out = farOut(), r = Math.ceil(out / CHUNK) + 1, ci0 = Math.floor(x / CHUNK), cj0 = Math.floor(z / CHUNK), want: [number, number, string, boolean, number][] = [];
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
        const ci = ci0 + i, cj = cj0 + j, k = `${ci}:${cj}`, d = Math.hypot((ci + 0.5) * CHUNK - x, (cj + 0.5) * CHUNK - z), far = d > LOAD;
        if (d <= out && (!this.chunks.has(k) || this.farKeys.has(k) !== far)) want.push([ci, cj, k, far, d]);
      }
      this.queue = want.sort((a, b) => a[4] - b[4]).map(([ci, cj, k, far]) => [ci, cj, k, far]); // (nearest first)
      for (const k of [...this.chunks.keys()]) {
        const [ci, cj] = k.split(':').map(Number);
        if (Math.hypot((ci + 0.5) * CHUNK - x, (cj + 0.5) * CHUNK - z) > out + 14) this.unload(k);
      }
    }
    for (let n = 0; n < PER_FRAME && this.queue.length; n++) this.build(...this.queue.shift()!);
  }

  /** Build everything near a point at once (on arrival, before the screen is shown). */
  fill(x: number, z: number) {
    this.last = ''; this.update(x, z, 0);
    while (this.queue.length && !this.queue[0][3]) this.build(...this.queue.shift()!); // (the far ring comes in over the next frames)
  }

  private build(ci: number, cj: number, k: string, far: boolean) {
    if (this.chunks.has(k) && this.farKeys.has(k) === far) return;
    const m = this.keep((ci + 0.5) * CHUNK, (cj + 0.5) * CHUNK) ? chunkMesh(this.seed, this.z, ci, cj, far) : null;
    this.unload(k);
    this.chunks.set(k, m);
    if (far) this.farKeys.add(k);
    if (m) this.group.add(m);
  }
  private unload(k: string) {
    const m = this.chunks.get(k);
    if (m) { this.group.remove(m); m.geometry.dispose(); }
    this.chunks.delete(k); this.farKeys.delete(k);
  }

  dispose() { for (const m of this.chunks.values()) m?.geometry.dispose(); this.chunks.clear(); this.farKeys.clear(); }
  /** Build it all again (the density was changed in Settings). */
  refresh() { for (const m of this.chunks.values()) if (m) this.group.remove(m); this.dispose(); this.last = ''; }
}
