import { baked } from './bake';
import { asset } from './asset';
import { isGear, paintDetail, paintRole, paintHeights } from './paint';
// The world on screen: a painted ground (grass, with the path and clearings worn to dirt) and scenery streamed in
// 16 m chunks around the warrior. Each chunk draws its trees, rocks and ruins as instanced meshes (one draw per kind
// of model), built when you come near and thrown away once you're well past.
import * as THREE from 'three';
import { inTown, SIDE_OUT, type Town } from '../engine/town';
import type { Vec } from '../engine/types';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { cobbleTile, paintGround, grainFloor, soilTile } from './ground';
import { CoverView } from './cover';
import { windOf, windy } from './gfx';
import { groundAt } from './terrain';
import { CELL, CHUNKS, WORLD, cellProps, openness, zone, type Prop } from '../engine/world';

const CHUNK = 48; // metres; 12 × 12 scenery cells (bigger chunks, fewer draw calls: 48 m cut them by a fifth with no change on screen, Steve 2026-12-19)
/** Props shorter than this (metres) don't cast shadows. */
const SHADOW_HEIGHT = 1.3;
/** How far you can see, as a multiple of the original view (the haze and the scenery built round you both scale with it). */
export const SIGHT = { k: 1 };
const LOAD = () => 68 * SIGHT.k; // build chunks whose centre is this close (past the fog's start, so nothing pops in where you can see it)
const UNLOAD = () => 88 * SIGHT.k; // drop chunks further than this

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const props = new Map<string, Promise<GLTF>>();
export const loadProp = (kind: string) => {
  const file = aliasOf(kind)?.file ?? kind;
  let p = props.get(file);
  if (!p) { p = loader.loadAsync(asset(`models/props/${file}.glb`)); props.set(file, p); }
  return p;
};
/** Scenery drawn from another model, recoloured (and reshaped): the red canyons' sandstone is the KayKit rocks and the
 *  Pirate Kit's cliffs in the canyons' reds, its acacias the oaks squashed flat and wide with olive-gold leaves, its
 *  grass the wheat and tufts gone to straw. `mul` tints every material; `colour` sets a material's own by its name. */
const SANDSTONE: [number, number, number] = [1.45, 0.78, 0.5], DUST: [number, number, number] = [0.86, 0.87, 0.9], BLIGHT: [number, number, number] = [0.82, 0.84, 0.7];
/** Each wild zone's edge crags' rock, over lm_crag's grey: Elwynn's warm grey, Duskwood's cold blue-grey, Ashenvale's
 *  violet, the Hinterlands' orange crags, Winterspring's pale ice-grey... (the canyons, Barrens, crater and Plaguelands
 *  ring theirs with their own rocks). */
const CRAG_ROCK: Record<string, [number, number, number]> = {
  plains: [0.98, 0.95, 0.86], haunted: [0.55, 0.6, 0.68], moonwood: [0.62, 0.6, 0.82], swamp: [0.72, 0.74, 0.64], jungle: [0.62, 0.74, 0.52],
  cove: [1.05, 0.9, 0.72], hinterlands: [1.12, 0.82, 0.6], forest: [0.56, 0.68, 0.5], desert: [1.18, 0.96, 0.7], peaks: [0.3, 0.25, 0.24],
  snow: [1.18, 1.22, 1.32], felwood: [0.42, 0.46, 0.36],
};
const ALIAS: Record<string, { file: string; mul?: [number, number, number]; colour?: Record<string, [number, number, number]>; squash?: [number, number, number]; glow?: Record<string, [number, number, number]>; maps?: Record<string, string> }> = {
  // (`maps`: a material's texture swapped for props/<name>.webp, to recolour a textured model: see swapMap.)
  // The crags round each wild zone's edge (scripts/blender/lm_crag.py), in its own rock (Steve, 2026-12-19: each zone
  // like its WoW zone): `<zone><1-3>_mountain`, so they collide and keep to their side of a seam as the old mountains did.
  ...Object.fromEntries(Object.entries(CRAG_ROCK).flatMap(([z, mul]) => ['a', 'b', 'c'].map((v, n) => [`${z}${n + 1}_mountain`, { file: `lm_crag_${v}`, mul }]))),
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`sv_rock_${k}`, { file: `rock_${k}`, mul: SANDSTONE }])),
  // Moonwood: the Ultimate Nature trees in violet and teal leaf, its grass blue-green, glowing pale mushrooms, and old
  // elven ruins in moon-white stone.
  ...Object.fromEntries([1, 2, 3, 4, 5].map(k => [`mw_oak_${k}`, { file: `un_oak_${k}`, colour: { Green: [0.2, 0.08, 0.36], DarkGreen: [0.12, 0.05, 0.24], Wood: [0.12, 0.08, 0.12] } as Record<string, [number, number, number]> }])),
  mw_willow: { file: 'un_willow_2', colour: { DarkGreen: [0.05, 0.22, 0.26], Wood: [0.12, 0.08, 0.12] } },
  mw_pine: { file: 'un_pine_2', colour: { Green: [0.06, 0.16, 0.24], Wood: [0.12, 0.08, 0.12] } },
  mw_bush: { file: 'f_bush_2_a', mul: [0.95, 0.45, 1.6] },
  mw_bush_b: { file: 'f_bush_4_a', mul: [0.5, 0.75, 1.5] },
  mw_grass: { file: 'f_grass_1_a', mul: [0.55, 0.85, 1.25] },
  mw_rock: { file: 'rock_c', mul: [0.8, 0.8, 1.0] },
  mw_mush: { file: 'sw_mush_3', colour: { Mushroom1: [0.7, 0.75, 0.9], Red: [0.1, 0.55, 0.7] } },
  mw_mush_b: { file: 'sw_mush_1', colour: { Mushroom1: [0.7, 0.75, 0.9], Red: [0.45, 0.2, 0.75] } },
  mw_flower: { file: 'sw_flower_3', mul: [0.8, 0.8, 1.6] },
  mw_column: { file: 'column', mul: [0.95, 0.95, 1.15] },
  mw_pillar: { file: 'pillar_dec', mul: [0.95, 0.95, 1.15] },
  mw_ruin_wall: { file: 'wall_broken', mul: [0.95, 0.95, 1.15] },
  // The Jadeblight Weald (Felwood; its trees are its own, lm_feltree_*): the dead brush black, the rock dark, toadstools
  // and flowers glowing fel green (`glow`: a material's own light), the elven ruins stained green-grey.
  fw_dead_l: { file: 'hw_dead_l', mul: [0.3, 0.32, 0.3] },
  fw_dead_m: { file: 'hw_dead_m', mul: [0.3, 0.32, 0.3] },
  fw_dead_s: { file: 'hw_dead_s', mul: [0.32, 0.36, 0.3] },
  fw_bush: { file: 'f_bush_2_a', mul: [0.55, 0.7, 0.25] },
  fw_grass: { file: 'f_grass_1_a', mul: [0.6, 0.78, 0.28] },
  fw_rock: { file: 'rock_c', mul: [0.5, 0.56, 0.48] },
  fw_mush: { file: 'sw_mush_3', colour: { Mushroom1: [0.3, 0.75, 0.15], Red: [0.06, 0.3, 0.04] }, glow: { Mushroom1: [0.12, 0.45, 0.04] } },
  fw_mush_b: { file: 'sw_mush_1', colour: { Mushroom1: [0.5, 0.7, 0.2], Red: [0.15, 0.6, 0.06] }, glow: { Red: [0.08, 0.4, 0.02] } },
  fw_flower: { file: 'sw_flower_3', colour: { Cyan: [0.3, 1.0, 0.2], DarkGreen2: [0.04, 0.08, 0.03] }, glow: { Cyan: [0.15, 0.6, 0.05] } },
  fw_column: { file: 'column', mul: [0.62, 0.72, 0.58] },
  fw_ruin_wall: { file: 'wall_broken', mul: [0.62, 0.72, 0.58] },
  fw_mountain: { file: 'mountain', mul: [0.32, 0.36, 0.26] },
  dw_fence_rail: { file: 'lm_fence_rail', mul: [0.62, 0.62, 0.7] }, // (Duskwood's roadside fence, old and grey in the gloom)
  fw_moonwell: { file: 'lm_moonwell', mul: [0.55, 1.0, 0.45], colour: { lm_moonwell_glow: [0.3, 0.9, 0.15] }, glow: { lm_moonwell_glow: [0.18, 0.6, 0.05] } }, // (the Tainted Moonwell: Moonwood's well gone fel green)
  // The graveyard (the crypt's zone): dark yews, tall and narrow, in rows round its wall and here and there inside.
  ...Object.fromEntries([1, 3, 5].map((k, n) => [`gy_yew_${n + 1}`, { file: `un_pine_${k}`, colour: { Green: [0.05, 0.13, 0.1], Wood: [0.1, 0.08, 0.07] } as Record<string, [number, number, number]>, squash: [0.7, 1.35, 0.7] as [number, number, number] }])),
  gy_mausoleum: { file: 'hw_crypt', mul: [0.62, 0.74, 0.86] },
  t_grove_oak: { file: 'lm_tree_shrine' }, // (the Druid's Tree Shrine: scripts/blender/tree_shrine.py)
  t_hall_dark: { file: 'hw_crypt', mul: [0.42, 0.34, 0.55] }, // (the city's Shadowed Hall, where the Warlock trains: the crypt, small and violet-dark, in a corner)
  gy_lamp: { file: 'hw_post_lantern', mul: [0.7, 1.15, 0.95] }, // (the graveyard's lamps: a ghostly green, not the haunted woods' violet)
  sv_pebble: { file: 'f_rock_2_b', mul: SANDSTONE },
  // The Barrens: the KayKit rocks in a dusty tan.
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`bn_rock_${k}`, { file: `rock_${k}`, mul: [1.25, 1.02, 0.7] as [number, number, number] }])),
  bn_pebble: { file: 'f_rock_2_b', mul: [1.25, 1.02, 0.7] },
  sv_wolf_den: { file: 'lm_wolf_den', mul: SANDSTONE }, // (the red canyons' wolf den, in their stone)
  ...Object.fromEntries([2, 3, 4].map(k => [`sv_cliff_${k}`, { file: `sv_cliff_${k}`, mul: [1.3, 0.72, 0.5] as [number, number, number] }])), // (the Pirate Kit's sea cliffs, simplified: scripts/canyon-cliffs.mjs; red)
  // Highbough (Feralas, Steve 2026-12-15: "rich in green, not gloomy"): the oaks and willows drawn tall in a deep,
  // warm green, their trunks gone mossy, and mossy boulders between.
  ...Object.fromEntries([1, 2, 3, 4, 5].map(k => [`fe_oak_${k}`, { file: `un_oak_${k}`, colour: { Green: [0.022, 0.12, 0.022], DarkGreen: [0.01, 0.065, 0.014], Wood: [0.1, 0.1, 0.04] } as Record<string, [number, number, number]>, squash: [1, 1.45, 1] as [number, number, number] }])),
  ...Object.fromEntries([1, 3].map(k => [`fe_willow_${k}`, { file: `un_willow_${k}`, colour: { DarkGreen: [0.016, 0.09, 0.016], Wood: [0.1, 0.1, 0.04] } as Record<string, [number, number, number]>, squash: [1, 1.3, 1] as [number, number, number] }])),
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e', 'f'].map(k => [`fe_bush_${k}`, { file: `f_bush_4_${k}`, mul: [0.34, 0.55, 0.32] as [number, number, number] }])),
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`fe_rock_${k}`, { file: `f_rock_1_${k}`, mul: [0.45, 0.85, 0.32] as [number, number, number] }])),
  sv_acacia: { file: 'un_oak_2', colour: { Green: [0.24, 0.2, 0.04], Wood: [0.2, 0.12, 0.08] }, squash: [1.35, 0.6, 1.35] },
  sv_acacia_b: { file: 'un_oak_4', colour: { Green: [0.22, 0.2, 0.05], Wood: [0.2, 0.12, 0.08] }, squash: [1.45, 0.55, 1.45] },
  sv_thorn: { file: 'un_dead_2', colour: { Wood: [0.14, 0.1, 0.07] } },
  sv_dead: { file: 'un_dead_1', colour: { Wood: [0.32, 0.24, 0.17] } },
  sv_bush: { file: 'f_bush_2_a', mul: [1.9, 1.0, 0.3] },
  sv_tuft: { file: 'f_grass_1_a', mul: [2.1, 1.25, 0.35] },
  sv_grass_a: { file: 'ds_grass_2', colour: { Green: [0.62, 0.48, 0.2] } },
  sv_grass_b: { file: 'ds_grass_3', colour: { Green: [0.55, 0.4, 0.16] } },
  // The red canyons' Desolace (`Cave.alt`): the same rocks and cliffs in a dead grey, bleached trees, dusty tufts.
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`dl_rock_${k}`, { file: `rock_${k}`, mul: DUST }])),
  ...Object.fromEntries([2, 3, 4].map(k => [`dl_cliff_${k}`, { file: `sv_cliff_${k}`, mul: [0.92, 0.9, 0.9] as [number, number, number] }])),
  dl_pebble: { file: 'f_rock_2_b', mul: DUST },
  // The crater: the KayKit rocks in its dark volcanic brown-black.
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`cr_rock_${k}`, { file: `rock_${k}`, mul: [0.62, 0.5, 0.44] as [number, number, number] }])),
  cr_pebble: { file: 'f_rock_2_b', mul: [0.62, 0.5, 0.44] },
  dl_dead: { file: 'un_dead_1', colour: { Wood: [0.42, 0.41, 0.39] } },
  dl_dead_b: { file: 'un_dead_2', colour: { Wood: [0.34, 0.33, 0.32] } },
  dl_tuft: { file: 'f_grass_1_a', mul: [1.5, 1.0, 0.8] },
  // The Plaguelands' blight: dead trees bleached a grey-brown, the dead orchards' fruit trees (the oaks, pared down) with
  // a few sick yellow-brown leaves left, grey-green crags, dead tufts.
  ...Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map(k => [`pl_rock_${k}`, { file: `rock_${k}`, mul: BLIGHT }])),
  pl_pebble: { file: 'f_rock_2_b', mul: BLIGHT },
  pl_dead: { file: 'un_dead_1', colour: { Wood: [0.3, 0.27, 0.22] } },
  pl_dead_b: { file: 'un_dead_2', colour: { Wood: [0.24, 0.22, 0.18] } },
  pl_dead_s: { file: 'hw_dead_s', mul: [0.8, 0.78, 0.72] },
  pl_orchard: { file: 'un_oak_2', colour: { Green: [0.36, 0.33, 0.12], DarkGreen: [0.26, 0.22, 0.1], Wood: [0.22, 0.18, 0.14] }, squash: [0.75, 0.8, 0.75] },
  pl_orchard_b: { file: 'un_oak_4', colour: { Green: [0.3, 0.3, 0.1], DarkGreen: [0.22, 0.2, 0.08], Wood: [0.2, 0.16, 0.13] }, squash: [0.7, 0.85, 0.7] },
  pl_tuft: { file: 'f_grass_1_a', mul: [1.35, 1.15, 0.55] },
};

/** The meshes inside a prop model, each with its transform relative to the model's root. */
/** Seeing him through scenery (the behind camera): anything standing between the camera and him is dithered away in a
 *  soft-edged tube along the line from the camera to his chest, widening towards him, so walls, trees and rocks that
 *  would hide him fade out (they still cast their shadows). The view sets these every frame. */
export const SEE = { player: { value: new THREE.Vector3() }, cam: { value: new THREE.Vector3() }, on: { value: 0 } };
function seeThrough(mat: THREE.Material) {
  if (mat.userData.see) return;
  mat.userData.see = true;
  const before = mat.onBeforeCompile.bind(mat);
  mat.onBeforeCompile = (sh, r) => {
    sh.uniforms.uSeePlayer = SEE.player; sh.uniforms.uSeeCam = SEE.cam; sh.uniforms.uSeeOn = SEE.on;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSeeWorld;')
      .replace('#include <project_vertex>', `#include <project_vertex>
  vec4 seeW = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
    seeW = instanceMatrix * seeW;
  #endif
  vSeeWorld = (modelMatrix * seeW).xyz;
  #ifdef TERRAIN
    vSeeWorld.y += terrainH(vSeeWorld.xz);
  #endif`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vSeeWorld;\nuniform vec3 uSeePlayer;\nuniform vec3 uSeeCam;\nuniform float uSeeOn;')
      .replace('void main() {', `void main() {
  if (uSeeOn > 0.5 && vSeeWorld.y > uSeePlayer.y - 0.65) { // (not the ground: above his feet's level)
    vec3 seeD = uSeePlayer - uSeeCam; float seeL = length(seeD); vec3 seeN = seeD / seeL;
    vec3 seeP = vSeeWorld - uSeeCam; float seeT = dot(seeP, seeN);
    if (seeT > 0.0 && seeT < seeL - 0.3) {
      float seeR = 0.9 + 2.3 * seeT / seeL;
      float seeA = (1.0 - smoothstep(seeR * 0.5, seeR, length(seeP - seeN * seeT))) * 0.92;
      float seeB = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
      if (seeB < seeA) discard;
    }
  }`);
    before(sh, r); // (then the hills: terrain.ts)
  };
  mat.customProgramCacheKey = () => 'see';
  mat.needsUpdate = true;
}

/** A texture swapped in for a model's own (`maps` in ALIAS), set up as the glTF loader sets up its own. */
const swapped = new Map<string, THREE.Texture>();
function swapMap(name: string, like: THREE.Texture | null) {
  let t = swapped.get(name);
  if (!t) {
    t = new THREE.TextureLoader().load(asset(`models/props/${name}.webp`));
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace;
    if (like) { t.wrapS = like.wrapS; t.wrapT = like.wrapT; t.anisotropy = like.anisotropy; }
    swapped.set(name, t);
  }
  return t;
}

/** A tree grown to its WoW zone's size (`tall_<kind>`, world.ts's TREE_GROW) has its trunk drawn out as well (Steve,
 *  2026-12-19: each zone like its WoW zone): WoW's trees carry their crowns high, clear of the camera, over long bare
 *  trunks, where the packs' sit low on short ones. Everything under `LIFT_AT` of its height stretches by `LIFT_BY`, and
 *  the crown above rides up on it unchanged. */
const TALL = 'tall_', LIFT_AT = 0.3, LIFT_BY = 2.3;
/** The kind a grown tree was before it grew. */
const bare = (kind: string) => (kind.startsWith(TALL) ? kind.slice(TALL.length) : kind);
/** A kind's alias (a grown tree: its own kind's, with its trunk lifted). */
function aliasOf(kind: string): ((typeof ALIAS)[string] & { lift?: boolean }) | undefined {
  if (!kind.startsWith(TALL)) return ALIAS[kind];
  const b = bare(kind);
  return { ...(ALIAS[b] ?? { file: b }), lift: true };
}
/** A tree's part with its trunk drawn out (`TALL`): in the model's own space (`matrix` applied), `top` its height. */
function lifted(geometry: THREE.BufferGeometry, matrix: THREE.Matrix4, top: number) {
  // (In plain floats: the packs' positions and normals are quantised to small integers, which won't hold the new ones.)
  const g = geometry.clone(), p = geometry.attributes.position, n = geometry.attributes.normal, at = top * LIFT_AT;
  const pos = new Float32Array(p.count * 3), nrm = n ? new Float32Array(n.count * 3) : null, v = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(matrix);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).applyMatrix4(matrix);
    pos.set([v.x, v.y < at ? v.y * LIFT_BY : v.y + at * (LIFT_BY - 1), v.z], i * 3);
    if (n && nrm) { v.fromBufferAttribute(n, i).applyMatrix3(nm).normalize(); nrm.set([v.x, v.y, v.z], i * 3); } // (a trunk's sides still face out, the crown only moved)
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  if (nrm) g.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
  g.computeBoundingBox(); g.computeBoundingSphere();
  return g;
}
const partsCache = new Map<string, { geometry: THREE.BufferGeometry; material: THREE.Material; matrix: THREE.Matrix4 }[]>();
function parts(kind: string, g: GLTF) {
  let p = partsCache.get(kind);
  if (p) return p;
  g.scene.updateMatrixWorld(true);
  const list: { geometry: THREE.BufferGeometry; material: THREE.Material; matrix: THREE.Matrix4 }[] = [];
  const top = new THREE.Box3().setFromObject(g.scene).max.y;
  g.scene.traverse(o => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    let material = m.material as THREE.Material;
    const al = aliasOf(kind);
    if (al) {
      material = material.clone();
      const c = (material as THREE.MeshStandardMaterial).color, own = al.colour?.[material.name];
      if (own) c.setRGB(...own); else if (al.mul) c.setRGB(c.r * al.mul[0], c.g * al.mul[1], c.b * al.mul[2]);
      const map = al.maps?.[material.name];
      if (map) (material as THREE.MeshStandardMaterial).map = swapMap(map, (material as THREE.MeshStandardMaterial).map);
      const glow = al.glow?.[material.name];
      if (glow) (material as THREE.MeshStandardMaterial).emissive.setRGB(...glow);
    }
    // A model shipped without normals is drawn flat-shaded (none now: scripts/smooth.mjs gives every model smoothed ones).
    if (!m.geometry.attributes.normal) { material = material.clone(); (material as THREE.MeshStandardMaterial).flatShading = true; }
    // (Painted detail over the flat colours: paint.ts. Its own material per kind, as built and grown things differ.)
    const role = paintRole(bare(kind), al?.file ?? kind), painted = !isGear(bare(kind));
    if (painted) { material = material.clone(); paintDetail(material, role); }
    seeThrough(material);
    if (painted) material.customProgramCacheKey = () => `see-paint-${role}`;
    const wind = windOf(al?.file ?? kind); // (trees, bushes and grass sway: gfx.ts)
    if (wind) windy(material, wind);
    const matrix = m.matrixWorld.clone();
    if (al?.squash) matrix.premultiply(new THREE.Matrix4().makeScale(...al.squash));
    if (al?.lift) { list.push({ geometry: lifted(m.geometry, matrix, top * (al.squash?.[1] ?? 1)), material, matrix: new THREE.Matrix4() }); return; }
    list.push({ geometry: m.geometry, material, matrix });
  });
  if (!isGear(kind)) paintHeights(list);
  partsCache.set(kind, list);
  return list;
}

/** One prop as an ordinary group of meshes (for the odd piece placed by hand). */
/** Flat things lifted a hair off the ground, so they don't flicker against it as the camera moves. */
const LIFT: Record<string, number> = { hw_dirt_grave: 0.04, floor_tile: 0.09 }; // (the crypt's tiles sit over its floor, which sits over the forest's ground)

/** A prop's meshes (geometry, material and where each sits in the model), as the world draws them. */
export async function propParts(kind: string) { return parts(kind, await loadProp(kind)); }

export async function propGroup(kind: string): Promise<THREE.Group> {
  const g = await loadProp(kind), out = new THREE.Group();
  for (const part of parts(kind, g)) {
    const m = new THREE.Mesh(part.geometry, part.material);
    m.applyMatrix4(part.matrix); m.castShadow = true; m.receiveShadow = true;
    out.add(m);
  }
  return out;
}

/** The ground: grass, worn to dirt along the paths and in clearings, stone in the ruins. */
/** The forest floor: grass, worn to soil along the paths, round the camps and in the ruins. Worked out at about 1 m a
 *  pixel (a million openness checks at full size took seconds on a phone; the paths are 5 m wide and the detail
 *  texture adds the grain), stretched smoothly over the whole world (the areas have floors of their own over it). */
export const GROUND = { w: WORLD.hw * 2, h: WORLD.hh * 2 };
/** How far (m) each side of a seam between zones their grounds blend into each other: inside the flat band along a
 *  pass's edge (terrain.ts), so the two lie level together. */
const BLEND = 10;
/** A ground material drawn round a seam (`WorldView.blend`): past its box only over the seam, and faded out across it
 *  when it's the zone next door's. */
function seamFade(mat: THREE.Material, u: { at: { value: THREE.Vector4 }; mode: { value: number } }, half: THREE.Vector2) {
  const prev = mat.onBeforeCompile, key = mat.customProgramCacheKey;
  mat.onBeforeCompile = (sh, r) => {
    prev.call(mat, sh, r);
    sh.uniforms.uSeamAt = u.at; sh.uniforms.uSeamMode = u.mode; sh.uniforms.uSeamHalf = { value: half };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vSeamW, vSeamL;')
      .replace('#include <fog_vertex>', '#include <fog_vertex>\nvSeamW = (modelMatrix * vec4(transformed, 1.0)).xz; vSeamL = transformed.xz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uSeamAt; uniform float uSeamMode; uniform vec2 uSeamHalf; varying vec2 vSeamW, vSeamL;')
      .replace('#include <alphatest_fragment>', `{
  float dS = dot(vSeamW - uSeamAt.xy, uSeamAt.zw);
  if ((abs(vSeamL.x) > uSeamHalf.x || abs(vSeamL.y) > uSeamHalf.y) && (uSeamMode < 0.5 || dS < -0.5)) discard;
  if (uSeamMode > 1.5) diffuseColor.a *= smoothstep(${BLEND.toFixed(1)}, ${(-BLEND).toFixed(1)}, dS);
}
#include <alphatest_fragment>`);
  };
  mat.customProgramCacheKey = () => key.call(mat) + '-seam';
}
function groundTexture(seed: number): THREE.Texture {
  const z = zone(seed), NX = 400, NZ = Math.round(400 * GROUND.h / GROUND.w);
  const img = new ImageData(NX, NZ);
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {
    const x = -GROUND.w / 2 + (i + 0.5) / NX * GROUND.w, zz = -GROUND.h / 2 + (j + 0.5) / NZ * GROUND.h;
    const open = openness(z, { x, z: zz });
    const ruin = Math.hypot(x - z.ruins.x, zz - z.ruins.z) < z.ruins.r;
    const n = (Math.sin(x * 0.37 + zz * 0.21) + Math.sin(x * 0.11 - zz * 0.29) * 1.4) * 0.5;
    // (Inside the city's walls, no worn soil: its streets are cobbled and grass meets them cleanly.)
    const city = z.kind === 'town' && z.town && inTown(z.town, { x, z: zz }, 1);
    const dirt = ruin ? 1 : city ? 0 : Math.max(0, Math.min(1, 1 - open / 1.6 + n * 0.15));
    const grass = [74 + n * 10, 104 + n * 14, 52 + n * 6], soil = ruin ? [96, 92, 98] : [122 + n * 8, 98 + n * 6, 70 + n * 4];
    const k = (j * NX + i) * 4;
    for (let ch = 0; ch < 3; ch++) img.data[k + ch] = grass[ch] * (1 - dirt) + soil[ch] * dirt;
    img.data[k + 3] = Math.round(dirt * 255);
  }
  // Straight into a texture (not through the canvas, which would spoil the colours where alpha is low): alpha says how
  // much is soil, for ground.ts.
  const data = new Uint8Array(NX * NZ * 4), row = NX * 4;
  for (let j = 0; j < NZ; j++) data.set(img.data.subarray(j * row, (j + 1) * row), (NZ - 1 - j) * row);
  const t = new THREE.DataTexture(data, NX, NZ, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

/** How wide the city's paving is (m): its streets and the paths to its doors. */
const PAVE = { street: 3.6, lane: 1.6, px: 8, edge: 0.08 }; // (a crisp edge: Steve found a soft one into dirt cheap)
/** The city's cobbles: a sheet over the walls' ground, its stones the cobble tile repeated every 2.4 m, a mask (8 px a
 *  metre, edges a little soft) where the streets, the square and the door paths are. */
function cobbleSheet(t: Town): THREE.Mesh {
  const W = t.wide + 8, H = t.deep + 8, x0 = t.x - W / 2, z0 = t.z - H / 2;
  const c = document.createElement('canvas'); c.width = Math.round(W * PAVE.px); c.height = Math.round(H * PAVE.px);
  const g = c.getContext('2d')!;
  g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
  g.filter = `blur(${PAVE.edge * PAVE.px}px)`; g.strokeStyle = '#fff'; g.lineCap = 'round';
  const line = (a: Vec, b: Vec, w: number) => { g.lineWidth = w * PAVE.px; g.beginPath(); g.moveTo((a.x - x0) * PAVE.px, (a.z - z0) * PAVE.px); g.lineTo((b.x - x0) * PAVE.px, (b.z - z0) * PAVE.px); g.stroke(); };
  for (const [a, b] of t.streets) line(a, b, PAVE.street);
  for (const [a, b] of t.lanes) line(a, b, PAVE.lane);
  const mask = new THREE.CanvasTexture(c);
  const stones = cobbleTile().clone(); stones.repeat.set(W / 2.4, H / 2.4); stones.needsUpdate = true;
  const geo = new THREE.PlaneGeometry(W, H, Math.round(W / 2), Math.round(H / 2));
  geo.rotateX(-Math.PI / 2); geo.translate(t.x, 0, t.z);
  const gp = geo.getAttribute('position');
  for (let k = 0; k < gp.count; k++) gp.setY(k, groundAt(gp.getX(k), gp.getZ(k)) + 0.03);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: stones, alphaMap: mask, transparent: true, depthWrite: false, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2 }));
  mesh.receiveShadow = true; mesh.renderOrder = 1;
  return mesh;
}

/** How wide a settlement's dirt paths are (m): its streets, the paths from its doors, the trodden square. */
const DIRT = { street: 3, lane: 1.8, square: 4.2, px: 8, fade: 22 }; // (fade: how far past the walls the zone's own roads are drawn in the same dirt, thinning out, m)
/** A settlement's dirt paths (Steve, 2026-12-17: "dirt paths between buildings, from the doors"): a sheet of packed
 *  earth over its ground, in the zone's road colour, where its streets, square and door paths are, out through each
 *  gate to meet the zone's road; the edges a little ragged, as feet wear them. */
function dirtSheet(t: Town, kind: string, zoneRoads?: Set<string>): THREE.Mesh {
  const W = t.wide + 16 + DIRT.fade * 2, H = t.deep + 16 + DIRT.fade * 2, x0 = t.x - W / 2, z0 = t.z - H / 2, P = DIRT.px;
  const c = document.createElement('canvas'); c.width = Math.round(W * P); c.height = Math.round(H * P);
  const g = c.getContext('2d')!;
  g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
  g.filter = `blur(${0.35 * P}px)`; g.strokeStyle = g.fillStyle = '#fff'; g.lineCap = 'round';
  let s = (Math.round(t.x * 31 + t.z * 17) >>> 0) % 2147483646 + 1; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const at = (v: Vec) => [(v.x - x0) * P, (v.z - z0) * P] as const;
  const dab = (v: Vec, rad: number) => { const [x, y] = at(v); g.beginPath(); g.arc(x, y, rad * P, 0, Math.PI * 2); g.fill(); };
  // (Each path a line, then dabs scattered along its edges so they wander a little, and the odd bite of grass back.)
  const path = (a: Vec, b: Vec, w: number) => {
    g.lineWidth = w * P; g.beginPath(); g.moveTo(...at(a)); g.lineTo(...at(b)); g.stroke();
    const len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(len / 0.7), nx = -(b.z - a.z) / (len || 1), nz = (b.x - a.x) / (len || 1);
    for (let k = 0; k <= n; k++) {
      const t = k / n, side = r() < 0.5 ? -1 : 1, off = w / 2 * (0.6 + r() * 0.4) * side;
      dab({ x: a.x + (b.x - a.x) * t + nx * off, z: a.z + (b.z - a.z) * t + nz * off }, w * (0.12 + r() * 0.22));
    }
  };
  const out = t.gates.map(gt => ({ x: gt.at.x + SIDE_OUT[gt.side].x * 7, z: gt.at.z + SIDE_OUT[gt.side].z * 7 }));
  t.gates.forEach((gt, k) => path(out[k], gt.at, DIRT.street));
  for (const [a, b] of t.streets) path(a, b, DIRT.street);
  for (const [a, b] of t.lanes) path(a, b, DIRT.lane);
  // (The zone's roads leaving the gates in the same dirt, thinning into the zone's own road paint over DIRT.fade m: so the
  // dirt doesn't stop at the end of the gate's path (Steve, 2026-12-19: "After the flags it looks like it stops suddenly").)
  if (zoneRoads) for (const k of zoneRoads) {
    const [cx, cz] = k.split(',').map(Number), m = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
    const d = Math.max(Math.abs(m.x - t.x) - t.wide / 2, Math.abs(m.z - t.z) - t.deep / 2);
    if (d < 0 || d > DIRT.fade + 4) continue;
    g.globalAlpha = Math.max(0, Math.min(1, 1 - (d - 6) / DIRT.fade)); dab(m, CELL * 0.6);
  }
  g.globalAlpha = 1;
  dab(t, DIRT.square);
  for (let k = 0; k < 10; k++) { const a = r() * 6.28; dab({ x: t.x + Math.cos(a) * DIRT.square * 0.9, z: t.z + Math.sin(a) * DIRT.square * 0.9 }, 0.8 + r() * 1.2); }
  g.fillStyle = '#000';
  for (let k = 0; k < 40; k++) { const a = r() * 6.28; dab({ x: t.x + Math.cos(a) * DIRT.square * 1.05, z: t.z + Math.sin(a) * DIRT.square * 1.05 }, 0.2 + r() * 0.3); }
  const mask = new THREE.CanvasTexture(c);
  const earth = soilTile().clone(); earth.repeat.set(W / 3, H / 3); earth.needsUpdate = true;
  // (The soil tile is brown; tinted toward the zone's own road colour, so the desert's paths are sand and the
  // snowfields' slush.)
  const avg = new THREE.Color('#7a6044'), road = new THREE.Color(ROAD[kind] ?? '#8a7450');
  const tint = new THREE.Color(Math.min(1.6, road.r / avg.r), Math.min(1.6, road.g / avg.g), Math.min(1.6, road.b / avg.b));
  const geo = new THREE.PlaneGeometry(W, H, Math.round(W / 2), Math.round(H / 2));
  geo.rotateX(-Math.PI / 2); geo.translate(t.x, 0, t.z);
  const gp = geo.getAttribute('position');
  for (let k = 0; k < gp.count; k++) gp.setY(k, groundAt(gp.getX(k), gp.getZ(k)) + 0.05);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: earth, color: tint, alphaMap: mask, transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2 }));
  mesh.receiveShadow = true; mesh.renderOrder = 1;
  return mesh;
}

/** Each zone's roads: its ground trodden paler, or darker where it's soft. */
const ROAD: Record<string, string> = { forest: '#8a7450', cave: '#8a735a', swamp: '#6e6040', desert: '#dfbe84', snow: '#b8c0c8', peaks: '#655650', haunted: '#6e5e46', plains: '#a89462', jungle: '#6e6440', cove: '#ecdcac', canyons: '#d2a26c', moonwood: '#4f6a5e', crater: '#8a7448', hinterlands: '#8e8260', barrens: '#c4a676' };

interface Chunk { group: THREE.Group; ready: boolean }

export class WorldView {
  readonly group = new THREE.Group();
  private chunks = new Map<string, Chunk>();
  private last = '';
  /** The small things underfoot (cover.ts), drawn near him only. */
  readonly cover: CoverView;
  /** The seam to the zone next door (Steve 2026-12-17: walking between zones "needs to be seamless"): past the line
   *  through a pass's mouth `at`, facing out `n`, the other zone is drawn, so nothing of this one is, but for the
   *  mountains along the edge if this zone's the one that keeps them (`owner`: the zone whose pass faces north or
   *  west). The same rule whichever zone you're in, so crossing over changes nothing on screen. */
  private seam: { at: Vec; n: Vec; owner: boolean } | null = null;
  /** Where this zone's ground is drawn from (the zone next door's is moved over to meet yours at the seam). */
  private off = { x: 0, z: 0 };
  /** Its own ground cut off at the seam (a clipping plane, in the world's space; far off when there's none). */
  private readonly clip = new THREE.Plane(new THREE.Vector3(0, 1, 0), 1e6);
  /** The seam for the ground's blend (where, in the world's space, and which way: x, z, n.x, n.z) and how it's
   *  drawn: 0 no seam, 1 yours (on past it, under the blend), 2 the zone next door (faded out over yours). */
  private readonly fade = { at: { value: new THREE.Vector4() }, mode: { value: 0 } };
  private nb = false;
  private readonly grounds: THREE.Mesh[] = [];

  constructor(scene: THREE.Scene, private seed: number) {
    scene.add(this.group);
    this.cover = new CoverView(seed);
    this.group.add(this.cover.group);
    const mat = new THREE.MeshStandardMaterial({ map: groundTexture(seed), roughness: 1 });
    paintGround(mat); // (painted grass and soil up close: ground.ts)
    // The ground, rolling (terrain.ts): a 2 m grid lifted here, with its normals, so the hills catch the light (its own
    // shader isn't lifted again: it doesn't hand on to the terrain's).
    const geo = new THREE.PlaneGeometry(GROUND.w, GROUND.h, Math.round(GROUND.w / 2), Math.round(GROUND.h / 2));
    geo.rotateX(-Math.PI / 2);
    const gp = geo.getAttribute('position');
    for (let k = 0; k < gp.count; k++) gp.setY(k, groundAt(gp.getX(k), gp.getZ(k)));
    geo.computeVertexNormals();
    const ground = new THREE.Mesh(geo, mat); // (east and west of it are the areas, with floors of their own)
    ground.receiveShadow = true;
    // (Drawn with the see-through things, first, so the zone next door's can be laid over it faded: `blend`.)
    mat.transparent = true;
    this.ground(ground, -3, -1, new THREE.Vector2(1e6, 1e6));
    this.group.add(ground);
    // The city's streets, its square and the paths to its doors paved with cobbles (a sheet over the ground there,
    // the stones repeating, a soft-edged mask saying where).
    const tz = zone(seed);
    if (tz.kind === 'town' && tz.town) this.group.add(cobbleSheet(tz.town));
    // (A settlement's streets, square and door paths: dirt.)
    else if (tz.town) this.group.add(dirtSheet(tz.town, tz.kind, tz.dungeons[0]?.road));
    // Underground floors: rough dark stone in the cave, cold grey flagstones under the crypt's tiles; black rock
    // elsewhere, with soft edges.
    for (const dg of zone(seed).dungeons) {
      // Each area's floor covers its box (and on past it, away from the forest and the other area on that side).
      const b = dg.box, X0 = b.cx0, X1 = b.cx1;
      const Z0 = b.cz0, Z1 = b.cz1;
      // The open ground drawn a few pixels to the cell, then scaled up smoothly for soft edges (a canvas blur filter
      // per cell took seconds on a phone), with a scatter of specks for grain.
      const W = X1 - X0 + 1, H = Z1 - Z0 + 1, PX = Math.max(4, Math.min(16, Math.floor(1120 / Math.max(W, H)))), LO = dg.chunks ? 8 : 4; // (a zone's floor: about 1100 pixels across; a chunked zone's finer, its roads and rock drawn round)
      const small = document.createElement('canvas'); small.width = W * LO; small.height = H * LO;
      const s = small.getContext('2d')!;
      // (Each area's rock, then its open ground: the swamp brown mud, the peaks dark ash, the haunted woods dead leaf
      // litter, the plains bright grass, the jungle a mossy floor.)
      const FLOOR: Record<string, [string, string]> = { forest: ['#0e200c', '#25481a'], cave: ['#1e1610', '#6e5a46'], swamp: ['#141c10', '#4c4630'], desert: ['#7a5630', '#c49a5c'], snow: ['#8c98a6', '#e2e8f0'],
        crypt: ['#141a16', '#4a5846'], peaks: ['#1a1210', '#4a3e3a'], haunted: ['#1c1a20', '#4e4436'], plains: ['#4a5e2c', '#7e9a48'], jungle: ['#16240f', '#46562c'], cove: ['#a8905c', '#dcc896'], canyons: ['#7a3a22', '#b07a48'], moonwood: ['#1e2a2c', '#3a5a52'], crater: ['#2a2016', '#6a6a34'], plague: ['#26231c', '#5a5440'], hinterlands: ['#2e3a26', '#56763a'], barrens: ['#6a4a2a', '#9c8a50'], felwood: ['#141a10', '#3a4424'] };
      s.fillStyle = FLOOR[dg.kind][0]; s.fillRect(0, 0, small.width, small.height);
      // (The zone's second country, `Cave.alt`, in its own colours: the plains' highlands a darker moorland green, the
      // canyons' Desolace grey dust.)
      const ALT_FLOOR: Record<string, [string, string]> = { plains: ['#34442a', '#5e7438'], canyons: ['#3e3c3a', '#858076'] }, alt = dg.alt && ALT_FLOOR[dg.kind];
      if (alt) { s.fillStyle = alt[0]; for (const k of dg.alt!) { if (dg.open.has(k)) continue; const [cx, cz] = k.split(',').map(Number); s.fillRect((cx - X0) * LO, (cz - Z0) * LO, LO, LO); } }
      // (A blob round a cell, so a chunked zone's ground has no square corners.)
      const dot = (k: string, r: number) => { const [cx, cz] = k.split(',').map(Number); s.beginPath(); s.arc((cx - X0 + 0.5) * LO, (cz - Z0 + 0.5) * LO, LO * r, 0, Math.PI * 2); s.fill(); };
      if (dg.chunks) {
        // (Open ground everywhere first, then the rock's floor as blobs under its heaps: the rocks give the shape.)
        for (const k of dg.open) { s.fillStyle = alt && dg.alt!.has(k) ? alt[1] : FLOOR[dg.kind][1]; dot(k, 1.1); }
        for (const k of dg.open) { s.fillStyle = alt && dg.alt!.has(k) ? alt[1] : FLOOR[dg.kind][1]; const [cx, cz] = k.split(',').map(Number); s.fillRect((cx - X0) * LO, (cz - Z0) * LO, LO, LO); }
        // (The Barrens' red dirt: broad patches of rust-orange earth through the khaki grass, as WoW's.)
        if (dg.kind === 'barrens') {
          const h = (i: number, j: number) => { const v = Math.sin(i * 127.1 + j * 311.7 + seed * 0.013) * 43758.5453; return v - Math.floor(v); };
          const noise = (cx: number, cz: number) => { const G = 6, i = Math.floor(cx / G), j = Math.floor(cz / G), fx = cx / G - i, fz = cz / G - j, sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
            const a0 = h(i, j), b0 = h(i + 1, j), c0 = h(i, j + 1), d0 = h(i + 1, j + 1); return a0 + (b0 - a0) * sx + (c0 - a0) * sz + (a0 - b0 - c0 + d0) * sx * sz; };
          for (const k of dg.open) { const [cx, cz] = k.split(',').map(Number), n = noise(cx, cz) + (h(cx, cz) - 0.5) * 0.12; if (n > 0.6) { s.fillStyle = n > 0.7 ? '#a8603a' : '#a07444'; dot(k, 0.9); } }
        }
        // (Roads: the zone's ground trodden paler, or darker where it's soft.)
        const ALT_ROAD: Record<string, string> = { plains: '#7e7c5a', canyons: '#a8a294' };
        for (const k of dg.road ?? []) { s.fillStyle = alt && dg.alt!.has(k) ? ALT_ROAD[dg.kind] : ROAD[dg.kind] ?? '#a08a66'; dot(k, 0.85); }
        for (const k of dg.chasm ?? []) { s.fillStyle = '#2e140c'; const [cx, cz] = k.split(',').map(Number); s.fillRect((cx - X0) * LO, (cz - Z0) * LO, LO, LO); }
      } else for (const k of dg.open) { s.fillStyle = dg.farm?.cells.has(k) ? '#8e8a52' : alt && dg.alt!.has(k) ? alt[1] : FLOOR[dg.kind][1]; const [cx, cz] = k.split(',').map(Number); s.fillRect((cx - X0) * LO, (cz - Z0) * LO, LO, LO); }
      const c = document.createElement('canvas'); c.width = W * PX; c.height = H * PX;
      const g = c.getContext('2d')!;
      g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(small, 0, 0, c.width, c.height);
      let s2 = 5; const rr = () => { s2 = (s2 * 16807) % 2147483647; return s2 / 2147483647; };
      for (let k = 0, n = Math.round(2200 * W * H / 1024); k < n; k++) { g.fillStyle = rr() < 0.5 ? '#00000022' : '#ffffff10'; g.fillRect(rr() * c.width, rr() * c.height, 1 + rr() * 3, 1 + rr() * 3); }
      // Where it meets the forest, it fades into the forest's ground over three cells (12 m) instead of a hard edge.
      const z = zone(seed), FADE = 3 * PX;
      const chunkAt = (x: number, zz: number) => z.chunks[Math.floor((x + WORLD.hw) / CHUNKS.size)]?.[Math.floor((zz + WORLD.hh) / CHUNKS.size)];
      const forestBy = (pts: [number, number][]) => pts.some(([x, zz]) => chunkAt(x, zz) === 'forest');
      const x0m = X0 * CELL, x1m = (X1 + 1) * CELL, z0m = Z0 * CELL, z1m = (Z1 + 1) * CELL, q1 = (x0m * 3 + x1m) / 4, q3 = (x0m + x1m * 3) / 4, r1 = (z0m * 3 + z1m) / 4, r3 = (z0m + z1m * 3) / 4;
      const sides: [boolean, number, number, number, number][] = [
        [forestBy([[x0m - 1, r1], [x0m - 1, r3]]), 0, 0, FADE, 0], [forestBy([[x1m + 1, r1], [x1m + 1, r3]]), c.width, 0, c.width - FADE, 0],
        [forestBy([[q1, z0m - 1], [q3, z0m - 1]]), 0, 0, 0, FADE], [forestBy([[q1, z1m + 1], [q3, z1m + 1]]), 0, c.height, 0, c.height - FADE],
      ];
      g.globalCompositeOperation = 'destination-in';
      for (const [on, ax, ay, bx, by] of sides) {
        if (!on) continue;
        const grad = g.createLinearGradient(ax, ay, bx, by); grad.addColorStop(0, 'rgba(0,0,0,0)'); grad.addColorStop(1, 'rgba(0,0,0,1)');
        g.fillStyle = grad; g.fillRect(0, 0, c.width, c.height);
      }
      g.globalCompositeOperation = 'source-over';
      const tex = baked(c); tex.colorSpace = THREE.SRGBColorSpace;
      // (Flat, or with a chunked zone's chasms cut into it: a 2 m grid, its heights baked in as the ground's are.)
      // (It reaches BLEND m past the box on every side, its edge's colours carried on, for the seam's blend; past the
      // box it's only drawn over a seam: `seamFade`.)
      const Wm = W * CELL, Hm = H * CELL;
      const fgeo = new THREE.PlaneGeometry(Wm + BLEND * 2, Hm + BLEND * 2, W * 2 + BLEND, H * 2 + BLEND); // (2 m squares: the hills and chasms baked into it, terrain.ts)
      fgeo.rotateX(-Math.PI / 2);
      { const fp = fgeo.getAttribute('position'), uv = fgeo.getAttribute('uv'), ox = (X0 + W / 2) * CELL, oz = (Z0 + H / 2) * CELL;
        for (let k = 0; k < fp.count; k++) { fp.setY(k, groundAt(fp.getX(k) + ox, fp.getZ(k) + oz)); uv.setXY(k, 0.5 + fp.getX(k) / Wm, 0.5 - fp.getZ(k) / Hm); }
        fgeo.computeVertexNormals(); }
      const floor = new THREE.Mesh(fgeo, new THREE.MeshStandardMaterial({ map: tex, roughness: 1, transparent: true, alphaTest: 0.004 }));
      grainFloor(floor.material as THREE.MeshStandardMaterial, dg.kind, FLOOR[dg.kind][1], dg.chunks ? ROAD[dg.kind] : undefined);
      floor.position.set((X0 + W / 2) * CELL, 0.02, (Z0 + H / 2) * CELL); // (over the forest's ground; the crypt's tiles are lifted over it) // (under the crypt's tiles, so they don't flicker against it)
      this.ground(floor, -2, -1.5, new THREE.Vector2(Wm / 2, Hm / 2));
      floor.receiveShadow = true;
      this.group.add(floor);
    }
    for (const o of this.group.children) { const m = o as THREE.Mesh; if (m.isMesh) for (const x of Array.isArray(m.material) ? m.material : [m.material]) x.clippingPlanes = [this.clip]; }
    this.cover.keep = (x, z) => !this.beyond(x, z, 0);
  }

  /** How far past the seam a point is (m; ≤ 0 on this side, and always with no seam). */
  private beyond(x: number, z: number, pad: number) {
    const s = this.seam;
    return s ? (x - s.at.x) * s.n.x + (z - s.at.z) * s.n.z + pad > 0 : false;
  }
  /** Whether a piece of scenery is drawn, with the seam where it is. */
  private keep(p: Prop) {
    const s = this.seam;
    if (!s) return true;
    const d = (p.x - s.at.x) * s.n.x + (p.z - s.at.z) * s.n.z;
    return d <= 0 || (s.owner && d < 16 && (p.kind.endsWith('mountain') || (p.r === 5 && p.scale >= 6))); // (the edge's mountains, kept by one side)
  }
  /** Set (or clear) the seam: the scenery near it built again by the new rule as you come near. */
  setSeam(seam: { at: Vec; n: Vec; owner: boolean } | null) {
    const a = this.seam, same = a && seam ? a.at.x === seam.at.x && a.at.z === seam.at.z && a.owner === seam.owner : a === seam;
    if (same) return;
    const near = (x: number, z: number) => [a, seam].some(s => s && (x - s.at.x) * s.n.x + (z - s.at.z) * s.n.z > -CHUNK * 0.75 - 18);
    this.seam = seam;
    for (const [k, c] of this.chunks) {
      const [cx, cz] = k.split(':').map(Number);
      if (!near((cx + 0.5) * CHUNK, (cz + 0.5) * CHUNK)) continue;
      this.group.remove(c.group); c.group.traverse(o => { if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose(); }); this.chunks.delete(k);
    }
    this.cover.drop(near);
    this.last = '';
    this.place(this.off);
  }
  /** Draw this zone's ground moved by `off` (the zone next door's, to meet yours at the seam; 0 for your own). */
  place(off: { x: number; z: number }) {
    this.off = { ...off }; this.group.position.set(off.x, 0, off.z);
    const s = this.seam;
    // (Cut where d > 0: the plane's normal is −n, through the seam moved by off.)
    // (Its ground goes on BLEND m further, under the blend: `blend`.)
    if (s) this.clip.set(new THREE.Vector3(-s.n.x, 0, -s.n.z), (s.at.x + off.x) * s.n.x + (s.at.z + off.z) * s.n.z + BLEND);
    else this.clip.set(new THREE.Vector3(0, 1, 0), 1e6);
    if (s) this.fade.at.value.set(s.at.x + off.x, s.at.z + off.z, s.n.x, s.n.z);
    this.mode();
  }
  /** Whether this is the zone next door, its ground laid over yours and faded out across the seam (Steve 2026-12-18:
   *  "make the color change between the zones be a gradient between the 2"). Fading from 1 BLEND m inside its own
   *  side to 0 BLEND m inside yours, it's the same blend from either side, so when the two swap round as you cross
   *  nothing changes on screen. */
  blend(nb: boolean) { this.nb = nb; this.mode(); }
  private mode() {
    const m = this.seam ? this.nb ? 2 : 1 : 0, on = m === 2;
    this.fade.mode.value = m;
    // (Over yours: drawn after it, and the floor before its own ground, so where it has a floor its ground under
    // it is hidden rather than blended in twice.)
    for (const g of this.grounds) {
      g.renderOrder = on ? g.userData.nbOrder : g.userData.order; g.position.y = g.userData.y + (on ? 0.03 : 0);
      const mat = g.material as THREE.Material; mat.polygonOffset = on; mat.polygonOffsetFactor = -1; mat.polygonOffsetUnits = -2;
    }
  }
  /** A piece of this zone's ground (`half`: its box's half sizes, past which it's only drawn over a seam). */
  private ground(m: THREE.Mesh, order: number, nbOrder: number, half: THREE.Vector2) {
    m.renderOrder = order; m.userData = { order, nbOrder, y: m.position.y };
    seamFade(m.material as THREE.Material, this.fade, half);
    this.grounds.push(m);
  }

  /** Done with (another zone's come in): its small things, its chunks' instances and its own ground's meshes freed. */
  dispose() {
    this.cover.dispose();
    this.group.traverse(o => {
      const m = o as THREE.Mesh;
      if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose();
      else if (m.isMesh && m.parent === this.group) { m.geometry.dispose(); for (const x of Array.isArray(m.material) ? m.material : [m.material]) { (x as THREE.MeshStandardMaterial).map?.dispose(); x.dispose(); } }
    });
    this.chunks.clear();
  }

  /** Rebuild what's in range next frame (after the view distance changes). */
  refresh() { this.last = ''; }

  /** Call every frame with the warrior's position: builds chunks coming into range and drops ones left behind. */
  update(x: number, z: number) {
    this.cover.update(x, z, performance.now());
    const key = `${Math.floor(x / CHUNK)}:${Math.floor(z / CHUNK)}`;
    if (key === this.last) return;
    this.last = key;
    const r = Math.ceil(LOAD() / CHUNK) + 1;
    const cx0 = Math.floor(x / CHUNK), cz0 = Math.floor(z / CHUNK);
    for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
      const cx = cx0 + i, cz = cz0 + j, k = `${cx}:${cz}`;
      if (this.chunks.has(k)) continue;
      if (Math.hypot((cx + 0.5) * CHUNK - x, (cz + 0.5) * CHUNK - z) > LOAD()) continue;
      this.build(cx, cz, k);
    }
    for (const [k, c] of this.chunks) {
      const [cx, cz] = k.split(':').map(Number);
      if (Math.hypot((cx + 0.5) * CHUNK - x, (cz + 0.5) * CHUNK - z) > UNLOAD()) {
        this.group.remove(c.group);
        c.group.traverse(o => { if ((o as THREE.InstancedMesh).isInstancedMesh) (o as THREE.InstancedMesh).dispose(); });
        this.chunks.delete(k);
      }
    }
  }

  /** Build the chunks round a point and resolve once those within `near` m are ready (or after a few seconds anyway). */
  whenReady(x: number, z: number, near = 34): Promise<void> {
    this.last = ''; this.update(x, z); this.cover.fill(x, z);
    const mine = [...this.chunks.entries()].filter(([k]) => { const [cx, cz] = k.split(':').map(Number); return Math.hypot((cx + 0.5) * CHUNK - x, (cz + 0.5) * CHUNK - z) < near; }).map(([, c]) => c);
    return new Promise(res => {
      const t0 = performance.now();
      const check = () => (mine.every(c => c.ready) || performance.now() - t0 > 6000 ? res() : setTimeout(check, 40));
      check();
    });
  }

  /** How many chunks are loaded and built (for checks). */
  get loaded() { return [...this.chunks.values()].filter(c => c.ready).length; }

  private build(cx: number, cz: number, key: string) {
    const chunk: Chunk = { group: new THREE.Group(), ready: false };
    this.chunks.set(key, chunk);
    const per = CHUNK / CELL, list: Prop[] = [];
    for (let i = 0; i < per; i++) for (let j = 0; j < per; j++) for (const p of cellProps(this.seed, cx * per + i, cz * per + j)) if (this.keep(p)) list.push(p);
    const kinds = [...new Set(list.map(p => p.kind))].filter(k => !k.startsWith('_')); // (`_`: invisible, the town walls' collision)
    void Promise.all(kinds.map(k => loadProp(k).then(g => [k, g] as const))).then(loaded => {
      if (this.chunks.get(key) !== chunk) return; // dropped while loading
      const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
      for (const [kind, g] of loaded) {
        const mine = list.filter(p => p.kind === kind);
        for (const part of parts(kind, g)) {
          const inst = new THREE.InstancedMesh(part.geometry, part.material, mine.length);
          inst.name = kind;
          mine.forEach((p, n) => {
            q.setFromAxisAngle(up, p.rot);
            m.compose(new THREE.Vector3(p.x, LIFT[kind] ?? 0, p.z), q, new THREE.Vector3(p.scale, p.scale * (p.sy ?? 1), p.scale)).multiply(part.matrix);
            inst.setMatrixAt(n, m);
          });
          inst.computeBoundingSphere();
          // Only things taller than the knight's waist cast shadows (grass, bones, pebbles and tiles don't: the shadow
          // pass draws everything again, so small casters cost a lot for nothing you'd notice). Flat things receive them.
          if (!part.geometry.boundingBox) part.geometry.computeBoundingBox();
          const tall = (part.geometry.boundingBox!.max.y - part.geometry.boundingBox!.min.y) * new THREE.Vector3().setFromMatrixScale(part.matrix).y * Math.max(...mine.map(p => p.scale * (p.sy ?? 1)));
          inst.castShadow = tall > SHADOW_HEIGHT && !kind.startsWith('f_grass') && kind !== 'floor_tile';
          inst.receiveShadow = kind === 'floor_tile' || kind.startsWith('rubble');
          chunk.group.add(inst);
        }
      }
      chunk.ready = true;
      this.group.add(chunk.group);
    });
  }
}
