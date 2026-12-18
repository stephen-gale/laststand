// Achievements: the character's own (each character earns its own, kept in its stats, `warrior-stats`). They give no
// points; the Achievements screen (Character → Achievements, under the inventory) shows how many of each category are earned,
// time played at the top, and tapping one not yet earned shows how far along it is. Every achievement reads its progress
// from the lifetime stats (src/ui/stats.ts), so what was counted before achievements came in counts towards them.
import { BAG, BOSSES, ENEMY_NAMES, type EnemyType } from '../engine/tuning';
import { ZONES } from '../engine/world';
import { BIOME_LABEL } from '../engine/names';
import { MAX_LEVEL } from '../engine/talents';
import type { GearSlot, Item } from '../engine/loot';
import type { Stats } from './stats';

/** What an achievement's progress is read from: the character's stats, level, what it wears and how many bags it has bought. */
export interface Progress { stats: Stats; level: number; worn: Partial<Record<GearSlot, Item | null>>; bags?: number }
export type CategoryId = 'character' | 'exploration' | 'quests' | 'bosses' | 'slayer' | 'combat' | 'loot';
export interface Achievement { id: string; cat: CategoryId; name: string; line: string; goal: number; have: (p: Progress) => number }

export const CATEGORIES: { id: CategoryId; name: string; icon: string }[] = [
  { id: 'character', name: 'Character', icon: 'head' },
  { id: 'exploration', name: 'Exploration', icon: 'map' },
  { id: 'quests', name: 'Quests', icon: 'waypoint' },
  { id: 'bosses', name: 'Bosses', icon: 'skull' },
  { id: 'slayer', name: 'Slayer', icon: 'weapon' },
  { id: 'combat', name: 'Combat', icon: 'heroic' },
  { id: 'loot', name: 'Loot', icon: 'chest' },
];

/** The mob families (every enemy that isn't a boss is in exactly one; checked by the tests). */
export const FAMILIES: { id: string; name: string; plural: string; types: EnemyType[] }[] = [
  { id: 'beasts', name: 'Beast Hunter', plural: 'beasts', types: ['sailback', 'plaguehound', 'grub', 'grubdevourer', 'gorilla', 'silverback', 'hyena', 'chimaera', 'owl', 'kodo', 'thunderlizard', 'wolf', 'canyonwolf', 'silvermane', 'stag', 'fox', 'bull', 'boar', 'plagueboar', 'plaguebear', 'strider', 'monkroose', 'birb', 'raptor', 'bear', 'panther', 'gryphon', 'tiger', 'lion', 'lioness', 'hippogryph', 'worg', 'scorpid', 'snake', 'serpent', 'crab', 'turtle', 'crocolisk', 'basilisk', 'vulture', 'roc', 'bat', 'nightwing', 'windserpent', 'skycoil', 'frostsaber'] },
  { id: 'vermin', name: 'Pest Control', plural: 'vermin', types: ['rat', 'wasp', 'frog', 'armabee'] },
  { id: 'goblinoids', name: 'Goblin Bane', plural: 'goblins and kobolds', types: ['goblin', 'shredder', 'hobgoblin', 'goblincaster', 'guard', 'kobold', 'rockcaller'] },
  { id: 'outlaws', name: 'Peacekeeper', plural: 'bandits, raiders, tribesmen and centaurs', types: ['bandit', 'woodbandit', 'banditmage', 'raider', 'tribal', 'corsair', 'witch', 'orc', 'orccaster', 'centaur', 'centaurcaster', 'centaurbrute', 'footpad', 'shadowmage'] },
  { id: 'crusade', name: 'Oath Breaker', plural: 'crusaders', types: ['crusader', 'inquisitor'] },
  { id: 'pirates', name: 'Scourge of the Seas', plural: 'pirates', types: ['buccaneer', 'magus'] },
  { id: 'tauren', name: 'Horn Breaker', plural: 'tauren', types: ['tauren', 'taurencaster'] },
  { id: 'quillbacks', name: 'Boar Breaker', plural: 'quillbacks', types: ['quilboar', 'earthcaller'] },
  { id: 'undead', name: 'Gravewarden', plural: 'undead', types: ['zombie', 'ghoul', 'cryptfiend', 'abomination', 'abomspewer', 'gargoyle', 'banshee', 'apparition', 'minion', 'brute', 'archer', 'skelmage', 'ghost', 'wraith', 'drowned', 'gunner'] },
  { id: 'monsters', name: 'Monster Slayer', plural: 'ogres, yetis, harpies and other monsters', types: ['ogre', 'ogremage', 'yeti', 'prickling', 'thornhulk', 'mushnub', 'mushbrute', 'harpy', 'harpycaster'] },
  { id: 'elementals', name: 'Stone and Slime', plural: 'elementals, giants, oozes, tar beasts and moss flayers', types: ['bogbeast', 'tarbeast', 'golemling', 'golem', 'airelemental', 'waterelemental', 'rockelemental', 'giant', 'snowling', 'ooze', 'tarooze', 'spikeooze', 'fencreeper', 'jadeooze'] },
  { id: 'sea', name: 'Tidebreaker', plural: 'naga and creatures of the sea', types: ['naga', 'nagacaster', 'mirefin', 'murloc', 'tideseer', 'finback', 'jawbrute', 'tentacle', 'makrura', 'makrurabrute'] },
  { id: 'dragonkin', name: 'Dragonslayer', plural: 'dragonkin', types: ['faerie', 'whelp', 'drake', 'drakonid', 'drakonidcaster', 'blackwhelp', 'blackdrake', 'blackdrakonid', 'blackflamecaller'] },
  { id: 'moonkin', name: 'Owlbane', plural: 'moonkin', types: ['moonkin', 'moonkincaster', 'owlbeast'] },
  { id: 'ebonpact', name: 'Pactbreaker', plural: 'Ebonpact cultists', types: ['pactwarlock', 'pactenforcer'] },
  { id: 'satyrs', name: 'Horns of the Shadehorn', plural: 'satyrs', types: ['satyr', 'satyrcaster', 'satyrrogue'] },
  { id: 'demons', name: 'Demonbane', plural: 'demons of the Legion', types: ['dreadlord', 'infernal', 'voidwalker', 'succubus', 'felguard', 'felhound', 'imp'] },
  { id: 'worgen', name: 'Wolfsbane', plural: 'worgen', types: ['worgen', 'worgencaster'] },
  { id: 'furbolgs', name: 'Bear Baiter', plural: 'furbolgs', types: ['furbolg', 'furbolgshaman', 'deadfurbolg'] },
  { id: 'sandhive', name: 'Swarm Breaker', plural: 'Sandhive silithids', types: ['silithid', 'silithidreaver', 'silithidwasp'] },
  { id: 'spiders', name: 'Web Breaker', plural: 'spiders', types: ['spider', 'spiderlurker'] },
  { id: 'treants', name: 'Timber!', plural: 'treants', types: ['treant', 'treantcaster'] },
  { id: 'dryads', name: 'Glade Breaker', plural: 'dryads', types: ['dryad', 'dryadthorn'] },
  { id: 'nightelves', name: 'Moonfall', plural: 'night elves', types: ['nightelf', 'nightelfdruid'] },
  { id: 'deathless', name: 'Rest at Last', plural: 'deathless', types: ['gravewarden', 'plaguebrewer', 'deathstalker'] },
  { id: 'cult', name: 'Cult Breaker', plural: 'Blightsworn necromancers', types: ['necromancer'] },
  { id: 'gnomes', name: 'Cog Breaker', plural: 'leper gnomes', types: ['gnome', 'sparkwright', 'radguard'] },
  { id: 'troggs', name: 'Trogg Smasher', plural: 'troggs', types: ['trogg', 'troggcaster'] },
  { id: 'gnolls', name: 'Pack Breaker', plural: 'gnolls', types: ['gnoll', 'gnollmystic', 'gnollbrute'] },
  { id: 'dwarves', name: 'Forge Breaker', plural: 'Embervein dwarves', types: ['ironguard', 'firebinder'] },
  { id: 'trolls', name: 'Troll Hunter', plural: 'trolls', types: ['troll', 'trollaxe', 'trollhexer', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'sandtroll', 'sandtrollhexer', 'icetroll', 'icetrollhexer', 'mossflayer', 'mosscannibal'] },
  { id: 'golems', name: 'Scrap Dealer', plural: 'harvest golems', types: ['harvestgolem', 'harvestwatcher'] },
  { id: 'dinosaurs', name: 'Extinction Event', plural: 'dinosaurs', types: ['velociraptor', 'trex', 'pterrordax', 'triceratops', 'stegosaurus', 'parasaurolophus', 'apatosaurus'] },
];
export const BOSS_TYPES = [...new Set(Object.values(BOSSES).map(b => b.boss))];
/** Every kind of foe that isn't a boss. */
export const FOES = FAMILIES.flatMap(f => f.types);

const kills = (p: Progress, ts: readonly EnemyType[]) => ts.reduce((n, t) => n + (p.stats.kills[t] ?? 0), 0);
const num = (n: number) => n.toLocaleString('en-GB');
const ARMOUR: GearSlot[] = ['head', 'shoulders', 'chest', 'hands', 'legs', 'feet'];

/** Quests to hand in in each zone for its achievement. */
export const ZONE_QUESTS = 25;

function build(): Achievement[] {
  const a: Achievement[] = [];
  const add = (cat: CategoryId, id: string, name: string, line: string, goal: number, have: (p: Progress) => number) => a.push({ id, cat, name, line, goal, have });

  // Character: levels.
  for (const l of [10, 20, 30, 40, 50, MAX_LEVEL]) add('character', `level${l}`, l === MAX_LEVEL ? 'Champion' : `Level ${l}`, `Reach level ${l}`, l, p => Math.max(p.level, p.stats.bestLevel));
  // Exploration: places discovered; each zone explored all over (kept for good, as WoW's map: Steve 2026-12-17), then every one.
  // (Flying to each zone went: Steve, 2026-12-15, quests in each zone instead.)
  for (const n of [10, 50, 200]) add('exploration', `discover${n}`, n === 10 ? 'Wanderer' : n === 50 ? 'Pathfinder' : 'Cartographer', `Discover ${n} places`, n, p => p.stats.discovered ?? 0);
  for (const z of ZONES) add('exploration', `explore-${z}`, `Explore ${BIOME_LABEL[z]}`, `Discover every place in ${BIOME_LABEL[z]}`, 1, p => Math.min(1, p.stats.explored?.[z] ?? 0));
  add('exploration', 'explore-all', 'Seasoned Explorer', 'Explore every zone', ZONES.length, p => ZONES.filter(z => p.stats.explored?.[z]).length);
  // Quests: how many, and one in every zone.
  for (const n of [1, 10, 25, 50, 100, 250]) add('quests', `quests${n}`, n === 1 ? 'Odd Jobs' : `${num(n)} Quests`, n === 1 ? 'Hand in a quest' : `Hand in ${num(n)} quests`, n, p => p.stats.quests);
  add('quests', 'quests-zones', 'Known Everywhere', 'Hand in a quest for every zone', ZONES.length, p => ZONES.filter(z => p.stats.questZones[z]).length);
  // (Steve, 2026-12-15: so many quests in each zone, in place of flying to each.)
  for (const z of ZONES) add('quests', `zonequests-${z}`, `Friend of ${BIOME_LABEL[z]}`, `Hand in ${ZONE_QUESTS} quests in ${BIOME_LABEL[z]}`, ZONE_QUESTS, p => p.stats.questZones[z] ?? 0);
  // Bosses: each one, then how many.
  for (const b of BOSS_TYPES) add('bosses', `boss-${b}`, `${ENEMY_NAMES[b].replace(/^The /, '')} Defeated`, `Defeat ${ENEMY_NAMES[b]}`, 1, p => Math.min(1, p.stats.kills[b] ?? 0));
  add('bosses', 'bosses-all', 'Bane of Bosses', 'Defeat every boss', BOSS_TYPES.length, p => BOSS_TYPES.filter(b => p.stats.kills[b]).length);
  for (const n of [10, 50]) add('bosses', `bosses${n}`, n === 10 ? 'Boss Hunter' : 'Boss Breaker', `Defeat ${n} bosses`, n, p => p.stats.bossesSlain);
  // Slayer: enemies defeated, each family, and one of every kind.
  for (const n of [100, 1000, 5000, 10000]) add('slayer', `kills${n}`, `${num(n)} Kills`, `Defeat ${num(n)} enemies`, n, p => p.stats.enemiesDefeated);
  for (const f of FAMILIES) add('slayer', `family-${f.id}`, f.name, `Defeat 100 ${f.plural}`, 100, p => kills(p, f.types));
  add('slayer', 'bestiary', 'Bestiary', 'Defeat one of every kind of foe', FOES.length, p => FOES.filter(t => p.stats.kills[t]).length);
  // Combat.
  for (const n of [100, 1000]) add('combat', `crits${n}`, n === 100 ? 'Sharp Eye' : 'Deadly', `Land ${num(n)} critical hits`, n, p => p.stats.crits);
  for (const n of [100, 1000]) add('combat', `dodges${n}`, n === 100 ? 'Light on Your Feet' : 'Untouchable', `Dodge ${num(n)} blows`, n, p => p.stats.dodges);
  for (const n of [100000, 1000000]) add('combat', `damage${n}`, n === 100000 ? 'Heavy Hitter' : 'Million', `Deal ${num(n)} damage`, n, p => p.stats.damageDealt);
  for (const n of [10, 100, 500]) add('combat', `camps${n}`, n === 10 ? 'Camp Breaker' : n === 100 ? 'Warpath' : 'Scourge of the Wilds', `Clear ${n} camps`, n, p => p.stats.campsCleared);
  // Loot.
  for (const n of [10, 100, 500]) add('loot', `items${n}`, n === 10 ? 'Magpie' : n === 100 ? 'Hoarder' : 'Treasure Hunter', `Pick up ${n} items`, n, p => p.stats.itemsFound);
  for (const n of [1, 10, 50]) add('loot', `blues${n}`, n === 1 ? 'Something Blue' : n === 10 ? 'Rare Finds' : 'Collector', n === 1 ? 'Pick up a rare (blue) item' : `Pick up ${n} rare (blue) items`, n, p => p.stats.blues);
  // Each bag bought from a merchant (Steve, 2026-12-18), one after another as BAG sells them.
  BAG.bags.forEach((b, i) => add('loot', `bag${i + 1}`, b.name, `Buy a ${b.name} from a merchant`, 1, p => (p.bags ?? 0) > i ? 1 : 0));
  add('loot', 'blue-set', 'Dressed in Blue', 'Wear rare (blue) armour in all six armour slots', ARMOUR.length, p => ARMOUR.filter(sl => p.worn[sl]?.rarity === 'blue').length);
  return a;
}
export const ACHIEVEMENTS = build();

/** How far along an achievement is (capped at its goal). */
export const progressOf = (a: Achievement, p: Progress) => Math.min(a.goal, Math.max(0, a.have(p)));
/** Those whose goal is reached but aren't marked earned yet. */
export const newlyEarned = (p: Progress) => ACHIEVEMENTS.filter(a => !p.stats.earned[a.id] && a.have(p) >= a.goal);
/** Earned and in all, for one category (or every one). */
export function tally(earned: Record<string, number>, cat?: CategoryId) {
  const of = ACHIEVEMENTS.filter(a => !cat || a.cat === cat);
  return { earned: of.filter(a => earned[a.id]).length, total: of.length };
}
