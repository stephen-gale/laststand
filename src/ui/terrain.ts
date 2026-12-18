// Rolling ground: hills and hollows, and in the wild zones' second countries (the plains' highlands, the canyons'
// Desolace) a raised upland, so no zone is one flat plane (Steve, 2026-12-16: "ensure there's some elevation differences
// for all zones"). It's only for show: the game's rules stay on the flat (the engine is 2D), and the drawing lifts
// everything (the ground, scenery, characters, effects, health bars) by the height under it, in the vertex shader. What
// is built level stays flat, the hills easing down to it over 12 m: the town or settlement, water, lava and the sea,
// a zone's rim, the rope bridges, and each landmark's ground.
//
// The same height comes from `heightAt` (for the camera and anything placed on screen from a world position, and the
// floors' meshes, baked) and from the GLSL below: the sine hills times a map of where they may rise (red) plus the
// upland's lift (green), one texel a cell, both sampled the same way. Only the game's own renderer uses it (the portrait
// and the character screen's figure have renderers of their own, and stay level).
import * as THREE from 'three';
import { CELL, WORLD, type Zone } from '../engine/world';
import { CHASM_DEPTH } from '../engine/chunks';
import { effects } from './gfx';

/** How high the hills go (m), how quickly they ease down to the flat places (m), how high the uplands stand (m) and
 *  how wide their slopes are (cells), and the flat band round a wild zone's rim (m). */
const HILLS = { height: 3.6, fade: 12, upland: 4.5, slope: 3, rim: 8 };

interface Terrain { seed: number; key: string; phase: number[]; chasm: Set<string> | null; x0: number; z0: number; nx: number; nz: number; hill: Float32Array; lift: Float32Array; tex: THREE.DataTexture }
let T: Terrain | null = null;
let main: THREE.WebGLRenderer | null = null;
/** The hills' map and the sine hills' phases, shared by every lifted shader (their values swapped for each world: the
 *  shaders themselves are the same in every zone, so a new zone never has every shader compiled again, which took
 *  seconds on a phone and was most of the loading screen between zones). */
const MAP = { value: null as THREE.DataTexture | null };
const PHASE = { value: new THREE.Vector4() };
/** The seam to the zone next door, drawn on past a pass's edge (Steve 2026-12-17: "It needs to be seamless"): beyond the
 *  line through `SEAM_AT` (x, z, and its way out n.x, n.z) the hills are the other zone's (`MAP2`, `PHASE2`), read at the
 *  point less `SEAM_OFF` (x, z, and 1 while there's a seam). */
const MAP2 = { value: null as THREE.DataTexture | null };
const PHASE2 = { value: new THREE.Vector4() };
const SEAM_AT = { value: new THREE.Vector4(0, 0, 0, 1) };
const SEAM_OFF = { value: new THREE.Vector3() };
let N: Terrain | null = null;
const seam = { on: false, ax: 0, az: 0, nx: 0, nz: 0, ox: 0, oz: 0 };

/** The sine hills (before the map says where they may rise). */
function waves(p: number[], x: number, z: number) {
  return 0.5 * Math.sin(x * 0.09 + p[0]) * Math.sin(z * 0.08 + p[1]) + 0.2 * Math.sin((x * 0.6 + z * 0.8) * 0.06 + p[2])
    + 0.35 * Math.sin((x * -0.8 + z * 0.5) * 0.17 + p[3]) + 0.2 * Math.sin((x * 0.3 - z * 0.9) * 0.26 + p[0] + p[2]) + 0.3;
}
/** The map at a point, as the GPU's linear filter reads it (texel k's middle at x0 + (k + 0.5) cells). */
function sample(t: Terrain, a: Float32Array, x: number, z: number) {
  const u = Math.max(0, Math.min(t.nx - 1, (x - t.x0) / CELL - 0.5)), v = Math.max(0, Math.min(t.nz - 1, (z - t.z0) / CELL - 0.5));
  const i = Math.min(t.nx - 2, Math.floor(u)), j = Math.min(t.nz - 2, Math.floor(v)), fu = u - i, fv = v - j, at = (ii: number, jj: number) => a[jj * t.nx + ii];
  return (at(i, j) * (1 - fu) + at(i + 1, j) * fu) * (1 - fv) + (at(i, j + 1) * (1 - fu) + at(i + 1, j + 1) * fu) * fv;
}

/** The height (m) at a point (past the seam, the zone next door's). */
export function heightAt(x: number, z: number): number {
  if (!T) return 0;
  if (seam.on && N && (x - seam.ax) * seam.nx + (z - seam.az) * seam.nz > 0) return hillsOf(N, x - seam.ox, z - seam.oz);
  return hillsOf(T, x, z);
}
function hillsOf(t: Terrain, x: number, z: number) {
  return HILLS.height * waves(t.phase, x, z) * sample(t, t.hill, x, z) + HILLS.upland * sample(t, t.lift, x, z);
}

/** The ground itself (the floor's mesh, not what stands on it): a chunked zone's chasms cut down into it. A point
 *  sinks only where every cell it touches is chasm, so a gorge's lip stays at the top and its walls fall within its
 *  own cells (nothing walks there: the chasm isn't open ground), and the ground under a bridge stays deep. */
export function groundAt(x: number, z: number): number {
  const h = heightAt(x, z), c = T?.chasm;
  if (!c?.size) return h;
  const e = 0.01, cells = new Set([[x - e, z - e], [x + e, z - e], [x - e, z + e], [x + e, z + e]].map(([a, b]) => `${Math.floor(a / CELL)},${Math.floor(b / CELL)}`));
  return [...cells].every(k => c.has(k)) ? h - CHASM_DEPTH : h;
}

/** Where the hills may rise (0 flat .. 1) and the uplands' lift (0 .. 1), a texel a cell over the whole world. */
function hillMap(z: Zone) {
  const x0 = -WORLD.hw - 4 * CELL, z0 = -WORLD.hh - 4 * CELL, nx = Math.ceil(WORLD.hw * 2 / CELL) + 8, nz = Math.ceil(WORLD.hh * 2 / CELL) + 8, N = nx * nz, nx_ = nx;
  const flat = new Uint8Array(N), hard = new Uint8Array(N), up = new Float32Array(N); // flat: no hills; hard: no upland either
  const idx = (cx: number, cz: number) => { const i = cx - Math.floor(x0 / CELL), j = cz - Math.floor(z0 / CELL); return i < 0 || j < 0 || i >= nx || j >= nz ? -1 : j * nx + i; };
  const disc = (x: number, zz: number, r: number, both: boolean) => {
    for (let cx = Math.floor((x - r) / CELL); cx <= Math.floor((x + r) / CELL); cx++) for (let cz = Math.floor((zz - r) / CELL); cz <= Math.floor((zz + r) / CELL); cz++) {
      const k = idx(cx, cz); if (k < 0 || Math.hypot((cx + 0.5) * CELL - x, (cz + 0.5) * CELL - zz) > r + CELL * 0.7) continue;
      flat[k] = 1; if (both) hard[k] = 1;
    }
  };
  const cell = (key: string, both = true) => { const [cx, cz] = key.split(',').map(Number), k = idx(cx, cz); if (k >= 0) { flat[k] = 1; if (both) hard[k] = 1; } };
  if (z.town) { const t = z.town; for (let x = t.x - t.wide / 2 - 3; x <= t.x + t.wide / 2 + 3; x += CELL / 2) for (let zz = t.z - t.deep / 2 - 3; zz <= t.z + t.deep / 2 + 3; zz += CELL / 2) disc(x, zz, 0, true); }
  for (const d of z.dungeons) {
    for (const k of d.water) cell(k); for (const k of d.lava) cell(k); for (const k of d.built) cell(k);
    for (const k of d.alt ?? []) { const [cx, cz] = k.split(',').map(Number), i = idx(cx, cz); if (i >= 0) up[i] = 1; }
    for (const b of d.bridges ?? []) disc(b.x, b.z, b.len / 2 + 8, true);
    // (The rim: a band just inside the zone's box, so the water's and sea's sheets meet level ground at their edges.)
    const b = d.box, rim = Math.ceil(HILLS.rim / CELL);
    for (let cx = b.cx0 - 4; cx <= b.cx1 + 4; cx++) for (let cz = b.cz0 - 4; cz <= b.cz1 + 4; cz++) {
      const inner = Math.min(cx - b.cx0, b.cx1 - cx, cz - b.cz0, b.cz1 - cz);
      if (inner < rim) { const k = idx(cx, cz); if (k >= 0) { flat[k] = 1; hard[k] = 1; } }
    }
  }
  for (const m of z.marks ?? []) disc(m.x, m.z, m.r + 2, false);
  // (Along the edge at each pass, both sides, level: the zone next door meets it there on the flat.)
  for (const e of z.exits ?? []) {
    const dx = e.at.x - e.land.x, dz = e.at.z - e.land.z, l = Math.hypot(dx, dz) || 1, nx = dx / l, nz = dz / l;
    for (let k = 0; k < N; k++) { const i = k % nx_, j = Math.floor(k / nx_), px = x0 + (i + 0.5) * CELL, pz = z0 + (j + 0.5) * CELL; if (Math.abs((px - e.at.x) * nx + (pz - e.at.z) * nz) < HILLS.rim + CELL) { flat[k] = 1; hard[k] = 1; } }
  }
  if (z.dungeons.length && z.ruins.r) disc(z.ruins.x, z.ruins.z, z.ruins.r + 2, false);
  // Distance (m) to the nearest flat cell (a chamfer pass each way), eased to 0..1 over the fade.
  const dist = (src: Uint8Array) => {
    const d = new Float32Array(N).fill(1e9);
    for (let k = 0; k < N; k++) if (src[k]) d[k] = 0;
    const D = CELL, D2 = CELL * Math.SQRT2;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i; let v = d[k];
      if (i > 0) v = Math.min(v, d[k - 1] + D); if (j > 0) { v = Math.min(v, d[k - nx] + D); if (i > 0) v = Math.min(v, d[k - nx - 1] + D2); if (i < nx - 1) v = Math.min(v, d[k - nx + 1] + D2); } d[k] = v; }
    for (let j = nz - 1; j >= 0; j--) for (let i = nx - 1; i >= 0; i--) { const k = j * nx + i; let v = d[k];
      if (i < nx - 1) v = Math.min(v, d[k + 1] + D); if (j < nz - 1) { v = Math.min(v, d[k + nx] + D); if (i < nx - 1) v = Math.min(v, d[k + nx + 1] + D2); if (i > 0) v = Math.min(v, d[k + nx - 1] + D2); } d[k] = v; }
    return d;
  };
  const ease = (v: number) => { const u = Math.max(0, Math.min(1, v)); return u * u * (3 - 2 * u); };
  const df = dist(flat), dh = dist(hard), hill = new Float32Array(N), lift = new Float32Array(N);
  // The uplands: blurred to slopes a few cells wide (a box blur each way, twice), then kept off the hard-flat places.
  let a = up;
  for (let pass = 0; pass < 2; pass++) {
    const R = HILLS.slope, h1 = new Float32Array(N), h2 = new Float32Array(N);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { let s = 0, n = 0; for (let o = -R; o <= R; o++) { const ii = i + o; if (ii >= 0 && ii < nx) { s += a[j * nx + ii]; n++; } } h1[j * nx + i] = s / n; }
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { let s = 0, n = 0; for (let o = -R; o <= R; o++) { const jj = j + o; if (jj >= 0 && jj < nz) { s += h1[jj * nx + i]; n++; } } h2[j * nx + i] = s / n; }
    a = h2;
  }
  for (let k = 0; k < N; k++) { hill[k] = ease(df[k] / HILLS.fade); lift[k] = ease(a[k] * 1.6 - 0.3) * ease(dh[k] / HILLS.fade); }
  const data = new Uint8Array(N * 4);
  for (let k = 0; k < N; k++) { data[k * 4] = Math.round(hill[k] * 255); data[k * 4 + 1] = Math.round(lift[k] * 255); data[k * 4 + 3] = 255; }
  // (Kept as the bytes the GPU reads, so heightAt and the shader agree exactly.)
  for (let k = 0; k < N; k++) { hill[k] = data[k * 4] / 255; lift[k] = data[k * 4 + 1] / 255; }
  const tex = new THREE.DataTexture(data, nx, nz, THREE.RGBAFormat);
  tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearFilter; tex.generateMipmaps = false; tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping; tex.needsUpdate = true;
  return { x0, z0, nx, nz, hill, lift, tex };
}

const glsl = (t: Terrain) => {
  const f = (v: number) => v.toFixed(4);
  return `
uniform sampler2D terrainMap;
uniform vec4 terrainPhase;
uniform sampler2D terrainMap2;
uniform vec4 terrainPhase2;
uniform vec4 terrainSeam;
uniform vec3 terrainOff;
float terrainWaves(vec2 q, vec4 p) {
  return 0.5 * sin(q.x * 0.09 + p.x) * sin(q.y * 0.08 + p.y) + 0.2 * sin((q.x * 0.6 + q.y * 0.8) * 0.06 + p.z)
    + 0.35 * sin((q.x * -0.8 + q.y * 0.5) * 0.17 + p.w) + 0.2 * sin((q.x * 0.3 - q.y * 0.9) * 0.26 + p.x + p.z) + 0.3;
}
float terrainH(vec2 q) {
  vec2 uvOf = vec2(${f(t.x0)}, ${f(t.z0)}), size = vec2(${f(t.nx * CELL)}, ${f(t.nz * CELL)});
  if (terrainOff.z > 0.5 && dot(q - terrainSeam.xy, terrainSeam.zw) > 0.0) {
    vec2 r = q - terrainOff.xy;
    vec4 m2 = texture2D(terrainMap2, (r - uvOf) / size);
    return ${f(HILLS.height)} * terrainWaves(r, terrainPhase2) * m2.r + ${f(HILLS.upland)} * m2.g;
  }
  vec4 m = texture2D(terrainMap, (q - uvOf) / size);
  return ${f(HILLS.height)} * terrainWaves(q, terrainPhase) * m.r + ${f(HILLS.upland)} * m.g;
}
`;
};

/** Lay the hills for a world (once per world; the game's renderer only). The last world's are kept a while (it may be
 *  the zone next door, drawn on past the seam). */
export function setTerrain(renderer: THREE.WebGLRenderer, seed: number, z: Zone) {
  main = renderer;
  const first = !T, next = makeTerrain(seed, z);
  if (T && T !== next) ready.set(T.seed, T);
  T = next; ready.delete(seed);
  while (ready.size > 3) { const [k, t] = ready.entries().next().value!; if (t === N) { ready.delete(k); ready.set(k, t); continue; } t.tex.dispose(); ready.delete(k); }
  MAP.value = T.tex; PHASE.value.set(T.phase[0], T.phase[1], T.phase[2], T.phase[3]);
  if (!MAP2.value) MAP2.value = T.tex;
  // (The first world: every shader built before it, with no hills in it, built again with them.)
  if (first) for (const m of lifted) m.needsUpdate = true;
}
/** The zone next door's hills past the seam (its seed's worked out ahead): the line through `at` facing out `n` (in
 *  this zone's ground), and `off`, where the other zone's ground is drawn from (its point plus off is ours). Null: none. */
export function setSeam(seed: number | null, at?: { x: number; z: number }, n?: { x: number; z: number }, off?: { x: number; z: number }) {
  const t = seed === null ? undefined : ready.get(seed);
  if (!t || !at || !n || !off) { seam.on = false; N = null; SEAM_OFF.value.z = 0; return; }
  N = t; Object.assign(seam, { on: true, ax: at.x, az: at.z, nx: n.x, nz: n.z, ox: off.x, oz: off.z });
  MAP2.value = t.tex; PHASE2.value.set(t.phase[0], t.phase[1], t.phase[2], t.phase[3]);
  SEAM_AT.value.set(at.x, at.z, n.x, n.z); SEAM_OFF.value.set(off.x, off.z, 1);
}
/** Zones whose hills are worked out ahead (the one over the pass you're walking to, the one you're flying to, the one
 *  you've just left). */
const ready = new Map<number, Terrain>();
/** A world's hills, worked out (or taken from those worked out ahead). */
function makeTerrain(seed: number, z: Zone): Terrain {
  const hit = ready.get(seed);
  if (hit) return hit;
  let s = (seed * 2654435761) >>> 0;
  const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const phase = [r() * 6.28, r() * 6.28, r() * 6.28, r() * 6.28];
  return { seed, key: 't', phase, chasm: z.dungeons.find(d => d.chasm?.size)?.chasm ?? null, ...hillMap(z) };
}
/** Work a zone's hills out ahead, so going there is only a swap. */
export function prepareTerrain(seed: number, z: Zone) {
  if (ready.has(seed) || T?.seed === seed) return;
  ready.set(seed, makeTerrain(seed, z));
}
/** Do something (build a zone's ground ahead) as if its hills were the ones in use, and no seam. */
export function withTerrain<R>(seed: number, fn: () => R): R {
  const t = ready.get(seed) ?? (T?.seed === seed ? T : undefined), was = T, on = seam.on;
  if (!t) return fn();
  T = t; seam.on = false;
  try { return fn(); } finally { T = was; seam.on = on; }
}
/** Every material whose shader has the hills in it. */
const lifted = new Set<THREE.Material>();

// Every material's shader, when the game's renderer compiles it: everything lifted by the ground's height under it
// (meshes, instanced scenery, skinned figures, shadows, and sprites by their middle).
const proto = THREE.Material.prototype as THREE.Material & { onBeforeCompile: (s: THREE.WebGLProgramParametersWithUniforms, r: THREE.WebGLRenderer) => void };
const baseKey = proto.customProgramCacheKey;
proto.customProgramCacheKey = function (this: THREE.Material) { return baseKey.call(this) + (T?.key ?? ''); };
proto.onBeforeCompile = function (this: THREE.Material, sh, renderer) { if (renderer === main) lifted.add(this); lift(sh, renderer); };
/** Put the hills into a shader (materials with an onBeforeCompile of their own call this too). */
export function lift(sh: { vertexShader: string; fragmentShader?: string; uniforms?: Record<string, THREE.IUniform> }, renderer: THREE.WebGLRenderer) {
  if (!T || renderer !== main) return;
  if (sh.fragmentShader !== undefined) effects(sh as Parameters<typeof effects>[0]); // (the zone's colour grade and the figures' rim light: gfx.ts)
  let v = sh.vertexShader;
  if (sh.uniforms) { sh.uniforms.terrainMap = MAP; sh.uniforms.terrainPhase = PHASE; sh.uniforms.terrainMap2 = MAP2; sh.uniforms.terrainPhase2 = PHASE2; sh.uniforms.terrainSeam = SEAM_AT; sh.uniforms.terrainOff = SEAM_OFF; }
  if (v.includes('terrainH')) return;
  v = v.replace('#include <common>', `#include <common>\n#define TERRAIN 1\n${glsl(T)}`)
    .replace('#include <project_vertex>', `vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
  mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
  mvPosition = instanceMatrix * mvPosition;
#endif
vec4 tWorld = modelMatrix * mvPosition; tWorld.y += terrainH(tWorld.xz);
mvPosition = viewMatrix * tWorld;
gl_Position = projectionMatrix * mvPosition;`)
    .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0\n  worldPosition.y += terrainH(worldPosition.xz);\n#endif')
    .replace('vec4 mvPosition = modelViewMatrix[ 3 ];', 'vec4 sWorld = modelMatrix[ 3 ]; sWorld.y += terrainH(sWorld.xz); vec4 mvPosition = viewMatrix * sWorld;');
  sh.vertexShader = v;
}
