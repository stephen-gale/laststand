// Cheap graphics: the touches that make the world feel alive for next to nothing on a phone, and the Graphics settings
// that trade looks for speed (Steve, 2026-12-17: "what other low demand techniques and effects can we apply?").
//
// - Wind: trees, bushes, grass and flowers sway in the vertex shader (no extra draws), each tree as one, gusting.
// - Rim light: a soft edge of light round every character and mob (skinned figures), so they stand out from the scenery.
// - Ambient particles: each zone its own (leaves, pollen, fireflies, snow, dust, embers, spores), one draw of a few
//   hundred points that wrap round the camera, moved wholly on the GPU.
// - A colour grade and vignette per zone: the grade folded into every material's last line (no post-processing pass,
//   too slow on phones), the vignette a CSS gradient over the canvas.
// - Settings → Graphics: shadows (off, low, high) and their distance, resolution, a 30/60 fps cap, ground cover density,
//   particles and anti-aliasing. With shadows off, every figure's soft blob under it darkens to stand in for them.
// - Mobs stand out from the landscape (Steve, 2026-12-17: "why are mobs harder to spot against the landscape in our game,
//   easier in WoW?"): as WoW does, figures are lit apart from the world. A brighter, whiter rim, a fill light so their
//   shadowed sides don't sink into the ground, a touch more colour, less of the distance haze, a darker contact shadow,
//   and a thin dark outline round every mob (STANDOUT; the outline can be turned off in Settings → Graphics).
import * as THREE from 'three';
import type { DungeonKind } from '../engine/world';

// ---- the settings ----

export type ShadowQ = 'off' | 'low' | 'high';
export type ResQ = 'auto' | 'high' | 'medium' | 'low';
export interface Gfx { shadows: ShadowQ; shadowDist: 'near' | 'normal' | 'far'; res: ResQ; fps: 30 | 60; cover: 'off' | 'low' | 'medium' | 'full'; particles: boolean; outline: boolean; aa: boolean }
const KEY = 'questfall-gfx';
// Shadows are off unless picked (Steve 2026-12-19, after tablet lag). Settings saved before then (no `v`) had High
// stored with the rest, so their shadows setting is dropped once, back to the default. Anti-aliasing likewise off
// (Steve 2026-12-19: no difference he could see, and it costs frame rate): saved before `v` 3, it's dropped once.
export const GFX_DEFAULT: Gfx = { shadows: 'off', shadowDist: 'normal', res: 'auto', fps: 60, cover: 'full', particles: true, outline: false, aa: false };
export const GFX: Gfx = (() => {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Gfx> & { v?: number };
    if (!saved.v) delete saved.shadows;
    if ((saved.v ?? 0) < 3) delete saved.aa;
    delete saved.v;
    return { ...GFX_DEFAULT, ...saved };
  } catch { return { ...GFX_DEFAULT }; }
})();
export const saveGfx = () => { try { localStorage.setItem(KEY, JSON.stringify({ ...GFX, v: 3 })); } catch { /* (private mode) */ } };
/** What each setting's choices are called and are, in the order a tap goes round them. */
export const GFX_CHOICES = {
  shadows: [['off', 'Off'], ['low', 'Low'], ['high', 'High']],
  shadowDist: [['near', 'Near'], ['normal', 'Normal'], ['far', 'Far']],
  res: [['auto', 'Auto'], ['high', 'High'], ['medium', 'Medium'], ['low', 'Low']],
  fps: [[30, '30 fps'], [60, '60 fps']],
  cover: [['off', 'Off'], ['low', 'Low'], ['medium', 'Medium'], ['full', 'Full']],
  particles: [[false, 'Off'], [true, 'On']],
  outline: [[false, 'Off'], [true, 'On']],
  aa: [[false, 'Off'], [true, 'On']],
} as const satisfies { [K in keyof Gfx]: readonly (readonly [Gfx[K], string])[] };
/** How much of the ground cover is drawn. */
export const COVER_DENSITY: Record<Gfx['cover'], number> = { off: 0, low: 0.35, medium: 0.65, full: 1 };
/** The shadow map's size and how far round you it reaches (× the normal box). */
export const SHADOW_MAP: Record<Exclude<ShadowQ, 'off'>, number> = { low: 512, high: 1024 };
export const SHADOW_REACH: Record<Gfx['shadowDist'], number> = { near: 0.65, normal: 1, far: 1.5 };
/** Fixed resolutions (pixel ratio, at most the screen's own); Auto follows the frame rate (view.ts adapt). */
export const RES_RATIO: Record<Exclude<ResQ, 'auto'>, number> = { high: 1.75, medium: 1.25, low: 1 };

/** The soft shadow under every figure: how dark with the sun's shadows on (a contact shadow) and off (standing in). */
export const BLOB = { on: 0.46, off: 0.66 };
export const BLOB_MAT = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, '#fff'); r.addColorStop(0.45, '#ccc'); r.addColorStop(1, '#000'); // (an alpha map: its grey is the opacity)
  g.fillStyle = '#000'; g.fillRect(0, 0, 64, 64); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  return new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: new THREE.CanvasTexture(c), transparent: true, opacity: BLOB.on, depthWrite: false });
})();
/** A blob shadow of radius about `r` (m), lying flat; place it at the figure's feet. */
export function blobMesh(r: number) {
  const m = new THREE.Mesh(new THREE.CircleGeometry(r * 1.25, 24), BLOB_MAT);
  m.rotation.x = -Math.PI / 2; m.position.y = 0.015;
  return m;
}

// ---- how each zone looks ----

/** A zone's look: its grade (saturation, contrast, a tint multiplied in and a lift added to the shadows), its vignette
 *  (how dark, in what colour, from how far out) and rim light, and its particles. */
interface Look {
  sat: number; contrast: number; gain: [number, number, number]; lift: [number, number, number];
  vig: [colour: string, alpha: number, from: number]; rim: [number, number, number];
  motes: Motes;
}
/** Ambient particles: how many, their colour and size (m), how they move (fall m/s, side drift m/s, how much they
 *  wander), whether they glow (added light, twinkling), their shape, and the height band (m over the ground) they fill. */
interface Motes { n: number; colour: number; colour2: number; size: number; fall: number; drift: [number, number]; wander: number; glow: boolean; shape: 'dot' | 'leaf' | 'flake'; band: [number, number]; alpha: number }
const motes = (m: Partial<Motes>): Motes => ({ n: 160, colour: 0xffffff, colour2: 0xffffff, size: 0.12, fall: 0, drift: [0, 0], wander: 0.4, glow: false, shape: 'dot', band: [0.2, 6], alpha: 0.8, ...m });
const look = (l: Partial<Omit<Look, 'motes'>> & { motes: Motes }): Look => ({ sat: 1, contrast: 1, gain: [1, 1, 1], lift: [0, 0, 0], vig: ['#000', 0.38, 55], rim: [0.3, 0.28, 0.24], ...l });
const pollen = motes({ n: 110, colour: 0xfff4c0, colour2: 0xe8ffb0, size: 0.11, fall: -0.04, drift: [0.25, 0.1], wander: 0.6, band: [0.3, 5], alpha: 0.75 });
export const LOOKS: Record<DungeonKind, Look> = {
  // The Highbough Wilds (and the city): golden afternoon, leaves drifting down.
  forest: look({ sat: 1.06, contrast: 1.04, gain: [1.03, 1.0, 0.94], vig: ['#1a1408', 0.38, 55], rim: [0.36, 0.3, 0.2], motes: motes({ n: 90, colour: 0x9ab040, colour2: 0xd0a040, size: 0.3, fall: 0.45, drift: [0.35, 0.15], wander: 1.1, shape: 'leaf', band: [0.1, 9], alpha: 0.95 }) }),
  cave: look({ gain: [1.04, 1.0, 0.92], vig: ['#000', 0.55, 45], rim: [0.3, 0.24, 0.16], motes: motes({ n: 140, colour: 0xd8c0a0, size: 0.08, fall: 0.03, wander: 0.3, alpha: 0.5 }) }),
  crypt: look({ sat: 0.9, gain: [0.94, 1.0, 1.06], vig: ['#000', 0.55, 45], rim: [0.2, 0.3, 0.34], motes: motes({ n: 140, colour: 0xc0d8e0, size: 0.08, fall: 0.02, wander: 0.3, alpha: 0.45 }) }),
  swamp: look({ sat: 0.92, contrast: 1.04, gain: [0.97, 1.02, 0.9], vig: ['#0a1408', 0.5, 50], rim: [0.24, 0.3, 0.2], motes: motes({ n: 70, colour: 0xd8ff60, colour2: 0xa0ff80, size: 0.19, fall: 0, wander: 0.8, glow: true, band: [0.3, 3.5] }) }),
  desert: look({ sat: 1.04, contrast: 1.05, gain: [1.06, 1.0, 0.88], vig: ['#2a1404', 0.32, 58], rim: [0.4, 0.3, 0.18], motes: motes({ n: 170, colour: 0xe8c890, size: 0.09, fall: 0.05, drift: [1.6, 0.4], wander: 0.4, band: [0.1, 4], alpha: 0.55 }) }),
  snow: look({ sat: 0.9, gain: [0.95, 1.0, 1.06], lift: [0.0, 0.01, 0.025], vig: ['#0a1428', 0.32, 58], rim: [0.3, 0.34, 0.4], motes: motes({ n: 260, colour: 0xffffff, size: 0.09, fall: 0.9, drift: [0.3, 0.1], wander: 0.5, shape: 'flake', band: [0, 12], alpha: 0.9 }) }),
  peaks: look({ contrast: 1.06, gain: [1.08, 0.96, 0.88], vig: ['#200400', 0.48, 50], rim: [0.45, 0.22, 0.1], motes: motes({ n: 110, colour: 0xffa030, colour2: 0xff5010, size: 0.14, fall: -0.7, drift: [0.2, 0.1], wander: 0.6, glow: true, band: [0, 10] }) }),
  haunted: look({ sat: 0.8, contrast: 1.05, gain: [0.95, 0.92, 1.08], lift: [0.01, 0.0, 0.025], vig: ['#0c0618', 0.55, 48], rim: [0.26, 0.24, 0.4], motes: motes({ n: 80, colour: 0xb8a8ff, colour2: 0x90ffd0, size: 0.17, fall: -0.08, wander: 0.7, glow: true, band: [0.3, 4], alpha: 0.7 }) }),
  plains: look({ sat: 1.08, contrast: 1.03, gain: [1.03, 1.01, 0.95], vig: ['#100c04', 0.3, 60], rim: [0.36, 0.32, 0.24], motes: pollen }),
  jungle: look({ sat: 1.12, contrast: 1.04, gain: [0.98, 1.03, 0.94], vig: ['#041004', 0.45, 52], rim: [0.28, 0.34, 0.2], motes: motes({ n: 90, colour: 0xe0ff90, colour2: 0xfff0a0, size: 0.12, fall: 0.02, wander: 0.7, glow: true, band: [0.3, 5], alpha: 0.7 }) }),
  cove: look({ sat: 1.1, contrast: 1.03, gain: [0.98, 1.0, 1.04], vig: ['#041420', 0.28, 60], rim: [0.36, 0.36, 0.32], motes: motes({ n: 90, colour: 0xf0fcff, size: 0.09, fall: -0.03, drift: [0.6, -0.3], wander: 0.5, band: [0.2, 4], alpha: 0.55 }) }),
  canyons: look({ contrast: 1.05, gain: [1.06, 0.98, 0.9], vig: ['#200a04', 0.36, 56], rim: [0.42, 0.28, 0.18], motes: motes({ n: 150, colour: 0xd89870, size: 0.09, fall: 0.04, drift: [1.4, 0.5], wander: 0.4, band: [0.1, 4], alpha: 0.5 }) }),
  moonwood: look({ sat: 0.95, contrast: 1.04, gain: [0.93, 0.94, 1.08], lift: [0.01, 0.0, 0.03], vig: ['#080420', 0.5, 50], rim: [0.26, 0.28, 0.46], motes: motes({ n: 110, colour: 0xc8b0ff, colour2: 0x90e8ff, size: 0.17, fall: 0, wander: 0.8, glow: true, band: [0.3, 5] }) }),
  crater: look({ sat: 1.08, gain: [1.02, 1.02, 0.92], vig: ['#101004', 0.36, 56], rim: [0.36, 0.34, 0.2], motes: motes({ n: 90, colour: 0xf0ffc0, colour2: 0xfff0a0, size: 0.11, fall: -0.05, drift: [0.2, 0.2], wander: 0.6, band: [0.3, 5], alpha: 0.65 }) }),
  plague: look({ sat: 0.85, contrast: 1.04, gain: [1.02, 1.02, 0.86], vig: ['#141004', 0.48, 50], rim: [0.3, 0.3, 0.18], motes: motes({ n: 130, colour: 0xd8e070, colour2: 0xa8c050, size: 0.11, fall: -0.05, drift: [0.3, 0.1], wander: 0.6, band: [0.2, 5], alpha: 0.6 }) }),
  hinterlands: look({ sat: 1.06, contrast: 1.03, gain: [1.0, 1.01, 0.98], vig: ['#081010', 0.3, 60], rim: [0.32, 0.34, 0.3], motes: pollen }),
  barrens: look({ sat: 1.02, contrast: 1.04, gain: [1.05, 1.0, 0.9], vig: ['#1a1004', 0.32, 58], rim: [0.4, 0.32, 0.2], motes: motes({ n: 120, colour: 0xe8d8a0, size: 0.09, fall: 0.03, drift: [1.1, 0.3], wander: 0.4, band: [0.1, 4], alpha: 0.5 }) }),
  felwood: look({ sat: 0.9, contrast: 1.05, gain: [0.95, 1.05, 0.88], vig: ['#041004', 0.52, 48], rim: [0.2, 0.36, 0.14], motes: motes({ n: 100, colour: 0x80ff40, colour2: 0xc0ff60, size: 0.15, fall: -0.1, wander: 0.7, glow: true, band: [0.2, 5] }) }),
};

// ---- the shared uniforms (every lifted shader holds the same objects, so setting them costs nothing) ----

export const U = {
  time: { value: 0 },
  gradeSat: { value: 1 }, gradeContrast: { value: 1 }, gradeGain: { value: new THREE.Vector3(1, 1, 1) }, gradeLift: { value: new THREE.Vector3() },
  rim: { value: new THREE.Vector3(0.3, 0.28, 0.24) },
  /** The figures' look (STANDOUT): rim, fill, saturation, haze; and the rim's whitening and where it starts. */
  stand: { value: new THREE.Vector4() }, stand2: { value: new THREE.Vector4() },
  /** The ground: how bright (× its colour) and how patchy (STANDOUT.ground, .mottle). */
  groundTone: { value: new THREE.Vector2(1, 0) },
};
/** Put STANDOUT's numbers into the shaders (again after changing them). */
export function applyStandout() { const S = STANDOUT; U.stand.value.set(S.rim, S.fill, S.sat, S.haze); U.stand2.value.set(S.rimWhite, S.rimFrom, S.top, S.pop); U.groundTone.value.set(S.ground, S.mottle); }

/** Set the grade, rim and vignette for a zone. Returns the grade as a function, for the sky colour behind the haze. */
let vigEl: HTMLElement | null = null;
export function applyLook(kind: DungeonKind, to?: DungeonKind, t = 0) {
  const l = LOOKS[kind], m = LOOKS[to ?? kind], f = (x: number, y: number) => x + (y - x) * t, v3 = (x: number[], y: number[]) => [f(x[0], y[0]), f(x[1], y[1]), f(x[2], y[2])] as [number, number, number];
  // (`to`, `t`: blended toward another zone's look, crossing the seam at a pass)
  U.gradeSat.value = f(l.sat, m.sat); U.gradeContrast.value = f(l.contrast, m.contrast);
  U.gradeGain.value.set(...v3(l.gain, m.gain)); U.gradeLift.value.set(...v3(l.lift, m.lift)); U.rim.value.set(...v3(l.rim, m.rim));
  vigEl ??= document.getElementById('vignette');
  if (vigEl) { const c = t < 0.5 ? l.vig[0] : m.vig[0], a = f(l.vig[1], m.vig[1]), from = f(l.vig[2], m.vig[2]); vigEl.style.setProperty('--vig', c + Math.round(a * 255).toString(16).padStart(2, '0')); vigEl.style.setProperty('--vig-from', `${from}%`); }
}
/** The grade, in JS (the same as the shader's): for the sky behind the haze, which no shader draws. */
export function gradeColour(c: THREE.Color): THREE.Color {
  const s = { r: 0, g: 0, b: 0 }; c.getRGB(s, THREE.SRGBColorSpace);
  let v = [s.r, s.g, s.b].map(x => (x - 0.5) * U.gradeContrast.value + 0.5);
  const l = v[0] * 0.2126 + v[1] * 0.7152 + v[2] * 0.0722;
  v = v.map(x => l + (x - l) * U.gradeSat.value);
  const g = U.gradeGain.value, f = U.gradeLift.value;
  return c.setRGB(Math.min(1, Math.max(0, v[0] * g.x + f.x)), Math.min(1, Math.max(0, v[1] * g.y + f.y)), Math.min(1, Math.max(0, v[2] * g.z + f.z)), THREE.SRGBColorSpace);
}

// ---- how figures stand out from the world ----

/** Mobs (marked by markMob; you, your pet and the townsfolk keep a faint rim only) lit apart from the world, as WoW does, so a mob is easy to spot
 *  against the ground: a rim of light (the zone's rim colour, whitened by `rimWhite`, from `rimFrom` of the way to the
 *  edge, `rim` strong), a fill (their own colour added back, so the side away from the sun isn't lost in the ground's
 *  shadow) and a soft light from above on their tops (`top`), their colour richer (`sat`) and its lights and darks
 *  pushed apart (`pop`), and only `haze` of the distance fog. The ground under them a step darker (`ground`, × its
 *  colour; snow less) and patchier (`mottle`), as WoW's is (Steve picked both, 2026-12-17, from WoW screenshots). A thin
 *  dark outline round every mob (`outline` CSS px wide, in `outlineColour`) is an option, off by default: Steve found
 *  it cel-shaded, like a cartoon game. */
export const STANDOUT = { rim: 2.3, rimFrom: 0.38, rimWhite: 0.35, fill: 0.16, top: 0.45, pop: 1.25, sat: 1.18, haze: 0.55, ground: 0.66, mottle: 0.3, outline: 1.6, outlineColour: 0x1a120c };
applyStandout();

/** One dark outline material for every mob: a shell pushed out along the normals by a fixed width on screen, and drawn
 *  a little deeper (0.35 m) so the figure itself always covers it but for the rim round its edge. (Both sides, set back,
 *  rather than back faces only: many mobs are double-sided with mixed winding, and their back faces would cover them.) */
const OUTLINE_W = { value: 0.0023 };
const OUTLINE_MAT = (() => {
  const m = new THREE.MeshBasicMaterial({ color: STANDOUT.outlineColour, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh, r) => {
    THREE.Material.prototype.onBeforeCompile.call(m, sh, r); // (the hills: terrain.ts lift, put on every material's prototype after this module loads)
    sh.uniforms.uOutlineW = OUTLINE_W;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uOutlineW;')
      .replace('gl_Position = projectionMatrix * mvPosition;', `mvPosition.xy += normalize((viewMatrix * vec4(normalize(mat3(modelMatrix) * objectNormal), 0.0)).xyz).xy * uOutlineW * max(-mvPosition.z, 1.0);
gl_Position = projectionMatrix * mvPosition;
{ vec4 pBack = projectionMatrix * vec4(mvPosition.xy, mvPosition.z - 0.35, 1.0); gl_Position.z = pBack.z / pBack.w * gl_Position.w; }`);
  };
  m.customProgramCacheKey = () => THREE.Material.prototype.customProgramCacheKey.call(m) + 'outline'; // (with the world's hills in the key: terrain.ts)
  return m;
})();
/** Light a mob's materials apart from the world (STANDOUT): only mobs, not you, your pet or the townsfolk (Steve,
 *  2026-12-17: the glow round him and the NPCs made them look like things to click). */
export function markMob(mats: THREE.Material[]) { for (const m of mats) { m.defines = { ...m.defines, MOB: '' }; m.needsUpdate = true; } }
/** Size the outline for the camera: `STANDOUT.outline` CSS pixels at any distance. */
export function outlineFor(cam: THREE.PerspectiveCamera, cssHeight: number) {
  OUTLINE_W.value = STANDOUT.outline * 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(1, cssHeight);
}
/** Give a figure its outline: a second, dark, inside-out copy of each skinned part (sharing its geometry and bones),
 *  shown while Settings → Graphics → Outlines is on. See-through and self-lit parts (ghosts, glows) go without. */
export function outline(body: THREE.Object3D) {
  const add: [THREE.Object3D, THREE.SkinnedMesh][] = [];
  body.traverse(o => {
    const m = o as THREE.SkinnedMesh;
    if (!m.isSkinnedMesh || !m.parent || !m.visible) return;
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    if (mats.some(x => x.transparent || /_(glow|lit)$/.test(x.name))) return;
    const o2 = new THREE.SkinnedMesh(m.geometry, OUTLINE_MAT);
    o2.bind(m.skeleton, m.bindMatrix);
    o2.position.copy(m.position); o2.quaternion.copy(m.quaternion); o2.scale.copy(m.scale);
    o2.frustumCulled = false; o2.castShadow = false; o2.receiveShadow = false;
    o2.userData.outline = true; o2.visible = GFX.outline;
    add.push([m.parent, o2]);
  });
  for (const [p, o2] of add) p.add(o2);
}
/** Show or hide every outline under `root` (Settings → Graphics). */
export function showOutlines(root: THREE.Object3D) { root.traverse(o => { if (o.userData.outline) o.visible = GFX.outline; }); }

// ---- the grade and the rim light, in every material of the game's renderer (called from terrain.ts's lift) ----

const GRADE_GLSL = `uniform float uGradeSat; uniform float uGradeContrast; uniform vec3 uGradeGain; uniform vec3 uGradeLift;
vec3 gradeCol(vec3 c) { c = (c - 0.5) * uGradeContrast + 0.5; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, uGradeSat); return clamp(c * uGradeGain + uGradeLift, 0.0, 1.0); }`;
export function effects(sh: { vertexShader: string; fragmentShader: string; uniforms?: Record<string, THREE.IUniform> }) {
  if (sh.fragmentShader.includes('gradeCol')) return;
  const u = sh.uniforms;
  let f = sh.fragmentShader, v = sh.vertexShader;
  // The grade: last, after the haze (so the haze is graded too, and matches the graded sky).
  if (u && f.includes('#include <fog_fragment>')) {
    u.uGradeSat = U.gradeSat; u.uGradeContrast = U.gradeContrast; u.uGradeGain = U.gradeGain; u.uGradeLift = U.gradeLift;
    f = f.replace('#include <common>', `#include <common>\n${GRADE_GLSL}`).replace('#include <fog_fragment>', '#include <fog_fragment>\ngl_FragColor.rgb = gradeCol(gl_FragColor.rgb);');
  }
  // The rim light: only on skinned figures (characters, mobs, the pet), lit materials, as added light at grazing angles.
  if (u && f.includes('#include <emissivemap_fragment>') && f.includes('#include <normal_fragment_begin>') && f.includes('vViewPosition') && v.includes('#include <skinning_vertex>')) {
    u.uRim = U.rim; u.uStand = U.stand; u.uStand2 = U.stand2;
    v = v.replace('#include <common>', '#include <common>\nvarying float vRimOn;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef USE_SKINNING\n  vRimOn = 1.0;\n#else\n  vRimOn = 0.0;\n#endif');
    f = f.replace('#include <common>', '#include <common>\nvarying float vRimOn;\nuniform vec3 uRim;\nuniform vec4 uStand;\nuniform vec4 uStand2;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  if (vRimOn > 0.5) {
    float rimF = 1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0);
#ifdef MOB
    totalEmissiveRadiance += mix(uRim, vec3(dot(uRim, vec3(0.3333))), uStand2.x) * smoothstep(uStand2.y, 1.0, rimF) * uStand.x;
    totalEmissiveRadiance += diffuseColor.rgb * (uStand.y + uStand2.z * max(dot(normalize(normal), normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz)), 0.0)); // (the fill, and a soft light from above on their tops)
#else
    totalEmissiveRadiance += uRim * smoothstep(0.45, 1.0, rimF) * 1.6; // (you, your pet and the townsfolk: just the faint rim)
#endif
  }`)
      // (more colour, and less of the haze: they read as near as they are)
      .replace('#include <fog_fragment>', `#ifndef MOB
  #define uStandHaze 1.0
#else
  #define uStandHaze uStand.w
#endif
#ifdef MOB
if (vRimOn > 0.5) { float sL = dot(gl_FragColor.rgb, vec3(0.2126, 0.7152, 0.0722)); gl_FragColor.rgb = max(mix(vec3(sL), gl_FragColor.rgb, uStand.z), 0.0); gl_FragColor.rgb = max((gl_FragColor.rgb - 0.35) * uStand2.w + 0.35, 0.0); } // (richer colour, and its lights and darks pushed apart)
#endif
#ifdef USE_FOG
  #ifdef FOG_EXP2
    float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
  #else
    float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
  #endif
  gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor * (vRimOn > 0.5 ? uStandHaze : 1.0) );
#endif`);
  }
  sh.fragmentShader = f; sh.vertexShader = v;
}

// ---- wind ----

/** How much a prop sways (per metre of height, squared), by its model's file: trees a little, bushes, grass and flowers
 *  more; anything else (rocks, buildings, gear) not at all. */
export function windOf(file: string): number {
  if (/^(sw_grass|ds_grass|f_grass|sw_flower|sw_reed|lm_field_wheat|lm_fern_low)/.test(file)) return 0.09;
  if (/^(f_bush|sw_bush|sn_bush|sw_vine)/.test(file)) return 0.035;
  if (/^(sw_bamboo)/.test(file)) return 0.01;
  if (/^(un_dead|hw_dead|sn_dead|f_tree_bare|un_willow_dead)/.test(file)) return 0.0015;
  if (/^(lm_giant_tree|lm_moon_tree|lm_feltree|lm_mangrove|lm_tree_shrine)/.test(file)) return 0.0012;
  if (/^(f_tree|un_oak|un_pine|un_willow|un_birch|sn_oak|sn_pine|sn_birch|hw_pine|sw_palm|pk_palm|lm_tree_fern|tree_a|tree_b|trees_)/.test(file)) return 0.005;
  return 0;
}
/** Make a prop's material sway (after the hills are put in: in world space, each instance by its own root, so a tree
 *  bends as one). */
export function windy(mat: THREE.Material, k: number) {
  const before = mat.onBeforeCompile.bind(mat);
  const kU = { value: k };
  mat.onBeforeCompile = (sh, r) => {
    before(sh, r);
    if (!sh.vertexShader.includes('tWorld.y += terrainH(tWorld.xz);')) return;
    sh.uniforms.uWindT = U.time; sh.uniforms.uWindK = kU;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uWindT;\nuniform float uWindK;')
      .replace('tWorld.y += terrainH(tWorld.xz);', `{
#ifdef USE_INSTANCING
  vec3 wRoot = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
#else
  vec3 wRoot = modelMatrix[3].xyz;
#endif
  float wH = max(tWorld.y - wRoot.y, 0.0), wB = min(uWindK * wH * wH, 0.6);
  float wP = uWindT * 1.15 + wRoot.x * 0.11 + wRoot.z * 0.07;
  float wGust = 0.65 + 0.35 * sin(uWindT * 0.31 + wRoot.x * 0.02 + wRoot.z * 0.015);
  float wFl = 0.25 * sin(uWindT * 3.7 + tWorld.x * 1.9 + tWorld.y * 1.3 + tWorld.z * 1.7);
  tWorld.x += wB * wGust * (0.8 * sin(wP) + 0.35 + wFl);
  tWorld.z += wB * wGust * (0.5 * cos(wP * 0.83) + 0.15 + wFl * 0.6);
}
tWorld.y += terrainH(tWorld.xz);`);
  };
  const key = mat.customProgramCacheKey.bind(mat);
  mat.customProgramCacheKey = () => key() + 'wind';
  mat.needsUpdate = true;
}

// ---- ambient particles ----

/** A zone's drifting particles: a box of points round the camera's target, wrapping as you move (so they never run out
 *  and stay put in the world), all motion in the vertex shader. One draw call. */
export class Ambient {
  readonly points: THREE.Points;
  private mat: THREE.ShaderMaterial;
  private kind: DungeonKind | null = null;
  private static MAX = 300;
  private static BOX = new THREE.Vector3(34, 1, 34); // (y: the zone's band)
  constructor() {
    const n = Ambient.MAX, seed = new Float32Array(n * 4);
    let s = 12345; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    for (let i = 0; i < n * 4; i++) seed[i] = r();
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); // (unused: placed by aSeed)
    g.setAttribute('aSeed', new THREE.BufferAttribute(seed, 4));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: {
        uTime: U.time, uCentre: { value: new THREE.Vector3() }, uBox: { value: Ambient.BOX.clone() }, uBand: { value: new THREE.Vector2(0, 6) },
        uFall: { value: 0 }, uDrift: { value: new THREE.Vector2() }, uWander: { value: 0.5 }, uSize: { value: 0.1 }, uScale: { value: 400 },
        uColour: { value: new THREE.Color() }, uColour2: { value: new THREE.Color() }, uAlpha: { value: 0.8 }, uGlow: { value: 0 }, uShape: { value: 0 }, uFade: { value: 30 },
      },
      vertexShader: `#include <common>
attribute vec4 aSeed;
uniform float uTime; uniform vec3 uCentre; uniform vec3 uBox; uniform vec2 uBand; uniform float uFall; uniform vec2 uDrift;
uniform float uWander; uniform float uSize; uniform float uScale; uniform float uFade;
varying float vA; varying float vMix; varying float vTurn;
void main() {
  float h = uBand.y - uBand.x;
  vec3 p = vec3(aSeed.x * uBox.x, aSeed.y * h, aSeed.z * uBox.z);
  float t = uTime * (0.7 + aSeed.w * 0.6);
  p.x += uDrift.x * t + sin(t * 0.9 + aSeed.w * 40.0) * uWander;
  p.z += uDrift.y * t + cos(t * 0.7 + aSeed.x * 40.0) * uWander;
  p.y -= uFall * t; p.y += sin(t * 1.3 + aSeed.z * 30.0) * uWander * 0.4;
  // (wrap into the box round the centre)
  vec3 lo = uCentre - vec3(uBox.x * 0.5, 0.0, uBox.z * 0.5);
  p.x = lo.x + mod(p.x - lo.x, uBox.x); p.z = lo.z + mod(p.z - lo.z, uBox.z); p.y = uBand.x + mod(p.y, h);
  vec3 transformed = p;
  #include <project_vertex>
  float d = -mvPosition.z;
  vA = (1.0 - smoothstep(uFade * 0.6, uFade, d)) * smoothstep(1.0, 3.0, d) * smoothstep(0.0, 0.08, min(mod(p.y - uBand.x, h), h - mod(p.y - uBand.x, h)) / h);
  vMix = fract(aSeed.w * 7.3); vTurn = t * (0.8 + aSeed.x) + aSeed.y * 6.28;
  gl_PointSize = uSize * uScale / max(d, 0.5);
}`,
      fragmentShader: `uniform vec3 uColour; uniform vec3 uColour2; uniform float uAlpha; uniform float uGlow; uniform float uShape; uniform float uTime;
varying float vA; varying float vMix; varying float vTurn;
void main() {
  vec2 q = gl_PointCoord - 0.5;
  float a;
  if (uShape > 1.5) { a = 1.0 - smoothstep(0.25, 0.5, length(q)); } // (a snowflake: a soft round flake)
  else if (uShape > 0.5) { // (a leaf: a turning almond, tumbling)
    float c = cos(vTurn), s = sin(vTurn); vec2 r = vec2(c * q.x - s * q.y, s * q.x + c * q.y);
    r.y *= 0.5 + 0.5 * abs(sin(vTurn * 1.3));
    a = 1.0 - smoothstep(0.16, 0.22, length(vec2(r.x * 0.55, r.y * 1.6)));
  } else { a = pow(max(0.0, 1.0 - length(q) * 2.0), 1.6); }
  float tw = uGlow > 0.5 ? 0.45 + 0.55 * sin(uTime * (1.5 + vMix * 2.0) + vTurn * 3.0) : 1.0;
  vec3 col = mix(uColour, uColour2, vMix);
  gl_FragColor = vec4(col * (uGlow > 0.5 ? 1.6 : 1.0), a * vA * uAlpha * max(tw, 0.0));
  if (gl_FragColor.a < 0.01) discard;
}`,
    });
    this.points = new THREE.Points(g, this.mat);
    this.points.frustumCulled = false; this.points.renderOrder = 5;
  }
  /** Set the zone's particles (once per zone change). */
  setKind(kind: DungeonKind) {
    if (kind === this.kind) return;
    this.kind = kind;
    const m = LOOKS[kind].motes, u = this.mat.uniforms;
    this.points.geometry.setDrawRange(0, Math.min(Ambient.MAX, m.n));
    u.uBand.value.set(m.band[0], m.band[1]); u.uFall.value = m.fall; u.uDrift.value.set(...m.drift); u.uWander.value = m.wander; u.uSize.value = m.size;
    u.uColour.value.setHex(m.colour); u.uColour2.value.setHex(m.colour2); u.uAlpha.value = m.alpha; u.uGlow.value = m.glow ? 1 : 0;
    u.uShape.value = m.shape === 'flake' ? 2 : m.shape === 'leaf' ? 1 : 0;
    this.mat.blending = m.glow ? THREE.AdditiveBlending : THREE.NormalBlending; this.mat.needsUpdate = true;
  }
  /** Centre the box on where you are; `px`: the canvas's height in device pixels (point sizes follow it). */
  update(x: number, z: number, camera: THREE.PerspectiveCamera, px: number) {
    this.points.visible = GFX.particles;
    const u = this.mat.uniforms;
    u.uCentre.value.set(x, 0, z);
    u.uScale.value = px / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
  }
}
