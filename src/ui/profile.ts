import { ABILITIES, BAG, CLASS_ABILITIES, MOUNT_LEVEL, MONEY, rankLevels, ranksAt, type AbilityId, type PetFamily, type RageAbility } from '../engine/tuning';
// The character, kept between runs in the browser: level and XP, talents, gear worn and the bag (items go in as
// they're picked up), and the difficulty picked.
import { ARMOUR_SLOTS, CLASSES, CLASS_NAMES, GEAR_SLOTS, armourType, bracketOf, haveOf, handsOf, kitOf, starterGear, slotsFor, upgradeItem, usable, sellPrice, type ClassId, type GearSlot, type Item, type Stat, type Style } from '../engine/loot';
import { DIFFICULTY, MAX_LEVEL, NORMAL, validTalents, type Build, type Talents } from '../engine/talents';
import type { Recent, State } from '../engine/types';
import { markSaved } from './cloud';
import type { RaceId } from './races';

const KEY = 'warrior-character';
/** How many items the inventory holds: BAG.base and every bag bought from a merchant (BAG.bags, in order). */
export const bagSize = (p: Profile) => BAG.base + BAG.bags.slice(0, p.bags ?? 0).reduce((t, b) => t + b.slots, 0);
/** The next bag a merchant has for you, if any. */
export const nextBag = (p: Profile) => BAG.bags[p.bags ?? 0];
/** The abilities this character's level allows that are still to be trained (MONEY.train), lowest first. */
export const toTrain = (p: Profile): AbilityId[] => (CLASS_ABILITIES[p.cls] as AbilityId[]).filter(id => ABILITIES[id].level > 1 && ABILITIES[id].level <= p.level && !p.trained?.includes(id)).sort((a, b) => ABILITIES[a].level - ABILITIES[b].level);
/** What training an ability (rank 1) or one of its ranks costs, in copper: what a new ability of that rank's level does. */
export const trainPrice = (id: AbilityId, rank = 1) => MONEY.train(rankLevels(id)[rank - 1] ?? ABILITIES[id].level);
/** The rank of an ability held (0: not learnt yet; its rank 1 is learning it). */
export const rankOf = (p: Profile, id: AbilityId) => ABILITIES[id].level > 1 && !p.trained?.includes(id) ? 0 : p.ranks?.[id] ?? 1;
/** What the trainer has for this character now: each of its class's abilities' next rank its level allows (a new
 *  ability is its rank 1), lowest level first. */
export const trainable = (p: Profile) => (CLASS_ABILITIES[p.cls] as AbilityId[]).map(id => ({ id, rank: rankOf(p, id) + 1 }))
  .filter(r => (rankLevels(r.id)[r.rank - 1] ?? Infinity) <= p.level).sort((a, b) => rankLevels(a.id)[a.rank - 1] - rankLevels(b.id)[b.rank - 1]);
/** Train an ability's next rank (or learn it), if it's ready and affordable. */
export const trainNext = (p: Profile, id: AbilityId) => {
  const rank = rankOf(p, id) + 1, at = rankLevels(id)[rank - 1];
  if (at === undefined || at > p.level || !spend(p, trainPrice(id, rank))) return false;
  if (rank === 1) p.trained = [...(p.trained ?? []), id]; else p.ranks = { ...p.ranks, [id]: rank };
  return true;
};

export interface Profile {
  cls: ClassId; // Knight or Archer (characters from before classes are Knights)
  race?: RaceId; // how they look (src/ui/races.ts); none is Human (characters from before races)
  level: number; xp: number; talents: Talents;
  worn: Partial<Record<GearSlot, Item>>; bag: Item[]; nextItem: number;
  runLevel?: number; bestRun?: number; // (no longer used: run levels gave way to the difficulty)
  difficulty?: number; // Easy, Normal or Hard (DIFFICULTY's index; Settings): how far the mobs' levels sit from yours
  rageAbility?: RageAbility; // which rage ability sits in the fourth slot (Whirlwind, the only one for now)
  trainerCard?: boolean; // the card saying abilities are learnt at the class's trainer has been shown (level 2)
  talentCard?: boolean; // the card explaining talents has been shown (with the first talent point, at level 10)
  welcomed?: boolean; // the welcome card (moving, attacking) has been shown: a new character's first moment in the world
  questNudged?: boolean; // the reminder to take a quest has been shown (walking out of a settlement with none taken)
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
  city?: string; // their city's name (learnt on setting out from it): where the character select says they are with no run to go back to
  gold?: number; // money, in copper (MONEY): from selling at merchants and from quests
  bags?: number; // how many of BAG.bags have been bought (each adds its slots)
  cap60?: boolean; // levels on the 60 scale (2026-12-17: a character from before had its level and its gear's moved, `to60`)
  ranks?: Partial<Record<AbilityId, number>>; // the rank of each trained ability (none listed: rank 1; characters from before ranks: every rank their level allowed)
  trained?: AbilityId[]; // abilities trained at the class's trainer (characters from before: every one their level allowed)
  rides?: boolean; // riding bought from the trainer (characters already at MOUNT_LEVEL before: theirs already)
}

/** The longest a name may be. */
export const NAME_MAX = 16;
/** Who a class's figure is (`figureOf` in models.ts): the Knight's figure (Warrior, Paladin) is a man, the Rogue's (Hunter, Rogue, Druid) and the Mage's (Mage, Priest, Warlock, Shaman) women. */
export type Sex = 'he' | 'she';
export const sexOf = (cls: ClassId): Sex => cls === 'knight' || cls === 'paladin' ? 'he' : 'she';
/** Names to start from, our own, each pool in its class's mood, his and hers (Steve 2026-12-17: only men's names on men, women's on women;
 *  nothing too recognisable: no Zelda, no WoW, Arthurian or other famous names). */
export const NAMES: Record<ClassId, Record<Sex, string[]>> = {
  knight: { // the Warrior: hard Saxon and Norse names
    he: ['Aldric', 'Bram', 'Cedric', 'Doran', 'Gareth', 'Godric', 'Osric', 'Leofric', 'Alaric', 'Bertram', 'Halden', 'Wystan', 'Torvald', 'Kenric', 'Merrick', 'Wulfstan', 'Garrick', 'Edric', 'Ranulf', 'Brannoc', 'Hakon', 'Sigmar'],
    she: ['Hilde', 'Gudrun', 'Astrid', 'Freydis', 'Ragna', 'Sigrun', 'Thyra', 'Ingrid', 'Matilda', 'Aelfrida', 'Brenna', 'Gwenllian', 'Eadgyth', 'Haldis', 'Runa', 'Solveig', 'Tova', 'Bodil', 'Ylva', 'Kerstin'],
  },
  paladin: { // saints' and crusaders' names
    he: ['Anselm', 'Benedict', 'Crispin', 'Eustace', 'Hugh', 'Jerome', 'Lionel', 'Matthias', 'Theobald', 'Valentine', 'Wilfred', 'Baldwin', 'Gervase', 'Ambrose', 'Odo', 'Aurelian', 'Clement', 'Laurence', 'Gilbert', 'Aldhelm', 'Fulk', 'Raymond'],
    she: ['Constance', 'Gisela', 'Adelaide', 'Clotilde', 'Benedicta', 'Aldith', 'Beatrix', 'Ermentrude', 'Sancha', 'Ottilia', 'Margery', 'Petronel', 'Isabeau', 'Joanna', 'Bertrade', 'Hawise', 'Emmeline', 'Richenza', 'Alienor', 'Gundred'],
  },
  archer: { // the Hunter: of the woods and the wild
    he: ['Ashby', 'Brock', 'Colm', 'Dacian', 'Emmet', 'Fenwick', 'Hale', 'Jarrow', 'Ketil', 'Lorcan', 'Oswin', 'Rowan', 'Wade', 'Bowen', 'Cormac', 'Finnian', 'Harlan', 'Ronan', 'Tamlin', 'Garth'],
    she: ['Elowen', 'Maren', 'Wren', 'Sylvi', 'Ashlin', 'Brynn', 'Kestra', 'Tamsin', 'Faela', 'Seren', 'Ailith', 'Rhosyn', 'Nessa', 'Orla', 'Wynne', 'Eira', 'Saoirse', 'Thea', 'Mirren', 'Aveline'],
  },
  rogue: { // quick, sly, a little foreign
    he: ['Corvin', 'Garret', 'Dashiell', 'Silas', 'Rook', 'Fennick', 'Varek', 'Cassius', 'Wick', 'Jory', 'Tobin', 'Renard', 'Ludo', 'Flint', 'Corin', 'Sly', 'Jasper', 'Marlo', 'Quentin', 'Vane'],
    she: ['Sable', 'Ravenna', 'Lisette', 'Mireille', 'Talia', 'Jessamy', 'Ottoline', 'Lark', 'Isra', 'Moira', 'Vesna', 'Roxane', 'Margot', 'Colette', 'Nell', 'Shara', 'Celia', 'Dita', 'Fleur', 'Odette'],
  },
  druid: { // green and growing things
    he: ['Alder', 'Bramwell', 'Elmar', 'Hawthorn', 'Larkin', 'Oakes', 'Sylvan', 'Thornton', 'Heath', 'Birch', 'Fenwold', 'Cedrin', 'Ashwin', 'Rushden', 'Hollin', 'Yew', 'Bracken', 'Linnet'],
    she: ['Fernwen', 'Hazel', 'Ivy', 'Juniper', 'Mossa', 'Nyssa', 'Oakwyn', 'Rowanne', 'Sylvara', 'Thistle', 'Yarrow', 'Aspen', 'Linden', 'Sorrel', 'Tansy', 'Briar', 'Clover', 'Laurel', 'Marigold', 'Senna'],
  },
  mage: { // learned, a little grand
    he: ['Aldous', 'Cyprian', 'Evander', 'Lucian', 'Orrin', 'Phineas', 'Thaddeus', 'Ulric', 'Zephyr', 'Leander', 'Corbin', 'Erasmus', 'Hieronymus', 'Bastian', 'Cassian', 'Valerian', 'Octavian', 'Barnaby', 'Ignatius', 'Alcuin'],
    she: ['Rosalind', 'Ysmay', 'Elspeth', 'Melisande', 'Aurelia', 'Celandine', 'Ottilie', 'Sabine', 'Imelda', 'Briony', 'Hesper', 'Odile', 'Iolanthe', 'Seraphine', 'Alys', 'Clemence', 'Esmeray', 'Sidonie', 'Amaranth', 'Ermengarde'],
  },
  priest: { // gentle virtues and saints
    he: ['Ailred', 'Cuthbert', 'Dunstan', 'Edmund', 'Felix', 'Gregory', 'Jocelyn', 'Osmund', 'Piers', 'Silvan', 'Tobias', 'Aidan', 'Columba', 'Bennet', 'Hilary', 'Remigius', 'Alban', 'Martin', 'Aelred', 'Simeon'],
    she: ['Annora', 'Cecily', 'Davina', 'Felicity', 'Grace', 'Ida', 'Lucia', 'Mabel', 'Agnes', 'Oriel', 'Prudence', 'Rosamund', 'Sybil', 'Ursula', 'Verity', 'Mercy', 'Celestine', 'Honora', 'Hope', 'Winifred'],
  },
  warlock: { // dark and a little sinister
    he: ['Malachar', 'Vorn', 'Azrik', 'Corvane', 'Mortimer', 'Severin', 'Ulrich', 'Desmond', 'Grimwald', 'Hask', 'Kazimir', 'Obadiah', 'Vellis', 'Zoltan', 'Sorrin', 'Mallory', 'Ezrah', 'Thurl', 'Morven', 'Draxis'],
    she: ['Morwen', 'Nerys', 'Vesper', 'Calla', 'Ismene', 'Jezra', 'Kalyx', 'Malva', 'Sorcha', 'Thessaly', 'Xanthe', 'Severa', 'Corva', 'Mordra', 'Hestra', 'Varna', 'Isolene', 'Ebba', 'Nocturne', 'Umbrielle'],
  },
  shaman: { // earthy, tribal
    he: ['Thrakk', 'Tarak', 'Kurn', 'Tuskar', 'Brakk', 'Jorin', 'Marukk', 'Grolt', 'Haruk', 'Morak', 'Nazruk', 'Ogrin', 'Durak', 'Kagar', 'Ruhk', 'Torek', 'Ulgar', 'Zogan'],
    she: ['Mokra', 'Zulgra', 'Ushka', 'Garra', 'Oshka', 'Shagra', 'Drekka', 'Hurra', 'Rakha', 'Sena', 'Zukka', 'Orda', 'Tamsa', 'Nokra', 'Yarra', 'Hesha', 'Ruka', 'Vasha'],
  },
};
/** A random name for a new character of a class, fitting their figure (not `not`, the one just shown). */
export const randomName = (cls: ClassId, not = '') => { const l = NAMES[cls][sexOf(cls)].filter(n => n !== not); return l[Math.floor(Math.random() * l.length)]; };
/** A name as typed, tidied: trimmed, spaces squeezed, at most NAME_MAX letters. */
export const cleanName = (s: string) => s.replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
/** What a character's called (one from before names: their class). */
export const nameOf = (p: { name?: string | null; cls: ClassId }) => p.name?.trim() || CLASS_NAMES[p.cls] || 'Warrior';

/** A level on the old 30 scale on the new 60 one (as strong: `pace` in tuning.ts). */
export const to60 = (level: number) => Math.min(60, Math.ceil(1 + (level - 1) * 59 / 29));
const fresh = (cls: ClassId = 'knight'): Profile => ({ cls, cap60: true, level: 1, xp: 0, talents: {}, ranks: {}, worn: starterGear(cls), bag: [], nextItem: 3, difficulty: NORMAL }); // (a poor sword and shield, or dagger and bow)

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
    // The level cap went from 30 to 60 (Steve 2026-12-17, WoW's zone levels): a character from before keeps its strength,
    // its level and its gear's moved onto the new scale (30 is 60), its XP into the new level from nothing.
    if (!stored.cap60) {
      if (stored.level && stored.level > 1) { p.level = to60(stored.level); p.xp = 0; }
      for (const it of [...Object.values((p.worn ?? {}) as Record<string, { level?: number }>), ...((p.bag ?? []) as { level?: number }[])]) if (it && typeof it.level === 'number') it.level = to60(it.level);
      p.cap60 = true;
    }
    p.level = Math.max(1, Math.min(MAX_LEVEL, p.level));
    p.talents = validTalents(p.talents, p.level, p.cls);
    if (!DIFFICULTY[p.difficulty ?? -1]) p.difficulty = NORMAL;
    // Money (2026-12-17): characters from before keep every ability their level had given them, and riding if they had it.
    p.trained ??= (CLASS_ABILITIES[p.cls] as AbilityId[]).filter(id => ABILITIES[id].level <= p.level);
    p.rides ??= p.level >= MOUNT_LEVEL;
    // Ranks (2026-12-18): characters from before have every rank of what they'd trained that their level allows.
    p.ranks ??= Object.fromEntries(p.trained.map(id => [id, ranksAt(id, p.level)]));
    p.gold = Math.max(0, Math.floor(p.gold ?? 0)); p.bags = Math.max(0, Math.min(BAG.bags.length, p.bags ?? 0));
    // Gear from before plate: the weapon slot is the main hand, and every item in today's terms.
    const worn = p.worn as Record<string, unknown>, out: Profile['worn'] = {};
    for (const [k, v] of Object.entries(worn)) { const it = upgradeItem(v as Record<string, unknown>); const slot = (k === 'weapon' ? 'main' : k) as GearSlot; if (it && GEAR_SLOTS.includes(slot) && slotsFor(it.kind).includes(slot)) out[slot] = it; }
    // A weapon in the off hand of a class that doesn't dual wield (the Paladin, the Druid) goes back into the bag.
    const off: Item[] = [];
    for (const [k, it] of Object.entries(out)) if (it && !handsOf(p.cls, it.kind, 99).includes(k as GearSlot)) { delete out[k as GearSlot]; off.push(it); }
    p.worn = out;
    p.bag = [...p.bag.map(v => upgradeItem(v as unknown as Record<string, unknown>)).filter((x): x is Item => !!x), ...off];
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
export const buildOf = (p: Profile): Build => ({ cls: p.cls, level: p.level, xp: p.xp, difficulty: p.difficulty, rageAbility: p.rageAbility, talents: p.talents, kit: kitOf(p.worn, p.cls, p.level), style: p.style, recent: p.recent, pet: p.pet ?? null, trained: p.trained, ranks: p.ranks, rides: !!p.rides, have: haveOf([...Object.values(p.worn), ...p.bag], p.cls ?? 'knight') }); // (newGame keeps it to the abilities you can use)

/** An item picked up (straight away, mid-run): armour, a shield, a two-handed or a ranged weapon goes on if its slot is
 *  empty and the class can use it; a one-handed weapon never does (main hand or off hand is yours to choose), so it,
 *  and anything else, goes into the bag; with the bag full it's lost. */
export function addItem(p: Profile, it: Item): 'worn' | 'bag' | 'lost' {
  const item = { ...it, id: p.nextItem++ };
  learnLook(p, item); // (its look collected for good, whatever becomes of it)
  let where: 'worn' | 'bag' | 'lost' = 'lost';
  const empty = item.kind === 'one' || !usable(p.cls, item, p.level) ? undefined : slotsFor(item.kind).find(sl => !p.worn[sl]);
  if (empty) { p.worn[empty] = item; where = 'worn'; p.fresh = [...(p.fresh ?? []), item.id]; }
  else if (p.bag.length < bagSize(p)) { p.bag.push(item); where = 'bag'; if (compare(p, item) === 'up') p.upgrade = true; }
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
  if (!usable(p.cls, item, p.level)) return; // (the other class's, or one not yet for its level: it can't go on)
  const hands = handsOf(p.cls, item.kind, p.level), sl = slot && hands.includes(slot) ? slot : hands[0], old = p.worn[sl];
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
  const ws = handsOf(p.cls, it.kind, p.level).map(sl => p.worn[sl]);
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
/** How many levels better one item's armour (or a weapon's damage) is than another's, read off the numbers you see
 *  (levelScale's inverse), so a higher item level that rounds to the same armour counts for nothing (Steve 2026-12-18:
 *  a breastplate one level up with the same 10 Armour and a point less Spirit showed a green arrow). Items with neither
 *  (rings, trinkets) go by item level. */
export const levelGap = (it: Item, w: Item) => {
  const a = it.armour ?? it.damage, b = w.armour ?? w.damage;
  return a && b ? (6 * 59 / 29) * Math.log(a / b) / Math.log(1.5) : it.level - w.level;
};
/** How an item in the bag compares with what's worn in its slot (by worth, so a Knight's Strength counts for more than
 *  Agility, and the other way round for an Archer): up, down or the same (or no: the other class's, which can't be
 *  worn). */
export const compare = (p: Profile, it: Item): 'up' | 'down' | 'same' | 'no' => {
  if (it.kind === 'junk') return 'same'; // (grey junk: for selling, no arrow)
  if (!usable(p.cls, it, p.level)) return 'no';
  const w = against(p, it);
  if (!w) return 'up';
  const d = worth(p.cls, it) - worth(p.cls, w) - (it.level - w.level) + levelGap(it, w);
  return d > 0.05 ? 'up' : d < -0.05 ? 'down' : 'same';
};

/** Sell an item from the bag to a merchant: its price (sellPrice) into your money. Returns what it fetched. */
export function sell(p: Profile, id: number): number {
  const it = p.bag.find(i => i.id === id);
  if (!it) return 0;
  const c = sellPrice(it);
  p.bag = p.bag.filter(i => i !== it); p.gold = (p.gold ?? 0) + c;
  saveProfile(p);
  return c;
}
/** Sell all: empty the inventory (everything in it, blues too; what's worn stays). Returns what it all fetched. */
export function sellAll(p: Profile): number {
  const c = p.bag.reduce((t, it) => t + sellPrice(it), 0);
  p.bag = []; p.gold = (p.gold ?? 0) + c;
  saveProfile(p);
  return c;
}
/** Spend money, if there's enough. */
export function spend(p: Profile, c: number): boolean {
  if ((p.gold ?? 0) < c) return false;
  p.gold = (p.gold ?? 0) - c; saveProfile(p);
  return true;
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
