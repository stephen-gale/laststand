// What the warrior's wearing, on him: each armour piece in its class's colours (the knight's own palette with the
// metal and cloth recoloured: public/models/armour_N.webp, made by scripts/make-armour.py), plate pieces as their
// class's own set over that (a helm, pauldrons, chest, gloves, leggings and boots per class, built by
// scripts/blender/plate.py into his model as plate<N>_<slot>; the Archer's leather likewise, leather.py), and the weapons of the
// style he's fighting in (a model per class and weapon type, tinted to the class's metal). Empty armour slots show
// him unarmoured: bare-headed, a brown cloth shirt (no cape), brown cloth trousers, bare hands and sandals; empty
// hands show the knight's own sword and round shield.
import { figureHeights, keepPaint, paintFigure } from './paint';
import { asset } from './asset';
import * as THREE from 'three';
import { ARMOUR_SLOTS, EPIC_SETS, armourType, bracketOf, type ClassId, type GearSlot, type Item, type Style, type WeaponType } from '../engine/loot';
import type { Figure } from './models';
import { propGroup } from './world';
import { tessellateScene } from './tessellate';

// ── Armour ───────────────────────────────────────────────────────────────────────────────────────────────────────
/** The knight's parts by slot: the helmet, the body (and cape, in the chest's cloth), and the arms and legs split in
 *  two at the elbow and the knee (shoulders and gloves, leggings and boots). */
const PART: Record<string, GearSlot | ['shoulders' | 'legs', 'hands' | 'feet', number]> = {
  Knight_Helmet: 'head', Knight_Body: 'chest', Knight_Cape: 'chest',
  // (split by how far along the arm or down the leg a triangle is: the arm's first 62% from the shoulder; the leg's top 55%)
  Knight_ArmLeft: ['shoulders', 'hands', 0.62], Knight_ArmRight: ['shoulders', 'hands', 0.62],
  Knight_LegLeft: ['legs', 'feet', 0.45], Knight_LegRight: ['legs', 'feet', 0.45],
  // The Archer (the Rogue): her hood is the helm (a head of its own, shown in place of her bare head).
  Rogue_Head_Hooded: 'head', Rogue_Body: 'chest', Rogue_Cape: 'chest',
  Rogue_ArmLeft: ['shoulders', 'hands', 0.62], Rogue_ArmRight: ['shoulders', 'hands', 0.62],
  Rogue_LegLeft: ['legs', 'feet', 0.45], Rogue_LegRight: ['legs', 'feet', 0.45],
  // The Mage: her hat is the helm, her robe the chest (and her cape, in its trim).
  Mage_Hat: 'head', Mage_Body: 'chest', Mage_Cape: 'chest',
  Mage_ArmLeft: ['shoulders', 'hands', 0.62], Mage_ArmRight: ['shoulders', 'hands', 0.62],
  Mage_LegLeft: ['legs', 'feet', 0.45], Mage_LegRight: ['legs', 'feet', 0.45],
};
const textures: Partial<Record<'armour' | 'leather' | 'cloth', THREE.Texture[]>> = {};
/** Plate's six classes (on the Knight: armour_N, scripts/make-armour.py), leather's (on the Rogue: leather_N,
 *  scripts/make-leather.py) or cloth's (on the Mage: cloth_N, scripts/make-cloth.py). */
function armourTextures(kind: 'armour' | 'leather' | 'cloth' = 'armour'): THREE.Texture[] {
  if (textures[kind]) return textures[kind];
  const loader = new THREE.TextureLoader();
  return (textures[kind] = Array.from({ length: 6 }, (_, i) => {
    const t = loader.load(asset(`models/${kind}_${i}.webp`));
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; // (as glTF textures are)
    return t;
  }));
}

/** Split a part's triangles into two groups, the first (shoulder or thigh) then the second (glove or boot), once per
 *  geometry (clones share it). */
function splitGeometry(g: THREE.BufferGeometry, along: 'x' | 'y', cut: number) {
  if (g.userData.split) return;
  const pos = g.getAttribute('position'), idx = g.getIndex();
  if (!idx) return;
  g.computeBoundingBox();
  const bb = g.boundingBox!, a = along === 'x' ? 0 : 1;
  const lo = a ? bb.min.y : Math.min(Math.abs(bb.min.x), Math.abs(bb.max.x)), hi = a ? bb.max.y : Math.max(Math.abs(bb.min.x), Math.abs(bb.max.x));
  const first: number[] = [], second: number[] = [];
  for (let i = 0; i < idx.count; i += 3) {
    let c = 0;
    for (let k = 0; k < 3; k++) { const v = idx.getX(i + k); c += a ? pos.getY(v) : Math.abs(pos.getX(v)); }
    const t = (c / 3 - lo) / (hi - lo || 1);
    // arms: near the shoulder first; legs: near the hip (high up) first
    ((a ? 1 - t : t) < cut ? first : second).push(idx.getX(i), idx.getX(i + 1), idx.getX(i + 2));
  }
  const arr = idx.array.constructor as new (n: number) => Uint16Array | Uint32Array, out = new arr(idx.count);
  out.set(first, 0); out.set(second, first.length);
  g.setIndex(new THREE.BufferAttribute(out, 1));
  g.clearGroups(); g.addGroup(0, first.length, 0); g.addGroup(first.length, second.length, 1);
  g.userData.split = true;
}

/** His hair is black, not the model's blond: the head's own material gets a copy of its texture with the hair's
 *  triangles (those on the atlas's blond hair swatch) painted near-black. Done once per head; only shows with no helm. */
const hairTex = new Map<THREE.Texture, THREE.Texture>();
function blackHair(head: THREE.Mesh | undefined) {
  if (!head?.isMesh || head.userData.blackHair) return;
  const mat = head.material as THREE.MeshStandardMaterial, src = mat.map, img = src?.image as (CanvasImageSource & { width: number; height: number }) | undefined;
  if (!src || !img?.width) return; // (not loaded yet: tried again next time he's dressed)
  head.userData.blackHair = true;
  let tex = hairTex.get(src);
  if (!tex) {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d')!; g.drawImage(img, 0, 0);
    const uv = head.geometry.getAttribute('uv'), idx = head.geometry.getIndex();
    const tri = (k: number) => (idx ? idx.getX(k) : k);
    const at = (i: number) => [uv.getX(i) * c.width, (src.flipY ? 1 - uv.getY(i) : uv.getY(i)) * c.height];
    g.fillStyle = '#17120f';
    const n = idx ? idx.count : uv.count;
    for (let k = 0; k < n; k += 3) {
      const p = [at(tri(k)), at(tri(k + 1)), at(tri(k + 2))], cx = (p[0][0] + p[1][0] + p[2][0]) / 3, cy = (p[0][1] + p[1][1] + p[2][1]) / 3;
      if (cx >= c.width / 8 && cx < c.width / 4 && cy < c.height / 8) { // (the atlas's hair swatch: second along the top row; the skin is the first)
        g.beginPath(); g.moveTo(p[0][0], p[0][1]); g.lineTo(p[1][0], p[1][1]); g.lineTo(p[2][0], p[2][1]); g.closePath(); g.fill();
        g.fillRect(cx - 1, cy - 1, 2, 2);
      }
    }
    tex = new THREE.CanvasTexture(c); tex.flipY = src.flipY; tex.colorSpace = src.colorSpace; tex.magFilter = src.magFilter; tex.minFilter = src.minFilter;
    hairTex.set(src, tex);
  }
  const m = mat.clone(); m.map = tex; keepPaint(m); head.material = m;
}

/** Unarmoured, slot by slot: a brown cloth shirt (its sleeves on the upper arms), brown trousers, bare hands,
 *  leather sandals. (The helmet is simply hidden.) */
const BARE: Partial<Record<GearSlot, number>> = { chest: 0x7a5232, shoulders: 0x7a5232, legs: 0x5a3e26, hands: 0xd9a983, feet: 0x8a6440, head: 0xffffff };

/** A race's model carries its skin's colour (and its race) on its rig (glTF extras, scripts/blender/race.py): bare
 *  hands in that colour; Human's carry none. */
function raceSkin(f: Figure): { race?: string; skin?: number } {
  if (!f.body.userData.raceSkin) {
    let found: { race?: string; skin?: number } = {};
    f.body.traverse(o => { const u = o.userData as { race?: string; skin?: string }; if (u.race && !found.race) found = { race: u.race, skin: u.skin ? parseInt(u.skin.slice(1), 16) : undefined }; });
    f.body.userData.raceSkin = found;
  }
  return f.body.userData.raceSkin as { race?: string; skin?: number };
}
const bare = (f: Figure, slot: GearSlot) => (slot === 'hands' ? raceSkin(f).skin : undefined) ?? BARE[slot] ?? 0xffffff;

interface Dressing { mats: Partial<Record<GearSlot, THREE.MeshStandardMaterial>>; own: THREE.Texture | null }
/** Give each slot its own material on the knight (once per figure). */
function prepare(f: Figure): Dressing {
  if (f.body.userData.dressing) return f.body.userData.dressing as Dressing;
  const d: Dressing = { mats: {}, own: null };
  const mat = (slot: GearSlot, from: THREE.MeshStandardMaterial) => {
    if (!d.mats[slot]) { const m = from.clone(); keepPaint(m); m.userData.metal = m.metalness; m.userData.rough = m.roughness; d.mats[slot] = m; f.materials.push(m); d.own ??= from.map; }
    return d.mats[slot]!;
  };
  f.body.traverse(o => {
    const m = o as THREE.SkinnedMesh, part = PART[o.name];
    if (!m.isMesh || !part) return;
    const base = (Array.isArray(m.material) ? m.material[0] : m.material) as THREE.MeshStandardMaterial;
    if (typeof part === 'string') { m.material = mat(part, base); return; }
    splitGeometry(m.geometry, part[0] === 'shoulders' ? 'x' : 'y', part[2]);
    m.material = [mat(part[0], base), mat(part[1], base)];
  });
  f.body.userData.dressing = d;
  return d;
}

// ── Weapons ──────────────────────────────────────────────────────────────────────────────────────────────────────
/** Each class's metal, to tint its weapons and shields (a multiply on the model's colours: light for steel, warm for
 *  Recruit's, blued for Knight's, dark for Reinforced, gold for Champion's). */
const METAL = [0xcab8a2, 0xc4c8cc, 0xffffff, 0xd2deff, 0x80848e, 0xffe2a0];
/** The models for each class (Recruit's … Champion's) of each kind of weapon, and their scales (two-handed versions of
 *  one-handed models are drawn bigger): from KayKit's packs (`aw_`: Adventurers 1.0 and 2.0, `fw_`, `sk_`) and Quaternius's Medieval Weapons
 *  (`qw_`). Where a class has more than one, each item is one of them (by its id), so a tier's finds don't all look alike. */
type Look = [string, number];
type Looks = Look[][];
const g = (...names: string[]): Look[] => names.map(n => [`gw_${n}`, 1]);
// Brackets 1-5 (levels 6-30): each class's iconic WoW Classic weapon of that kind, our own model (scripts/blender/weapons.py,
// docs/mechanics.md, Weapon looks); bracket 0 the packs' plain starting ones.
const ONE: Partial<Record<WeaponType, Looks>> = {
  sword: [[['aw_sword_1h', 1]], g('redmask_barb'), g('silversong'), g('sandfang'), g('warchiefs_edge'), g('moonsong')],
  axe: [[['aw_axe_1h', 1], ['qw_axe_small', 1]], g('foremans_reaver'), g('crimson_hatchet'), g('bonecleaver'), g('sunderer'), g('deepwood_axe')],
  mace: [[['fw_hammer_a', 1]], g('cooks_mallet'), g('vigil_mace'), g('troll_skullcrusher'), g('anvilbreaker'), g('lightstone_hammer')],
  spear: [[['fw_spear', 1]], g('tribal_spear'), g('crimson_halberd'), g('frostbarb_spear'), g('smiting_halberd'), g('dunebarb')],
  dagger: [[['aw_dagger', 0.9]], g('thiefs_knife'), g('scarlet_kris'), g('crystalfang'), g('emberedge'), g('cinderfang')], // (the Rogue's)
};
/** The Archer's ranged weapons, held when she shoots; the casters' staves and wands. */
const RANGED: Partial<Record<WeaponType, Looks>> = {
  bow: [[['qw_bow_wooden2', 1], ['kb_bow', 1]], g('ash_shortbow'), g('thornbough_longbow'), g('venomspit_bow'), g('bonewing_bow'), g('strikeshot_bow')],
  crossbow: [[['aw_crossbow_1h', 1]], [['aw_crossbow_1h', 1]], [['aw_crossbow_2h', 1]], [['sk_crossbow', 1]], [['aw_crossbow_2h', 1]], [['aw_crossbow_2h', 1]]],
  staff: [g('gnarled_staff'), g('gnarled_staff'), g('silverspire_staff'), g('glamour_rod'), g('scholars_charge'), g('dominion_staff')],
  wand: [g('starshard_wand'), g('starshard_wand'), g('gravestone_rod'), g('frostsnap_wand'), g('ghastgrip_wand'), g('cinderglass_wand')],
};
/** Bows' and crossbows' wood, by class. */
const WOOD = [0xc8b8a0, 0xd8b890, 0xffffff, 0xe0ecd8, 0x8a8078, 0xffe2a0];
const TWO: Partial<Record<WeaponType, Looks>> = {
  sword: [[['aw_sword_2h', 1]], g('ironbound_claymore'), g('silverwrought_champion'), g('sandlash'), g('gravelords_runeblade'), g('dawnward')],
  axe: [[['aw_axe_2h', 1]], g('corpsehewer'), g('whirling_reaper'), g('bonesplitter_greataxe'), g('headsmans_cleaver'), g('runeglass_reaper')],
  mace: [[['fw_hammer_a', 1.45]], g('foremans_maul'), g('vigil_maul'), g('troll_skullcrusher').map(([k]) => [k, 1.5] as Look), g('earthshaker_maul'), g('emberhand_maul')],
  spear: [[['fw_spear', 1]], g('tribal_spear'), g('crimson_halberd'), g('frostbarb_spear'), g('smiting_halberd'), g('dunebarb')],
};
const SHIELDS: Looks = [[['aw_shield_round', 1], ['qw_shield_round', 1], ['aw_shield_round_barbarian', 1]], g('redmask_buckler'), g('vigil_heater'), g('highguard_heater'), g('skullfire_shield'), g('drillspike_disk')];
/** The classes' epic weapons and shields, each its own model (by the first word of its name). */
const EPIC_LOOK: Record<string, string> = {
  Kingsbane: 'kingsbane', Ashfall: 'ashfall', Bulwark: 'ashen_bulwark', Dawnmaul: 'dawnmaul', Dawnforge: 'dawnforge', Aegis: 'sunward_aegis',
  Nightsting: 'nightsting', Thunderstring: 'thunderstring', Thornclaw: 'thornclaw', Moonbough: 'moonbough',
  Astralis: 'astralis', Lightbinder: 'lightbinder', Soulwick: 'soulwick', Stormroot: 'stormroot',
};
/** Weapons and shields grow with their class: modest early on, full size only at the end (Reinforced, Champion's), and
 *  a rare (blue) one of those bigger still: the super-sized look is kept for the end game's rare items. */
const GROWTH = [0.82, 0.85, 0.9, 0.95, 1, 1];
const RARE_SIZE = 1.12;
/** Shields beside his own round shield's size (a buckler): drawn bigger, as WoW's cover the forearm. */
const SHIELD_SIZE = 1.4;
/** An item's model, scale and tint. */
export function lookOf(it: Item): { key: string; scale: number; tint: number } {
  const b = bracketOf(it.level);
  const w = it.weapon ?? 'sword';
  const epic = it.rarity === 'epic' ? EPIC_LOOK[it.name.split(/[ ,]/)[0]] : undefined;
  const looks = epic ? g(epic) : (it.kind === 'shield' ? SHIELDS : it.kind === 'two' ? (TWO[w] ?? TWO.sword!) : it.kind === 'ranged' ? (RANGED[w] ?? RANGED.bow!) : (ONE[w] ?? ONE.sword!))[b];
  const [key, scale] = looks[Math.abs(it.id) % looks.length];
  const own = key.startsWith('gw_'); // (our own models come in their own colours: no class tint, and full size)
  return { key, scale: scale * (own ? 1 : GROWTH[b]) * ((it.rarity === 'blue' || it.rarity === 'epic') && b >= 4 ? RARE_SIZE : 1), tint: own ? 0xffffff : it.kind === 'ranged' ? WOOD[b] : METAL[b] };
}

/** Hang an item's model where the knight's own piece of that kind sits (`ref`: his sword, off-hand sword, two-handed
 *  sword or shield, keeping its place in the hand), replacing what was there; `own` is his own piece there, shown when
 *  the hand is otherwise empty and `useOwn` is set. The Fantasy Weapons models face the other way and sit at the hand
 *  itself, so they're turned to match (`fw`: from the hand's frame into `ref`'s). */
function hold(hand: THREE.Object3D | undefined, slotName: string, it: Item | undefined, ref: THREE.Object3D | undefined, own: THREE.Object3D | undefined, useOwn: boolean, fw: THREE.Matrix4) {
  if (!hand) return;
  const want = it ? `${it.id}:${lookOf(it).key}` : null;
  const name = `wielded-${slotName}`, old = hand.getObjectByName(name);
  if (own) own.visible = !it && useOwn;
  if ((hand.userData[name] ?? null) === want) return;
  hand.userData[name] = want;
  if (old) hand.remove(old);
  if (!it) return;
  const { key, scale, tint } = lookOf(it);
  void propGroup(key).then(g => {
    if (hand.userData[name] !== want) return; // (changed again while it loaded)
    tessellateScene(g); // (rounded out like the hero holding it: tessellate.ts)
    figureHeights(g); // (the painted grain: paint.ts)
    const holder = new THREE.Group(); holder.name = name;
    // (An Adventurers weapon already carries its own way out along the hand from the hand slot, as KayKit placed it:
    // so it takes only his piece's turn and size, not its place too, or it hangs in the air past his fist.)
    const placed = key.startsWith('aw_') && slotName !== 'shield';
    if (ref) { if (!placed) holder.position.copy(ref.position); holder.quaternion.copy(ref.quaternion); holder.scale.copy(ref.scale); }
    // (A shield sits where his round shield does, as KayKit's do: the sword's place isn't for it. Our own and Quaternius's
    // axes and halberds have the blade out along +X, KayKit's along -X: turned half round so the edge faces down as his.)
    if (slotName === 'shield') { g.applyMatrix4(new THREE.Matrix4().makeRotationZ(-Math.PI / 2)); g.scale.multiplyScalar(SHIELD_SIZE); } // (a heater's point down, not along his fist)
    else if (!key.startsWith('aw_')) {
      if (it.weapon === 'axe' || it.weapon === 'spear') g.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI));
      g.applyMatrix4(fw);
    }
    g.scale.multiplyScalar(scale);
    g.traverse(o => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.castShadow = true;
      m.material = (Array.isArray(m.material) ? m.material : [m.material]).map(x => { const c = (x as THREE.MeshStandardMaterial).clone(); c.color.multiply(new THREE.Color(tint)); paintFigure(c, true); return c; })[0];
    });
    holder.add(g);
    hand.add(holder);
  }).catch(() => { if (own && hand.userData[name] === want) own.visible = useOwn; });
}

/** Dress the knight (or the Archer) in what's worn, holding the weapons of `style`. */
export function dress(f: Figure, worn: Partial<Record<GearSlot, Item>>, style: Style, cls?: ClassId) {
  if (cls) f.body.userData.cls = cls; // (whose class sets to show: the Champion's class and the epics are each class's own)
  if (f.body.getObjectByName('Rogue_Body')) { dressArcher(f, worn, style); return; }
  if (f.body.getObjectByName('Mage_Body')) { dressMage(f, worn); return; }
  const d = prepare(f), tex = armourTextures();
  for (const [slot, m] of Object.entries(d.mats) as [GearSlot, THREE.MeshStandardMaterial][]) {
    const it = worn[slot], map = it ? tex[bracketOf(it.level)] : null;
    if (m.map !== map) { m.map = map; m.needsUpdate = true; }
    m.color.setHex(it ? 0xffffff : bare(f, slot));
    m.metalness = it ? m.userData.metal ?? m.metalness : 0; m.roughness = it ? m.userData.rough ?? m.roughness : 0.95;
  }
  // Each plate piece shows its class's own set (leather or cloth on him shows only as the colours). No helm: his head
  // shows (a set's helm takes the place of his own helmet). No chest piece, or the Recruit's padded gambeson: no cape.
  const set = setOf(worn, 'plate', classOf(f, worn));
  wearSet(f, 'plate', set);
  const helm = f.body.getObjectByName('Knight_Helmet'), cape = f.body.getObjectByName('Knight_Cape');
  if (helm) helm.visible = !!worn.head && set.head === undefined;
  if (!raceSkin(f).race) blackHair(f.body.getObjectByName('Knight_Head') as THREE.Mesh | undefined); // (a race's hair is painted its own colour)
  if (cape) cape.visible = !!worn.chest && set.chest !== 0;
  // His own pieces mark where things go (three.js loads 'handslot.r' as 'handslotr'); the off-hand and two-handed
  // swords are only markers.
  const sword = f.body.getObjectByName('1H_Sword'), shield = f.body.getObjectByName('Round_Shield');
  const offRef = f.body.getObjectByName('1H_Sword_Offhand'), twoRef = f.body.getObjectByName('2H_Sword');
  if (offRef) offRef.visible = false;
  if (twoRef) twoRef.visible = false;
  const right = sword?.parent ?? f.body.getObjectByName('handslotr'), left = shield?.parent ?? f.body.getObjectByName('handslotl');
  // A Fantasy Weapons model sat straight on the hand, turned half round, matched his own sword: so inside his sword's
  // place it's that, undone by his sword's own turn.
  const fw = sword ? new THREE.Matrix4().compose(sword.position, sword.quaternion, sword.scale).invert().multiply(new THREE.Matrix4().makeRotationY(Math.PI)) : new THREE.Matrix4().makeRotationY(Math.PI);
  hold(right, 'main', style === 'two' ? undefined : worn.main, sword, sword, style !== 'two', fw);
  hold(twoRef?.parent ?? right, 'two', style === 'two' ? worn.two : undefined, twoRef, undefined, false, fw);
  hold(left, 'shield', style === 'shield' ? worn.shield : undefined, shield, shield, style === 'shield', fw);
  hold(offRef?.parent ?? left, 'off', style === 'dual' ? worn.off : undefined, offRef, undefined, false, fw);
}

/** The sets that are one class's own, by kind of armour (scripts/blender/plate.py's list): in the last class (bracket),
 *  each class wears its own Tier 0 look (`own`), and its epic set its own Tier 1 look (`epic`). A class with none
 *  listed shows the bracket's shared set. */
export const CLASS_SETS: Record<'plate' | 'leather' | 'cloth', Partial<Record<ClassId, { own: number; epic: number }>>> = {
  plate: { knight: { own: 5, epic: 7 }, paladin: { own: 6, epic: 8 } },
  leather: { rogue: { own: 5, epic: 8 }, archer: { own: 6, epic: 9 }, druid: { own: 7, epic: 10 } },
  cloth: { mage: { own: 5, epic: 9 }, priest: { own: 6, epic: 10 }, warlock: { own: 7, epic: 11 }, shaman: { own: 8, epic: 12 } }, // (the Shaman's mail: drawn on the cloth body)
};
/** Whose class sets a figure shows: the class it was dressed as, or else the class an epic it wears belongs to. */
function classOf(f: Figure, worn: Partial<Record<GearSlot, Item>>): ClassId | undefined {
  if (f.body.userData.cls) return f.body.userData.cls as ClassId;
  for (const it of Object.values(worn)) if (it?.rarity === 'epic')
    for (const [c, set] of Object.entries(EPIC_SETS)) if (Object.values(set.pieces).some(p => p?.name === it.name)) return c as ClassId;
  return undefined;
}
/** The set each piece of `kind` worn shows: its class (bracket)'s shared set, or in the last class and for an epic,
 *  `cls`'s own (CLASS_SETS). */
export function setOf(worn: Partial<Record<GearSlot, Item>>, kind: 'plate' | 'leather' | 'cloth' = 'plate', cls?: ClassId): Partial<Record<GearSlot, number>> {
  const out: Partial<Record<GearSlot, number>> = {}, own = cls ? CLASS_SETS[kind][cls] : undefined;
  for (const slot of ARMOUR_SLOTS) {
    const it = worn[slot];
    const t = it && armourType(it);
    if (!it || (t !== kind && !(kind === 'cloth' && t === 'mail'))) continue;
    const b = bracketOf(it.level);
    const n = own && it.rarity === 'epic' ? own.epic : own && b === 5 ? own.own : b;
    if (t === 'mail' && n === b) continue; // (mail has no shared sets of its own yet: only the Shaman's Tier 0 and Tier 1 show)
    out[slot] = n;
  }
  return out;
}
/** Show the set pieces worn (<kind><N>_<slot>: every class's pieces are in the model, hidden but the ones worn; built
 *  by scripts/blender/plate.py, leather.py and cloth.py). */
function wearSet(f: Figure, kind: 'plate' | 'leather' | 'cloth', set: Partial<Record<GearSlot, number>>) {
  for (const slot of ARMOUR_SLOTS) for (let n = 0; n < SETS; n++) {
    const o = f.body.getObjectByName(`${kind}${n}_${slot}`);
    if (o) o.visible = set[slot] === n;
  }
}
/** How many sets of each kind a model can hold (a shared one per class, then the classes' own). */
export const SETS = 13;

/** The Archer: leather on the Rogue (only leather goes on; anything else is ignored), each piece its class's own set
 *  over the recoloured body (a headband, a cap or a hood for a helm), her bow (in
 *  her left hand) or crossbow (her right) always in hand, her quiver on her back. The Rogue (the class) is the same
 *  figure with no bow: a blade in the right hand, and another in the left when dual wielding. */
function dressArcher(f: Figure, worn: Partial<Record<GearSlot, Item>>, style: Style = 'shield') {
  const d = prepare(f), tex = armourTextures('leather');
  const mine = (it: Item | undefined) => (it && it.material === 'leather' ? it : undefined);
  for (const [slot, m] of Object.entries(d.mats) as [GearSlot, THREE.MeshStandardMaterial][]) {
    const it = mine(worn[slot]), map = it ? tex[bracketOf(it.level)] : null;
    if (m.map !== map) { m.map = map; m.needsUpdate = true; }
    m.color.setHex(it ? 0xffffff : bare(f, slot));
    m.metalness = 0; m.roughness = it ? m.userData.rough ?? m.roughness : 0.95;
  }
  // Her helm is her set's (her own hood stays off). No chest piece: no cape.
  wearSet(f, 'leather', setOf(worn, 'leather', classOf(f, worn)));
  const hood = f.body.getObjectByName('Rogue_Head_Hooded'), head = f.body.getObjectByName('Rogue_Head'), cape = f.body.getObjectByName('Rogue_Cape');
  if (hood) hood.visible = false;
  if (head) head.visible = true;
  if (cape) cape.visible = !!mine(worn.chest);
  // Her own pieces mark where things go: her off-hand knife (the bow's hand) and two-handed crossbow; none show.
  const knife = f.body.getObjectByName('Knife'), offRef = f.body.getObjectByName('Knife_Offhand');
  const cb1 = f.body.getObjectByName('1H_Crossbow'), cb2 = f.body.getObjectByName('2H_Crossbow');
  for (const o of [knife, offRef, cb1, cb2]) if (o) o.visible = false;
  const right = knife?.parent ?? f.body.getObjectByName('handslotr'), left = offRef?.parent ?? f.body.getObjectByName('handslotl');
  const fw = knife ? new THREE.Matrix4().compose(knife.position, knife.quaternion, knife.scale).invert().multiply(new THREE.Matrix4().makeRotationY(Math.PI)) : new THREE.Matrix4().makeRotationY(Math.PI);
  const r = worn.ranged?.kind === 'ranged' ? worn.ranged : undefined, bow = r?.weapon !== 'crossbow';
  const blades = !r; // (the Rogue's: no bow, so blades)
  hold(right, 'main', blades ? worn.main : undefined, knife, undefined, false, fw);
  hold(left, 'off', blades && style === 'dual' ? worn.off : undefined, offRef, undefined, false, fw);
  hold(left, 'ranged-bow', bow ? r : undefined, offRef, undefined, false, fw);
  hold(cb2?.parent ?? right, 'ranged-xbow', bow ? undefined : r, cb2, undefined, false, fw);
  quiverOn(f, worn.quiver?.kind === 'quiver' ? worn.quiver : undefined);
}

/** The Mage: cloth on KayKit's Mage (only cloth goes on), her hat for a helm; her staff (or wand) in her right hand,
 *  her own model's, tinted by its class; an orb, glowing in its class's colour, in her left. */
function dressMage(f: Figure, worn: Partial<Record<GearSlot, Item>>) {
  const d = prepare(f), tex = armourTextures('cloth');
  const mine = (it: Item | undefined) => (it && (it.material === 'cloth' || it.material === 'mail') ? it : undefined); // (the Shaman's mail: the robes' cut, steel-grey and a little metallic, till mail has looks of its own)
  for (const [slot, m] of Object.entries(d.mats) as [GearSlot, THREE.MeshStandardMaterial][]) {
    const it = mine(worn[slot]), map = it ? tex[bracketOf(it.level)] : null, mail = it?.material === 'mail';
    if (m.map !== map) { m.map = map; m.needsUpdate = true; }
    m.color.setHex(it ? (mail ? 0xa8b4c0 : 0xffffff) : bare(f, slot));
    m.metalness = mail ? 0.35 : 0; m.roughness = it ? (mail ? 0.55 : m.userData.rough ?? m.roughness) : 0.95;
  }
  // Each cloth piece its class's own set (a set's helm in place of her own hat); no cape without a robe.
  wearSet(f, 'cloth', setOf(worn, 'cloth', classOf(f, worn)));
  const hat = f.body.getObjectByName('Mage_Hat'), cape = f.body.getObjectByName('Mage_Cape');
  if (hat) hat.visible = false;
  if (cape) cape.visible = !!mine(worn.chest);
  // Her staff or wand (her own models), the one she fights with showing, in its class's colours and size.
  const r = worn.ranged?.kind === 'ranged' && (worn.ranged.weapon === 'staff' || worn.ranged.weapon === 'wand') ? worn.ranged : undefined;
  // From the second class on (and an epic), the staff or wand is its own model (lookOf), held where her own one sits.
  const own = !r || (bracketOf(r.level) === 0 && r.rarity !== 'epic');
  for (const [name, w] of [['2H_Staff', 'staff'], ['1H_Wand', 'wand']] as const) {
    const o = f.body.getObjectByName(name);
    if (!o) continue;
    const fw = new THREE.Matrix4().compose(o.position, o.quaternion, o.scale).invert().multiply(new THREE.Matrix4().makeRotationY(Math.PI));
    hold(o.parent ?? undefined, `ranged-${w}`, !own && r?.weapon === w ? r : undefined, o, undefined, false, fw);
    o.visible = own && (r?.weapon ?? 'wand') === w;
    const b = r ? bracketOf(r.level) : 0, key = r ? `${r.id}` : 'own';
    if (o.userData.look === key) continue;
    o.userData.look = key;
    o.userData.scale0 ??= o.scale.clone();
    o.scale.copy(o.userData.scale0 as THREE.Vector3).multiplyScalar(GROWTH[b] * ((r?.rarity === 'blue' || r?.rarity === 'epic') && b >= 4 ? RARE_SIZE : 1));
    o.traverse(x => {
      const m = x as THREE.Mesh;
      if (!m.isMesh) return;
      const base = (m.userData.mat0 ??= m.material) as THREE.MeshStandardMaterial, c = base.clone();
      c.color.multiply(new THREE.Color(STAVES[b])); if (b >= 5) c.emissive = new THREE.Color(0x2a1a04);
      m.material = c;
    });
  }
  orbOn(f, worn.quiver?.kind === 'orb' ? worn.quiver : undefined);
}
/** The Mage's staves and wands, by class: plain wood, then darker, silvered, violet, red, gold. */
const STAVES = [0xd8c8b0, 0xb8a890, 0xdce4f0, 0xd0b8ff, 0xffb0a0, 0xffe2a0];
/** An orb's glow, by class (WoW's held-in-off-hand orbs). */
const ORB_GLOW = [0x9ad8ff, 0x7affc8, 0x6aa8ff, 0xc07aff, 0xff6a4a, 0xffd860];
/** Her orb, held in her left hand: a glowing ball in a little gold claw. */
function orbOn(f: Figure, it: Item | undefined) {
  const hand = f.body.getObjectByName('handslotl');
  if (!hand) return;
  const want = it ? `${it.id}` : null;
  if ((hand.userData.orb ?? null) === want) return;
  hand.userData.orb = want;
  hand.getObjectByName('worn-orb')?.removeFromParent();
  if (!it) return;
  const b = bracketOf(it.level), glow = new THREE.Color(ORB_GLOW[b]);
  const g = new THREE.Group(); g.name = 'worn-orb';
  const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(0.11 * (0.85 + 0.05 * b), 2), new THREE.MeshStandardMaterial({ color: glow, emissive: glow, emissiveIntensity: 0.9, roughness: 0.25, transparent: true, opacity: 0.9 }));
  const claw = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.018, 5, 10), new THREE.MeshStandardMaterial({ color: 0xc8a050, metalness: 0.6, roughness: 0.4 }));
  claw.rotation.x = Math.PI / 2; claw.position.y = -0.04;
  ball.position.y = 0.05; g.add(ball, claw); g.position.set(ORB.x, ORB.y, ORB.z);
  g.traverse(o => { if ((o as THREE.Mesh).isMesh) o.castShadow = true; });
  hand.add(g);
}
/** Where the orb sits in her left hand (its frame). */
export const ORB = { x: 0, y: 0.08, z: 0.02 };

/** Her quiver, on her back (on the chest bone, behind and over her left shoulder). */
function quiverOn(f: Figure, it: Item | undefined) {
  const chest = f.body.getObjectByName('chest');
  if (!chest) return;
  const want = it ? `${it.id}` : null;
  if ((chest.userData.quiver ?? null) === want) return;
  chest.userData.quiver = want;
  chest.getObjectByName('worn-quiver')?.removeFromParent();
  if (!it) return;
  void propGroup('aw_quiver').then(g => {
    if (chest.userData.quiver !== want) return;
    const holder = new THREE.Group(); holder.name = 'worn-quiver';
    holder.position.set(QUIVER.x, QUIVER.y, QUIVER.z); holder.rotation.set(QUIVER.rx, 0, QUIVER.rz);
    g.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.material = (m.material as THREE.MeshStandardMaterial).clone(); (m.material as THREE.MeshStandardMaterial).color.multiply(new THREE.Color(WOOD[bracketOf(it.level)])); } });
    holder.add(g); chest.add(holder);
  });
}
/** Where the quiver sits on the chest bone (its frame: y up the spine, z out of her front). */
export const QUIVER = { x: 0.1, y: 0.35, z: -0.4, rx: 0, rz: -0.5 };
