// Gear, for the three classes: the Knight wears plate, the Archer leather, the Mage cloth (each can find the others',
// but can't wear it).
// A new class of gear every five levels (plate: Recruit's, Iron, Steel, Knight's, Reinforced, Champion's; leather:
// Scout's, Redmask, Serpentcoil, Tyranthide, Ossuary, then each class's own), each with its own look: six armour pieces and the weapons. An item's class gives its base (armour for
// armour and shields, a damage rating for weapons); its suffix ("of the Bear") gives attributes (Strength, Stamina,
// Agility, Spirit). Greens (uncommon) have one suffix; blues (rare) two different ones and a name of their own. One
// suffix pool for everything.
import { rand } from './rng';
import { MONEY, STYLE_LEVEL, pace } from './tuning';
import type { Effects } from './talents';

// ── Slots ──────────────────────────────────────────────────────────────────────────────────────────────────────────
/** What an item is: an armour piece, a one-handed weapon (main or off hand), a shield or a two-handed weapon. */
export type ItemKind = 'head' | 'shoulders' | 'chest' | 'hands' | 'legs' | 'feet' | 'one' | 'shield' | 'two' | 'ranged' | 'quiver' | 'orb' | 'junk'; // (orb: the Mage's off-hand, worn in the quiver's slot; junk: grey vendor trash, worn nowhere)
/** Where it's worn: the six armour slots, and the weapon slots of the three fighting styles (sword and shield: main
 *  hand + shield; two-handed; dual wield: main hand + off hand). */
export type GearSlot = 'head' | 'shoulders' | 'chest' | 'hands' | 'legs' | 'feet' | 'main' | 'off' | 'shield' | 'two' | 'ranged' | 'quiver';
export const ARMOUR_SLOTS: GearSlot[] = ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet'];
export const WEAPON_SLOTS: GearSlot[] = ['main', 'off', 'shield', 'two', 'ranged', 'quiver'];
export const GEAR_SLOTS: GearSlot[] = [...ARMOUR_SLOTS, ...WEAPON_SLOTS];
export const SLOT_NAMES: Record<GearSlot, string> = {
  head: 'Helm', shoulders: 'Shoulders', chest: 'Chest', hands: 'Gloves', legs: 'Leggings', feet: 'Boots',
  main: 'Main hand', off: 'Off hand', shield: 'Shield', two: 'Two hand', ranged: 'Ranged', quiver: 'Quiver',
};
export const KIND_NAMES: Record<ItemKind, string> = {
  head: 'Helm', shoulders: 'Shoulders', chest: 'Chest', hands: 'Gloves', legs: 'Leggings', feet: 'Boots',
  one: 'One-handed', shield: 'Shield', two: 'Two-handed', ranged: 'Ranged', quiver: 'Quiver', orb: 'Held in off-hand', junk: 'Junk',
};
/** The slots an item can go in (a one-handed weapon in either hand). */
export const slotsFor = (k: ItemKind): GearSlot[] => (k === 'one' ? ['main', 'off'] : k === 'orb' ? ['quiver'] : k === 'junk' ? [] : [k]);

/** The fighting styles, by the weapons worn: sword and shield, two-handed, dual wield. */
export type Style = 'shield' | 'two' | 'dual';
export const STYLES: Style[] = ['shield', 'two', 'dual'];
export const STYLE_NAMES: Record<Style, string> = { shield: 'Weapon and shield', two: 'Two-handed', dual: 'Dual wield' };
/** Weapon types: swords, axes and maces come one- or two-handed; spears (polearms) only two-handed (all the Knight's);
 *  bows and crossbows are ranged (the Archer's), and so are staves and wands (the Mage's). */
export type WeaponType = 'sword' | 'axe' | 'mace' | 'spear' | 'dagger' | 'bow' | 'crossbow' | 'staff' | 'wand';
export const ONE_TYPES: WeaponType[] = ['sword', 'axe', 'mace', 'dagger']; // (daggers: the Rogue's only)
export const TWO_TYPES: WeaponType[] = ['sword', 'axe', 'mace', 'spear'];
export const RANGED_TYPES: WeaponType[] = ['bow', 'crossbow', 'staff', 'wand'];

// ── Classes ────────────────────────────────────────────────────────────────────────────────────────────────────────
/** The three classes: the Knight (plate, Strength), the Archer (leather, Agility) and the Mage (cloth, Intellect). */
export type ClassId = 'knight' | 'archer' | 'mage' | 'rogue' | 'priest' | 'warlock' | 'paladin' | 'shaman' | 'druid';
export const CLASSES: ClassId[] = ['knight', 'archer', 'mage', 'rogue', 'priest', 'warlock', 'paladin', 'shaman', 'druid'];
/** The classes a new character can be: the rest are being built (and the Shaman waits for an orc or troll to be). */
export const OPEN_CLASSES: ClassId[] = ['knight', 'archer', 'mage', 'rogue', 'priest', 'paladin', 'warlock', 'druid', 'shaman'];
/** The names shown (Steve, 2026-12-15: WoW's Warrior and Hunter); the ids stay knight and archer, so saves carry on. */
export const CLASS_NAMES: Record<ClassId, string> = { knight: 'Warrior', archer: 'Hunter', mage: 'Mage', rogue: 'Rogue', priest: 'Priest', warlock: 'Warlock', paladin: 'Paladin', shaman: 'Shaman', druid: 'Druid' };
/** The machinery each class runs on: the Warrior's (melee: the Rogue, Paladin and Druid are his twins move for move) or
 *  the Hunter's (from range: the Mage, Priest, Warlock and Shaman are hers). Every move of a twin class works as its
 *  twin's (TWIN in tuning.ts), with the same numbers. */
export const BASE_OF: Record<ClassId, 'knight' | 'archer'> = { knight: 'knight', archer: 'archer', mage: 'archer', rogue: 'knight', priest: 'archer', warlock: 'archer', paladin: 'knight', shaman: 'archer', druid: 'knight' };
/** Whether a class fights from range (the Archer's Auto Shot, the casters' Shoot: the same rules). */
export const isRanged = (cls: ClassId | undefined) => BASE_OF[cls ?? 'knight'] === 'archer';
/** The casters (Intellect, Mana, spells for shots): the Mage, Priest, Warlock and Shaman. */
export const isCaster = (cls: ClassId | undefined) => isRanged(cls) && cls !== 'archer';
/** Armour types: plate for the Knight, leather for the Archer, cloth for the Mage, mail for the Shaman. */
export type ArmourType = 'plate' | 'leather' | 'cloth' | 'mail';
export const ARMOUR_OF: Record<ClassId, ArmourType> = { knight: 'plate', archer: 'leather', mage: 'cloth', rogue: 'leather', priest: 'cloth', warlock: 'cloth', paladin: 'plate', shaman: 'mail', druid: 'leather' };
/** Classes with no shield to block with (one blade, or a beast's form). */
export const NO_BLOCK: ClassId[] = ['rogue', 'druid'];
/** What each class can use: its armour, its weapon types, shields and two-handers (the Knight), the ranged slot and a
 *  quiver (the Archer: no melee weapons at all). */
export const CLASS_GEAR: Record<ClassId, { kinds: ItemKind[]; weapons: WeaponType[] }> = {
  knight: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'one', 'shield', 'two'], weapons: ['sword', 'axe', 'mace', 'spear'] },
  archer: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'ranged', 'quiver'], weapons: ['bow', 'crossbow'] },
  mage: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'ranged', 'orb'], weapons: ['staff', 'wand'] },
  // The Rogue: leather, and daggers and one-handed swords and maces (one in each hand from level 10); no shields, no two-handers.
  rogue: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'one'], weapons: ['dagger', 'sword', 'mace'] },
  // The Priest and Warlock: cloth, a wand or staff and an off-hand orb, as the Mage.
  priest: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'ranged', 'orb'], weapons: ['staff', 'wand'] },
  warlock: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'ranged', 'orb'], weapons: ['staff', 'wand'] },
  // The Paladin: the Warrior's plate, shields and two-handers (never two weapons at once), no daggers.
  paladin: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'one', 'shield', 'two'], weapons: ['sword', 'axe', 'mace', 'spear'] },
  // The Shaman: mail, a staff (no wands, as WoW's) and an off-hand orb.
  shaman: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'ranged', 'orb'], weapons: ['staff'] },
  // The Druid: leather, one-handed maces and daggers (Bear Form) and two-handed maces and polearms (Cat Form).
  druid: { kinds: ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet', 'one', 'two'], weapons: ['mace', 'dagger', 'spear'] },
};
/** The fighting styles a melee class can learn (the Warrior's three; the Rogue no two-handers; the Paladin never dual
 *  wields; the Druid's two styles are his forms, Bear and Cat). */
export const STYLES_OF: Partial<Record<ClassId, Style[]>> = { knight: ['shield', 'two', 'dual'], rogue: ['shield', 'dual'], paladin: ['shield', 'two'], druid: ['shield', 'two'] };
/** The level a class learns a fighting style: two-handed at 10 and dual wield at 16 (the Warrior); the Rogue dual
 *  wields from 10, as WoW's. */
export const styleLevel = (cls: ClassId | undefined, st: Style) => (cls === 'rogue' && st === 'dual' ? 18 : STYLE_LEVEL[st]);
/** A class's names for its styles (the Druid's are his forms). */
export const styleName = (cls: ClassId | undefined, st: Style) => (cls === 'druid' ? DRUID_FORMS[st] ?? STYLE_NAMES[st] : STYLE_NAMES[st]);
/** The slots a class may wear an item in: a one-handed weapon goes in either hand only for a class that dual wields,
 *  and only once it has learnt to (at `level`: `styleLevel`, as the off hand's slot; Steve, 2026-12-18); the
 *  Paladin and the Druid hold it in the main hand alone (shield or two-hander, never a weapon in the off hand). */
export const handsOf = (cls: ClassId, k: ItemKind, level: number): GearSlot[] => (k === 'one' && (!STYLES_OF[cls]?.includes('dual') || level < styleLevel(cls, 'dual')) ? ['main'] : slotsFor(k));
export const DRUID_FORMS: Partial<Record<Style, string>> = { shield: 'Bear Form', two: 'Cat Form' };
/** An item's armour type (armour pieces only; items from before leather are plate). */
export const armourType = (it: Item): ArmourType | undefined => (ARMOUR_KINDS.includes(it.kind) ? it.material ?? 'plate' : undefined);
const ARMOUR_KINDS: ItemKind[] = ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet'];
/** The Archer's quiver slot (the Mage's off-hand orb) opens at level 16 (as the Knight's off hand); none drop before. */
export const QUIVER_LEVEL = 30;
/** Pieces that come later, as WoW's (Steve, 2026-12-18): no helms or shoulders drop (or are a quest's reward) before
 *  these levels. */
export const KIND_LEVEL: Partial<Record<ItemKind, number>> = { head: 20, shoulders: 20 };
/** Whether a kind of piece can drop for a character of `level` (two-handers once learned, quivers and orbs once their
 *  slot opens, helms and shoulders from KIND_LEVEL). */
const dropsAt = (k: ItemKind, level: number) => (k !== 'two' || level >= STYLE_LEVEL.two) && (k !== 'quiver' && k !== 'orb' || level >= QUIVER_LEVEL) && level >= (KIND_LEVEL[k] ?? 0);
/** Whether a class can wear or wield an item (at a level: a quiver from QUIVER_LEVEL). */
export function usable(cls: ClassId, it: Item, level = 99): boolean {
  if ((it.kind === 'quiver' || it.kind === 'orb') && level < QUIVER_LEVEL) return false;
  const g = CLASS_GEAR[cls];
  if (!g.kinds.includes(it.kind)) return false;
  if (it.weapon && !g.weapons.includes(it.weapon)) return false;
  const a = armourType(it);
  return !a || a === ARMOUR_OF[cls];
}
/** Why a class can't use an item, for its card: "Knight only". */
export const onlyFor = (it: Item): ClassId | null => CLASSES.filter(c => usable(c, it)).length === 1 ? CLASSES.find(c => usable(c, it))! : null;

// ── Stats ──────────────────────────────────────────────────────────────────────────────────────────────────────────
/** The attributes: the character's own from his level, and gear's from its suffixes. */
export type Stat = 'str' | 'sta' | 'agi' | 'spi' | 'int';
export const STAT_NAMES: Record<Stat, string> = { str: 'Strength', sta: 'Stamina', agi: 'Agility', spi: 'Spirit', int: 'Intellect' };
/** What one point of each attribute gives, by class: each class's main attribute (the Knight's Strength, the Archer's
 *  Agility, the Mage's Intellect) gives 1% damage; the other one far less (a Knight's Agility half the crit, an
 *  Archer's Strength or a Mage's Agility a fifth of the damage). Stamina and Spirit are the same for all. Intellect is
 *  only on the Mage's gear (cloth, staves, wands, orbs), and Strength never is. */
export const CLASS_STAT_FX: Record<ClassId, Record<Stat, Effects>> = {
  knight: { str: { damage: 0.01, parry: 0.0005 }, sta: { hp: 2 }, agi: { crit: 0.002, dodge: 0.001 }, spi: { regen: 0.03 }, int: {} },
  archer: { str: { damage: 0.002 }, sta: { hp: 2 }, agi: { damage: 0.01, crit: 0.0015, dodge: 0.0008 }, spi: { regen: 0.03 }, int: {} },
  mage: { str: {}, sta: { hp: 2 }, agi: { damage: 0.002 }, spi: { regen: 0.03 }, int: { damage: 0.01, crit: 0.0015, dodge: 0.0008 } },
  rogue: { str: { damage: 0.002 }, sta: { hp: 2 }, agi: { damage: 0.01, crit: 0.0015, dodge: 0.0008 }, spi: { regen: 0.03 }, int: {} },
  priest: { str: {}, sta: { hp: 2 }, agi: { damage: 0.002 }, spi: { regen: 0.03 }, int: { damage: 0.01, crit: 0.0015, dodge: 0.0008 } },
  warlock: { str: {}, sta: { hp: 2 }, agi: { damage: 0.002 }, spi: { regen: 0.03 }, int: { damage: 0.01, crit: 0.0015, dodge: 0.0008 } },
  paladin: { str: { damage: 0.01, parry: 0.0005 }, sta: { hp: 2 }, agi: { crit: 0.002, dodge: 0.001 }, spi: { regen: 0.03 }, int: {} },
  shaman: { str: {}, sta: { hp: 2 }, agi: { damage: 0.002 }, spi: { regen: 0.03 }, int: { damage: 0.01, crit: 0.0015, dodge: 0.0008 } },
  druid: { str: { damage: 0.002 }, sta: { hp: 2 }, agi: { damage: 0.01, crit: 0.0015, dodge: 0.0008 }, spi: { regen: 0.03 }, int: {} },
};
/** The Knight's (kept as the default). */
export const STAT_FX = CLASS_STAT_FX.knight;
/** Each class's main attribute (the one that grows fastest and gives the damage). */
export const PRIMARY: Record<ClassId, Stat> = { knight: 'str', archer: 'agi', mage: 'int', rogue: 'agi', priest: 'int', warlock: 'int', paladin: 'str', shaman: 'int', druid: 'agi' };
/** Each class's other attribute (the one that grows by 1 a level): the Knight's Agility, the Archer's Strength, the
 *  Mage's Agility. */
/** The attributes a class's Character screen shows, in order. */
export const CLASS_STATS: Record<ClassId, Stat[]> = { knight: ['str', 'sta', 'agi', 'spi'], archer: ['str', 'sta', 'agi', 'spi'], mage: ['int', 'sta', 'agi', 'spi'], rogue: ['str', 'sta', 'agi', 'spi'], priest: ['int', 'sta', 'agi', 'spi'], warlock: ['int', 'sta', 'agi', 'spi'], paladin: ['str', 'sta', 'agi', 'spi'], shaman: ['int', 'sta', 'agi', 'spi'], druid: ['str', 'sta', 'agi', 'spi'] };
/** The character's own attributes from its level, by class: a value at level 1 and a gain per level. Only what's above
 *  the level-1 value has an effect. The main attribute grows by 3 a level, the other one by 1. */
export const CLASS_BASE_STATS: Record<ClassId, Record<Stat, { at1: number; per: number }>> = {
  knight: { str: { at1: 20, per: 3 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 10, per: 0 } },
  archer: { str: { at1: 15, per: 1 }, sta: { at1: 20, per: 2 }, agi: { at1: 20, per: 3 }, spi: { at1: 15, per: 1 }, int: { at1: 10, per: 0 } },
  mage: { str: { at1: 10, per: 0 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 20, per: 3 } },
  rogue: { str: { at1: 15, per: 1 }, sta: { at1: 20, per: 2 }, agi: { at1: 20, per: 3 }, spi: { at1: 15, per: 1 }, int: { at1: 10, per: 0 } },
  priest: { str: { at1: 10, per: 0 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 20, per: 3 } },
  warlock: { str: { at1: 10, per: 0 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 20, per: 3 } },
  paladin: { str: { at1: 20, per: 3 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 10, per: 0 } },
  shaman: { str: { at1: 10, per: 0 }, sta: { at1: 20, per: 2 }, agi: { at1: 15, per: 1 }, spi: { at1: 15, per: 1 }, int: { at1: 20, per: 3 } },
  druid: { str: { at1: 15, per: 1 }, sta: { at1: 20, per: 2 }, agi: { at1: 20, per: 3 }, spi: { at1: 15, per: 1 }, int: { at1: 10, per: 0 } },
};
export const BASE_STATS = CLASS_BASE_STATS.knight;
export const baseStat = (stat: Stat, level: number, cls: ClassId = 'knight') => CLASS_BASE_STATS[cls][stat].at1 + CLASS_BASE_STATS[cls][stat].per * (pace(level) - 1);
/** What the character's level adds through its attributes (the part above level 1). */
export function levelFx(level: number, cls: ClassId = 'knight'): Effects {
  const out: Effects = {}, base = CLASS_BASE_STATS[cls], fx = CLASS_STAT_FX[cls];
  for (const k of Object.keys(base) as Stat[]) for (const [e, x] of Object.entries(fx[k])) {
    const key = e as keyof Effects; out[key] = (out[key] ?? 0) + (x as number) * base[k].per * (pace(level) - 1);
  }
  return out;
}

/** How an attribute reads on an item: "+5 Strength". */
export const statText = (k: Stat, points: number) => `+${points} ${STAT_NAMES[k]}`;

/** The suffixes, and the attributes each splits its points between (shared by armour and weapons). */
export const SUFFIXES: { name: string; stats: Stat[] }[] = [
  { name: 'of Strength', stats: ['str'] }, { name: 'of Stamina', stats: ['sta'] }, { name: 'of Agility', stats: ['agi'] },
  { name: 'of Spirit', stats: ['spi'] }, { name: 'of the Bear', stats: ['str', 'sta'] }, { name: 'of the Tiger', stats: ['str', 'agi'] },
  { name: 'of the Monkey', stats: ['agi', 'sta'] }, { name: 'of the Boar', stats: ['str', 'spi'] }, { name: 'of the Whale', stats: ['sta', 'spi'] },
  { name: 'of the Wolf', stats: ['agi', 'spi'] },
];
/** The Mage's gear's suffixes (cloth, staves, wands, orbs): the same pool with Intellect for Strength, under WoW's names
 *  for them (of the Eagle for the Bear, of the Falcon for the Tiger, of the Owl for the Boar). */
export const MAGE_SUFFIXES: { name: string; stats: Stat[] }[] = [
  { name: 'of Intellect', stats: ['int'] }, { name: 'of Stamina', stats: ['sta'] }, { name: 'of Agility', stats: ['agi'] },
  { name: 'of Spirit', stats: ['spi'] }, { name: 'of the Eagle', stats: ['int', 'sta'] }, { name: 'of the Falcon', stats: ['int', 'agi'] },
  { name: 'of the Monkey', stats: ['agi', 'sta'] }, { name: 'of the Owl', stats: ['int', 'spi'] }, { name: 'of the Whale', stats: ['sta', 'spi'] },
  { name: 'of the Wolf', stats: ['agi', 'spi'] },
];

// ── Gear classes (every five levels) ──────────────────────────────────────────────────────────────────────────────
export const BRACKETS = ['Recruit\'s', 'Greenforged', 'Crimson Vigil', 'Highguard', 'Gravebone', 'Iron Vow'];
/** The Paladin's: the Warrior's, but the last class his own (Sunforged, after WoW's Lightforge, as Iron Vow is after Valor). */
export const PALADIN_BRACKETS = [...BRACKETS.slice(0, 5), 'Sunforged'];
/** Leather's, and the Archer's weapons'. */
export const LEATHER_BRACKETS = ['Scout\'s', 'Redmask', 'Serpentcoil', 'Tyranthide', 'Ossuary', 'Nightstitch'];
/** The Hunter's and the Druid's leather: the shared sets, then each one's own Tier 0 at 26-30. */
export const HUNTER_BRACKETS = [...LEATHER_BRACKETS.slice(0, 5), 'Wildtracker'];
export const DRUID_BRACKETS = [...LEATHER_BRACKETS.slice(0, 5), 'Feathermantle'];
/** Cloth's, and the Mage's weapons' (after WoW's best-remembered cloth sets; docs/mechanics.md). */
export const CLOTH_BRACKETS = ['Linen', 'Skysilk', 'Duskweave', 'Umbral', 'Boneshroud', 'Spellwarden\'s'];
/** The Priest's and the Warlock's cloth: the shared sets, then each one's own Tier 0 at 26-30. */
export const PRIEST_BRACKETS = [...CLOTH_BRACKETS.slice(0, 5), 'Faithful'];
export const WARLOCK_BRACKETS = [...CLOTH_BRACKETS.slice(0, 5), 'Nightwhisper'];
/** Mail's (the Shaman's). */
export const MAIL_BRACKETS = ['Ringmail', 'Chainmail', 'Scalemail', 'Banded', 'Wyrmscale', 'Stormcaller\'s'];
/** Which class an item level belongs to: 1–5 Recruit's, 6–10 Iron … 26–30 Champion's. */
export const bracketOf = (level: number) => Math.max(0, Math.min(BRACKETS.length - 1, Math.floor((level - 1) / 10)));
/** Base names. */
type ArmourKind = Exclude<ItemKind, 'one' | 'two' | 'ranged' | 'quiver' | 'orb' | 'junk'>;
const NOUNS: Record<ArmourKind, string> = { head: 'Helm', shoulders: 'Pauldrons', chest: 'Breastplate', hands: 'Gauntlets', legs: 'Legplates', feet: 'Sabatons', shield: 'Shield' };
const LEATHER_NOUNS: Record<ArmourKind, string> = { head: 'Hood', shoulders: 'Shoulderpads', chest: 'Jerkin', hands: 'Gloves', legs: 'Breeches', feet: 'Boots', shield: 'Shield' };
const CLOTH_NOUNS: Record<ArmourKind, string> = { head: 'Cowl', shoulders: 'Mantle', chest: 'Robe', hands: 'Gloves', legs: 'Leggings', feet: 'Slippers', shield: 'Shield' };
const MAIL_NOUNS: Record<ArmourKind, string> = { head: 'Coif', shoulders: 'Spaulders', chest: 'Hauberk', hands: 'Gauntlets', legs: 'Leggings', feet: 'Greaves', shield: 'Shield' };
const ONE_NOUNS: Partial<Record<WeaponType, string>> = { sword: 'Sword', axe: 'Axe', mace: 'Mace', spear: 'Spear', dagger: 'Dagger', bow: 'Bow', crossbow: 'Crossbow', staff: 'Staff', wand: 'Wand' };
const TWO_NOUNS: Partial<Record<WeaponType, string>> = { sword: 'Greatsword', axe: 'Greataxe', mace: 'Maul', spear: 'Spear' };
/** Whose an item is, by what it's made of: the Archer's (leather, bows, crossbows, quivers), the Mage's (cloth,
 *  staves, wands, orbs), or the Knight's (named by plate's classes). */
export const ownerOf = (kind: ItemKind, weapon?: WeaponType, material?: ArmourType): ClassId =>
  material === 'mail' ? 'shaman' : material === 'leather' || weapon === 'bow' || weapon === 'crossbow' || kind === 'quiver' ? 'archer'
    : material === 'cloth' || weapon === 'staff' || weapon === 'wand' || kind === 'orb' ? 'mage' : 'knight';
/** Each class's gear's classes (the words before the piece). */
export const BRACKETS_OF: Record<ClassId, string[]> = { knight: BRACKETS, archer: HUNTER_BRACKETS, mage: CLOTH_BRACKETS, rogue: LEATHER_BRACKETS, priest: PRIEST_BRACKETS, warlock: WARLOCK_BRACKETS, paladin: PALADIN_BRACKETS, shaman: MAIL_BRACKETS, druid: DRUID_BRACKETS };
/** Whose bracket names a piece takes: its owner's, but a Paladin's plate is his own (Sunforged), and a Rogue's or a
 *  Druid's leather theirs (Nightstitch, Feathermantle) where the Hunter's is Wildtracker, and a Priest's or a Warlock's
 *  cloth theirs (Faithful, Nightwhisper) where the Mage's is Spellwarden's. */
const namer = (owner: ClassId, cls?: ClassId): ClassId =>
  owner === 'knight' && cls === 'paladin' ? 'paladin' : owner === 'archer' && (cls === 'rogue' || cls === 'druid') ? cls
    : owner === 'mage' && (cls === 'priest' || cls === 'warlock') ? cls : owner;
/** A piece's plain name: its class (bracket), then the piece. `cls`, who it drops for: the Paladin's plate and weapons
 *  take his own last class's name (Sunforged) where the Warrior's are Iron Vow; likewise leather (namer). */
export const baseName = (kind: ItemKind, level: number, weapon?: WeaponType, material?: ArmourType, cls?: ClassId) =>
  `${BRACKETS_OF[namer(ownerOf(kind, weapon, material), cls)][bracketOf(level)]} ${kind === 'quiver' ? 'Quiver' : kind === 'orb' ? 'Orb' : kind === 'one' || kind === 'ranged' ? ONE_NOUNS[weapon!] : kind === 'two' ? TWO_NOUNS[weapon!] : (material === 'leather' ? LEATHER_NOUNS : material === 'cloth' ? CLOTH_NOUNS : material === 'mail' ? MAIL_NOUNS : NOUNS)[kind as ArmourKind]}`;

/** A blue's name: its own, from the class's word and a word for the piece ("Gravewatch Helm", "Bonesplitter"). */
const ROOTS = [
  ['Gloom', 'Thorn', 'Moss', 'Oak', 'Bramble', 'Fern'],
  ['Grave', 'Bone', 'Marrow', 'Cairn', 'Ash', 'Dusk'],
  ['Stone', 'Ruin', 'Crown', 'Rubble', 'Pillar', 'Flint'],
  ['Storm', 'Thunder', 'Zephyr', 'Squall', 'Tempest', 'Sky'],
  ['Frost', 'Dread', 'Blood', 'Wraith', 'Grim', 'Night'],
  ['Dawn', 'Sun', 'King', 'Glory', 'Oath', 'Star'],
];
const TAILS = ['warden', 'heart', 'bound', 'watch', 'guard', 'crest', 'forged', 'vein', 'wake', 'born'];
const BLUE_NOUNS: Record<ArmourKind, string[]> = {
  head: ['Helm', 'Visor', 'Greathelm'], shoulders: ['Pauldrons', 'Mantle', 'Spaulders'], chest: ['Cuirass', 'Breastplate', 'Carapace'],
  hands: ['Gauntlets', 'Grips', 'Fists'], legs: ['Greaves', 'Legguards', 'Legplates'], feet: ['Sabatons', 'Treads', 'Stompers'], shield: ['Aegis', 'Bulwark', 'Ward'],
};
const BLUE_LEATHER: Record<ArmourKind, string[]> = {
  head: ['Hood', 'Cowl', 'Mask'], shoulders: ['Shoulderpads', 'Mantle', 'Spaulders'], chest: ['Jerkin', 'Tunic', 'Vest'],
  hands: ['Gloves', 'Grips', 'Handwraps'], legs: ['Breeches', 'Leggings', 'Trousers'], feet: ['Boots', 'Treads', 'Footpads'], shield: ['Ward'],
};
const BLUE_MAIL: Record<ArmourKind, string[]> = {
  head: ['Coif', 'Headguard', 'Helm'], shoulders: ['Spaulders', 'Mantle', 'Shoulderguards'], chest: ['Hauberk', 'Chain', 'Vest'],
  hands: ['Gauntlets', 'Grips', 'Handguards'], legs: ['Leggings', 'Legguards', 'Kilt'], feet: ['Greaves', 'Boots', 'Treads'], shield: ['Ward'],
};
const BLUE_CLOTH: Record<ArmourKind, string[]> = {
  head: ['Cowl', 'Circlet', 'Hood'], shoulders: ['Mantle', 'Amice', 'Shoulders'], chest: ['Robe', 'Vestments', 'Raiment'],
  hands: ['Gloves', 'Handwraps', 'Mitts'], legs: ['Leggings', 'Pants', 'Trousers'], feet: ['Slippers', 'Sandals', 'Footwraps'], shield: ['Ward'],
};
const WEAPON_TAILS: Record<WeaponType, string[]> = {
  sword: ['reaver', 'fang', 'edge', 'brand'], axe: ['splitter', 'cleaver', 'bite', 'hewer'],
  mace: ['breaker', 'crusher', 'smasher', 'fall'], spear: ['piercer', 'lance', 'spire', 'thorn'], dagger: ['shiv', 'stiletto', 'sting', 'whisper'],
  bow: ['string', 'flight', 'song', 'reach'], crossbow: ['bolt', 'quarrel', 'striker', 'shot'],
  staff: ['staff', 'spire', 'stave', 'rod'], wand: ['wand', 'spark', 'gleam', 'twig'],
};

// ── Bases ─────────────────────────────────────────────────────────────────────────────────────────────────────────
/** Gear grows ×1.5 every six item levels, like the character's power and the mobs' health. */
export const levelScale = (level: number) => Math.pow(1.5, (pace(level) - 1) / 6);
/** Base armour: a piece's share of a set (the chest most), × 8 × the level's scale. A shield counts only in the sword
 *  and shield style. */
export const ARMOUR_SHARE: Partial<Record<ItemKind, number>> = { chest: 1, legs: 0.8, head: 0.6, shoulders: 0.6, hands: 0.5, feet: 0.5, shield: 1.2 };
export const ARMOUR_BASE = 8;
/** Leather gives this much of plate's armour (the Archer fights more from range), and so does cloth (the Mage fights
 *  from the same range: her twin). */
export const LEATHER_ARMOUR = 0.6;
export const CLOTH_ARMOUR = 0.6;
/** Mail (the Shaman's): between leather and plate. */
export const MAIL_ARMOUR = 0.8;
export const armourFor = (kind: ItemKind, level: number, material: ArmourType = 'plate') => Math.round((ARMOUR_SHARE[kind] ?? 0) * ARMOUR_BASE * levelScale(level) * (material === 'leather' ? LEATHER_ARMOUR : material === 'cloth' ? CLOTH_ARMOUR : material === 'mail' ? MAIL_ARMOUR : 1));
/** A weapon's damage rating (what the item shows): 10 × the level's scale. */
export const ratingFor = (level: number) => Math.round(10 * levelScale(level));

/** Loot: how often a cleared camp drops an item, quests' rewards, blues' chance and points, and an item's stat points
 *  by level. Weapons carry more (the active style's weapons add up to 2.6 items' worth whichever style). */
export const LOOT = {
  campChance: (level: number) => (level <= 20 ? 0.2 : 0.15), // (by your level: more in the first two tiers, short as they are)
  starterBelow: 10, // quests below this level reward a Recruit's piece you're missing (the first set, collected while it lasts)
  quest: 1, blueChance: 0.1, // blueChance: a camp's green is a blue instead (Steve 2026-12-18: blues only from mobs, never quests)
  blue: 1.5, reach: 2.6, rewardAfter: 1.6, // rewardAfter: s till a quest's reward comes to you
  budget: (level: number) => 1 + Math.round(pace(level) * 0.6),
  weight: { one: 1.3, shield: 1.3, two: 2.6, ranged: 1.3, quiver: 0.5, orb: 0.5 } as Partial<Record<ItemKind, number>>, // (a quiver or an orb: half an item's points)
  /** Drops are all made for your own class (armour of your type, your weapons). Each kind of piece you don't yet hold in
   *  the class (bracket) dropping is `missing` times as likely, so a tier's set fills in before the next. */
  missing: 3,
};
/** The best class (bracket) of each kind of piece among `items` that `cls` can use (worn and in the bag), for drops to
 *  fill in what's missing. */
export function haveOf(items: (Item | undefined)[], cls: ClassId): Partial<Record<ItemKind, number>> {
  const out: Partial<Record<ItemKind, number>> = {};
  for (const it of items) if (it && usable(cls, it)) out[it.kind] = Math.max(out[it.kind] ?? -1, heldBracket(it));
  return out;
}
/** How often each kind drops, by class (each class's own kinds). */
const DROPS: Record<ClassId, [ItemKind, number][]> = {
  knight: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['one', 1.3], ['shield', 0.7], ['two', 1]],
  archer: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['ranged', 1.8], ['quiver', 1]],
  mage: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['ranged', 1.8], ['orb', 1]],
  rogue: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['one', 2]],
  priest: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['ranged', 1.8], ['orb', 1]],
  warlock: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['ranged', 1.8], ['orb', 1]],
  paladin: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['one', 1.3], ['shield', 0.7], ['two', 1]],
  shaman: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['ranged', 1.8], ['orb', 1]],
  druid: [['head', 1], ['shoulders', 1], ['chest', 1], ['hands', 1], ['legs', 1], ['feet', 1], ['one', 1.5], ['two', 1.5]],
};

/** The epic Best-in-Slot sets (Steve, 2026-12-15): one named purple set a class, one piece of each kind it wears,
 *  item level 30, fixed stats (the best there is). Diablo III-style, they drop only at level 30: any mob you kill
 *  (`kill`), a rare elite (`rare`), or a quest offered at level 30 (`quest`: one of its three rewards is the piece);
 *  a piece you hold (worn, in the bag or picked up this run) is out of the pool, so none drops twice. */
export const EPIC = { level: 60, kill: 0.004, rare: 0.1, quest: 0.05, budget: 2, bracket: 6 };
export const EPIC_SETS: Record<ClassId, { name: string; pieces: Partial<Record<ItemKind, { name: string; weapon?: WeaponType }>> }> = {
  knight: { name: 'Battlegear of the Ashen Crown', pieces: { head: { name: 'Ashen Crown Greathelm' }, shoulders: { name: 'Ashen Crown Pauldrons' }, chest: { name: 'Ashen Crown Breastplate' }, hands: { name: 'Ashen Crown Gauntlets' }, legs: { name: 'Ashen Crown Legplates' }, feet: { name: 'Ashen Crown Sabatons' }, one: { name: 'Kingsbane, Blade of the Ashen Crown', weapon: 'sword' }, shield: { name: 'Bulwark of the Ashen Crown' }, two: { name: 'Ashfall, Warhammer of the Ashen Crown', weapon: 'mace' } } },
  archer: { name: "Stormrunner's Harness", pieces: { head: { name: "Stormrunner's Mask" }, shoulders: { name: "Stormrunner's Spaulders" }, chest: { name: "Stormrunner's Tunic" }, hands: { name: "Stormrunner's Grips" }, legs: { name: "Stormrunner's Leggings" }, feet: { name: "Stormrunner's Treads" }, ranged: { name: 'Thunderstring, Bow of the Stormrunner', weapon: 'bow' }, quiver: { name: "Stormrunner's Quiver" } } },
  mage: { name: 'Regalia of the Starweaver', pieces: { head: { name: 'Starweaver Circlet' }, shoulders: { name: 'Starweaver Mantle' }, chest: { name: 'Starweaver Robe' }, hands: { name: 'Starweaver Gloves' }, legs: { name: 'Starweaver Leggings' }, feet: { name: 'Starweaver Slippers' }, ranged: { name: 'Astralis, Staff of the Starweaver', weapon: 'staff' }, orb: { name: 'Heart of the Starweaver' } } },
  rogue: { name: 'Shadowveil Garb', pieces: { head: { name: 'Shadowveil Hood' }, shoulders: { name: 'Shadowveil Shoulderpads' }, chest: { name: 'Shadowveil Jerkin' }, hands: { name: 'Shadowveil Gloves' }, legs: { name: 'Shadowveil Breeches' }, feet: { name: 'Shadowveil Boots' }, one: { name: 'Nightsting, Fang of the Shadowveil', weapon: 'dagger' } } },
  priest: { name: "Vestments of the Dawnchoir", pieces: { head: { name: "Dawnchoir Circlet" }, shoulders: { name: "Dawnchoir Mantle" }, chest: { name: "Dawnchoir Robe" }, hands: { name: "Dawnchoir Handwraps" }, legs: { name: "Dawnchoir Leggings" }, feet: { name: "Dawnchoir Sandals" }, ranged: { name: 'Lightbinder, Staff of the Dawnchoir', weapon: 'staff' }, orb: { name: 'Hymn of the Dawnchoir' } } },
  warlock: { name: "Raiment of the Hollow Pact", pieces: { head: { name: "Hollow Pact Horns" }, shoulders: { name: "Hollow Pact Mantle" }, chest: { name: "Hollow Pact Robe" }, hands: { name: "Hollow Pact Gloves" }, legs: { name: "Hollow Pact Leggings" }, feet: { name: "Hollow Pact Slippers" }, ranged: { name: 'Soulwick, Staff of the Hollow Pact', weapon: 'staff' }, orb: { name: 'Bound Heart of the Hollow Pact' } } },
  paladin: { name: "Battlegear of the Sunward Oath", pieces: { head: { name: "Sunward Oath Helm" }, shoulders: { name: "Sunward Oath Spaulders" }, chest: { name: "Sunward Oath Breastplate" }, hands: { name: "Sunward Oath Gauntlets" }, legs: { name: "Sunward Oath Legplates" }, feet: { name: "Sunward Oath Sabatons" }, one: { name: 'Dawnmaul, Hammer of the Sunward Oath', weapon: 'mace' }, shield: { name: 'Aegis of the Sunward Oath' }, two: { name: 'Dawnforge, Greathammer of the Sunward Oath', weapon: 'mace' } } },
  shaman: { name: "Earthcaller Regalia", pieces: { head: { name: "Earthcaller Headdress" }, shoulders: { name: "Earthcaller Pauldrons" }, chest: { name: "Earthcaller Hauberk" }, hands: { name: "Earthcaller Gauntlets" }, legs: { name: "Earthcaller Legguards" }, feet: { name: "Earthcaller Boots" }, ranged: { name: 'Stormroot, Staff of the Earthcaller', weapon: 'staff' }, orb: { name: 'Totem Heart of the Earthcaller' } } },
  druid: { name: "Grovewarden Raiment", pieces: { head: { name: "Grovewarden Cowl" }, shoulders: { name: "Grovewarden Spaulders" }, chest: { name: "Grovewarden Vest" }, hands: { name: "Grovewarden Gloves" }, legs: { name: "Grovewarden Kilt" }, feet: { name: "Grovewarden Boots" }, one: { name: 'Thornclaw, Mace of the Grovewarden', weapon: 'mace' }, two: { name: 'Moonbough, Greatmaul of the Grovewarden', weapon: 'mace' } } },
};
/** The class (bracket) an item counts as when filling in sets: an epic its own, above every other. */
export const heldBracket = (it: Item) => it.rarity === 'epic' ? EPIC.bracket : bracketOf(it.level);
/** The epic pieces of a class's set still to find: those it doesn't hold (`have`: haveOf), less any in `skip`. */
export const epicsLeft = (cls: ClassId, have: Partial<Record<ItemKind, number>> = {}, skip: ItemKind[] = []): ItemKind[] =>
  (Object.keys(EPIC_SETS[cls].pieces) as ItemKind[]).filter(k => (have[k] ?? -1) < EPIC.bracket && !skip.includes(k));
/** A piece of a class's epic set: item level 30, `EPIC.budget` × a green's points in its main attribute and Stamina
 *  (60/40), a weapon's or armour's base of the level. */
export function epicItem(cls: ClassId, kind: ItemKind, id: number): Item {
  const p = EPIC_SETS[cls].pieces[kind]!, level = EPIC.level, material: ArmourType | undefined = ARMOUR_KINDS.includes(kind) ? ARMOUR_OF[cls] : undefined;
  const points = Math.round(LOOT.budget(level) * (LOOT.weight[kind] ?? 1) * EPIC.budget), main = Math.round(points * 0.6);
  const item: Item = { id, kind, name: p.name, level, rarity: 'epic', suffixes: [], stats: { [PRIMARY[cls]]: main, sta: points - main } };
  if (p.weapon) { item.weapon = p.weapon; item.damage = ratingFor(level); }
  if (material && material !== 'plate') item.material = material;
  if (ARMOUR_SHARE[kind]) item.armour = armourFor(kind, level, material);
  return item;
}

export type Rarity = 'poor' | 'green' | 'blue' | 'epic';
export interface Item {
  id: number; kind: ItemKind; name: string; level: number; rarity?: Rarity;
  weapon?: WeaponType; // weapons: sword, axe, mace, spear, bow, crossbow, staff or wand
  material?: ArmourType; // armour pieces: plate (the default: items from before leather), leather or cloth
  armour?: number; // armour pieces and shields: base armour
  damage?: number; // weapons: damage rating
  suffixes: string[]; // one (green) or two (blue)
  stats: Partial<Record<Stat, number>>; // attribute points, from the suffixes
  value?: number; // junk: what a merchant pays for it, in copper (gear's is worked out: sellPrice)
  icon?: string; // junk: its icon (`j_*` in src/ui/gameIcons.ts)
}
/** What a merchant pays for an item, in copper (MONEY): junk its own worth; gear by its item level and rarity. */
export const sellPrice = (it: Item) => it.kind === 'junk' ? it.value ?? 1
  : Math.max(1, Math.round(MONEY.green(it.level) * (it.rarity === 'poor' ? MONEY.poor : it.rarity === 'blue' ? MONEY.blue : it.rarity === 'epic' ? MONEY.epic : 1)));
/** Rarity colours, WoW-style: green uncommon, blue rare. */
export const RARITY_COLOUR: Record<Rarity, number> = { poor: 0x9d9d9d, green: 0x1eff00, blue: 0x2a8cff, epic: 0xa335ee };
/** What a new character starts with: a poor (grey) sword and shield (the Knight), bow (the Archer) or wand (the Mage). */
export const starterGear = (cls: ClassId = 'knight'): Partial<Record<GearSlot, Item>> => cls === 'shaman' ? {
  ranged: { id: 2, kind: 'ranged', name: 'Gnarled Staff', level: 1, rarity: 'poor', weapon: 'staff', damage: ratingFor(1), suffixes: [], stats: {} },
} : cls === 'paladin' ? {
  main: { id: 1, kind: 'one', name: 'Worn Mace', level: 1, rarity: 'poor', weapon: 'mace', damage: ratingFor(1), suffixes: [], stats: {} },
  shield: { id: 2, kind: 'shield', name: 'Battered Buckler', level: 1, rarity: 'poor', armour: Math.round(armourFor('shield', 1) * 0.6), suffixes: [], stats: {} },
} : cls === 'druid' ? {
  main: { id: 1, kind: 'one', name: 'Worn Mace', level: 1, rarity: 'poor', weapon: 'mace', damage: ratingFor(1), suffixes: [], stats: {} },
} : isCaster(cls) ? {
  ranged: { id: 2, kind: 'ranged', name: 'Cracked Wand', level: 1, rarity: 'poor', weapon: 'wand', damage: ratingFor(1), suffixes: [], stats: {} },
} : cls === 'rogue' ? {
  main: { id: 1, kind: 'one', name: 'Worn Dagger', level: 1, rarity: 'poor', weapon: 'dagger', damage: ratingFor(1), suffixes: [], stats: {} },
} : cls === 'archer' ? {
  ranged: { id: 2, kind: 'ranged', name: 'Warped Shortbow', level: 1, rarity: 'poor', weapon: 'bow', damage: ratingFor(1), suffixes: [], stats: {} },
} : {
  main: { id: 1, kind: 'one', name: 'Worn Shortsword', level: 1, rarity: 'poor', weapon: 'sword', damage: ratingFor(1), suffixes: [], stats: {} },
  shield: { id: 2, kind: 'shield', name: 'Battered Buckler', level: 1, rarity: 'poor', armour: Math.round(armourFor('shield', 1) * 0.6), suffixes: [], stats: {} },
};

/** Roll an item (a green unless asked for a blue) on run level `run`: item levels span the six character levels that
 *  run level is meant for (run level 1: item levels 1–6, run level 2: 7–12…). Returns the item and the new seed. */
/** The set to collect at `level` (the Character screen's counter): your level's class (bracket) of gear, and how many of
 *  the kinds that drop for you then you hold in it or better (worn or in the bag). */
export function setProgress(items: (Item | undefined)[], cls: ClassId, level: number): { name: string; have: number; of: number } {
  const b = bracketOf(level), have = haveOf(items, cls);
  const kinds = DROPS[cls].map(([k]) => k).filter(k => dropsAt(k, level));
  return { name: BRACKETS_OF[cls][b], have: kinds.filter(k => (have[k] ?? -1) >= b).length, of: kinds.length };
}
/** `charLevel`: two-handed weapons only drop once you can use them (two-handed is learned at level 10). `cls`: whose
 *  run it is: every drop is made for that class. `have`: the best class of each kind you hold (haveOf): kinds missing
 *  in the dropping item's class come `LOOT.missing` times as often. */
export function rollItem(seed: number, base: number, id: number, rarity: Rarity = 'green', charLevel = 99, cls: ClassId = 'knight', have?: Partial<Record<ItemKind, number>>, starter = false): [Item, number] {
  let s = seed;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const pick = <T>(xs: T[]) => xs[Math.floor(r() * xs.length)];
  const forCls = cls;
  const rolled = Math.min(30, Math.max(1, base) + Math.floor(r() * 6)); // (from the bottom of the mobs' band: mobBase)
  const level = starter ? Math.min(rolled, LOOT.starterBelow - 1) : rolled; // (`starter`: a Recruit's piece, one you're missing if any)
  const want = bracketOf(level);
  const all = DROPS[forCls].filter(([k]) => dropsAt(k, charLevel));
  const missing = all.filter(([k]) => have && (have[k] ?? -1) < want);
  const drops = starter && missing.length ? missing : all.map(([k, x]): [ItemKind, number] => [k, x * (have && (have[k] ?? -1) < want ? LOOT.missing : 1)]);
  let w = r() * drops.reduce((a, [, x]) => a + x, 0), kind: ItemKind = 'head';
  for (const [k, x] of drops) { if ((w -= x) < 0) { kind = k; break; } }
  const mine = (xs: WeaponType[]) => xs.filter(x => CLASS_GEAR[forCls].weapons.includes(x));
  const weapon = kind === 'one' ? pick(mine(ONE_TYPES)) : kind === 'two' ? pick(mine(TWO_TYPES)) : kind === 'ranged' ? pick(mine(RANGED_TYPES)) : undefined;
  const material: ArmourType | undefined = ARMOUR_KINDS.includes(kind) ? ARMOUR_OF[forCls] : undefined;
  const points = Math.max(1, Math.round(LOOT.budget(level) * (LOOT.weight[kind] ?? 1) * (rarity === 'blue' ? LOOT.blue : 1)));
  // The suffixes: one, or two different ones, each with an even share of the points, split between its attributes
  // (35–65% to the first).
  const pool = PRIMARY[forCls] === 'int' ? MAGE_SUFFIXES : SUFFIXES; // (the casters' gear: Intellect for Strength)
  const sufs = [pick(pool)];
  if (rarity === 'blue') { let b = pick(pool); while (b === sufs[0]) b = pick(pool); sufs.push(b); }
  const stats: Partial<Record<Stat, number>> = {};
  sufs.forEach((suf, i) => {
    const share = rarity === 'blue' ? (i === 0 ? Math.ceil(points / 2) : Math.floor(points / 2)) : points;
    if (suf.stats.length === 1) { stats[suf.stats[0]] = (stats[suf.stats[0]] ?? 0) + share; return; }
    const a = Math.min(share, Math.max(1, Math.round(share * (0.35 + r() * 0.3))));
    stats[suf.stats[0]] = (stats[suf.stats[0]] ?? 0) + a;
    if (share - a > 0) stats[suf.stats[1]] = (stats[suf.stats[1]] ?? 0) + share - a;
  });
  const b = bracketOf(level);
  const name = rarity === 'blue'
    ? weapon ? `${pick(ROOTS[b])}${pick(WEAPON_TAILS[weapon])}` : kind === 'quiver' ? `${pick(ROOTS[b])}${pick(['fletch', 'flight', 'feather', 'shaft'])} Quiver`
      : kind === 'orb' ? `${pick(ROOTS[b])}${pick(['glow', 'light', 'heart', 'eye'])} Orb` : `${pick(ROOTS[b])}${pick(TAILS)} ${pick((material === 'leather' ? BLUE_LEATHER : material === 'cloth' ? BLUE_CLOTH : material === 'mail' ? BLUE_MAIL : BLUE_NOUNS)[kind as ArmourKind])}`
    : `${baseName(kind, level, weapon, material, forCls)} ${sufs[0].name}`;
  const item: Item = { id, kind, name, level, suffixes: sufs.map(x => x.name), stats };
  if (rarity === 'blue') item.rarity = 'blue';
  if (weapon) { item.weapon = weapon; item.damage = ratingFor(level); }
  if (material === 'leather' || material === 'cloth' || material === 'mail') item.material = material;
  if (ARMOUR_SHARE[kind]) item.armour = armourFor(kind, level, material);
  return [item, s];
}

/** An item's attributes (and base armour) as effects, for a class (what each attribute gives depends on it). */
export function itemFx(it: Item, cls: ClassId = 'knight'): Effects {
  const out: Effects = {};
  const add = (e: Effects, n: number) => { for (const [k, x] of Object.entries(e)) out[k as keyof Effects] = (out[k as keyof Effects] ?? 0) + (x as number) * n; };
  for (const [k, v] of Object.entries(it.stats)) add(CLASS_STAT_FX[cls][k as Stat] ?? {}, v as number);
  if (it.armour) add({ armour: 1 }, it.armour);
  return out;
}
const sum = (fxs: Effects[]) => { const out: Effects = {}; for (const e of fxs) for (const [k, x] of Object.entries(e)) out[k as keyof Effects] = (out[k as keyof Effects] ?? 0) + (x as number); return out; };

/** What a style fights with: its weapons' stats, the weapon type that sets the swings, and the damage rating (both
 *  weapons' average when dual wielding). With no weapon in the main hand he uses his own sword (a Recruit's Sword's
 *  rating at level 1) and his own shield. */
export interface StyleKit { fx: Effects; weapon: WeaponType; rating: number; off?: WeaponType; block?: number }
/** The Archer's or Mage's ranged weapon: its type (bow, crossbow, staff or wand) and damage rating. */
export interface RangedKit { weapon: WeaponType; rating: number }
/** Everything worn, as the run needs it: the class, the armour's effects (and the ranged weapon's attributes, worn in
 *  every style), each available style, and the ranged weapon. */
export interface Kit { cls?: ClassId; armour: Effects; styles: Partial<Record<Style, StyleKit>>; ranged?: RangedKit }
export const OWN_RATING = ratingFor(1);
/** A shield's chance to block: 10%, +1% for each class above Recruit's (his own shield counts as Recruit's). */
export const SHIELD_BLOCK = { base: 0.1, per: 0.01 };
/** Only what the class can use counts (anything else worn, from an old save, is ignored). */
export function kitOf(worn: Partial<Record<GearSlot, Item>>, cls: ClassId = 'knight', level = 99): Kit {
  const ok = (it: Item | undefined) => (it && usable(cls, it) ? it : undefined), fx = (it: Item) => itemFx(it, cls);
  const ranged = ok(worn.ranged);
  const armour = sum([...ARMOUR_SLOTS.map(s => ok(worn[s])), ranged, worn.quiver && usable(cls, worn.quiver, level) ? worn.quiver : undefined].filter((x): x is Item => !!x).map(fx)); // (her bow and quiver, or staff and orb: worn in every style)
  if (isRanged(cls)) {
    // The Archer (and the Mage): one style (no melee weapons), her bow (or crossbow, staff, wand) its weapon.
    const r: RangedKit = { weapon: ranged?.weapon ?? (cls === 'shaman' ? 'staff' : isCaster(cls) ? 'wand' : 'bow'), rating: ranged?.damage ?? OWN_RATING };
    return { cls, armour, styles: { shield: { fx: {}, weapon: r.weapon, rating: r.rating, block: 0 } }, ranged: r };
  }
  const main = ok(worn.main), off = ok(worn.off), shield = ok(worn.shield), two = ok(worn.two);
  const own: WeaponType = cls === 'paladin' || cls === 'druid' ? 'mace' : 'sword';
  const styles: Kit['styles'] = {
    shield: { fx: sum([main, shield].filter((x): x is Item => !!x).map(fx)), weapon: main?.weapon ?? own, rating: main?.damage ?? OWN_RATING, block: NO_BLOCK.includes(cls) ? 0 : SHIELD_BLOCK.base + SHIELD_BLOCK.per * (shield ? bracketOf(shield.level) : 0) }, // (the Rogue: one blade, no shield, no block)
  };
  if (two) styles.two = { fx: fx(two), weapon: two.weapon ?? 'sword', rating: two.damage ?? OWN_RATING };
  if (off) styles.dual = { fx: sum([main, off].filter((x): x is Item => !!x).map(fx)), weapon: main?.weapon ?? own, off: off.weapon ?? own, rating: Math.round(((main?.damage ?? OWN_RATING) + (off.damage ?? OWN_RATING)) / 2) };
  for (const st of STYLES) if (!(STYLES_OF[cls] ?? STYLES).includes(st)) delete styles[st]; // (the Rogue: no two-handers; the Paladin and Druid: never two weapons at once)
  return { cls, armour, styles };
}
/** The effects of what's worn in a style. */
export const gearFxOf = (kit: Kit, style: Style): Effects => sum([kit.armour, kit.styles[style]?.fx ?? kit.styles.shield!.fx]);
/** The styles you can switch between, in order (sword and shield always; two-handed from level 10, dual wield from 18). */
export const stylesOf = (kit: Kit, level = 99): Style[] => STYLES.filter(s => kit.styles[s] && level >= styleLevel(kit.cls, s));

/** An item's attributes, for showing: "+5 Strength, +3 Stamina". */
export const statLine = (it: Item) => (Object.entries(it.stats) as [Stat, number][]).map(([k, v]) => statText(k, v)).join(', ');
/** Its base line: "48 Armour" or "Damage 14". */
export const baseLine = (it: Item) => (it.damage ? `Damage ${it.damage}` : it.armour ? `${it.armour} Armour` : '');
/** A rough worth, for comparing items in the same slot. */
export const score = (it: Item) => Object.values(it.stats).reduce((a, b) => a + b, 0) + (it.armour ?? 0) / 3 + (it.damage ?? 0) / 2;

/** Items saved before plate (a single weapon slot), or with this morning's direct stats: the same item in today's
 *  terms: its slot (the old weapon slot is the main hand), item level and points, as attributes (Damage → Strength,
 *  Health → Stamina, Crit → Agility, Regen → Spirit; armour, damage reduction and block → Stamina, attack speed and crit
 *  damage → Agility, stagger → Strength), with its class's base armour or damage. */
const BACK: Record<string, Stat> = { str: 'str', sta: 'sta', agi: 'agi', spi: 'spi', int: 'int', damage: 'str', hp: 'sta', crit: 'agi', regen: 'spi', armour: 'sta', resist: 'sta', block: 'sta', haste: 'agi', critDmg: 'agi', stagger: 'str' };
export function upgradeItem(old: Record<string, unknown>): Item | null {
  if (typeof old !== 'object' || !old || typeof old.level !== 'number' || typeof old.name !== 'string') return null;
  const stats: Partial<Record<Stat, number>> = {};
  for (const [k, v] of Object.entries((old.stats ?? {}) as Record<string, number>)) if (BACK[k]) stats[BACK[k]] = (stats[BACK[k]] ?? 0) + v;
  if (old.kind) return { ...(old as unknown as Item), stats };
  const slotMap: Record<string, ItemKind> = { weapon: 'one', head: 'head', chest: 'chest', hands: 'hands', legs: 'legs', feet: 'feet' };
  const kind = slotMap[old.slot as string];
  if (!kind) return null;
  const level = old.level;
  const it: Item = { id: old.id as number, kind, name: old.name, level, suffixes: [], stats };
  if (old.rarity === 'blue') it.rarity = 'blue';
  if (kind === 'one') { it.weapon = /axe|splitter|cleaver/i.test(old.name) ? 'axe' : /hammer|bringer/i.test(old.name) ? 'mace' : 'sword'; it.damage = ratingFor(level); }
  if (ARMOUR_SHARE[kind]) it.armour = armourFor(kind, level);
  return it;
}
