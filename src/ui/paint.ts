// Hand-painted surface detail for the scenery and buildings. The packs' models are flat colours from small palette
// atlases; this lays a painted grey pattern over them in the shader, chosen by what the colour looks like it is: laid
// stone on the buildings' grey walls, planks on their wood, shingles on their roofs, plaster on their pale walls; bark,
// leaves and rough rock out in the wild. Each pattern is a grey tile drawn once on a canvas (light lifts the colour,
// dark sinks it, so every palette keeps its colours), placed by where the point is in the world, so patterns run on
// across pieces. Every model is also shaded darker towards its foot, as hand-painted models are.
import * as THREE from 'three';

type Draw = (g: CanvasRenderingContext2D, S: number, r: () => number) => void;
const S = 512;

/** A grey tile S px square that repeats seamlessly (shapes are drawn again a tile over each way); its red channel. */
function grey(seed: number, draw: Draw): Uint8ClampedArray {
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d')!;
  g.fillStyle = '#808080'; g.fillRect(0, 0, S, S);
  let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  draw(g, S, r);
  const src = g.getImageData(0, 0, S, S).data, out = new Uint8ClampedArray(S * S);
  for (let k = 0; k < S * S; k++) out[k] = src[k * 4];
  return out;
}
/** Draw a shape at its place and a tile over each way, so it wraps. */
const wrap = (g: CanvasRenderingContext2D, f: (dx: number, dy: number) => void) => { for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { g.save(); g.translate(dx, dy); f(dx, dy); g.restore(); } };
const v = (n: number) => { const k = Math.max(0, Math.min(255, Math.round(n))); return `rgb(${k},${k},${k})`; };
const ell = (g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, rot = 0) => { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot, 0, Math.PI * 2); g.fill(); };
const rrect = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, rad: number) => { g.beginPath(); g.roundRect(x, y, w, h, rad); g.fill(); };
const crack = (g: CanvasRenderingContext2D, r: () => number, x: number, y: number, n: number, step: number) => { g.beginPath(); g.moveTo(x, y); for (let k = 0; k < n; k++) { x += (r() - 0.5) * step; y += (r() - 0.3) * step; g.lineTo(x, y); } g.stroke(); };
const specks = (g: CanvasRenderingContext2D, r: () => number, n: number, lo: number, hi: number, a: number) => { g.globalAlpha = a; for (let k = 0; k < n; k++) { g.fillStyle = v(lo + r() * (hi - lo)); const x = r() * S, y = r() * S, w = 1 + r() * 2.5; g.fillRect(x, y, w, w); } g.globalAlpha = 1; };

/** Laid stone: 4 courses of blocks 2 to a row, staggered (the tile is 2.1 m by 2 m), each block its own shade, lit along
 *  its top, shadowed at its foot, in dark mortar, with chips and a crack or two. */
const blocks: Draw = (g, S, r) => {
  g.fillStyle = v(70); g.fillRect(0, 0, S, S);
  const rows = 4, rh = S / rows;
  for (let row = 0; row < rows; row++) {
    const off = row % 2 ? S / 4 : 0, n = 2 + (r() < 0.4 ? 1 : 0), cuts = [0];
    for (let k = 1; k < n; k++) cuts.push(S * k / n + (r() - 0.5) * S * 0.12);
    cuts.push(S);
    for (let k = 0; k < n; k++) {
      const x = cuts[k] + off + 3, w = cuts[k + 1] - cuts[k] - 6, y = row * rh + 3, h = rh - 6, base = 118 + r() * 34;
      wrap(g, () => {
        g.fillStyle = v(base); rrect(g, x, y, w, h, 9);
        g.fillStyle = v(base + 34); rrect(g, x + 4, y + 2, w - 10, 6, 3); // (lit top edge)
        g.fillStyle = v(base - 30); rrect(g, x + 6, y + h - 9, w - 8, 7, 3); // (shadowed foot)
        g.fillStyle = v(base - 18); rrect(g, x + w - 8, y + 6, 6, h - 10, 3);
        g.globalAlpha = 0.35; for (let s = 0; s < 6; s++) { g.fillStyle = v(base + (r() - 0.5) * 40); ell(g, x + r() * w, y + r() * h, 10 + r() * 26, 6 + r() * 14, r() * 3); } g.globalAlpha = 1;
        g.fillStyle = v(base - 45); for (let s = 0; s < 3; s++) ell(g, x + r() * w, y + (r() < 0.5 ? 4 : h - 4), 3 + r() * 5, 2 + r() * 3);
        if (r() < 0.3) { g.strokeStyle = v(base - 50); g.lineWidth = 1.5; crack(g, r, x + r() * w, y + 4, 4, 18); }
      });
    }
  }
  specks(g, r, 2500, 60, 200, 0.25);
};

/** Planks: 4 boards to the tile (1.2 m), joints dark with a lit edge beside, long grain, the odd knot and butt joint. */
const planks: Draw = (g, S, r) => {
  const n = 4, w = S / n;
  for (let k = 0; k < n; k++) {
    const x = k * w, base = 120 + r() * 26;
    g.fillStyle = v(base); g.fillRect(x, 0, w, S);
    g.lineCap = 'round';
    for (let s = 0; s < 34; s++) { // (grain: long wavy strokes down the board)
      const gx = x + 6 + r() * (w - 12), y0 = r() * S, len = 80 + r() * 260, d = r();
      g.strokeStyle = v(d < 0.6 ? base - 16 - r() * 18 : base + 12 + r() * 12); g.lineWidth = 1 + r() * 2.2; g.globalAlpha = 0.7;
      wrap(g, () => { g.beginPath(); g.moveTo(gx, y0); g.bezierCurveTo(gx + (r() - 0.5) * 10, y0 + len / 3, gx + (r() - 0.5) * 10, y0 + len * 2 / 3, gx + (r() - 0.5) * 6, y0 + len); g.stroke(); });
    }
    g.globalAlpha = 1;
    if (r() < 0.6) { const kx = x + 12 + r() * (w - 24), ky = r() * S; wrap(g, () => { g.fillStyle = v(base - 40); ell(g, kx, ky, 6, 9); g.strokeStyle = v(base - 22); g.lineWidth = 1.5; g.beginPath(); g.ellipse(kx, ky, 11, 17, 0, 0, Math.PI * 2); g.stroke(); }); }
    const cy = r() * S; wrap(g, () => { g.fillStyle = v(60); g.fillRect(x, cy, w, 4); g.fillStyle = v(base + 26); g.fillRect(x, cy + 4, w, 2); });
    g.fillStyle = v(56); g.fillRect(x, 0, 5, S); g.fillStyle = v(base + 28); g.fillRect(x + 5, 0, 3, S); g.fillStyle = v(base - 22); g.fillRect(x + w - 5, 0, 5, S);
  }
};

/** Shingles: 4 rows to the tile (0.9 m), 5 to a row, staggered, each lit at its top and shadowed along its rounded foot. */
const shingles: Draw = (g, S, r) => {
  g.fillStyle = v(64); g.fillRect(0, 0, S, S);
  const rows = 4, rh = S / rows, n = 5, sw = S / n;
  for (let row = 0; row < rows; row++) for (let k = 0; k < n; k++) {
    const x = k * sw + (row % 2 ? sw / 2 : 0) + 2, y = row * rh, base = 116 + r() * 34;
    wrap(g, () => {
      const grad = g.createLinearGradient(0, y, 0, y + rh);
      grad.addColorStop(0, v(base + 26)); grad.addColorStop(0.75, v(base)); grad.addColorStop(1, v(base - 34));
      g.fillStyle = grad; g.beginPath(); g.roundRect(x, y - 4, sw - 4, rh, [2, 2, 22, 22]); g.fill();
      g.strokeStyle = v(base - 26); g.lineWidth = 1.2; g.globalAlpha = 0.6;
      for (let s = 0; s < 3; s++) { const gx = x + 8 + r() * (sw - 20); g.beginPath(); g.moveTo(gx, y + 4); g.lineTo(gx + (r() - 0.5) * 4, y + rh * (0.5 + r() * 0.4)); g.stroke(); }
      g.globalAlpha = 1;
      if (r() < 0.15) { g.fillStyle = v(base - 30); ell(g, x + r() * sw, y + rh * 0.6, 8, 5); }
    });
  }
  specks(g, r, 1200, 70, 190, 0.2);
};

/** Leaves: clumps of overlapping leaves, each lit on its upper side and shaded below (the tile is 2.4 m). */
const leaves: Draw = (g, S, r) => {
  g.fillStyle = v(96); g.fillRect(0, 0, S, S);
  for (let k = 0; k < 90; k++) { const x = r() * S, y = r() * S, rad = 30 + r() * 40; wrap(g, () => { g.fillStyle = v(84 + r() * 30); g.globalAlpha = 0.5; ell(g, x, y, rad, rad * 0.8); g.globalAlpha = 1; }); }
  for (let k = 0; k < 800; k++) {
    const x = r() * S, y = r() * S, len = 12 + r() * 14, a = r() * Math.PI * 2, base = 108 + r() * 50;
    wrap(g, () => {
      g.fillStyle = v(base - 46); ell(g, x + 2.5, y + 3.5, len, len * 0.45, a);
      g.fillStyle = v(base); ell(g, x, y, len, len * 0.45, a);
      g.fillStyle = v(base + 34); ell(g, x - Math.cos(a) * len * 0.2, y - 1.5, len * 0.5, len * 0.18, a);
    });
  }
};

/** Rough rock: big soft blotches, facets lit and shaded, dark cracks and pale flecks (the tile is 3 m). */
const rock: Draw = (g, S, r) => {
  for (let k = 0; k < 60; k++) { const x = r() * S, y = r() * S, rad = 20 + r() * 70; wrap(g, () => { g.fillStyle = v(100 + r() * 56); g.globalAlpha = 0.45; ell(g, x, y, rad, rad * (0.5 + r() * 0.5), r() * 3); g.globalAlpha = 1; }); }
  for (let k = 0; k < 40; k++) { // (facets: a lit plane with a shaded edge)
    const x = r() * S, y = r() * S, w = 30 + r() * 60, h = 20 + r() * 40, a = r() * 3;
    wrap(g, () => { g.globalAlpha = 0.6; g.fillStyle = v(172); ell(g, x, y, w, h * 0.35, a); g.fillStyle = v(70); ell(g, x + 4, y + h * 0.3, w * 0.9, h * 0.15, a); g.globalAlpha = 1; });
  }
  g.lineWidth = 3; g.strokeStyle = v(50);
  for (let k = 0; k < 22; k++) { const x = r() * S, y = r() * S; wrap(g, () => crack(g, r, x, y, 5, 40)); }
  specks(g, r, 3000, 70, 210, 0.3);
};

/** Mottle: soft painterly blotches and broad brush strokes (the tile is 6 m), on everything. */
const mottle: Draw = (g, S, r) => {
  for (let k = 0; k < 140; k++) { const x = r() * S, y = r() * S, rad = 16 + r() * 60; wrap(g, () => { g.fillStyle = v(90 + r() * 76); g.globalAlpha = 0.3; ell(g, x, y, rad, rad * (0.4 + r() * 0.6), r() * 3); g.globalAlpha = 1; }); }
  g.lineCap = 'round';
  for (let k = 0; k < 120; k++) { const x = r() * S, y = r() * S, a = r() * 3, l = 20 + r() * 50; wrap(g, () => { g.strokeStyle = v(100 + r() * 56); g.globalAlpha = 0.3; g.lineWidth = 3 + r() * 6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); g.globalAlpha = 1; }); }
};

/** Plaster: a smooth wash, faint blotches and stains, fine specks, the odd hairline crack (the tile is 2 m). */
const plaster: Draw = (g, S, r) => {
  g.fillStyle = v(136); g.fillRect(0, 0, S, S);
  for (let k = 0; k < 70; k++) { const x = r() * S, y = r() * S, rad = 20 + r() * 60; wrap(g, () => { g.fillStyle = v(110 + r() * 40); g.globalAlpha = 0.3; ell(g, x, y, rad, rad * 0.7, r() * 3); g.globalAlpha = 1; }); }
  g.strokeStyle = v(95); g.lineWidth = 1.2;
  for (let k = 0; k < 5; k++) { const x = r() * S, y = r() * S; wrap(g, () => crack(g, r, x, y, 4, 24)); }
  specks(g, r, 2500, 90, 170, 0.35);
};

/** Bark: deep fissures running up the trunk between lit ridges (the tile is 1 m). */
const bark: Draw = (g, S, r) => {
  g.fillStyle = v(112); g.fillRect(0, 0, S, S);
  g.lineCap = 'round';
  for (let k = 0; k < 46; k++) {
    let x = r() * S, y = r() * S; const len = 6 + Math.floor(r() * 6), w = 3 + r() * 6;
    const pts: [number, number][] = [[x, y]]; for (let s = 0; s < len; s++) { x += (r() - 0.5) * 16; y += 18 + r() * 22; pts.push([x, y]); }
    wrap(g, () => {
      g.strokeStyle = v(152 + r() * 30); g.lineWidth = w + 6; g.beginPath(); pts.forEach(([px, py], i) => i ? g.lineTo(px - 4, py) : g.moveTo(px - 4, py)); g.stroke();
      g.strokeStyle = v(50 + r() * 20); g.lineWidth = w; g.beginPath(); pts.forEach(([px, py], i) => i ? g.lineTo(px, py) : g.moveTo(px, py)); g.stroke();
    });
  }
};

/** How strong the painted detail is (1: as drawn) and how much darker models are at the foot (1: a little over a third). */
export const PAINT = { detail: 1, shade: 1 }; // (Steve chose the stronger of two samples, 2026-12-17)

let tex: [THREE.DataTexture, THREE.DataTexture] | null = null;
function textures() {
  if (tex) return tex;
  const pack = (a: Uint8ClampedArray, b: Uint8ClampedArray, c: Uint8ClampedArray, d: Uint8ClampedArray) => {
    // (Canvases are top row first, textures bottom row first; the patterns don't mind which way up, so no flip.)
    const data = new Uint8Array(S * S * 4);
    for (let k = 0; k < S * S; k++) { data[k * 4] = a[k]; data[k * 4 + 1] = b[k]; data[k * 4 + 2] = c[k]; data[k * 4 + 3] = d[k]; }
    const t = new THREE.DataTexture(data, S, S, THREE.RGBAFormat);
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
    t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
    return t;
  };
  tex = [pack(grey(11, blocks), grey(23, planks), grey(37, shingles), grey(41, leaves)), pack(grey(53, rock), grey(67, mottle), grey(71, plaster), grey(83, bark))];
  return tex;
}

/** What a kind of scenery is made of, which picks its patterns: built (laid stone, planks, shingles, plaster), rock,
 *  plant (bark and leaves, whatever the leaves' colour: Moonwood's are violet), plain (no pattern, only the shading:
 *  crystals, ice and bones) or, for anything else, worked out from each colour. Landmarks are built unless they're
 *  rocks, trees, pools or bones. */
/** Gear (weapons and shields) moves with its bearer, so it keeps its own look: patterns laid by world position would swim. */
export const isGear = (kind: string) => /^(aw_|fw_|qw_|sk_|kb_)/.test(kind);

export type Role = 'built' | 'rock' | 'plant' | 'plain' | 'auto';
export function paintRole(kind: string, file: string): Role {
  const k = `${kind} ${file}`;
  if (/^t_/.test(kind)) return /oak|tree/.test(kind) ? 'plant' : 'built'; // (the town's own: its archery range isn't an arch of rock)
  if (/logging|lumber|gate|^wall/.test(k)) return 'built';
  if (/crystal|shards|ice_spire|bone|skull|skeleton|ribcage|_glow|egg/.test(k)) return 'plain';
  if (/tree|pine|oak|palm|bush|(^|_)fern|_dead|grass|reed|bamboo|birch|willow|cactus|flower|vine|mush|shroom|seaweed|mangrove|stump|log|clover|plant|petal|wispy|orchard|tuft|acacia|wheat|cabbage|pumpkin|hay|bramble|web/.test(k)) return /shrine/.test(k) ? 'built' : 'plant';
  if (/rock|cliff|mountain|hill|boulder|basalt|obsidian|crag|pebble|cave|arch|stone_circle|wraith_stones|ash_pillar|fire_plume|steam_vent|springs|frozen_lake|_pit|oasis|watering_hole|crater|sandstone|dune|^rb_(copper|gold|iron|silver|stone)/.test(k)) return /hive_arch|moonarch/.test(k) ? 'built' : 'rock';
  if (/^(t_|lm_|wall|ruin|pillar|column|fence|tent|barrier|banner|flag|crate|barrel|chest|sack|lumber|weaponrack|torch|floor_tile|rubble|hw_(fence|gate|grave|crypt|coffin|marker|post|lantern)|mk_|rb_(logs|planks|pallet)|pk_(house|dock|ship|barrel|chest|bucket|cannon))/.test(kind)) return 'built';
  return 'auto';
}

/** How high up its model each vertex is (0 at its foot, 1 at its top), for the shading darker towards the foot. */
export function paintHeights(list: { geometry: THREE.BufferGeometry; matrix: THREE.Matrix4 }[]) {
  const p = new THREE.Vector3();
  let lo = Infinity, hi = -Infinity;
  const ys = list.map(({ geometry, matrix }) => {
    const pos = geometry.getAttribute('position'), y = new Float32Array(pos.count);
    for (let k = 0; k < pos.count; k++) { p.fromBufferAttribute(pos, k).applyMatrix4(matrix); y[k] = p.y; lo = Math.min(lo, p.y); hi = Math.max(hi, p.y); }
    return y;
  });
  const span = Math.max(hi - lo, 1e-3);
  list.forEach(({ geometry }, n) => { const y = ys[n].map(h => (h - lo) / span); geometry.setAttribute('paintY', new THREE.BufferAttribute(y, 1)); });
}

/** Lay the painted detail into a scenery material (its shader must have `vSeeWorld`, the world position: world.ts). */
export function paintDetail(mat: THREE.Material, role: Role) {
  const [a, b] = textures();
  const before = mat.onBeforeCompile.bind(mat);
  mat.onBeforeCompile = (sh, r) => {
    sh.uniforms.tPaintA = { value: a }; sh.uniforms.tPaintB = { value: b };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float paintY;\nvarying float vPaintY;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPaintY = paintY;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\nuniform sampler2D tPaintA, tPaintB;\nvarying float vPaintY;\n#define PAINT_${role.toUpperCase()} 1`)
      .replace('#include <color_fragment>', `#include <color_fragment>
  {
    vec3 pw = vSeeWorld, wn = normalize(cross(dFdx(pw), dFdy(pw)));
    vec3 c = pow(max(diffuseColor.rgb, vec3(0.0)), vec3(0.4545));
    float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), sat = (mx - mn) / max(mx, 0.001), lum = dot(c, vec3(0.299, 0.587, 0.114));
    float ay = abs(wn.y);
    // (On a wall or slope: across it level, and up it; on a flat top: the ground's x and z.)
    vec2 hz = normalize(vec2(-wn.z, wn.x) + vec2(0.0001, 0.0));
    vec2 sp = vec2(dot(pw.xz, hz), pw.y / max(sqrt(max(1.0 - ay * ay, 0.0)), 0.3)), tp = pw.xz;
    vec2 uv = ay > 0.8 ? tp : sp;
    float d = 0.5, amt = 0.0;
    float hue = (c.g - c.b) / max(c.r - c.b, 0.001);
    bool wood = c.r > c.g && c.g >= c.b * 0.92 && sat > 0.2 && lum < 0.62 && hue > 0.12 && hue < 0.8;
    bool leaf = c.g > c.r * 1.02 && c.g > c.b * 1.05 && sat > 0.14;
    bool stone = sat < 0.16 && lum > 0.08;
#ifdef PAINT_BUILT
    if (ay > 0.2 && ay < 0.97 && sat > 0.18 && !leaf) { d = texture2D(tPaintA, sp / 0.9).b; amt = 0.85; } // roofs
    else if (wood) { d = texture2D(tPaintA, (ay > 0.8 ? tp : sp) / 1.2).g; amt = 0.75; }
    else if (stone && ay < 0.8) { d = texture2D(tPaintA, sp / vec2(2.1, 2.0)).r; amt = 0.85; }
    else if (stone) { d = texture2D(tPaintA, tp / 2.1).r; amt = 0.6; }
    else if (lum > 0.5 && sat < 0.35) { d = texture2D(tPaintB, uv / 2.0).b; amt = 0.7; }
    else if (leaf) { d = texture2D(tPaintA, uv / 2.4).a; amt = 0.8; }
#elif defined(PAINT_PLANT)
    if (wood || lum < 0.12) { d = texture2D(tPaintB, sp / 1.0).a; amt = 0.85; }
    else if (stone && !leaf) { d = texture2D(tPaintB, (ay > 0.8 ? tp : sp) / 3.0).r; amt = 0.8; }
    else { d = texture2D(tPaintA, (ay > 0.8 ? tp : sp) / 2.4 + pw.y * 0.09).a; amt = 1.0; }
#elif defined(PAINT_ROCK)
    if (leaf && sat > 0.3) { d = texture2D(tPaintA, (ay > 0.8 ? tp : sp) / 2.4).a; amt = 0.8; } // (moss and grass on the rock)
    else { d = texture2D(tPaintB, (ay > 0.8 ? tp : sp) / 3.0).r; amt = 0.85; }
#elif defined(PAINT_AUTO)
    if (leaf) { d = texture2D(tPaintA, (ay > 0.8 ? tp : sp) / 2.4 + pw.y * 0.09).a; amt = 1.0; }
    else if (wood) { d = texture2D(tPaintB, sp / 1.0).a; amt = 0.85; }
    else { d = texture2D(tPaintB, (ay > 0.8 ? tp : sp) / 3.0).r; amt = stone ? 0.8 : 0.5; }
#endif
    float m = texture2D(tPaintB, pw.xz / 6.0 + pw.y * 0.05).g;
    diffuseColor.rgb *= (1.0 + (d - 0.5) * 2.0 * amt * ${PAINT.detail.toFixed(2)}) * (1.0 + (m - 0.5) * ${(0.32 * PAINT.detail).toFixed(2)});
    // (Darker towards the foot, a little cooler in the shade: hand-painted models carry their own light.)
    float up = smoothstep(0.0, 1.0, vPaintY);
    diffuseColor.rgb *= mix(mix(vec3(1.0), vec3(0.62, 0.64, 0.74), ${PAINT.shade.toFixed(2)}), vec3(1.0 + 0.08 * ${PAINT.shade.toFixed(2)}), up);
  }`);
    before(sh, r);
  };
}

/** For the figures (heroes, mobs, townsfolk): where each vertex is in its model at rest, as a fraction of the model's
 *  height (paintP), and how high up it is (paintY, 0 at the feet). Set once per loaded model; its copies share it. */
export function figureHeights(scene: THREE.Object3D) {
  scene.updateMatrixWorld(true);
  const p = new THREE.Vector3(), meshes: THREE.Mesh[] = [];
  scene.traverse(o => { if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh); });
  let lo = Infinity, hi = -Infinity;
  const all = meshes.map(m => {
    const pos = m.geometry.getAttribute('position'), out = new Float32Array(pos.count * 3);
    const skinned = (m as THREE.SkinnedMesh).isSkinnedMesh ? m as THREE.SkinnedMesh : null;
    skinned?.skeleton.update();
    for (let k = 0; k < pos.count; k++) {
      // (A skinned part's points are placed by its bones: the KayKit figures' head, body and limbs are each their own.)
      if (skinned) skinned.getVertexPosition(k, p); else p.fromBufferAttribute(pos, k);
      p.applyMatrix4(m.matrixWorld); out.set([p.x, p.y, p.z], k * 3); lo = Math.min(lo, p.y); hi = Math.max(hi, p.y);
    }
    return out;
  });
  const h = Math.max(hi - lo, 1e-3);
  meshes.forEach((m, n) => {
    if (m.geometry.getAttribute('paintY')) return; // (shared with a model done already)
    const P = all[n], y = new Float32Array(P.length / 3);
    for (let k = 0; k < y.length; k++) { y[k] = (P[k * 3 + 1] - lo) / h; P[k * 3] /= h; P[k * 3 + 1] = (P[k * 3 + 1] - lo) / h; P[k * 3 + 2] /= h; }
    m.geometry.setAttribute('paintY', new THREE.BufferAttribute(y, 1));
    m.geometry.setAttribute('paintP', new THREE.BufferAttribute(P, 3));
  });
}

const painted = new WeakSet<THREE.Material>();
/** A copy of a figure's material (a material's copy loses its shader changes) painted again. */
export function keepPaint(mat: THREE.Material) { if (mat.userData.fig && !painted.has(mat)) paintFigure(mat, mat.userData.fig === 'gear'); }

/** A figure's material painted: a fine grain and soft mottle that stay on the body as it moves (laid by where each
 *  point is in the model at rest), and darker, cooler towards the feet, lighter at the head and shoulders. */
export function paintFigure(mat: THREE.Material, gear = false) {
  const [, b] = textures();
  mat.userData.fig = gear ? 'gear' : true; painted.add(mat);
  // (Gear: a lighter grain, and only a little darker at the grip than at the tip.)
  const grain = gear ? [0.22, 0.16] : [0.4, 0.3], foot = gear ? 'vec3(0.86, 0.87, 0.92)' : 'vec3(0.6, 0.62, 0.74)', top = gear ? '1.04' : '1.1';
  const before = mat.onBeforeCompile.bind(mat), key = mat.customProgramCacheKey.bind(mat);
  mat.onBeforeCompile = (sh, r) => {
    sh.uniforms.tPaintB = { value: b };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float paintY;\nattribute vec3 paintP;\nvarying float vFigY;\nvarying vec3 vFigP, vFigN;')
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvFigY = paintY; vFigP = paintP; vFigN = normal;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D tPaintB;\nvarying float vFigY;\nvarying vec3 vFigP, vFigN;')
      .replace('#include <color_fragment>', `#include <color_fragment>
  {
    vec3 an = abs(vFigN);
    vec2 fuv = an.x > an.y && an.x > an.z ? vFigP.zy : an.y > an.z ? vFigP.xz : vFigP.xy;
    float fm = texture2D(tPaintB, fuv * 2.2).g, fg = texture2D(tPaintB, fuv * 8.0).b;
    diffuseColor.rgb *= 1.0 + (fm - 0.5) * ${grain[0]} + (fg - 0.5) * ${grain[1]};
    diffuseColor.rgb *= mix(${foot}, vec3(${top}), smoothstep(0.0, 0.9, vFigY));
  }`);
    before(sh, r);
  };
  mat.customProgramCacheKey = () => key() + (gear ? '-gear' : '-fig');
  mat.needsUpdate = true;
}
