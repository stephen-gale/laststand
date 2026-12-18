// The sky and the far distance (Steve, 2026-12-17: "the skies in the background look very plain. They should give the
// appearance of something in the distance"). Behind the haze where the world stops, every zone gets:
//
// - a sky dome: the haze colour at the horizon (so the fogged ground meets it without a seam) rising into the zone's
//   own sky, soft painted clouds drifting across it, a warm glow low towards the sun, and stars and a big moon at
//   night (Moonwood) or dusk (the haunted woods);
// - three rings of distant land round the camera, far to near: the zone's skyline (snowy ranges, volcanoes, mesas,
//   dunes, a sea with islands), then hills, then a treeline of the zone's own trees (pines, broad crowns, dead trees,
//   acacias, palms, jungle canopy), each nearer ring darker and clearer and the farthest nearly lost in the haze, lit
//   on the side facing the sun.
//
// All drawn behind everything (first, no depth), following the camera so it never gets any nearer: three draws and
// a few thousand vertices. The skyline of a zone is the same every visit (seeded by the zone, not the run). Colours
// are worked out once per zone, graded with the zone's colour grade, so they sit with the rest of the world.
import * as THREE from 'three';
import type { DungeonKind, ZoneKind } from '../engine/world';
import { gradeColour } from './gfx';

/** What a ring's skyline is made of. Heights are elevations in degrees seen from the camera. */
type Shape =
  | { k: 'range'; lo: number; hi: number; sharp: number; snow?: number } // mountains (snow above this share of the highest peak)
  | { k: 'volcano'; lo: number; hi: number; n: number } // cones with glowing tops among jagged ridges
  | { k: 'hills'; lo: number; hi: number }
  | { k: 'mesa'; lo: number; hi: number; n: number } // flat tops, sheer sides
  | { k: 'dunes'; lo: number; hi: number }
  | { k: 'sea'; arc: [number, number]; isles: number; hi: number } // the sea's flat edge over an arc of the compass (rad), with islands
  | { k: 'trees'; tree: Tree; lo: number; hi: number; n: number; base: number }; // a treeline on low hills
type Tree = 'pine' | 'broad' | 'dead' | 'acacia' | 'palm' | 'canopy';
/** A ring: its shape, the colour of its land, how strongly that shows through the haze (0 all haze, 1 none). */
interface Ring { shape: Shape; land: number; amt: number; snow?: number; glow?: number }
/** A zone's sky: the colour overhead, its clouds (colour, how much of the sky, how dark their undersides), the glow
 *  towards the sun, stars and a moon, and its rings, far to near. */
interface SkyDef { zenith: number; cloud: number; cover: number; shade: number; glow: number; stars?: boolean; moon?: number; rings: [Ring, Ring, Ring] }

const pines = (lo: number, hi: number, n: number): Shape => ({ k: 'trees', tree: 'pine', lo, hi, n: Math.round(n * 1.8), base: 0.5 });
const trees = (tree: Tree, lo: number, hi: number, n: number, base = 0.5): Shape => ({ k: 'trees', tree, lo, hi, n, base });

/** Each zone's sky (by its light: the city shares the forest's), the rings sized for the behind-camera's view, which
 *  shows about 7° above the horizon. */
const SKY: Record<DungeonKind, SkyDef> = {
  forest: { zenith: 0x86acc8, cloud: 0xfff4e0, cover: 0.42, shade: 0.25, glow: 0xffe0a0, rings: [
    { shape: { k: 'range', lo: 2.2, hi: 6.5, sharp: 0.7, snow: 0.72 }, land: 0x5a7488, amt: 0.38, snow: 0xf4f6ff },
    { shape: { k: 'hills', lo: 0.8, hi: 2.6 }, land: 0x3a5a3a, amt: 0.5 },
    { shape: trees('broad', 1.0, 2.2, 260, 0.6), land: 0x22381e, amt: 0.62 }] },
  cave: { zenith: 0x3a3028, cloud: 0x6a5a48, cover: 0.3, shade: 0.3, glow: 0xffc080, rings: [
    { shape: { k: 'range', lo: 2, hi: 5, sharp: 0.8 }, land: 0x2a2018, amt: 0.4 }, { shape: { k: 'hills', lo: 0.6, hi: 2 }, land: 0x1a140e, amt: 0.5 }, { shape: { k: 'hills', lo: 0.3, hi: 1 }, land: 0x140e0a, amt: 0.6 }] },
  crypt: { zenith: 0x1e2c38, cloud: 0x3a4a58, cover: 0.3, shade: 0.3, glow: 0xa0c8e0, rings: [
    { shape: { k: 'range', lo: 2, hi: 5, sharp: 0.8 }, land: 0x1c2830, amt: 0.4 }, { shape: { k: 'hills', lo: 0.6, hi: 2 }, land: 0x141c22, amt: 0.5 }, { shape: pines(1, 2, 200), land: 0x0e1418, amt: 0.6 }] },
  swamp: { zenith: 0x4a5a4c, cloud: 0x7a8670, cover: 0.75, shade: 0.4, glow: 0xd8d8a8, rings: [
    { shape: { k: 'hills', lo: 1.2, hi: 3.4 }, land: 0x26342a, amt: 0.35 },
    { shape: trees('broad', 1.2, 2.8, 150, 0.4), land: 0x1a261c, amt: 0.48 },
    { shape: trees('dead', 1.0, 2.6, 200, 0.5), land: 0x10180f, amt: 0.6 }] },
  desert: { zenith: 0x8eaac0, cloud: 0xfae8cc, cover: 0.14, shade: 0.15, glow: 0xffd8a0, rings: [
    { shape: { k: 'mesa', lo: 1.2, hi: 4.4, n: 9 }, land: 0xa06038, amt: 0.32 },
    { shape: { k: 'dunes', lo: 0.6, hi: 2.4 }, land: 0xb87a44, amt: 0.4 },
    { shape: { k: 'dunes', lo: 0.3, hi: 1.4 }, land: 0xa86c3a, amt: 0.5 }] },
  snow: { zenith: 0x7c98bc, cloud: 0xeef2fa, cover: 0.55, shade: 0.25, glow: 0xfff0e0, rings: [
    { shape: { k: 'range', lo: 3.0, hi: 7.5, sharp: 0.9, snow: 0.35 }, land: 0x5a6a84, amt: 0.42, snow: 0xf6f8ff },
    { shape: { k: 'range', lo: 1.2, hi: 3.6, sharp: 0.6, snow: 0.45 }, land: 0x4a5a6c, amt: 0.5, snow: 0xe8eef8 },
    { shape: pines(1.0, 2.6, 240), land: 0x26363a, amt: 0.6, snow: 0xdce6f0 }] },
  peaks: { zenith: 0x2a1c1e, cloud: 0x5a4038, cover: 0.65, shade: 0.45, glow: 0xff7030, rings: [
    { shape: { k: 'volcano', lo: 2.5, hi: 7.5, n: 4 }, land: 0x281a16, amt: 0.45, glow: 0xff6a20 },
    { shape: { k: 'range', lo: 1.4, hi: 3.8, sharp: 1.0 }, land: 0x1e1412, amt: 0.55 },
    { shape: { k: 'range', lo: 0.6, hi: 2.0, sharp: 1.0 }, land: 0x160e0c, amt: 0.65 }] },
  haunted: { zenith: 0x1c1834, cloud: 0x4a4468, cover: 0.5, shade: 0.35, glow: 0xb0a0e0, stars: true, moon: 0xeae6ff, rings: [
    { shape: { k: 'range', lo: 1.6, hi: 4.2, sharp: 0.8 }, land: 0x2a2440, amt: 0.4 },
    { shape: trees('pine', 1.2, 2.8, 300, 0.6), land: 0x1c1830, amt: 0.52 },
    { shape: trees('dead', 1.2, 3.0, 220, 0.5), land: 0x120e1c, amt: 0.64 }] },
  plains: { zenith: 0x6ca4dc, cloud: 0xffffff, cover: 0.4, shade: 0.2, glow: 0xfff0c8, rings: [
    { shape: { k: 'range', lo: 1.6, hi: 4.6, sharp: 0.6, snow: 0.75 }, land: 0x7090a8, amt: 0.3, snow: 0xfafcff },
    { shape: { k: 'hills', lo: 0.6, hi: 2.0 }, land: 0x5a7a48, amt: 0.42 },
    { shape: trees('broad', 0.3, 1.6, 70, 0.35), land: 0x3a5a2c, amt: 0.55 }] },
  jungle: { zenith: 0x6a9a8c, cloud: 0xe0ecd8, cover: 0.5, shade: 0.3, glow: 0xf8f0c0, rings: [
    { shape: { k: 'range', lo: 2.0, hi: 7.0, sharp: 0.2 }, land: 0x2c4a36, amt: 0.35 }, // (steep green karst)
    { shape: trees('canopy', 1.4, 3.0, 180, 0.8), land: 0x1c3422, amt: 0.48 },
    { shape: trees('palm', 1.2, 2.6, 160, 0.6), land: 0x102018, amt: 0.62 }] },
  cove: { zenith: 0x58a4dc, cloud: 0xffffff, cover: 0.35, shade: 0.15, glow: 0xfff4d8, rings: [
    { shape: { k: 'sea', arc: [Math.PI * 1.08, Math.PI * 1.92], isles: 5, hi: 3.2 }, land: 0x5a8aa0, amt: 0.35 }, // (the sea along the north edge)
    { shape: { k: 'hills', lo: 0.4, hi: 2.4 }, land: 0x4a7a5a, amt: 0.42 },
    { shape: trees('palm', 0.8, 2.2, 90, 0.4), land: 0x2a4a30, amt: 0.55 }] },
  canyons: { zenith: 0x78a0c8, cloud: 0xfff0e0, cover: 0.28, shade: 0.2, glow: 0xffd0a0, rings: [
    { shape: { k: 'mesa', lo: 1.8, hi: 6.0, n: 7 }, land: 0xa05a3c, amt: 0.32 },
    { shape: { k: 'mesa', lo: 0.8, hi: 3.6, n: 11 }, land: 0x8a4228, amt: 0.45 },
    { shape: { k: 'range', lo: 0.4, hi: 1.8, sharp: 0.9 }, land: 0x6a3420, amt: 0.55 }] },
  moonwood: { zenith: 0x0c1232, cloud: 0x343c6c, cover: 0.3, shade: 0.4, glow: 0x8090e0, stars: true, moon: 0xe8ecff, rings: [
    { shape: { k: 'range', lo: 2.0, hi: 6.0, sharp: 0.7, snow: 0.7 }, land: 0x262c58, amt: 0.4, snow: 0x8a90c8 },
    { shape: trees('broad', 1.4, 3.0, 160, 0.7), land: 0x221c48, amt: 0.5 },
    { shape: trees('broad', 1.4, 3.2, 220, 0.6), land: 0x160f30, amt: 0.62 }] },
  crater: { zenith: 0x88b0b0, cloud: 0xf4f8e8, cover: 0.45, shade: 0.25, glow: 0xfff0c0, rings: [
    { shape: { k: 'range', lo: 4.0, hi: 7.0, sharp: 0.8 }, land: 0x5a6440, amt: 0.38 }, // (the crater's rim walls, all round)
    { shape: trees('canopy', 1.2, 2.6, 160, 0.7), land: 0x3a5a2c, amt: 0.46 },
    { shape: trees('palm', 1.0, 2.4, 140, 0.5), land: 0x24401e, amt: 0.6 }] },
  plague: { zenith: 0x9a9a74, cloud: 0xc8c8a0, cover: 0.7, shade: 0.35, glow: 0xf0e8a0, rings: [
    { shape: { k: 'hills', lo: 1.2, hi: 3.4 }, land: 0x6a6a40, amt: 0.32 },
    { shape: { k: 'hills', lo: 0.6, hi: 2.0 }, land: 0x4a4a2c, amt: 0.44 },
    { shape: trees('dead', 0.8, 2.6, 160, 0.4), land: 0x2a2a1a, amt: 0.58 }] },
  hinterlands: { zenith: 0x68a0d4, cloud: 0xffffff, cover: 0.45, shade: 0.2, glow: 0xfff2d4, rings: [
    { shape: { k: 'range', lo: 2.4, hi: 6.5, sharp: 0.8, snow: 0.6 }, land: 0x6a88a0, amt: 0.36, snow: 0xfafcff },
    { shape: { k: 'hills', lo: 1.0, hi: 3.0 }, land: 0x4a6e50, amt: 0.46 },
    { shape: pines(1.0, 2.4, 200), land: 0x24402c, amt: 0.6 }] },
  barrens: { zenith: 0x7aa8d4, cloud: 0xfff8e8, cover: 0.3, shade: 0.15, glow: 0xffe8b0, rings: [
    { shape: { k: 'mesa', lo: 0.8, hi: 3.4, n: 6 }, land: 0x9a7050, amt: 0.3 },
    { shape: { k: 'hills', lo: 0.4, hi: 1.6 }, land: 0x9a8a50, amt: 0.4 },
    { shape: trees('acacia', 0.2, 1.8, 46, 0.25), land: 0x5a5028, amt: 0.55 }] },
  felwood: { zenith: 0x1e3018, cloud: 0x3e5a2c, cover: 0.55, shade: 0.4, glow: 0xb0e060, rings: [
    { shape: { k: 'range', lo: 1.6, hi: 4.4, sharp: 0.9 }, land: 0x223a1a, amt: 0.4 },
    { shape: trees('dead', 1.2, 2.8, 160, 0.6), land: 0x18280e, amt: 0.52 },
    { shape: trees('pine', 1.2, 2.8, 360, 0.6), land: 0x0e1808, amt: 0.64 }] },
};
/** The city: its own skyline under the forest's sky (snowy mountains far off, green hills, a low wood). */
const CITY: SkyDef['rings'] = [
  { shape: { k: 'range', lo: 2.4, hi: 6.8, sharp: 0.75, snow: 0.6 }, land: 0x5a7490, amt: 0.38, snow: 0xf4f6ff },
  { shape: { k: 'hills', lo: 0.8, hi: 2.6 }, land: 0x4a6a3c, amt: 0.48 },
  { shape: trees('broad', 0.6, 1.8, 180, 0.5), land: 0x2a4422, amt: 0.6 }];

// ---- the skylines ----

const N = 2880; // samples round the ring (an eighth of a degree each)
const SPD = N / 360; // (samples a degree)
const BELOW = -5; // the rings' foot (°), under the far fogged ground
const DEG = Math.PI / 180;
/** A small seeded generator (the UI's own: the skyline is looks only, and must be the same every visit). */
const rng = (seed: number) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Smooth noise round the circle (sums of whole-number waves, so it joins up): 0..1. */
function wave(r: () => number, lo: number, hi: number, ridged = 0) {
  const parts: [number, number, number][] = [];
  for (let f = lo, a = 1; f <= hi; f = Math.round(f * 2.1 + 1), a *= 0.5) parts.push([f, a, r() * Math.PI * 2]);
  const sum = parts.reduce((t, p) => t + p[1], 0);
  return (th: number) => {
    let v = 0;
    for (const [f, a, ph] of parts) { const s = Math.sin(f * th + ph); v += a * (ridged ? 1 - Math.abs(s) ** (1 - 0.45 * ridged) : s * 0.5 + 0.5); }
    return v / sum;
  };
}
/** A skyline: the height (°) at each sample, and how much of it glows (volcano tops). */
function skyline(shape: Shape, seed: number): { h: Float32Array; glow: Float32Array } {
  const r = rng(seed), h = new Float32Array(N), glow = new Float32Array(N), th = (i: number) => (i / N) * Math.PI * 2;
  const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
  switch (shape.k) {
    case 'range': case 'hills': case 'dunes': {
      const big = wave(r, 3, 9), ridge = wave(r, shape.k === 'range' ? 7 : 5, shape.k === 'range' ? 50 : 30, shape.k === 'range' ? shape.sharp : 0), fine = wave(r, 40, 200);
      for (let i = 0; i < N; i++) {
        const t = th(i); let v = shape.k === 'range' ? big(t) * 0.45 + ridge(t) * 0.43 + fine(t) * 0.12 : big(t) * 0.6 + ridge(t) * 0.4;
        if (shape.k === 'dunes') { const s = (t * 14 + big(t) * 6) % (Math.PI * 2) / (Math.PI * 2); v = v * 0.55 + 0.45 * (s < 0.7 ? s / 0.7 : (1 - s) / 0.3) ** 1.5; } // (long windward slopes, short steep lees)
        h[i] = lerp(shape.lo, shape.hi, Math.min(1, Math.max(0, (v - 0.2) / 0.65)));
      }
      break;
    }
    case 'volcano': {
      const ridge = wave(r, 6, 80, 1);
      for (let i = 0; i < N; i++) h[i] = lerp(shape.lo * 0.4, shape.lo * 1.1, ridge(th(i)));
      for (let c = 0; c < shape.n; c++) {
        const at = (c + 0.2 + r() * 0.6) / shape.n * N, tall = lerp(shape.lo, shape.hi, 0.55 + r() * 0.45), half = (8 + r() * 6) / 360 * N, top = half * 0.16;
        for (let d = -half; d <= half; d++) {
          const i = ((Math.round(at + d) % N) + N) % N, x = Math.abs(d);
          const v = x < top ? tall - 0.15 : tall * (1 - ((x - top) / (half - top)) ** 0.75);
          if (v > h[i]) { h[i] = v; glow[i] = x < top * 1.6 ? 1 - x / (top * 1.6) : 0; }
        }
      }
      break;
    }
    case 'mesa': {
      const base = wave(r, 3, 24);
      for (let i = 0; i < N; i++) h[i] = shape.lo * (0.35 + 0.4 * base(th(i)));
      for (let m = 0; m < shape.n; m++) {
        const at = r() * N, half = (3 + r() * 9) / 360 * N, tall = lerp(shape.lo, shape.hi, 0.4 + r() * 0.6), edge = Math.max(2, half * 0.12), slant = (r() - 0.5) * 0.3;
        for (let d = -half - edge * 3; d <= half + edge * 3; d++) {
          const i = ((Math.round(at + d) % N) + N) % N, x = Math.abs(d);
          const v = x <= half ? tall + slant * d / half * 0.4 - (x / half) ** 8 * 0.2 : tall * Math.max(0, 1 - (x - half) / (edge * 3)) ** 0.5; // (sheer sides, a talus at the foot)
          if (v > h[i]) h[i] = v;
        }
      }
      break;
    }
    case 'sea': {
      const land = wave(r, 3, 40), [a0, a1] = shape.arc;
      for (let i = 0; i < N; i++) {
        const t = th(i), inArc = t > a0 && t < a1, edge = Math.min(Math.abs(t - a0), Math.abs(t - a1)), fade = inArc ? Math.max(0, 1 - edge / 0.25) : 1;
        h[i] = lerp(0.05, 1.2 + land(t) * 2.4, fade); // (the sea's edge flat at the horizon, coast rising at both ends)
      }
      for (let k = 0; k < shape.isles; k++) {
        const at = (a0 + (a1 - a0) * (0.1 + 0.8 * r())) / (Math.PI * 2) * N, half = (2 + r() * 4) / 360 * N, tall = shape.hi * (0.4 + 0.6 * r());
        for (let d = -half; d <= half; d++) { const i = ((Math.round(at + d) % N) + N) % N, v = tall * Math.cos((d / half) * Math.PI / 2) ** 0.8; if (v > h[i]) h[i] = v; }
      }
      break;
    }
    case 'trees': {
      const ground = wave(r, 3, 20);
      for (let i = 0; i < N; i++) h[i] = shape.base * (0.4 + ground(th(i)));
      const ground0 = h.slice(); // (the ground under the trees, before any trees stand on it)
      const put = (i: number, v: number) => { i = ((Math.round(i) % N) + N) % N; if (v > h[i]) h[i] = v; };
      const thin = shape.tree === 'acacia' || shape.tree === 'palm'; // (sparse: they stand apart, not as a wall)
      for (let k = 0; k < shape.n; k++) {
        const at = r() * N, g = ground0[Math.floor(at)], tall = lerp(shape.lo, shape.hi, r() ** 0.7), w = tall * (0.5 + r() * 0.4) * SPD; // (w in samples: a tree about as wide as it's tall)
        if (thin && r() < 0.3) continue;
        switch (shape.tree) {
          case 'pine': { const half = tall * (0.2 + r() * 0.06) * SPD; for (let d = -half; d <= half; d++) { const x = Math.abs(d) / half; put(at + d, g + tall * (1 - x) + tall * 0.09 * ((x * 3.2) % 1)); } put(at, g + tall * 1.04); break; } // (narrow, in stepped tiers, a spire)
          case 'broad': case 'canopy': {
            const lobes = shape.tree === 'canopy' ? 4 : 3, ww = w * 2.2; // (crowns wider than they're tall, heaped together)
            for (let l = 0; l < lobes; l++) {
              const c = at + (r() - 0.5) * ww * 0.8, rad = ww * (0.26 + r() * 0.16), top = g + tall * (0.7 + r() * 0.3) - tall * 0.3;
              for (let d = -rad; d <= rad; d++) put(c + d, top + Math.sqrt(1 - (d / rad) ** 2) * tall * 0.3);
            }
            break;
          }
          case 'dead': {
            put(at, g + tall); put(at + 1, g + tall * 0.92); // (a bare trunk, a branch or two forking off)
            for (let b = 0; b < 3; b++) { const side = r() < 0.5 ? -1 : 1, len = 2 + Math.floor(r() * w * 0.25), from = tall * (0.45 + r() * 0.35); for (let d = 1; d <= len; d++) put(at + side * d, g + from + (tall - from) * 0.8 * (d / len)); }
            break;
          }
          case 'acacia': {
            for (let d = 0; d <= 1; d++) put(at + d, g + tall * 0.8); // (a thin trunk, a wide flat crown)
            const half = w * 0.7; for (let d = -half; d <= half; d++) put(at + d, g + tall * (0.82 + 0.18 * Math.sqrt(1 - (d / half) ** 2)));
            break;
          }
          case 'palm': {
            const lean = (r() - 0.5) * 3; for (let d = 0; d <= 1; d++) put(at + d + lean * 0.5, g + tall * 0.9);
            const half = w * 0.45; for (let d = -half; d <= half; d++) { const x = Math.abs(d) / half; put(at + lean + d, g + tall * (1 - 0.35 * x * x)); } // (drooping fronds)
            break;
          }
        }
      }
      break;
    }
  }
  return { h, glow };
}

// ---- the sky dome ----

const NOISE = `float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// (value noise that wraps every W cells across, so the clouds join up all the way round)
float noise(vec2 p, float w) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec2 j = vec2(mod(i.x + 1.0, w), i.y); i.x = mod(i.x, w);
  return mix(mix(hash(i), hash(vec2(j.x, i.y)), f.x), mix(hash(i + vec2(0, 1)), hash(j + vec2(0, 1)), f.x), f.y); }
float fbm(vec2 p, float w) { float v = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { v += a * noise(p, w); p = p * 2.0 + vec2(0.0, 17.1); w *= 2.0; a *= 0.5; } return v; }`;

// The rings, painted rather than smooth: each brushed in a few flat tones by what it is (rock streaked down its gullies,
// mesas banded in strata, hills in long horizontal strokes, trees in clumped crowns), a lit edge along the skyline,
// the strokes' edges broken by noise so the tones step like a painted backdrop, not a blend.
const RING_V = `attribute vec3 aCol; attribute float aTop; attribute float aSnow; varying vec3 vCol; varying vec3 vP; varying float vTop; varying float vSnow;
void main() { vCol = aCol; vSnow = aSnow; vP = position; vTop = aTop; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const RING_F = `uniform float uFade; uniform float uKind; uniform float uSeed; uniform vec3 uSnow; varying vec3 vCol; varying vec3 vP; varying float vTop; varying float vSnow;
${NOISE}
void main() {
  float az = (atan(vP.z, vP.x) / 6.2831853 + 0.5) * 1200.0 + uSeed, y = vP.y * 190.0, depth = (vTop - vP.y) * 57.3; // (° under the skyline)
  float v, brk = noise(vec2(az * 2.0, y * 2.3), 2400.0) - 0.5;
  if (uKind < 0.5) v = fbm(vec2(az * 0.9, y * 0.22), 1080.0) * 0.7 + fbm(vec2(az * 3.0, y * 1.2), 3600.0) * 0.3; // rock: gullies running down
  else if (uKind < 1.5) v = fbm(vec2(az * 0.25, y * 1.6), 300.0) * 0.75 + noise(vec2(az * 2.0, y * 4.0), 2400.0) * 0.25; // land: long flat strokes
  else if (uKind < 2.5) v = fbm(vec2(az * 1.6, y * 1.6), 1920.0) * 0.6 + (1.0 - smoothstep(0.0, 1.2, depth)) * 0.35; // trees: clumps, lit crowns
  else v = fbm(vec2(az * 0.08, y * 1.4), 96.0) * 0.55 + fbm(vec2(az * 1.2, y * 0.3), 1440.0) * 0.45; // mesas: strata, streaked
  float t = floor(v * 4.0 + brk * 0.9) / 4.0;
  vec3 c = vCol * (0.8 + 0.42 * t);
  // Snow: caps down from the peaks, their edge ragged along the gullies (a dusting on the crowns of a snowy wood).
  if (vSnow > 0.0) { float g = fbm(vec2(az * 0.9, y * 0.35), 1080.0) - 0.5; if (depth < vSnow * (1.0 + g * 1.4) + brk * 0.15) c = uSnow * (0.86 + 0.2 * t); }
  c *= 1.0 + 0.14 * (1.0 - smoothstep(0.0, 0.35 + brk * 0.2, depth)) * step(0.05, vTop); // (light catching the skyline)
  gl_FragColor = vec4(c, uFade);
  #include <colorspace_fragment>
}`;

const DOME_V = `varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const DOME_F = `uniform vec3 uHorizon; uniform vec3 uZenith; uniform vec3 uCloud; uniform vec3 uGlow; uniform vec3 uMoon; uniform vec3 uSun; uniform vec3 uMoonDir;
uniform float uFade; uniform float uCover; uniform float uShade; uniform float uStars; uniform float uMoonOn; uniform float uTime;
varying vec3 vDir;
${NOISE}
void main() {
  vec3 d = normalize(vDir); float e = d.y;
  vec3 col = uHorizon;
  if (e > -0.02) {
    // The sky: the haze at the horizon rising into the zone's own colour, a warm glow low towards the sun.
    col = mix(uHorizon, uZenith, smoothstep(0.0, 0.28, e) * 0.85 + smoothstep(0.28, 0.9, e) * 0.15);
    float sun = max(0.0, dot(normalize(d.xz), normalize(uSun.xz)));
    col = mix(col, uGlow, pow(sun, 6.0) * (1.0 - smoothstep(0.0, 0.22, e)) * 0.45);
    // Stars and the moon (night and dusk).
    if (uStars > 0.0) { vec2 g = vec2(atan(d.z, d.x) * 180.0, e * 300.0); float s = hash(floor(g)); col += uMoon * step(0.996, s) * smoothstep(0.02, 0.1, e) * (0.5 + 0.5 * sin(uTime * 2.0 + s * 90.0)) * uStars; }
    if (uMoonOn > 0.0) { float m = dot(d, uMoonDir); col = mix(col, uMoon, smoothstep(0.9988, 0.9991, m)); col += uMoon * 0.25 * smoothstep(0.985, 0.999, m); }
    // Clouds: soft painted heaps banked up over the horizon (round tops, flat bases), drifting round; lit on top,
    // the zone's shadow underneath, fading into the haze low down.
    float az = atan(d.z, d.x) / 6.2831853 * 40.0 + uTime * 0.01;
    vec2 q = vec2(az, e * 26.0);
    float n = fbm(q, 40.0), up = fbm(q + vec2(0.0, -0.35), 40.0);
    float heap = n + 0.35 * (1.0 - smoothstep(0.0, 0.16, e)) - smoothstep(0.08, 0.45, e) * 0.3;
    float c = smoothstep(1.0 - uCover, 1.06 - uCover, heap) * smoothstep(-0.005, 0.03, e);
    // (painted: the shading stepped into three tones with brushy edges, the heaps' outlines broken up)
    float brk = noise(vec2(az * 5.0, e * 140.0), 200.0) - 0.5;
    c = smoothstep(1.0 - uCover, 1.03 - uCover, heap + brk * 0.07) * smoothstep(-0.005, 0.03, e);
    float sh = floor(clamp((n - up) * 3.5 + 0.35, 0.0, 1.0) * 3.0 + brk * 0.8) / 3.0;
    vec3 cc = mix(uCloud * 1.04, mix(uCloud, uZenith, 0.55) * (1.0 - uShade * 0.6), clamp(sh, 0.0, 1.0));
    col *= 1.0 + (fbm(vec2(az * 0.6, e * 90.0), 24.0) - 0.5) * 0.08; // (long brush strokes across the open sky)
    col = mix(col, mix(cc, uHorizon, (1.0 - smoothstep(0.0, 0.07, e)) * 0.55), c * 0.95);
  }
  gl_FragColor = vec4(col, uFade);
  #include <colorspace_fragment>
}`;

/** Drawn first, as the opaque things are (by renderOrder), but blended by its alpha (uFade), so the zone next door's sky
 *  can fade in over ours: a transparent material would be drawn after the whole scene, over it. */
const FADED = { transparent: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor };

export class Sky {
  readonly group = new THREE.Group();
  private dome: THREE.Mesh<THREE.SphereGeometry, THREE.ShaderMaterial>;
  private rings: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>[] = [];
  private key = '';
  private readonly u = {
    uHorizon: { value: new THREE.Color() }, uZenith: { value: new THREE.Color() }, uCloud: { value: new THREE.Color() }, uGlow: { value: new THREE.Color() },
    uMoon: { value: new THREE.Color() }, uSun: { value: new THREE.Vector3(-8, 26, 10) }, uMoonDir: { value: new THREE.Vector3() },
    uFade: { value: 1 }, uCover: { value: 0.4 }, uShade: { value: 0.2 }, uStars: { value: 0 }, uMoonOn: { value: 0 }, uTime: { value: 0 },
  };

  /** `layer` 1: the zone next door's sky, drawn over ours (each part just after ours) and faded in as you cross. */
  constructor(layer = 0) {
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: DOME_V, fragmentShader: DOME_F, side: THREE.BackSide, depthTest: false, depthWrite: false, fog: false, toneMapped: false, ...FADED }));
    this.dome.frustumCulled = false;
    this.group.add(this.dome);
    for (let i = 0; i < 3; i++) {
      const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ ...FADED, uniforms: { uFade: { value: 1 }, uKind: { value: 0 }, uSeed: { value: i * 37 }, uSnow: { value: new THREE.Color() } }, vertexShader: RING_V, fragmentShader: RING_F, side: THREE.DoubleSide, depthTest: false, depthWrite: false, fog: false, toneMapped: false }));
      m.frustumCulled = false;
      this.rings.push(m); this.group.add(m);
    }
    this.layer(layer);
  }
  /** Which sky it is: 0 the zone you're in, 1 the zone next door's, drawn over it. */
  layer(n: number) { this.dome.renderOrder = -30 + n; this.rings.forEach((m, i) => { m.renderOrder = -20 + i + n * 3; }); }
  /** How much of it shows (its dome, its skyline). */
  fade(dome: number, rings: number) { this.u.uFade.value = dome; for (const m of this.rings) m.material.uniforms.uFade.value = rings; }

  /** The zone's sky: its skyline (by the zone, the city its own) and colours (by its light: `fog` the haze colour
   *  before the grade, `horizon` after it, the zone's grade already applied). */
  set(zoneKind: ZoneKind, light: DungeonKind, fog: THREE.Color, horizon: THREE.Color) {
    const key = `${zoneKind}:${light}:${fog.getHex()}:${horizon.getHex()}`;
    if (key === this.key) return;
    this.key = key;
    const def = SKY[light], rings = zoneKind === 'town' ? CITY : def.rings, g = (hex: number) => gradeColour(new THREE.Color(hex));
    const u = this.u;
    u.uHorizon.value.copy(horizon); u.uZenith.value.copy(g(def.zenith)); u.uCloud.value.copy(g(def.cloud)); u.uGlow.value.copy(g(def.glow));
    u.uCover.value = def.cover; u.uShade.value = def.shade; u.uStars.value = def.stars ? 1 : 0; u.uMoonOn.value = def.moon ? 1 : 0;
    u.uMoon.value.copy(g(def.moon ?? 0xffffff));
    u.uMoonDir.value.set(Math.cos(-2.3), Math.tan(6.5 * DEG), Math.sin(-2.3)).normalize(); // (low in the north-west, where you can see it)
    let seed = 0; for (const ch of zoneKind) seed = (seed * 31 + ch.charCodeAt(0)) | 0;
    rings.forEach((ring, i) => this.build(this.rings[i], ring, seed * 7 + i, fog));
  }

  /** One ring's strip: four rows (the foot under the far ground, the horizon, two-thirds up, the top), coloured from
   *  the haze at the foot to the land (lit on the side facing the sun), snow or a glow at the top. */
  private build(mesh: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>, ring: Ring, seed: number, fog: THREE.Color) {
    const { h, glow } = skyline(ring.shape, seed);
    const peak = h.reduce((a, b) => Math.max(a, b), 0), snowAt = ring.shape.k === 'range' && ring.shape.snow !== undefined ? peak * ring.shape.snow : Infinity;
    const sunAz = Math.atan2(this.u.uSun.value.z, this.u.uSun.value.x);
    const land = fog.clone().lerp(new THREE.Color(ring.land), ring.amt), snow = ring.snow !== undefined ? fog.clone().lerp(new THREE.Color(ring.snow), Math.min(1, ring.amt + 0.35)) : null;
    const hot = ring.glow !== undefined ? new THREE.Color(ring.glow) : null;
    const haze = gradeColour(fog.clone()), low = gradeColour(fog.clone().lerp(land, 0.45));
    const tops = new Float32Array((N + 1) * 4), snows = new Float32Array((N + 1) * 4), pos = new Float32Array((N + 1) * 4 * 3), col = new Float32Array((N + 1) * 4 * 3), idx: number[] = [];
    const c = new THREE.Color(), shadeC = new THREE.Color();
    for (let i = 0; i <= N; i++) {
      const j = i % N, t = (i / N) * Math.PI * 2, x = Math.cos(t), z = Math.sin(t), top = h[j];
      const slope = (h[(j + 1) % N] - h[(j + N - 1) % N]) / (2 * 360 / N); // (° up per ° round)
      const lit = Math.max(-1, Math.min(1, slope * 1.2 * Math.sin(t - sunAz))); // (the side of a slope that faces the sun)
      shadeC.copy(land).multiplyScalar(1 + lit * 0.22);
      const ys = [BELOW, 0, top * 0.62, top];
      for (let row = 0; row < 4; row++) {
        const v = (i * 4 + row) * 3, y = Math.tan(Math.max(ys[row], row ? 0.01 : BELOW) * DEG);
        pos[v] = x; pos[v + 1] = y; pos[v + 2] = z; tops[i * 4 + row] = Math.tan(top * DEG); snows[i * 4 + row] = !snow ? 0 : ring.shape.k === 'trees' ? 0.45 : Math.max(0, top - snowAt) * 1.1;
        if (row === 0) c.copy(haze);
        else if (row === 1) c.copy(low);
        else {
          c.copy(shadeC);
                    if (hot && glow[j] > 0 && row === 3) c.lerp(hot, glow[j]);
          if (!(hot && glow[j] > 0 && row === 3)) gradeColour(c);
        }
        col[v] = c.r; col[v + 1] = c.g; col[v + 2] = c.b;
      }
      if (i < N) for (let row = 0; row < 3; row++) { const a = i * 4 + row, b = a + 4; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('aCol', new THREE.BufferAttribute(col, 3)); geo.setAttribute('aTop', new THREE.BufferAttribute(tops, 1)); geo.setAttribute('aSnow', new THREE.BufferAttribute(snows, 1)); geo.setIndex(idx);
    mesh.geometry.dispose(); mesh.geometry = geo;
    if (snow) mesh.material.uniforms.uSnow.value.copy(gradeColour(snow.clone()));
    const k = ring.shape.k; mesh.material.uniforms.uKind.value = k === 'range' || k === 'volcano' ? 0 : k === 'trees' ? 2 : k === 'mesa' ? 3 : 1;
  }

  /** Follow the camera (the sky never gets nearer), sized inside its far plane; the clouds drift with `time`. */
  update(camera: THREE.PerspectiveCamera, time: number, sun: THREE.Vector3) {
    this.group.position.copy(camera.position);
    const far = camera.far;
    this.dome.scale.setScalar(far * 0.97);
    this.rings.forEach((m, i) => m.scale.setScalar(far * (0.92 - i * 0.06)));
    this.u.uTime.value = time; this.u.uSun.value.copy(sun);
  }
}
