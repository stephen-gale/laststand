import type { PetFamily, RageAbility } from '../engine/tuning';
// The character, kept between runs in the browser: level and XP, talents, gear worn and the bag (items go in as
// they're picked up), and the difficulty picked.
import { ARMOUR_SLOTS, CLASSES, CLASS_NAMES, GEAR_SLOTS, armourType, bracketOf, haveOf, kitOf, starterGear, slotsFor, upgradeItem, usable, type ClassId, type GearSlot, type Item, type Stat, type Style } from '../engine/loot';
import { DIFFICULTY, MAX_LEVEL, NORMAL, validTalents, type Build, type Talents } from '../engine/talents';
import type { Recent, State } from '../engine/types';
import { markSaved } from './cloud';
import type { RaceId } from './races';

const KEY = 'warrior-character';
export const BAG_SIZE = 24;

export interface Profile {
  cls: ClassId; // Knight or Archer (characters from before classes are Knights)
  race?: RaceId; // how they look (src/ui/races.ts); none is Human (characters from before races)
  level: number; xp: number; talents: Talents;
  worn: Partial<Record<GearSlot, Item>>; bag: Item[]; nextItem: number;
  runLevel?: number; bestRun?: number; // (no longer used: run levels gave way to the difficulty)
  difficulty?: number; // Easy, Normal or Hard (DIFFICULTY's index; Settings): how far the mobs' levels sit from yours
  rageAbility?: RageAbility; // which rage ability sits in the fourth slot (Whirlwind, the only one for now)
  talentCard?: boolean; // the card explaining talents has been shown (with the first talent point, at level 10)
  mogCard?: boolean; // the card explaining transmog has been shown (coming into the city after a talent point's been spent)
  upgrade?: boolean; // an item better than what's worn has gone in the bag since the Character screen was last open (the dot)
  fresh?: number[]; // items put on by themselves (into an empty slot) since the Character screen was last open: a dot on each, and on the portrait
  style?: Style; // the fighting style last used (a run starts in it if its weapons are still worn)
  name?: string; // the character's name (chosen when made; editable by the cog on the character select)
  recent?: Recent; // the zones flown to and quests taken lately, most recent first (quest offers lean away from them)
  pet?: PetFamily | null; // the Hunter's tamed beast (from level 10; tamed at the stable master by the archery range)
  looks?: string[]; // transmog: the armour looks collected (`slot:class`, LOOK_KEY), kept for good even once the item's sold
  mog?: Partial<Record<GearSlot, number>>; // transmog: the class (bracket) of look shown in each armour slot over what's worn
  townSeed?: number; // their town's seed (kept from run to run till "Go to new town"; none yet: one's made at the first run)
  test?: boolean; // the test character (roster.ts): top level, every zone open, always last on the character select
  city?: string; // their city's name (learnt on setting out from it): where the character select says they are with no run to go back to
}

/** The longest a name may be. */
export const NAME_MAX = 16;
/** Names to start from (our own, medieval-sounding): his for the Knight, hers for the Archer and the Mage. */
const NAMES: Record<ClassId, string[]> = {
  knight: ['Aldric', 'Bram', 'Cedric', 'Doran', 'Edwin', 'Gareth', 'Godric', 'Roland', 'Osric', 'Tristan', 'Leofric', 'Alaric', 'Bertram', 'Corwin', 'Darian', 'Rowan', 'Halden', 'Wystan', 'Torvald', 'Emrys', 'Kenric', 'Aldous', 'Merrick', 'Sigurd'],
  archer: ['Elowen', 'Lyra', 'Maren', 'Wren', 'Sylvi', 'Ashlin', 'Brynn', 'Kestra', 'Isolde', 'Tamsin', 'Ysolde', 'Faela', 'Seren', 'Ailith', 'Rhosyn', 'Liesl', 'Nessa', 'Orla', 'Wynne', 'Eira', 'Saoirse', 'Thea', 'Mirren', 'Aveline'],
  rogue: ['Vex', 'Sable', 'Corvin', 'Ravenna', 'Lisette', 'Garret', 'Kael', 'Mireille', 'Dashiell', 'Nyx', 'Silas', 'Talia', 'Quill', 'Rook', 'Jessamy', 'Fennick', 'Shade', 'Ottoline', 'Varek', 'Lark', 'Cassius', 'Isra', 'Wick', 'Moira'],
  priest: ['Annora', 'Beatrix', 'Cecily', 'Davina', 'Edith', 'Felicity', 'Grace', 'Honora', 'Ida', 'Juliana', 'Katherine', 'Lucia', 'Mabel', 'Agnes', 'Oriel', 'Prudence', 'Rosamund', 'Sybil', 'Theda', 'Ursula', 'Verity', 'Wilmot', 'Ysolt', 'Constance'],
  warlock: ['Morwen', 'Hexene', 'Lilith', 'Nerys', 'Vesper', 'Zelda', 'Calla', 'Drusilla', 'Ebon', 'Grimelda', 'Hecuba', 'Ismene', 'Jezra', 'Kalyx', 'Lenore', 'Malva', 'Nocturne', 'Ombra', 'Raven', 'Sorcha', 'Thessaly', 'Umbra', 'Wraithe', 'Xanthe'],
  paladin: ['Anselm', 'Benedict', 'Crispin', 'Eustace', 'Galahad', 'Hugh', 'Jerome', 'Lionel', 'Matthias', 'Norbert', 'Percival', 'Raymond', 'Silvester', 'Theobald', 'Uther', 'Valentine', 'Wilfred', 'Baldwin', 'Gervase', 'Ambrose', 'Lancelyn', 'Odo', 'Reynard', 'Bors'],
  shaman: ['Thrakka', 'Grommash', 'Durga', 'Mokra', 'Zulgra', 'Rokhan', 'Tarak', 'Ushka', 'Vol', 'Garra', 'Kurn', 'Nazgra', 'Oshka', 'Shagra', 'Tuskar', 'Brakka', 'Drekka', 'Hurra', 'Jorin', 'Marukk', 'Rakha', 'Sena', 'Zukka', 'Orda'],
  druid: ['Aerith', 'Bryony', 'Celestria', 'Dawnleaf', 'Elune', 'Fernwen', 'Glade', 'Hazel', 'Ivy', 'Juniper', 'Lyria', 'Mossa', 'Nyssa', 'Oakwyn', 'Rowanne', 'Sylvara', 'Thistle', 'Willow', 'Yarrow', 'Aspen', 'Brisa', 'Linden', 'Sorrel', 'Tansy'],
  mage: ['Morgaine', 'Vivienne', 'Rosalind', 'Ysmay', 'Elspeth', 'Gwendolyn', 'Melisande', 'Aurelia', 'Celandine', 'Ottilie', 'Sabine', 'Imelda', 'Briony', 'Lunete', 'Hesper', 'Odile', 'Iolanthe', 'Ermengarde', 'Seraphine', 'Winifred', 'Alys', 'Clemence', 'Esmeray', 'Sidonie'],
};
/** A random name for a new character of a class (not `not`, the one just shown). */
export const randomName = (cls: ClassId, not = '') => { const l = NAMES[cls].filter(n => n !== not); return l[Math.floor(Math.random() * l.length)]; };
/** A name as typed, tidied: trimmed, spaces squeezed, at most NAME_MAX letters. */
export const cleanName = (s: string) => s.replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
/** What a character's called (one from before names: their class). */
export const nameOf = (p: { name?: string | null; cls: ClassId }) => p.name?.trim() || CLASS_NAMES[p.cls] || 'Warrior';

const fresh = (cls: ClassId = 'knight'): Profile => ({ cls, level: 1, xp: 0, talents: {}, worn: starterGear(cls), bag: [], nextItem: 3, difficulty: NORMAL }); // (a poor sword and shield, or dagger and bow)

export function loadProfile(): Profile {
  let json: string | null = null;
  try { json = localStorage.getItem(KEY); } catch { /* storage unavailable */ }
  return parseProfile(json);
}
/** A character as stored (this one's, or one waiting in the roster: the character select shows them all). */
export function parseProfile(json: string | null): Profile {
  try {
    const stored = JSON.parse(json ?? '{}') as Partial<Profile>, cls: ClassId = CLASSES.includes(stored.cls as ClassId) ? stored.cls as ClassId : 'knight';
    const p = { ...fresh(cls), ...stored, cls } as Profile; // (a new character is stored as just its class: roster.ts)
    p.level = Math.max(1, Math.min(MAX_LEVEL, p.level));
    p.talents = validTalents(p.talents, p.level, p.cls);
    if (!DIFFICULTY[p.difficulty ?? -1]) p.difficulty = NORMAL;
    // Gear from before plate: the weapon slot is the main hand, and every item in today's terms.
    const worn = p.worn as Record<string, unknown>, out: Profile['worn'] = {};
    for (const [k, v] of Object.entries(worn)) { const it = upgradeItem(v as Record<string, unknown>); const slot = (k === 'weapon' ? 'main' : k) as GearSlot; if (it && GEAR_SLOTS.includes(slot) && slotsFor(it.kind).includes(slot)) out[slot] = it; }
    p.worn = out;
    p.bag = p.bag.map(v => upgradeItem(v as unknown as Record<string, unknown>)).filter((x): x is Item => !!x);
    for (const it of [...Object.values(p.worn), ...p.bag]) if (it) learnLook(p, it); // (looks held before transmog came in)
    return p;
  } catch { return fresh(); }
}

export function saveProfile(p: Profile) {
  try { localStorage.setItem(KEY, JSON.stringify(p)); markSaved(true); } catch { /* storage unavailable */ }
}

/** Something new to see on the Character screen (the dot on the portrait and the Character button): a better item in
 *  the bag, or one that's gone on by itself. */
export const hasNews = (p: Profile) => !!p.upgrade || !!p.fresh?.length;

export const worn = (p: Profile) => GEAR_SLOTS.map(s => p.worn[s]).filter((x): x is Item => !!x);

/** What the character takes into a run. */
export const buildOf = (p: Profile): Build => ({ cls: p.cls, level: p.level, xp: p.xp, difficulty: p.difficulty, rageAbility: p.rageAbility, talents: p.talents, kit: kitOf(p.worn, p.cls, p.level), style: p.style, recent: p.recent, pet: p.pet ?? null, have: haveOf([...Object.values(p.worn), ...p.bag], p.cls ?? 'knight') }); // (newGame keeps it to the abilities you can use)

/** An item picked up (straight away, mid-run): armour, a shield, a two-handed or a ranged weapon goes on if its slot is
 *  empty and the class can use it; a one-handed weapon never does (main hand or off hand is yours to choose), so it,
 *  and anything else, goes into the bag; with the bag full it's lost. */
export function addItem(p: Profile, it: Item): 'worn' | 'bag' | 'lost' {
  const item = { ...it, id: p.nextItem++ };
  learnLook(p, item); // (its look collected for good, whatever becomes of it)
  let where: 'worn' | 'bag' | 'lost' = 'lost';
  const empty = item.kind === 'one' || !usable(p.cls, item, p.level) ? undefined : slotsFor(item.kind).find(sl => !p.worn[sl]);
  if (empty) { p.worn[empty] = item; where = 'worn'; p.fresh = [...(p.fresh ?? []), item.id]; }
  else if (p.bag.length < BAG_SIZE) { p.bag.push(item); where = 'bag'; if (compare(p, item) === 'up') p.upgrade = true; }
  saveProfile(p);
  return where;
}

/** After a run (finished, died or quit): keep the level and XP, and note a completed run level. */
export function absorb(p: Profile, s: State) {
  p.level = s.level; p.xp = s.xp;
  saveProfile(p);
}

/** Wear an item from the bag (a one-handed weapon in the hand given, else the main hand); what was worn goes into its
 *  place in the bag. */
export function equip(p: Profile, id: number, slot?: GearSlot) {
  const k = p.bag.findIndex(i => i.id === id);
  if (k < 0) return;
  const item = p.bag[k];
  if (!usable(p.cls, item, p.level)) return; // (the other class's, or a crossbow before level 10: it can't go on)
  const sl = slot && slotsFor(item.kind).includes(slot) ? slot : slotsFor(item.kind)[0], old = p.worn[sl];
  p.worn[sl] = item;
  if (old) p.bag[k] = old; else p.bag.splice(k, 1);
  saveProfile(p);
}

export function discard(p: Profile, id: number) {
  p.bag = p.bag.filter(i => i.id !== id);
  saveProfile(p);
}

/** What an item would replace: what's worn in its slot (for a one-handed weapon, the lower of the two hands, or an empty
 *  one). */
export const against = (p: Profile, it: Item): Item | undefined => {
  const ws = slotsFor(it.kind).map(sl => p.worn[sl]);
  return ws.some(w => !w) ? undefined : ws.reduce((a, b) => (worth(p.cls, b!) < worth(p.cls, a!) ? b : a));
};
/** How much an attribute point is worth to each class, against a point of item level: its main attribute the most (the
 *  Knight's Strength, the Archer's Agility), then Stamina, then the other one, then Spirit. */
export const STAT_WORTH: Record<ClassId, Record<Stat, number>> = {
  knight: { str: 1, sta: 0.5, agi: 0.3, spi: 0.25, int: 0 },
  archer: { agi: 1, sta: 0.5, str: 0.3, spi: 0.25, int: 0 },
  mage: { int: 1, sta: 0.5, agi: 0.3, spi: 0.25, str: 0 },
  rogue: { agi: 1, sta: 0.5, str: 0.3, spi: 0.25, int: 0 },
  priest: { int: 1, sta: 0.5, agi: 0.3, spi: 0.25, str: 0 },
  warlock: { int: 1, sta: 0.5, agi: 0.3, spi: 0.25, str: 0 },
  shaman: { int: 1, sta: 0.5, agi: 0.3, spi: 0.25, str: 0 },
  paladin: { str: 1, sta: 0.5, agi: 0.3, spi: 0.25, int: 0 },
  druid: { agi: 1, sta: 0.5, str: 0.3, spi: 0.25, int: 0 },
};
/** An item's worth to a class: its level (armour and damage go with it) plus its attributes, weighted. */
export const worth = (cls: ClassId, it: Item) => it.level + (Object.entries(it.stats) as [Stat, number][]).reduce((t, [k, v]) => t + STAT_WORTH[cls][k] * v, 0);
/** How an item in the bag compares with what's worn in its slot (by worth, so a Knight's Strength counts for more than
 *  Agility, and the other way round for an Archer): up, down or the same (or no: the other class's, which can't be
 *  worn). */
export const compare = (p: Profile, it: Item): 'up' | 'down' | 'same' | 'no' => {
  if (!usable(p.cls, it, p.level)) return 'no';
  const w = against(p, it);
  if (!w) return 'up';
  const d = worth(p.cls, it) - worth(p.cls, w);
  return d > 0.05 ? 'up' : d < -0.05 ? 'down' : 'same';
};

/** Sell all: empty the inventory (everything in it, blues too; what's worn stays). Returns how many went. */
export function sellAll(p: Profile): number {
  const before = p.bag.length;
  p.bag = [];
  saveProfile(p);
  return before - p.bag.length;
}



// Transmog (Steve, 2026-12-15): every armour look you pick up is collected for good, even if the item is sold; at the
// city's blacksmith you can show any collected look of a slot over what's worn there.
/** A look's key: the slot and the class (bracket) of the set it's from. */
export const lookKey = (slot: GearSlot, b: number) => `${slot}:${b}`;
/** Collect an item's look: armour of your own class's kind (plate, leather or cloth). An epic shows as the top class. */
export function learnLook(p: Profile, it: Item) {
  if (!ARMOUR_SLOTS.includes(it.kind as GearSlot) || !usable(p.cls, it)) return false;
  const k = lookKey(it.kind as GearSlot, Math.min(5, bracketOf(it.level)));
  if ((p.looks ??= []).includes(k)) return false;
  p.looks.push(k); return true;
}
/** The classes of look collected for a slot, lowest first. */
export const looksFor = (p: Profile, slot: GearSlot) => (p.looks ?? []).filter(k => k.startsWith(`${slot}:`)).map(k => Number(k.split(':')[1])).sort((a, b) => a - b);
/** What's worn as it's shown: each armour slot with a look picked shows that class's look (as WoW, only over something worn). */
export function shownWorn(p: Profile): Profile['worn'] {
  const out = { ...p.worn };
  for (const sl of ARMOUR_SLOTS) {
    const it = out[sl], b = p.mog?.[sl];
    if (it && b !== undefined && armourType(it) && looksFor(p, sl).includes(b)) out[sl] = { ...it, level: b * 5 + 1 };
  }
  return out;
}
