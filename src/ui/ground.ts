// The ground's surface up close: painted tiles (grass blades, soil with pebbles, sand, snow, mud, stone), drawn once
// on canvases and repeated over the world in the shader, two sizes mixed and turned so the repeat doesn't show, with
// a soft noise to break up where grass meets soil. The world's own low-resolution map (world.ts) still says where
// each goes and tints it, so paths, clearings and the ruins keep their look from afar.
import * as THREE from 'three';
import { baked } from './bake';
import { U } from './gfx';

type Paint = (g: CanvasRenderingContext2D, S: number, r: () => number) => void;

/** A tile S px square that repeats seamlessly: everything is drawn again shifted by a tile each way. */
function tile(S: number, seed: number, base: string, paint: Paint): THREE.Texture {
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d')!;
  g.fillStyle = base; g.fillRect(0, 0, S, S);
  let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const wrap = (draw: (dx: number, dy: number) => void) => { for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) draw(dx, dy); };
  const proxy = new Proxy(g, {
    get(t, k) {
      const v = (t as unknown as Record<string | symbol, unknown>)[k];
      if (typeof v !== 'function') return v;
      // Shapes are drawn nine times (wrapped); state calls pass straight through.
      if (k === 'fillRect' || k === 'fill' || k === 'stroke') return (...a: unknown[]) => {
        if (k === 'fillRect') { const [x, y, w, h] = a as number[]; wrap((dx, dy) => t.fillRect(x + dx, y + dy, w, h)); return; }
        const m = t.getTransform(); wrap((dx, dy) => { t.setTransform(m.a, m.b, m.c, m.d, m.e + dx, m.f + dy); (t[k as 'fill'])(); }); t.setTransform(m);
      };
      return (v as (...a: unknown[]) => unknown).bind(t);
    },
    set(t, k, v) { (t as unknown as Record<string | symbol, unknown>)[k] = v; return true; },
  });
  paint(proxy, S, r);
  const tex = baked(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}

const rgb = (a: number[]) => `rgb(${a.map(v => Math.max(0, Math.min(255, v | 0))).join(',')})`;
const blob = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, rot = 0) => { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); g.fill(); };

/** Grass: a mottled green under a thick layer of short blades leaning every way, a few clover leaves and tiny flowers. */
const grass: Paint = (g, S, r) => {
  for (let k = 0; k < 70; k++) { g.fillStyle = rgb([70 + r() * 20, 100 + r() * 26, 46 + r() * 14]); g.globalAlpha = 0.35; blob(g, r() * S, r() * S, 8 + r() * 20, 6 + r() * 16, r() * 3); }
  g.globalAlpha = 1; g.lineCap = 'round';
  for (let k = 0; k < 2600; k++) {
    const x = r() * S, y = r() * S, len = 3 + r() * 6, a = -Math.PI / 2 + (r() - 0.5) * 1.6, v = r();
    g.strokeStyle = v < 0.25 ? rgb([44 + r() * 12, 70 + r() * 16, 34]) : v < 0.85 ? rgb([78 + r() * 26, 112 + r() * 30, 50 + r() * 16]) : rgb([104 + r() * 20, 132 + r() * 16, 60]);
    g.lineWidth = 0.8 + r() * 0.9;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * len * 0.5 + (r() - 0.5) * 2, y + Math.sin(a) * len * 0.5, x + Math.cos(a) * len, y + Math.sin(a) * len); g.stroke();
  }
  for (let k = 0; k < 14; k++) { // clover
    const x = r() * S, y = r() * S; g.fillStyle = rgb([60, 108 + r() * 20, 44]);
    for (let l = 0; l < 3; l++) blob(g, x + Math.cos(l * 2.1) * 1.6, y + Math.sin(l * 2.1) * 1.6, 1.5, 1.5);
  }
  for (let k = 0; k < 10; k++) { g.fillStyle = r() < 0.5 ? '#e8e2c8' : '#d8c060'; blob(g, r() * S, r() * S, 1, 1); }
};

/** Soil: packed earth in patches of brown, small stones with a lit top and a shadow, a few cracks and twigs. */
const soil: Paint = (g, S, r) => {
  for (let k = 0; k < 900; k++) { const v = r(); g.fillStyle = rgb([104 + v * 34, 84 + v * 26, 60 + v * 18]); g.globalAlpha = 0.22; blob(g, r() * S, r() * S, 1.5 + r() * 3, 1 + r() * 2.5, r() * 3); }
  g.globalAlpha = 1;
  for (let k = 0; k < 1400; k++) { const v = r(); g.fillStyle = v < 0.5 ? 'rgba(60,44,30,.35)' : 'rgba(190,160,120,.25)'; g.fillRect(r() * S, r() * S, 1, 1); }
  g.strokeStyle = 'rgba(62,46,32,.45)'; g.lineWidth = 0.8;
  for (let k = 0; k < 10; k++) { let x = r() * S, y = r() * S; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 4; j++) { x += (r() - 0.5) * 14; y += (r() - 0.5) * 14; g.lineTo(x, y); } g.stroke(); }
  for (let k = 0; k < 40; k++) {
    const x = r() * S, y = r() * S, w = 1.2 + r() * 3, h = w * (0.6 + r() * 0.3), rot = r() * 3, v = 96 + r() * 40;
    g.fillStyle = 'rgba(40,30,22,.5)'; blob(g, x + 0.8, y + 0.9, w, h, rot);
    g.fillStyle = rgb([v, v * 0.95, v * 0.88]); blob(g, x, y, w, h, rot);
    g.fillStyle = 'rgba(255,250,235,.18)'; blob(g, x - w * 0.25, y - h * 0.3, w * 0.45, h * 0.35, rot);
  }
  g.strokeStyle = 'rgba(70,50,30,.8)'; g.lineWidth = 1;
  for (let k = 0; k < 5; k++) { const x = r() * S, y = r() * S, a = r() * 6.28, l = 5 + r() * 8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
};

/** Cobbles: the city's paving (Steve, 2026-12-16: "the main city should look as such"; then bigger, uneven, not in neat
 *  rows; then less contrast): worn grey stones about 40 cm across, each an irregular rounded shape of its own size, turn and shade,
 *  set on a jittered grid with dark joints between, lit on top and shadowed at the foot, the odd one mossy or cracked.
 *  One tile is 2.4 m square. */
const cobble: Paint = (g, S, r) => {
  g.fillStyle = '#5e5650'; g.fillRect(0, 0, S, S); // (the joints: a little darker than the stones, not black)
  const n = 6, cell = S / n;
  const stone = (cx: number, cy: number, rad: number, rot: number, grow: number) => {
    const k = 8, pts: [number, number][] = [];
    for (let i = 0; i < k; i++) { const a = rot + i / k * Math.PI * 2, d = rad * (0.78 + r() * 0.3) * grow; pts.push([cx + Math.cos(a) * d * 1.08, cy + Math.sin(a) * d * 0.92]); }
    g.beginPath();
    const mid = (i: number) => [(pts[i][0] + pts[(i + 1) % k][0]) / 2, (pts[i][1] + pts[(i + 1) % k][1]) / 2];
    g.moveTo(mid(k - 1)[0], mid(k - 1)[1]);
    for (let i = 0; i < k; i++) { const m = mid(i); g.quadraticCurveTo(pts[i][0], pts[i][1], m[0], m[1]); }
    g.closePath();
  };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const cx = (i + 0.5 + (j % 2) * 0.5 + (r() - 0.5) * 0.35) * cell, cy = (j + 0.5 + (r() - 0.5) * 0.35) * cell;
    const rad = cell * (0.48 + r() * 0.1), rot = r() * 6.28, v = 96 + r() * 22, warm = r() * 18, seed = r();
    const shape = (grow: number, dx = 0, dy = 0) => { const keep = r; let t = seed * 1e6 + 1; r = () => { t = (t * 16807) % 2147483647; return t / 2147483647; }; stone(cx + dx, cy + dy, rad, rot, grow); r = keep; };
    g.fillStyle = rgb([v + warm, v + warm * 0.6, v - 4]); shape(1); g.fill();
    g.fillStyle = 'rgba(255,248,230,.08)'; shape(0.7, -rad * 0.12, -rad * 0.18); g.fill(); // (its top, catching the light)
    g.strokeStyle = 'rgba(50,44,38,.22)'; g.lineWidth = 2; shape(1); g.stroke(); // (a soft rim into the joint)
    for (let k = 0; k < 14; k++) { g.fillStyle = r() < 0.5 ? 'rgba(40,36,32,.14)' : 'rgba(230,224,210,.1)'; g.fillRect(cx + (r() - 0.5) * rad, cy + (r() - 0.5) * rad, 2, 2); }
    if (r() < 0.1) { g.fillStyle = 'rgba(80,110,50,.3)'; blob(g, cx + (r() - 0.5) * rad, cy + rad * 0.75, rad * 0.4, rad * 0.18); } // (moss in a joint)
    if (r() < 0.1) { g.strokeStyle = 'rgba(40,34,30,.35)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(cx - rad * 0.4, cy - rad * 0.2); g.lineTo(cx, cy + rad * 0.1); g.lineTo(cx + rad * 0.3, cy); g.stroke(); }
  }
};
/** The cobbles' tile (made once). */
let cobbles: THREE.Texture | null = null;
export const cobbleTile = () => { if (!cobbles) { cobbles = tile(512, 41, '#3e3834', cobble); cobbles.anisotropy = 16; } return cobbles; };

/** The settlements' dirt paths' tile (made once): the soil tile drawn bigger, 3 m to the tile, so its stones read. */
export const soilTile = () => theTiles().soil;

/** Soft noise (grey), for breaking up edges and big patches of light and dark. */
const noise: Paint = (g, S, r) => {
  g.filter = 'blur(6px)';
  for (let k = 0; k < 160; k++) { const v = r() * 255; g.fillStyle = rgb([v, v, v]); g.globalAlpha = 0.5; blob(g, r() * S, r() * S, 8 + r() * 22, 8 + r() * 22); }
  g.globalAlpha = 1; g.filter = 'none';
};

let tiles: { grass: THREE.Texture; soil: THREE.Texture; noise: THREE.Texture } | null = null;
const theTiles = () => tiles ??= { grass: tile(256, 7, '#5a7a3a', grass), soil: tile(256, 13, '#7a6044', soil), noise: tile(128, 29, '#808080', noise) };

/** Turn the forest's ground material into the painted one. Its map's colour is the tint; its alpha, how much is soil
 * (1) rather than grass (0). The ground mesh sits at the world's origin, so its own x, z are the world's. */
export function paintGround(mat: THREE.MeshStandardMaterial) {
  const t = theTiles();
  mat.onBeforeCompile = sh => {
    sh.uniforms.tGrass = { value: t.grass }; sh.uniforms.tSoil = { value: t.soil }; sh.uniforms.tNoise = { value: t.noise }; sh.uniforms.uGroundTone = U.groundTone;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vGround; varying float vUp;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGround = position.xz; vUp = normal.y;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <map_pars_fragment>', `#include <map_pars_fragment>
uniform sampler2D tGrass, tSoil, tNoise; uniform vec2 uGroundTone; varying vec2 vGround; varying float vUp;
// Two sizes of the same tile, the second turned, mixed by the noise, so no repeat shows.
vec3 twice(sampler2D t, vec2 p, float n) {
  vec3 a = texture2D(t, p / 3.2).rgb, b = texture2D(t, mat2(0.8, -0.6, 0.6, 0.8) * p / 5.3 + 0.37).rgb;
  return mix(a, b, smoothstep(0.35, 0.65, n));
}`)
      .replace('#include <map_fragment>', `
vec4 macro = texture2D(map, vMapUv);
float n = texture2D(tNoise, vGround / 17.0).r, big = texture2D(tNoise, vGround / 71.0 + 0.5).r;
// How much soil: the map's say, its edge broken up by the noise, and more on steep slopes.
float soilAmt = clamp(macro.a + (n - 0.5) * 0.7 + (1.0 - vUp) * 5.0, 0.0, 1.0);
soilAmt = smoothstep(0.38, 0.62, soilAmt);
vec3 gr = twice(tGrass, vGround, n) * vec3(0.84, 0.86, 0.9), so = twice(tSoil, vGround, 1.0 - n);
// Tint by the map against the plain grass and soil it was made from, so the ruins' grey and every world's shades stay.
vec3 plain = mix(vec3(0.069, 0.136, 0.034), vec3(0.195, 0.120, 0.061), macro.a);
vec3 tint = clamp(macro.rgb / plain, 0.6, 1.6);
diffuseColor.rgb *= mix(gr, so, soilAmt) * mix(vec3(1.0), tint, 0.7) * (0.88 + big * 0.24);
float mid = texture2D(tNoise, vGround / 6.1 + 0.7).r;
diffuseColor.rgb *= mix(1.0, uGroundTone.x, smoothstep(0.03, 0.2, dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)))) * (1.0 + ((big - 0.5) * 1.4 + (mid - 0.5)) * uGroundTone.y); // (darker and patchier: gfx.ts STANDOUT)
`);
  };
  mat.customProgramCacheKey = () => 'ground';
}

/** Sand: wind ripples in long soft bands, fine grains, a few pebbles and shell bits (grey: a pattern only). */
const sand: Paint = (g, S, r) => {
  g.lineCap = 'round';
  for (let k = 0; k < 26; k++) { // (ripples: a lit crest with its shadow just below, gently waving)
    const y0 = (k + r() * 0.4) * S / 26, amp = 3 + r() * 4, ph = r() * 6.28;
    const wave = (dy: number) => { g.beginPath(); for (let x = -8; x <= S + 8; x += 8) { const y = y0 + dy + Math.sin(x / S * Math.PI * 2 * 2 + ph) * amp; x < 0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); };
    g.strokeStyle = rgb([150, 150, 150]); g.lineWidth = 3; g.globalAlpha = 0.7; wave(0);
    g.strokeStyle = rgb([100, 100, 100]); g.lineWidth = 2.5; wave(3.5); g.globalAlpha = 1;
  }
  for (let k = 0; k < 2600; k++) { const v = 90 + r() * 80; g.fillStyle = rgb([v, v, v]); g.fillRect(r() * S, r() * S, 1, 1); }
  for (let k = 0; k < 18; k++) { const x = r() * S, y = r() * S, w = 1.5 + r() * 2.5; g.fillStyle = 'rgba(40,40,40,.5)'; blob(g, x + 0.8, y + 0.8, w, w * 0.7); g.fillStyle = rgb([150 + r() * 40, 150, 150]); blob(g, x, y, w, w * 0.7); }
};
/** Snow: soft drifts, wind-scoured streaks and a sparkle of crystals. */
const snow: Paint = (g, S, r) => {
  for (let k = 0; k < 60; k++) { const v = 112 + r() * 34; g.fillStyle = rgb([v, v, v]); g.globalAlpha = 0.4; blob(g, r() * S, r() * S, 12 + r() * 30, 6 + r() * 14, r() * 0.4); }
  g.globalAlpha = 1; g.lineCap = 'round';
  for (let k = 0; k < 50; k++) { const x = r() * S, y = r() * S, l = 14 + r() * 30; g.strokeStyle = 'rgba(90,90,90,.35)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 2, x + l, y + 1); g.stroke(); g.strokeStyle = 'rgba(200,200,200,.5)'; g.beginPath(); g.moveTo(x, y - 2); g.quadraticCurveTo(x + l / 2, y - 4, x + l, y - 1); g.stroke(); }
  for (let k = 0; k < 500; k++) { g.fillStyle = r() < 0.7 ? 'rgba(230,230,230,.8)' : 'rgba(80,80,80,.3)'; g.fillRect(r() * S, r() * S, 1, 1); }
};
/** Mud: wet dark hollows with a sheen at their rims, churned clods, puddle glints and pebbles. */
const mud: Paint = (g, S, r) => {
  for (let k = 0; k < 40; k++) { const x = r() * S, y = r() * S, rx = 8 + r() * 22, ry = rx * (0.4 + r() * 0.4), a = r() * 3; g.fillStyle = 'rgba(60,60,60,.55)'; blob(g, x, y, rx, ry, a); g.fillStyle = 'rgba(190,190,190,.35)'; blob(g, x - rx * 0.2, y - ry * 0.5, rx * 0.6, ry * 0.18, a); }
  for (let k = 0; k < 500; k++) { const x = r() * S, y = r() * S, w = 1.5 + r() * 3, v = 100 + r() * 60; g.fillStyle = 'rgba(50,50,50,.5)'; blob(g, x + 0.8, y + 1, w, w * 0.6); g.fillStyle = rgb([v, v, v]); blob(g, x, y, w, w * 0.6); }
};
/** Leaf litter: fallen leaves of every shade, lying every way, over dark earth; twigs. */
const litter: Paint = (g, S, r) => {
  for (let k = 0; k < 900; k++) { const x = r() * S, y = r() * S, l = 3 + r() * 5, a = r() * 6.28, v = 90 + r() * 90; g.fillStyle = 'rgba(40,40,40,.45)'; blob(g, x + 1, y + 1.2, l, l * 0.5, a); g.fillStyle = rgb([v, v, v]); blob(g, x, y, l, l * 0.5, a); }
  g.strokeStyle = 'rgba(50,50,50,.7)'; g.lineWidth = 1;
  for (let k = 0; k < 14; k++) { const x = r() * S, y = r() * S, a = r() * 6.28, l = 8 + r() * 14; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
};
/** Cracked earth: baked ground split into plates, each its own shade, the cracks dark, the plate edges lit. */
const cracked: Paint = (g, S, r) => {
  for (let k = 0; k < 80; k++) { const v = 110 + r() * 40; g.fillStyle = rgb([v, v, v]); g.globalAlpha = 0.5; blob(g, r() * S, r() * S, 10 + r() * 24, 8 + r() * 18, r() * 3); }
  g.globalAlpha = 1; g.lineJoin = 'round';
  for (let k = 0; k < 30; k++) {
    let x = r() * S, y = r() * S; const pts: [number, number][] = [[x, y]];
    for (let j = 0; j < 5; j++) { x += (r() - 0.5) * 50; y += (r() - 0.5) * 50; pts.push([x, y]); }
    const path = () => { g.beginPath(); pts.forEach(([px, py], i) => i ? g.lineTo(px, py) : g.moveTo(px, py)); g.stroke(); };
    g.strokeStyle = 'rgba(200,200,200,.3)'; g.lineWidth = 3; g.setTransform(1, 0, 0, 1, -1, -1.5); path();
    g.setTransform(1, 0, 0, 1, 0, 0); g.strokeStyle = 'rgba(40,40,40,.55)'; g.lineWidth = 1.3; path();
  }
  for (let k = 0; k < 1200; k++) { const v = 80 + r() * 100; g.fillStyle = rgb([v, v, v]); g.fillRect(r() * S, r() * S, 1, 1); }
};

/** Which painted ground each area's floor wears (its own colours kept: the tiles are grey, or greyed). */
const FLOOR_TILE: Record<string, 'grass' | 'sand' | 'snow' | 'mud' | 'litter' | 'cracked' | 'soil'> = {
  forest: 'grass', plains: 'grass', jungle: 'grass', hinterlands: 'grass', moonwood: 'grass', felwood: 'grass', crater: 'grass', barrens: 'grass',
  desert: 'sand', cove: 'sand', snow: 'snow', swamp: 'mud', plague: 'mud', haunted: 'litter', canyons: 'cracked', peaks: 'cracked',
};
const floorTiles = new Map<string, THREE.Texture>();
function floorTile(name: string): THREE.Texture {
  let t = floorTiles.get(name);
  if (!t) {
    const paint = { sand, snow, mud, litter, cracked }[name as 'sand'];
    t = name === 'grass' ? theTiles().grass : name === 'soil' || !paint ? theTiles().soil : tile(256, 50 + name.length, '#808080', paint);
    floorTiles.set(name, t);
  }
  return t;
}

/** The areas' floors (their own map keeps its colour): the zone's painted ground (grass, sand, snow, mud, leaf litter
 *  or cracked earth: FLOOR_TILE) as a grey pattern over it at two sizes, trodden soil where the map shows a road (its
 *  road colour, `road`, against its open ground's, `open`), and a broad noise, so every zone's ground gets texture
 *  without changing colour. */
export function grainFloor(mat: THREE.MeshStandardMaterial, kind: string, open?: string, road?: string) {
  const t = theTiles(), name = FLOOR_TILE[kind] ?? 'soil', detail = floorTile(name);
  // (Each tile's average brightness, so the pattern only lightens and darkens round it: grass and soil are coloured.)
  const mean = name === 'grass' ? 0.11 : name === 'soil' ? 0.13 : 0.22;
  const amt = kind === 'snow' ? 0.5 : name === 'sand' ? 0.75 : 0.9;
  const lin = (hex?: string) => new THREE.Color(hex ?? '#000').convertSRGBToLinear();
  const openC = lin(open), roadC = lin(road ?? open);
  mat.onBeforeCompile = sh => {
    sh.uniforms.tSoil = { value: t.soil }; sh.uniforms.tNoise = { value: t.noise }; sh.uniforms.tDetail = { value: detail };
    sh.uniforms.uOpen = { value: openC }; sh.uniforms.uRoad = { value: roadC }; sh.uniforms.uGroundTone = U.groundTone;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vFloor;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvFloor = (modelMatrix * vec4(position, 1.0)).xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\nuniform sampler2D tSoil, tNoise, tDetail; uniform vec3 uOpen, uRoad; uniform vec2 uGroundTone; varying vec2 vFloor;')
      .replace('#include <map_fragment>', `#include <map_fragment>
float n = texture2D(tNoise, vFloor / 13.0).r, big = texture2D(tNoise, vFloor / 53.0 + 0.3).r;
// (Two sizes of the tile, the second turned, mixed by the noise, so no repeat shows.)
vec3 da = texture2D(tDetail, vFloor / 3.2).rgb, db = texture2D(tDetail, mat2(0.8, -0.6, 0.6, 0.8) * vFloor / 4.7 + 0.37).rgb;
float g = dot(mix(da, db, smoothstep(0.35, 0.65, n)), vec3(0.333)) / ${mean.toFixed(3)};
float s = dot(texture2D(tSoil, vFloor / 3.6).rgb, vec3(0.333)) / 0.13;
// (How much this is road: nearer the road's colour than the open ground's.)
float span = max(distance(uOpen, uRoad), 0.0001);
float road = ${road && road !== open ? '1.0' : '0.0'} * smoothstep(0.75, 0.25, distance(diffuseColor.rgb, uRoad) / span);
road *= smoothstep(0.3, 0.7, n + 0.25);
float grain = mix(g, s, road);
diffuseColor.rgb *= mix(1.0, clamp(grain, 0.45, 1.6), ${amt.toFixed(2)}) * (0.86 + n * 0.14 + big * 0.14);
// (A step darker (bright ground most, already-dark ground hardly) and patchier than it was, as WoW's ground is, so the figures on it stand out: gfx.ts STANDOUT.)
float mid = texture2D(tNoise, vFloor / 6.1 + 0.7).r;
diffuseColor.rgb *= mix(1.0, uGroundTone.x, ${kind === 'snow' ? '0.45' : '1.0'} * smoothstep(0.03, 0.2, dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)))) * (1.0 + ((big - 0.5) * 1.4 + (mid - 0.5)) * uGroundTone.y);
`);
  };
  mat.customProgramCacheKey = () => `floor-${kind}`;
}
