// What the warrior's wearing, on him: each armour piece in its class's colours (the knight's own palette with the
// metal and cloth recoloured: public/models/armour_N.webp, made by scripts/make-armour.py), plate pieces as their
// class's own set over that (a helm, pauldrons, chest, gloves, leggings and boots per class, built by
// scripts/blender/plate.py into his model as plate<N>_<slot>), and the weapons of the
// style he's fighting in (a model per class and weapon type, tinted to the class's metal). Empty armour slots show
// him unarmoured: bare-headed, a brown cloth shirt (no cape), brown cloth trousers, bare hands and sandals; empty
// hands show the knight's own sword and round shield.
import * as THREE from 'three';
import { ARMOUR_SLOTS, armourType, bracketOf, type GearSlot, type Item, type Style, type WeaponType } from '../engine/loot';
import type { Figure } from './models';
import { propGroup } from './world';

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
    const t = loader.load(`${import.meta.env.BASE_URL}models/${kind}_${i}.webp`);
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
  const m = mat.clone(); m.map = tex; head.material = m;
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
    if (!d.mats[slot]) { const m = from.clone(); m.userData.metal = m.metalness; m.userData.rough = m.roughness; d.mats[slot] = m; f.materials.push(m); d.own ??= from.map; }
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
/** The model for each class (Recruit's … Champion's) of each kind of weapon, and its scale (two-handed versions of
 *  one-handed models are drawn bigger). */
type Look = [string, number];
const ONE: Partial<Record<WeaponType, Look[]>> = {
  sword: [['aw_sword_1h', 1], ['fw_sword_a', 1], ['fw_sword_c', 1], ['fw_sword_b', 1], ['fw_sword_d', 1], ['fw_sword_e', 1]],
  axe: [['aw_axe_1h', 1], ['fw_axe_a', 1], ['sk_axe', 1], ['fw_axe_b', 1], ['fw_axe_c', 1], ['fw_axe_c', 1]],
  mace: [['fw_hammer_a', 1], ['fw_hammer_a', 1], ['fw_hammer_b', 1], ['fw_hammer_b', 1], ['fw_hammer_c', 1], ['fw_hammer_c', 1]],
  spear: [['fw_spear', 1], ['fw_spear', 1], ['fw_spear', 1], ['fw_spear', 1], ['fw_spear', 1], ['fw_spear', 1]],
};
/** The Archer's ranged weapons, held when she shoots. */
const RANGED: Partial<Record<WeaponType, Look[]>> = {
  bow: [['fw_bow_a', 1], ['fw_bow_a', 1], ['fw_bow_b', 1], ['fw_bow_a', 1], ['fw_bow_b', 1], ['fw_bow_b', 1]],
  crossbow: [['aw_crossbow_1h', 1], ['aw_crossbow_1h', 1], ['aw_crossbow_2h', 1], ['sk_crossbow', 1], ['aw_crossbow_2h', 1], ['aw_crossbow_2h', 1]],
};
/** Bows' and crossbows' wood, by class. */
const WOOD = [0xc8b8a0, 0xd8b890, 0xffffff, 0xe0ecd8, 0x8a8078, 0xffe2a0];
const TWO: Partial<Record<WeaponType, Look[]>> = {
  sword: [['aw_sword_2h', 1], ['aw_sword_2h', 1], ['fw_sword_b', 1.45], ['aw_sword_2h_c', 1], ['fw_sword_d', 1.45], ['fw_sword_e', 1.45]],
  axe: [['aw_axe_2h', 1], ['aw_axe_2h', 1], ['fw_axe_b', 1.45], ['fw_axe_a', 1.45], ['fw_axe_c', 1.45], ['fw_axe_c', 1.45]],
  mace: [['fw_hammer_a', 1.45], ['fw_hammer_a', 1.45], ['fw_hammer_b', 1.45], ['fw_hammer_b', 1.45], ['fw_hammer_c', 1.45], ['fw_hammer_c', 1.45]],
  spear: [['fw_spear', 1], ['fw_spear', 1], ['fw_halberd', 1], ['fw_spear', 1], ['fw_halberd', 1], ['fw_halberd', 1]],
};
const SHIELDS: Look[] = [['aw_shield_round', 1], ['aw_shield_square', 1], ['fw_shield_a', 1], ['aw_shield_badge', 1], ['aw_shield_spikes', 1], ['fw_shield_c', 1]];
/** Weapons and shields grow with their class: modest early on, full size only at the end (Reinforced, Champion's), and
 *  a rare (blue) one of those bigger still: the super-sized look is kept for the end game's rare items. */
const GROWTH = [0.82, 0.85, 0.9, 0.95, 1, 1];
const RARE_SIZE = 1.12;
/** An item's model, scale and tint. */
export function lookOf(it: Item): { key: string; scale: number; tint: number } {
  const b = bracketOf(it.level);
  const w = it.weapon ?? 'sword';
  const [key, scale] = it.kind === 'shield' ? SHIELDS[b] : it.kind === 'two' ? (TWO[w] ?? TWO.sword!)[b] : it.kind === 'ranged' ? (RANGED[w] ?? RANGED.bow!)[b] : (ONE[w] ?? ONE.sword!)[b];
  return { key, scale: scale * GROWTH[b] * (it.rarity === 'blue' && b >= 4 ? RARE_SIZE : 1), tint: it.kind === 'ranged' ? WOOD[b] : METAL[b] };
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
    const holder = new THREE.Group(); holder.name = name;
    if (ref) { holder.position.copy(ref.position); holder.quaternion.copy(ref.quaternion); holder.scale.copy(ref.scale); }
    if (!key.startsWith('aw_')) g.applyMatrix4(fw);
    g.scale.multiplyScalar(scale);
    g.traverse(o => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.castShadow = true;
      m.material = (Array.isArray(m.material) ? m.material : [m.material]).map(x => { const c = (x as THREE.MeshStandardMaterial).clone(); c.color.multiply(new THREE.Color(tint)); return c; })[0];
    });
    holder.add(g);
    hand.add(holder);
  }).catch(() => { if (own && hand.userData[name] === want) own.visible = useOwn; });
}

/** Dress the knight (or the Archer) in what's worn, holding the weapons of `style`. */
export function dress(f: Figure, worn: Partial<Record<GearSlot, Item>>, style: Style) {
  if (f.body.getObjectByName('Rogue_Body')) { dressArcher(f, worn); return; }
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
  const set = plateOf(worn);
  wearPlate(f, set);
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

/** The class (bracket) of each plate piece worn. */
export function plateOf(worn: Partial<Record<GearSlot, Item>>): Partial<Record<GearSlot, number>> {
  const out: Partial<Record<GearSlot, number>> = {};
  for (const slot of ARMOUR_SLOTS) { const it = worn[slot]; if (it && armourType(it) === 'plate') out[slot] = bracketOf(it.level); }
  return out;
}
/** Show the plate set's pieces worn (plate<N>_<slot>, every class's pieces in his model, hidden but the ones worn). */
function wearPlate(f: Figure, set: Partial<Record<GearSlot, number>>) {
  for (const slot of ARMOUR_SLOTS) for (let n = 0; n < PLATE_SETS; n++) {
    const o = f.body.getObjectByName(`plate${n}_${slot}`);
    if (o) o.visible = set[slot] === n;
  }
}
/** How many plate sets his model holds (one per class). */
export const PLATE_SETS = 6;

/** The Archer: leather on the Rogue (only leather goes on; anything else is ignored), the hood for a helm, her bow (in
 *  her left hand) or crossbow (her right) always in hand, her quiver on her back. */
function dressArcher(f: Figure, worn: Partial<Record<GearSlot, Item>>) {
  const d = prepare(f), tex = armourTextures('leather');
  const mine = (it: Item | undefined) => (it && it.material === 'leather' ? it : undefined);
  for (const [slot, m] of Object.entries(d.mats) as [GearSlot, THREE.MeshStandardMaterial][]) {
    const it = mine(worn[slot]), map = it ? tex[bracketOf(it.level)] : null;
    if (m.map !== map) { m.map = map; m.needsUpdate = true; }
    m.color.setHex(it ? 0xffffff : bare(f, slot));
    m.metalness = 0; m.roughness = it ? m.userData.rough ?? m.roughness : 0.95;
  }
  // A hood: her hooded head in place of her bare one. No chest piece: no cape.
  const hood = f.body.getObjectByName('Rogue_Head_Hooded'), head = f.body.getObjectByName('Rogue_Head'), cape = f.body.getObjectByName('Rogue_Cape');
  const hooded = !!mine(worn.head);
  if (hood) hood.visible = hooded;
  if (head) head.visible = !hooded;
  if (cape) cape.visible = !!mine(worn.chest);
  trappings(f, worn);
  // Her own pieces mark where things go: her off-hand knife (the bow's hand) and two-handed crossbow; none show.
  const knife = f.body.getObjectByName('Knife'), offRef = f.body.getObjectByName('Knife_Offhand');
  const cb1 = f.body.getObjectByName('1H_Crossbow'), cb2 = f.body.getObjectByName('2H_Crossbow');
  for (const o of [knife, offRef, cb1, cb2]) if (o) o.visible = false;
  const right = knife?.parent ?? f.body.getObjectByName('handslotr'), left = offRef?.parent ?? f.body.getObjectByName('handslotl');
  const fw = knife ? new THREE.Matrix4().compose(knife.position, knife.quaternion, knife.scale).invert().multiply(new THREE.Matrix4().makeRotationY(Math.PI)) : new THREE.Matrix4().makeRotationY(Math.PI);
  const r = worn.ranged?.kind === 'ranged' ? worn.ranged : undefined, bow = r?.weapon !== 'crossbow';
  hold(left, 'ranged-bow', bow ? r : undefined, offRef, undefined, false, fw);
  hold(cb2?.parent ?? right, 'ranged-xbow', bow ? undefined : r, cb2, undefined, false, fw);
  quiverOn(f, worn.quiver?.kind === 'quiver' ? worn.quiver : undefined);
}

/** The Mage: cloth on KayKit's Mage (only cloth goes on), her hat for a helm; her staff (or wand) in her right hand,
 *  her own model's, tinted by its class; an orb, glowing in its class's colour, in her left. */
function dressMage(f: Figure, worn: Partial<Record<GearSlot, Item>>) {
  const d = prepare(f), tex = armourTextures('cloth');
  const mine = (it: Item | undefined) => (it && it.material === 'cloth' ? it : undefined);
  for (const [slot, m] of Object.entries(d.mats) as [GearSlot, THREE.MeshStandardMaterial][]) {
    const it = mine(worn[slot]), map = it ? tex[bracketOf(it.level)] : null;
    if (m.map !== map) { m.map = map; m.needsUpdate = true; }
    m.color.setHex(it ? 0xffffff : bare(f, slot));
    m.metalness = 0; m.roughness = it ? m.userData.rough ?? m.roughness : 0.95;
  }
  // No hat without a helm; no cape without a robe.
  const hat = f.body.getObjectByName('Mage_Hat'), cape = f.body.getObjectByName('Mage_Cape');
  if (hat) hat.visible = !!mine(worn.head);
  if (cape) cape.visible = !!mine(worn.chest);
  // Her staff or wand (her own models), the one she fights with showing, in its class's colours and size.
  const r = worn.ranged?.kind === 'ranged' && (worn.ranged.weapon === 'staff' || worn.ranged.weapon === 'wand') ? worn.ranged : undefined;
  for (const [name, w] of [['2H_Staff', 'staff'], ['1H_Wand', 'wand']] as const) {
    const o = f.body.getObjectByName(name);
    if (!o) continue;
    o.visible = (r?.weapon ?? 'wand') === w;
    const b = r ? bracketOf(r.level) : 0, key = r ? `${r.id}` : 'own';
    if (o.userData.look === key) continue;
    o.userData.look = key;
    o.userData.scale0 ??= o.scale.clone();
    o.scale.copy(o.userData.scale0 as THREE.Vector3).multiplyScalar(GROWTH[b] * (r?.rarity === 'blue' && b >= 4 ? RARE_SIZE : 1));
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


// ── Trappings ────────────────────────────────────────────────────────────────────────────────────────────────────
/** Pieces of our own (low-poly, built in code) that grow on the Archer's leather as its class climbs, so the late
 *  classes look worth chasing (the Knight's plate has whole sets of its own instead): her shoulders get
 *  leather pads (Ranger's), a fur ruff (Hardened), then big spiked bone-and-fur shoulders (Stalker's) and a fur mantle
 *  with her Stalker's chest. Stalker's pieces have a faint glow in their trim. Each piece is authored in
 *  the figure's own frame (y up, z out of its front, x to its left, metres on a 1.9 m figure) and hung on its bone. */
const TRIM = {
  shoulder: { x: 0.1, y: 0.1, z: 0 }, // (from the upper arm's joint)
  mantle: { y: 0.08, z: -0.03 }, // (from the chest bone)
};
const flat = (colour: number, o: { metal?: number; rough?: number; glow?: number } = {}) =>
  new THREE.MeshStandardMaterial({ color: colour, metalness: o.metal ?? 0, roughness: o.rough ?? 0.8, flatShading: true, emissive: o.glow ?? 0 });
/** A spike: a low-poly cone pointing along `dir` from `at`. */
function spike(at: THREE.Vector3, dir: THREE.Vector3, len: number, r: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new THREE.ConeGeometry(r, len, 5), mat);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  m.position.copy(at).addScaledVector(dir.clone().normalize(), len / 2);
  return m;
}
/** A shoulder plate: the top of a squashed dome, the outer side (+x) lower. */
function pauldron(r: number, mat: THREE.Material, flare = 0.75) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 8, 4, 0, Math.PI * 2, 0, Math.PI * 0.55), mat);
  m.scale.set(1.15, flare, 1.05); m.rotation.z = -0.35;
  return m;
}
/** A shaggy ring of fur: a torus, its points pushed in and out a little. */
function fur(r: number, tube: number, colour: number, arc = Math.PI * 2) {
  const g = new THREE.TorusGeometry(r, tube, 5, 14, arc), pos = g.getAttribute('position');
  for (let i = 0; i < pos.count; i++) { const k = 1 + Math.sin(i * 12.9898) * 0.18; pos.setXYZ(i, pos.getX(i) * (1 + (k - 1) * 0.3), pos.getY(i) * k, pos.getZ(i) * (1 + (k - 1) * 0.3)); }
  g.computeVertexNormals();
  return new THREE.Mesh(g, flat(colour, { rough: 1 }));
}

/** The pieces for one of her shoulders (side 1 her left, −1 her right), by bracket; empty below the classes that
 *  have them. */
function shoulderPiece(b: number, side: number): THREE.Object3D | null {
  if (b < 3) return null;
  const g = new THREE.Group();
  const leather = flat(b >= 5 ? 0x2e2620 : 0x5a3e28, { rough: 0.9, glow: b >= 5 ? 0x0c1a14 : 0 });
  const p = pauldron(b >= 5 ? 0.22 : 0.18, leather, 0.6); p.rotation.z *= side; g.add(p);
  if (b >= 4) { const f = fur(0.14, 0.065, b >= 5 ? 0x8a8478 : 0x7a5e44); f.rotation.x = Math.PI / 2; f.position.set(-side * 0.04, 0.05, 0); f.scale.set(1, 1, 0.6); g.add(f); }
  if (b >= 5) {
    const bone = flat(0xece4d0, { rough: 0.6, glow: 0x1c2a22 });
    for (const [x, y, z, l] of [[0.04, 0.13, 0.06, 0.28], [0.04, 0.13, -0.06, 0.28], [0.14, 0.08, 0, 0.22], [0.1, 0.09, 0.13, 0.18], [0.1, 0.09, -0.13, 0.18]] as const)
      g.add(spike(new THREE.Vector3(side * x, y, z), new THREE.Vector3(side * (0.25 + x * 2.5), 1, z * 2.5), l, 0.04, bone));
  }
  return g;
}
/** The Archer's Stalker's chest: a fur mantle round her neck and shoulders. */
function mantlePiece(b: number): THREE.Object3D | null {
  if (b < 5) return null;
  const m = fur(0.22, 0.08, 0x8a8478); m.rotation.x = Math.PI / 2 - 0.25; m.scale.set(1.1, 0.95, 1);
  const g = new THREE.Group(); g.add(m); return g;
}

/** Hang `piece` on `bone`, in the figure's own frame (undoing the bone's turn and scale at the moment it's hung, so it
 *  rides the bone from there), replacing what was there under `name`. */
function hang(f: Figure, bone: THREE.Object3D | undefined, name: string, key: string | null, make: () => THREE.Object3D | null, at: THREE.Vector3) {
  if (!bone) return;
  if ((bone.userData[name] ?? null) === key) return;
  bone.userData[name] = key;
  bone.getObjectByName(name)?.removeFromParent();
  const piece = key ? make() : null;
  if (!piece) return;
  f.root.updateMatrixWorld(true);
  const rel = new THREE.Matrix4().copy(f.root.matrixWorld).invert().multiply(bone.matrixWorld);
  const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(); rel.decompose(p, q, sc);
  const holder = new THREE.Group(); holder.name = name;
  holder.matrixAutoUpdate = false;
  // (bone-local = inverse of the bone's turn and scale, so the piece's axes are the figure's)
  holder.matrix.compose(new THREE.Vector3(), new THREE.Quaternion(), new THREE.Vector3(1, 1, 1));
  holder.matrix.copy(new THREE.Matrix4().compose(new THREE.Vector3(), q, sc).invert()).multiply(new THREE.Matrix4().makeTranslation(at.x, at.y, at.z));
  piece.traverse(o => { if ((o as THREE.Mesh).isMesh) o.castShadow = true; });
  holder.add(piece); bone.add(holder);
}
/** Put on (or take off) the Archer's trappings for what's worn. */
function trappings(f: Figure, worn: Partial<Record<GearSlot, Item>>) {
  const mine = (it: Item | undefined) => (it && it.material === 'leather' ? it : undefined);
  const br = (slot: GearSlot) => { const it = mine(worn[slot]); return it ? bracketOf(it.level) : -1; };
  const sb = br('shoulders'), cb = br('chest');
  for (const [bone, side] of [['upperarml', 1], ['upperarmr', -1]] as const)
    hang(f, f.body.getObjectByName(bone), 'trim-shoulder', sb >= 3 ? `${sb}` : null, () => shoulderPiece(sb, side), new THREE.Vector3(side * TRIM.shoulder.x, TRIM.shoulder.y, TRIM.shoulder.z));
  const chest = f.body.getObjectByName('chest');
  hang(f, chest, 'trim-mantle', cb >= 5 ? 'mantle' : null, () => mantlePiece(cb), new THREE.Vector3(0, TRIM.mantle.y, TRIM.mantle.z));
}
