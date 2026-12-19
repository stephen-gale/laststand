// The whole fight, as pure functions: step(state, input) advances one fixed tick and returns the new state plus what
// happened, for the UI to turn into animation, sound and screen effects. No DOM, no timing, no Math.random.
import { rand } from './rng';
import {
  ABILITIES, AIM_RANGE, ARMED, LEVEL_GAP, PASSIVE, WANDER, SPREAD, ATTACKERS, AWAKEN, CAMP, CORPSE, CHARGE, CIRCLE_DIST, ENEMIES, GCD, HEARTH, PARRY, PLAYER, RAGE, RAGE_ABILITIES, RANGED, BOSSES, isBoss, SHOT, STRIKE, SWING, WEAPON_TYPES, type Ground, SLOWED, THUNDERCLAP, TICK, type EnemyType, type AbilityId,
  CHEST, FRESH, CAST, spellOf, MONEY, COIN_FOLK, WANTED, JUNK, ZONE_LEVEL, PASS, FLIGHT, QUEST, CHAIN, NODE, DISCOVER, RARE, TWIN, HAMMER, MOUNT, GHOST, PET, PET_FAMILIES, demonLevel, type PetFamily, STEALTH, SPRUNG, ownMove,
  RAMP,
} from './tuning';
import type { CampState, Flight, Giver, Enemy, GameEvent, HitKind, Input, Pet, Player, QuestNode, Shot, Recent, State, Vec } from './types';
import { contactAt, destFor, layNodes } from './errands';
import { markMobs, ZONE_MARKS, type MarkKind } from './landmarks';
import { DIFFICULTY, EASY, NORMAL, crushing, glancing, hitTable, mobBase, outgrownXp, MAX_LEVEL, QUESTS, XP, killQuest, type QuestDef, type QuestId, addFx, bossLevel, campLevel, dealtBy, defence, mobScale, questLevel, takenFrom, xpFor, mods, talentFx, validTalents, xpToNext, type Build } from './talents';
import { BASE_OF, LOOT, EPIC, isCaster, epicItem, epicsLeft, heldBracket, type Item, type ItemKind, gearFxOf, isRanged, kitOf, rollItem, stylesOf, usable } from './loot';
import { along, route } from './nav';
import { GIVER_SPOTS, TRAINER_PIECE, doorOf, inTown, overlook } from './town';
import { BIOME_LABEL } from './names';
import { WORLD_GRID, ZONE_PLANS } from './plans';
import { placeAt, placesOf } from './explore';
import { chestSpots } from './chests';
import { CELL, CHUNKS, WORLD, WORLD_SEED, ZONES, runSeed, zoneAreas, zoneMobs, zoneTiers, woodAt, collide, depthIn, dungeonAt, roadFree, standable, zone, zoneKind, zoneSeed, type ZoneKind, type CampDef, type Zone } from './world';

/** The zone you're in, and your city. */
export const hereKind = (s: State): ZoneKind => zoneKind(s.worldSeed);
export const townOf = (s: State) => zone(zoneSeed(s.townSeed, 'town')).town!;
/** Where the Hearthstone brings you (Steve 2026-12-18): the inn you last made your home at a tavern, in the city or any
 *  settlement; Lionsford's, the Goldmeadows' settlement, until you do. */
export const HOME: ZoneKind = 'plains';
export const homeOf = (s: State): ZoneKind => s.recent.home ?? HOME;
/** The town your Hearthstone's set to (its `hearth`: outside the tavern's door). */
export const homeTown = (s: State) => zone(zoneSeed(s.townSeed, homeOf(s))).town!;
/** The tavern here (the city's or a settlement's) if you're within reach of it, to make it your home. */
export const innNear = (s: State) => {
  const t = zone(s.worldSeed).town, tav = t?.pieces.find(q => q.kind.startsWith('t_tavern_'));
  return tav && Math.hypot(tav.x - s.player.pos.x, tav.z - s.player.pos.z) <= HEARTH.inn ? tav : null;
};
/** The innkeeper asked: the Hearthstone set to this town's inn. */
function setHome(s: State, ev: GameEvent[]) {
  if (!innNear(s)) return;
  const k = hereKind(s);
  s.recent.home = k;
  ev.push({ type: 'homeSet', at: k, name: zone(s.worldSeed).town!.name });
}
/** Where the flight master flies: the town, and every zone out in the wild (not the one you're in). */
const levelOf = (k: ZoneKind) => ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] ?? 1;
/** Quests handed in in a zone by this character. */
export const questsIn = (s: State, k: ZoneKind) => s.recent.done?.[k as Ground] ?? 0;
/** What keeps a zone's quests from you (nothing: they're offered): your level, below its ZONE_LEVEL, as WoW's are (Steve
 *  2026-12-17: every zone can be walked or flown to at any level; quests simply aren't offered until you meet the level,
 *  and the old "3 quests in the zone before" chain is gone). The city is always open, and so is the quests' zone and any
 *  you hold quests from. */
export const zoneLock = (s: State, k: ZoneKind): { level: number } | null => {
  if (k === 'town' || s.givers.some(g => g.where === k && (k === s.questZone || g.status === 'taken' || g.status === 'done'))) return null;
  const at = guideLevel(s, k);
  return s.level < at ? { level: at } : null;
};
/** The level a zone's quests start at for you: the lowest of its levels in the Guide (`zoneBand`'s from: its ZONE_LEVEL
 *  on your Difficulty). */
export const guideLevel = (s: State, k: ZoneKind) => mobBase(levelOf(k), s.difficulty);
/** Whether a zone offers you quests yet: `zoneLock`. */
export const zoneOpen = (s: State, k: ZoneKind) => !zoneLock(s, k);
/** Where the flight master will fly you: the city and every zone whose flight master you've found, whatever your level
 *  (Steve 2026-12-17: "players need to talk to flight masters first to unlock them"), but not where you are. */
export const flights = (s: State): ZoneKind[] => (['town', ...ZONES] as ZoneKind[]).filter(k => k !== hereKind(s) && (k === 'town' || knowsPath(s, k)));
/** Whether you've found a zone's flight master (the city's you know from the start). */
export const knowsPath = (s: State, k: ZoneKind) => k === 'town' || !!s.recent.paths?.includes(k as Ground);
/** The zones joined on foot (plans.ts' passes, the city's north gate road): who's next door to whom. */
const LINKS: Map<ZoneKind, ZoneKind[]> = (() => {
  const m = new Map<ZoneKind, ZoneKind[]>(), add = (a: ZoneKind, b: ZoneKind) => { if (!(m.get(a) ?? []).includes(b)) m.set(a, [...(m.get(a) ?? []), b]); };
  for (const [k, p] of Object.entries(ZONE_PLANS)) for (const e of p!.exits) { add(k as ZoneKind, e.to); add(e.to, k as ZoneKind); }
  return m;
})();
/** The zone next door to walk into on the way from `from` to `to` (the fewest passes), or null if there's no way. */
export function nextZone(from: ZoneKind, to: ZoneKind): ZoneKind | null {
  if (from === to) return null;
  const back = new Map<ZoneKind, ZoneKind>([[from, from]]), todo = [from];
  while (todo.length) {
    const k = todo.shift()!;
    for (const n of LINKS.get(k) ?? []) if (!back.has(n)) { back.set(n, k); if (n === to) { let c = n; while (back.get(c) !== from) c = back.get(c)!; return c; } todo.push(n); }
  }
  return null;
}
/** Where to head when there's nothing more to do here: the flight master if he'll fly you to the quests' zone, else
 *  the pass on the way there on foot (its flight master not found yet). */
function onward(s: State, z: Zone): Vec {
  const to = s.questZone, here = hereKind(s);
  if (to === here || knowsPath(s, to)) return { ...z.flight.at };
  const hop = nextZone(here, to), e = hop ? z.exits?.find(x => x.to === hop) : undefined;
  return e ? { ...e.at } : { ...z.flight.at };
}
/** Walking up to a zone's flight master finds him: you can fly there from then on. */
function findPath(s: State, ev: GameEvent[]) {
  if (s.tick % 6 || s.phase !== 'fight') return;
  const here = hereKind(s);
  if (knowsPath(s, here)) return;
  const z = zone(s.worldSeed);
  if (len(sub(z.flight.at, s.player.pos)) > HEARTH.talk) return;
  (s.recent.paths ??= []).push(here as Ground);
  ev.push({ type: 'flightPath', zone: here, name: z.town?.name ?? BIOME_LABEL[here] });
}

const len = (v: Vec) => Math.hypot(v.x, v.z);
const sub = (a: Vec, b: Vec): Vec => ({ x: a.x - b.x, z: a.z - b.z });
const angleOf = (v: Vec) => Math.atan2(v.x, v.z);
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const turnTo = (from: number, to: number, max: number) => { const d = wrap(to - from); return from + Math.max(-max, Math.min(max, d)); };
const alive = (e: Enemy) => e.state !== 'dead';
/** A body with quest items or gear still in it (it lies till looted). */
export const lootable = (e: Enemy) => e.state === 'dead' && (!!e.loot?.length || !!e.items?.length || !!e.coin);
/** A body done with: nothing in it, and it has lain a little while (CORPSE.fade). */
const gone = (e: Enemy) => e.state === 'dead' && !lootable(e) && e.t > CORPSE.fade;
const targetable = (e: Enemy) => alive(e) && e.state !== 'spawn' && e.state !== 'lying';

/** The way you face on landing in a zone: out in the wild, at the settlement's gate you start by (its way out into
 *  the zone; the camera swings round behind you); in your city, whose gates are shut, north into the town. */
export function landFacing(z: { kind: string; town: { gates: { at: Vec }[] } | null; start: Vec }): number {
  return z.kind !== 'town' && z.town?.gates.length ? angleOf(sub(z.town.gates[0].at, z.start)) : Math.PI;
}

export function newPlayer(at: Vec): Player {
  return { pos: { ...at }, vel: { x: 0, z: 0 }, facing: Math.PI, hp: PLAYER.hp, maxHp: PLAYER.hp, calm: 99, action: { kind: 'none' },
    auto: false, target: null, swingT: 0, offT: 0, swings: 0, next: null, shotT: 0, rapidT: 0, trapCd: 0, gcd: 0, chargeCd: 0, clapCd: 0, overpowerT: 0, invuln: 0, rage: 0, mounted: false, runT: 0, hearthT: 0 };
}

/** A new run: the character (its level, talents and gear from `build`) at the start of a zone laid out from
 *  `worldSeed` (the game starts you in your town, `zoneSeed(townSeed, 'town')`), every camp asleep. The town's seed is
 *  that seed's own part. */
export function newGame(seed: number, worldSeed = WORLD_SEED, build: Build = { level: 1, xp: 0 }): State {
  const cls = build.cls ?? build.kit?.cls ?? 'knight';
  const level = Math.max(1, Math.min(MAX_LEVEL, build.level)), z = zone(worldSeed), kit = build.kit ?? kitOf({}, cls), style = build.style && stylesOf(kit, level).includes(build.style) ? build.style : 'shield', gear = gearFxOf(kit, style);
  const difficulty = DIFFICULTY[build.difficulty ?? NORMAL] ? build.difficulty ?? NORMAL : NORMAL, talents = validTalents(build.talents, level, cls);
  const s: State = { tick: 0, seed, worldSeed, townSeed: runSeed(worldSeed), shots: [], phase: 'fight', player: { ...newPlayer(z.start), facing: landFacing(z) }, enemies: [], nextId: 1,
    camps: freshCamps(worldSeed, z),
    level, xp: build.xp, xpRun: 0, difficulty, rageAbility: RAGE_ABILITIES.includes(build.rageAbility ?? 'whirlwind') ? build.rageAbility ?? 'whirlwind' : RAGE_ABILITIES[0], talents, gear, fx: addFx(talentFx(talents, cls), gear), kit, style, cls, ...(build.trained ? { trained: [...build.trained] } : {}), ...(build.ranks ? { ranks: { ...build.ranks } } : {}), ...(build.rides !== undefined ? { rides: build.rides } : {}), petFamily: build.pet ?? null, pet: null, loot: [], found: [], have: { ...build.have },
    kills: 0, killsBy: {}, givers: [], questZone: 'forest', quests: 0, boss: null, recent: { zones: (build.recent?.zones ?? []).filter(k => (ZONES as string[]).includes(k)).slice(0, FRESH.zones), quests: (build.recent?.quests ?? []).filter(id => QUESTS.some(q => q.id === id)).slice(0, FRESH.quests), been: (build.recent?.been ?? build.recent?.zones ?? []).filter(k => (ZONES as string[]).includes(k)), done: Object.fromEntries(Object.entries(build.recent?.done ?? {}).filter(([k]) => (ZONES as string[]).includes(k))), paths: (build.recent?.paths ?? Object.keys(build.recent?.done ?? {}) as Ground[]).filter(k => (ZONES as string[]).includes(k)), explored: Object.fromEntries(Object.entries(build.recent?.explored ?? {}).filter(([k]) => (ZONES as string[]).includes(k)).map(([k, v]) => [k, [...(v ?? [])]])), ...(build.recent?.home === 'town' || (ZONES as string[]).includes(build.recent?.home ?? '') ? { home: build.recent!.home } : {}) }, // (home: where the Hearthstone's set, kept with the character) // (paths: a character from before flight masters were found keeps the zones it's handed quests in) // (been: a character from before it was kept starts with the zones flown to lately)
    place: z.kind === 'town' ? 'town' : null };
  s.player.hp = s.player.maxHp = mods(s).maxHp;
  updatePet(s, []); // (her pet at her side from the start)
  // (The first quests from numbers of their own, so the run's own come out as they would.)
  const keep = s.seed; s.seed = (seed ^ 0x5bd1e995) | 0;
  newQuests(s, true);
  [, s.seed] = rand(keep); // (as the one quest drawn at the start used to)
  if (build.intro && level === 1 && !build.xp && !knowsPath(s, s.questZone)) intro(s);
  return s;
}

/** Logging back in after an update changed the game's shape (Steve 2026-12-18: "it should feel like I can instantly
 *  jump back in"): `fresh` is a new game of the zone the old save was in (laid out as the game lays it out now), and
 *  the character's own part of the old state is carried onto it: where they stood, their health and resource, their
 *  quests (each giver's and how far along), the quest zone, a breadcrumb, this run's tallies, the chests' timers, the
 *  pet, and a fall (the corpse). The camps start afresh. Anything in the old state that no longer makes sense (a quest
 *  or zone that's gone, a spot that's now inside a wall) is left at the fresh game's. */
export function carryOver(fresh: State, old: Partial<State>): State {
  const s = fresh, z = zone(s.worldSeed);
  const num = (v: unknown, d: number) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
  const isZone = (k: unknown): k is ZoneKind => k === 'town' || (ZONES as string[]).includes(k as string);
  const isQuest = (id: unknown) => QUESTS.some(q => q.id === id);
  const keep = (f: () => void) => { try { f(); } catch { /* left at the fresh game's */ } };
  const p = old.player;
  keep(() => {
    if (!p || p.flight) return; // (mid-flight: landed at the zone's flight point, as the fresh game is)
    const at = { x: num(p.pos?.x, NaN), z: num(p.pos?.z, NaN) };
    if (Number.isNaN(at.x) || Number.isNaN(at.z)) return;
    collide(s.worldSeed, at, PLAYER.radius);
    if (!standable(z, at)) return;
    s.player.pos = at; s.player.facing = num(p.facing, s.player.facing);
  });
  keep(() => { if (p) { s.player.hp = Math.max(1, Math.min(s.player.maxHp, num(p.hp, s.player.hp))); s.player.rage = Math.max(0, num(p.rage, s.player.rage)); s.player.calm = num(p.calm, s.player.calm); if (p.shield !== undefined) s.player.shield = num(p.shield, 0); } });
  keep(() => {
    if (!Array.isArray(old.givers)) return;
    const gs = old.givers.filter(g => g && isQuest(g.quest) && isZone(g.where) && ['offer', 'taken', 'done', 'turned'].includes(g.status)).map(({ out: _, ...g }: Giver & { out?: unknown }) => ({ ...g, have: Math.max(0, num(g.have, 0)) })); // (out: once someone out at a landmark gave the quests after an errand; now they're all back in the settlement)
    if (gs.length) s.givers = gs;
  });
  keep(() => { if (isZone(old.questZone)) s.questZone = old.questZone; });
  keep(() => { if (Array.isArray(old.zoneQuests)) s.zoneQuests = old.zoneQuests.filter(isQuest); });
  keep(() => { if (Array.isArray(old.hereQuests)) s.hereQuests = old.hereQuests.filter(isQuest); });
  keep(() => { if (old.crumb === null || isZone(old.crumb)) s.crumb = old.crumb; });
  keep(() => { s.quests = num(old.quests, s.quests); s.kills = num(old.kills, s.kills); s.xpRun = num(old.xpRun, s.xpRun); if (old.killsBy && typeof old.killsBy === 'object') s.killsBy = { ...old.killsBy }; });
  keep(() => { if (Array.isArray(old.found)) s.found = [...old.found]; });
  keep(() => { if (old.chests && typeof old.chests === 'object') s.chests = Object.fromEntries(Object.entries(old.chests).filter(([k]) => isZone(k))); });
  keep(() => { if (old.place === null || typeof old.place === 'string') s.place = old.place; });
  keep(() => { if (old.pet && s.pet && old.pet.family === s.pet.family) s.pet.hp = Math.max(1, Math.min(s.pet.maxHp, num(old.pet.hp, s.pet.hp))); });
  keep(() => {
    if (old.phase !== 'dead' && old.phase !== 'ghost') return;
    const c = old.corpse;
    if (!c || !Number.isFinite(c.x) || !Number.isFinite(c.z)) return;
    s.phase = old.phase; s.corpse = { x: c.x, z: c.z };
    if (s.phase === 'dead') { s.player.hp = 0; s.player.pos = { ...s.corpse }; }
  });
  keep(() => layOut(s)); // (the things for gather and use quests, laid out for this layout)
  return s;
}

/** A new character's start (Steve 2026-12-18, as new humans in WoW start at the abbey): in Lionsford, its flight path
 *  known, at the back of the settlement facing its three givers, the first (the Marshal) whose first quest is a simple one on the boars about it; handed in, he
 *  sends you to your class trainer in the city (`trainer`, handed in by tapping the trainer's building), and back there
 *  the gate warden sends you on to Lionsford again (`letter`). */
function intro(s: State) {
  travel(s, 'plains', []);
  (s.recent.paths ??= []).push('plains');
  const g = s.givers.find(g => g.where === 'plains' && g.at === 0);
  if (!g) return;
  // (Only the Marshal to start (Steve 2026-12-19: one quest, then the trainer, then back; three from then on): the other
  // two givers come back once you're back in Lionsford from the city, `held`.)
  const others = s.givers.filter(o => o !== g && o.where === 'plains').map(o => o.quest);
  s.givers = s.givers.filter(o => o === g || o.where !== 'plains');
  s.zoneQuests = (s.zoneQuests ?? []).filter(q => !others.includes(q) && q !== g.quest);
  if (!s.zoneQuests.includes('chiefBoars')) s.zoneQuests.push('chiefBoars');
  Object.assign(g, { quest: 'chiefBoars', intro: true });
  const at = giverAt(s, s.givers.indexOf(g)), z = zone(s.worldSeed), c = z.town ? { x: z.town.x, z: z.town.z } : z.flight.at;
  // (At the back of the settlement, all three givers in view (Steve 2026-12-19: not straight out into the wild with
  // nothing to do); failing that, a few steps from him, between him and the square, facing him.)
  const view = z.town && overlook(z.town);
  const d = sub(c, at), l = len(d) || 1, p = view ? { ...view.at } : { x: at.x + d.x / l * 3, z: at.z + d.z / l * 3 };
  collide(s.worldSeed, p, PLAYER.radius);
  s.player.pos = p; s.player.facing = view ? view.face : angleOf(sub(at, p));
}

/** A quest, with how many it needs: half for a new character (below level 6, rounded up), to learn on. */
export const questDef = (s: State, id: QuestId) => { const q = QUESTS.find(q => q.id === id)!; return s.level < EASY.below ? { ...q, need: Math.ceil(q.need * QUEST.easy) } : q; };
/** The bottom of the mobs' band just now: your level and the difficulty's. */
/** The bottom of the mobs' band where you are: the zone's own levels (ZONE_LEVEL), whatever yours. */
export const baseOf = (s: State) => mobBase(levelOf(hereKind(s)), s.difficulty);
/** The level of a quest handed in here: yours, within the zone's band. */
export const questLevelOf = (s: State) => questLevel(baseOf(s), s.level);
/** The level of a quest from zone `k` (the tracker's, by each quest's name). */
export const questLevelIn = (s: State, k: ZoneKind) => questLevel(mobBase(levelOf(k), s.difficulty), s.level);
/** The level gear is rolled from (quest rewards, drops): two below the quest level, as when the mobs kept up with you. */
const gearBase = (s: State) => Math.max(1, questLevelOf(s) - 2);

/** The quests a zone could offer: those whose mobs it holds enough of in one area to do it there, on average (Steve,
 *  2026-12-18: "enough mobs for a quest in 1 area"; spreadCamps sizes the areas for them), and bosses whose ground it is
 *  (not those set aside, `off`). */
export function zoneQuests(s: State, k: ZoneKind, seed = zoneSeed(s.townSeed, k)) {
  const mobs = zoneMobs(seed), areas = zoneAreas(seed);
  return QUESTS.filter(q => q.off ? false : q.kind === 'boss' ? q.ground === k
    : q.kind === 'wanted' ? (q.zones as ZoneKind[]).includes(k) && !!((ZONE_MARKS as Record<string, string[] | undefined>)[k])?.includes(q.outlaw!.mark)
    : killQuest(q) ? areas.some(a => a.filter(e => q.from.includes(e)).length >= q.need / q.chance)
    // (Things in the world: in the zones they're found in, round the camps of their mobs if they lie by camps.)
    : (!q.zones || (q.zones as ZoneKind[]).includes(k)) && (q.lie !== 'camps' || mobs.filter(e => q.from.includes(e)).length >= NODE.camps));
}

/** How hard a quest in a zone is: the lowest camp tier you could do it at (its kills all from camps of that tier or
 *  below in one area, on average; things lying by camps, by that many of its mobs), a boss the top, an outlaw RAMP.wanted,
 *  anything else (errands, things in the open or at landmarks) the easiest. */
export function questTier(q: QuestDef, seed: number) {
  const top = RAMP.tiers - 1;
  if (q.kind === 'boss') return top;
  if (q.kind === 'wanted') return RAMP.wanted;
  const enough = killQuest(q) ? q.need / q.chance : q.lie === 'camps' ? NODE.camps : 0;
  if (!enough) return 0;
  const areas = killQuest(q) ? zoneTiers(seed) : [zoneTiers(seed).flat()];
  for (let t = 0; t < top; t++) if (areas.some(a => a.filter(e => e.tier <= t && q.from.includes(e.type)).length >= enough)) return t;
  return top;
}

/** The quests move: to a zone open at your level (ZONE_LEVEL) they've never been in, if there is one (the one opened
 *  earliest: a zone newly opened is where they go next, WoW's way on); else one picked at random, leaning hard away from
 *  those flown to lately (FRESH), never the one they were just in while another is open; and three quests from its
 *  settlement's three givers (`freshQuest`). A new character, never flown anywhere yet, starts in the starting zone
 *  (code name plains: Elwynn and Westfall's, Steve 2026-12-15). */
function newQuests(s: State, first = false) {
  const can = (k: ZoneKind) => zoneQuests(s, k).filter(q => !first || q.kind !== 'boss');
  const was = first ? null : s.questZone, open = ZONES.filter(k => zoneOpen(s, k));
  let zones = open.filter(k => k !== was && can(k).length >= GIVER_SPOTS);
  if (!zones.length) zones = open.filter(k => k !== was && can(k).length);
  if (!zones.length) zones = open.filter(k => can(k).length); // (only one open: the quests stay)
  const been = s.recent.been ??= [], fresh = zones.filter(k => !been.includes(k as Ground)).sort((a, b) => ZONE_LEVEL[a as keyof typeof ZONE_LEVEL] - ZONE_LEVEL[b as keyof typeof ZONE_LEVEL]);
  const zw = (k: ZoneKind) => freshness(s.recent.zones.indexOf(k as Recent['zones'][number]), FRESH.zoneFloor);
  let r: number; [r, s.seed] = rand(s.seed);
  const to = first && !s.recent.zones.length ? 'plains' : fresh[0] ?? zones[pickWeighted(zones.map(zw), r)] ?? 'plains';
  if (!been.includes(to as Ground)) been.push(to as Ground);
  // (Kept: the quests you have on, wherever they're from, and the givers of the zone you're in if it wasn't the quest zone.)
  const here = hereKind(s);
  // (Moved on by a level gained, standing in the zone they were in: its givers' offers stay, as WoW's, without the bonus.)
  s.givers = s.givers.filter(g => g.status === 'taken' || g.status === 'done' || (g.where === here && here !== to && (here !== was || g.status === 'offer')));
  if (here === was && here !== to) s.hereQuests = [...(s.zoneQuests ?? [])];
  s.questZone = to; s.zoneQuests = [];
  stock(s, to, to === here ? s.worldSeed : undefined);
}

/** A zone's three givers each offer a quest (those not already holding one of yours, or done for the quest zone):
 *  judged on the layout you're in (`seed`), or the town-seed layout for the quest zone from afar. */
function stock(s: State, k: ZoneKind, seed?: number) {
  if (held(s, k)) return;
  for (let at = 0; at < GIVER_SPOTS; at++) {
    if (s.givers.some(g => g.where === k && g.at === at)) continue;
    const quest = freshQuest(s, k, seed);
    if (!quest) break;
    usedIn(s, k).push(quest);
    s.givers.push({ quest, have: 0, status: 'offer', at, where: k, step: 1, rewards: rollRewards(s) });
  }
}

/** A new character's Lionsford: only the Marshal till his boars and the visit to your trainer are done (his part 3 on)
 *  and you're back (Steve 2026-12-19); the other two givers offer theirs on your return. */
const held = (s: State, k: ZoneKind) => s.givers.some(g => (g.intro && g.where === k && (g.step ?? 1) < 3) || (g.quest === 'trainer' && g.status !== 'turned')); // (and nowhere else while the visit to your trainer is out: the one quest then (Steve 2026-12-19))

/** The quests a zone's givers have given: the quest zone's since the quests came there, any other's this visit. */
const usedIn = (s: State, k: ZoneKind) => k === s.questZone ? (s.zoneQuests ??= []) : (s.hereQuests ??= []);

/** Landing in a wild zone (every zone has quests, Steve 2026-12-17): offers elsewhere are dropped (but the quest
 *  zone's, kept till it moves) and this zone's givers each offer a fresh one, judged on this layout; the quest zone's
 *  keep where they were. */
function arrive(s: State) {
  const here = hereKind(s);
  s.givers = s.givers.filter(g => g.status === 'taken' || g.status === 'done' || g.where === s.questZone);
  if (here === 'town') return;
  if (here !== s.questZone) s.hereQuests = [];
  stock(s, here, here === s.questZone ? undefined : s.worldSeed);
  layOut(s);
}

/** A quest for one of a zone's givers: one it holds the mobs for that the givers haven't given since the quests came
 *  here (so none twice), at random leaning away from those taken lately; one boss at most, and none in a run's first
 *  three (a run starts on ordinary quests). Null: the zone has no fresh ones left. */
export function freshQuest(s: State, k: ZoneKind, seed?: number, chain: { prev?: QuestDef; before?: QuestDef; near?: EnemyType[]; deliver?: boolean } = {}): QuestId | null {
  const used = [...usedIn(s, k), ...s.givers.filter(g => g.status !== 'turned').map(g => g.quest)], isBoss = (id: QuestId) => QUESTS.find(q => q.id === id)!.kind === 'boss';
  const bossOk = s.quests >= GIVER_SPOTS && !used.some(isBoss);
  const all = zoneQuests(s, k, seed).filter(q => !used.includes(q.id) && (q.kind !== 'boss' || bossOk));
  // A follow-up (CHAIN): now and then an errand to someone out at a landmark; else the story goes on: likelier on the
  // same mobs as the quest before, or (after an errand) on the mobs round the landmark it went to.
  const errands = chain.deliver ? all.filter(q => q.kind === 'deliver') : [];
  let r: number;
  if (errands.length) { [r, s.seed] = rand(s.seed); if (r < CHAIN.deliver) { [r, s.seed] = rand(s.seed); return errands[Math.floor(r * errands.length)].id; } }
  // (One gather quest on at a time (Steve 2026-12-18: not two "retrieve the stolen goods" side by side): while a giver
  // has one on offer or under way, the others' are slaying or looting from the slain.)
  const gathering = s.givers.some(g => g.status !== 'turned' && QUESTS.find(q => q.id === g.quest)?.kind === 'gather');
  let left = all.filter(q => q.kind !== 'deliver' && !(gathering && q.kind === 'gather'));
  // (A zone's fresh quests run out before its givers do (CHAIN.steps): then more of the same work, as WoW's "more of
  // them" follow-ups, never one a giver has on now.)
  if (!left.length) left = zoneQuests(s, k, seed).filter(q => q.kind !== 'deliver' && q.kind !== 'boss' && !(gathering && q.kind === 'gather') && !s.givers.some(g => g.status !== 'turned' && g.quest === q.id));
  if (!left.length) return null;
  // At your level (RAMP, Steve 2026-12-18: "based on my current level"): the hardest tier whose mobs are no higher than
  // you, those at or below it, if any (else the easiest left); the other sort (fights or things) if only it has any.
  const tierOf = new Map(left.map(q => [q.id, questTier(q, seed ?? zoneSeed(s.townSeed, k))]));
  const base = mobBase(levelOf(k), s.difficulty), aim = Array.from({ length: RAMP.tiers }, (_, t) => t).filter(t => campLevel(base, t) <= s.level).pop() ?? 0;
  const easy = (l: QuestDef[]) => l.some(q => tierOf.get(q.id)! <= aim);
  // Never two quests on the same mobs in a row (Steve 2026-12-19: "slay kobolds then next loot candle sticks from them
  // ... feels like you're re doing the same quest"): not on the mobs of the giver's quest before (or, after an errand,
  // the one before that), while anything else is left; and, where there's still a choice, not on the mobs another
  // giver has on offer or under way, so the board doesn't hand out the same mobs twice at once.
  const mobsOf = (l: (QuestDef | undefined)[]) => new Set(l.flatMap(q => q?.from ?? []));
  const prior = mobsOf([chain.prev, chain.prev?.kind === 'deliver' ? chain.before : undefined]);
  const busy = mobsOf(s.givers.filter(g => g.status !== 'turned' && g.where === k).map(g => QUESTS.find(q => q.id === g.quest)));
  for (const fl of [prior, busy]) { const other = left.filter(q => !q.from.some(e => fl.has(e))); if (other.length && (easy(other) || !easy(left))) left = other; } // (never at the cost of quests at your level)
  // Most quests are to slay mobs or loot their bodies (Steve, 2026-12-17: 3 in 4): objects in the world now and then.
  const fights = left.filter(q => killQuest(q) || q.kind === 'boss' || q.kind === 'wanted'), things = left.filter(q => !killQuest(q) && q.kind !== 'boss' && q.kind !== 'wanted');
  if (fights.length && things.length) { [r, s.seed] = rand(s.seed); left = r < CHAIN.fight ? fights : things; if (!easy(left)) left = left === fights ? (easy(things) ? things : fights) : (easy(fights) ? fights : things); }
  const cap = Math.max(aim, Math.min(...left.map(q => tierOf.get(q.id)!)));
  left = left.filter(q => tierOf.get(q.id)! <= cap);
  if (left.some(q => tierOf.get(q.id)! >= aim)) left = left.filter(q => tierOf.get(q.id)! >= aim); // (none of the camps you've outgrown while there's work at yours)
  const ramp = (q: QuestDef) => RAMP.below ** (cap - tierOf.get(q.id)!);
  const kin = (q: QuestDef) => chain.near && q.from.some(e => chain.near!.includes(e)) ? CHAIN.local : 1;
  [r, s.seed] = rand(s.seed);
  return left[pickWeighted(left.map(q => freshness(s.recent.quests.indexOf(q.id), FRESH.questFloor) * kin(q) * ramp(q)), r)].id;
}

/** A quest's rewards to choose from (CHAIN.rewards, shown on its card from the start): items of your own class, each a
 *  different kind of piece where it can be (pieces you're missing likelier, as drops), all greens (Steve 2026-12-18:
 *  blues come only from mobs). */
function rollRewards(s: State): Item[] {
  const out: Item[] = [];
  for (let n = 0; n < CHAIN.rewards; n++) {
    let item!: Item;
    for (let t = 0; t < 8; t++) {
      [item, s.seed] = rollItem(s.seed, gearBase(s), s.nextId, 'green', s.level, s.cls ?? 'knight', s.have, s.level < LOOT.starterBelow); // (below level 6: Recruit's pieces you're missing, the first set)
      if (!out.some(o => o.kind === item.kind)) break;
    }
    s.nextId++; out.push(item);
  }
  // At level 30 (EPIC): now and then one of them is a piece of your epic set you don't hold (shown from the start).
  let e: number; [e, s.seed] = rand(s.seed);
  const left = s.level >= EPIC.level ? epicsLeft(s.cls ?? 'knight', s.have, epicsOut(s)) : [];
  if (left.length && e < EPIC.quest) { let k: number; [k, s.seed] = rand(s.seed); out[0] = epicItem(s.cls ?? 'knight', left[Math.floor(k * left.length)], s.nextId++); }
  return out;
}

/** The epic pieces already about: lying on the ground or on offer as a quest's reward (so none comes twice). */
const epicsOut = (s: State): ItemKind[] => [...s.loot.map(l => l.item), ...s.enemies.flatMap(e => e.items ?? []), ...s.givers.flatMap(g => g.status === 'turned' ? [] : g.rewards ?? [])].filter(i => i.rarity === 'epic').map(i => i.kind);

/** A kill at level 30: a chance (EPIC.kill, or EPIC.rare from a rare elite) of a piece of your epic set you don't hold. */
function rollEpic(s: State, body: Enemy, ev: GameEvent[], chance: number) {
  if (s.level < EPIC.level) return;
  const left = epicsLeft(s.cls ?? 'knight', s.have, epicsOut(s));
  let r: number; [r, s.seed] = rand(s.seed);
  if (!left.length || r >= chance) return;
  [r, s.seed] = rand(s.seed);
  intoBody(body, epicItem(s.cls ?? 'knight', left[Math.floor(r * left.length)], s.nextId++), ev);
}

/** Grey junk (Steve, 2026-12-17: "have some mobs drop greys. These will sell for money and clog up bags"): a kill's
 *  chance (MONEY.junkChance; a boss or rare elite always) of a piece into its body, named for what it was (JUNK). Drawn
 *  from a number of the kill's own, so the run's other rolls come out as they did. */
function rollJunk(s: State, e: Enemy, ev: GameEvent[]) {
  const big = isBoss(e.type) || !!e.rare;
  let r: number, seed = (s.seed ^ Math.imul(e.id + 1, 0x9e3779b1)) | 0;
  [r, seed] = rand(seed);
  if (!big && r >= MONEY.junkChance) return;
  const rule = JUNK.find(j => j.match.test(e.type)) ?? JUNK[JUNK.length - 1];
  [r, seed] = rand(seed); const [name, icon] = rule.items[Math.floor(r * rule.items.length)];
  [r, seed] = rand(seed); const value = Math.max(1, Math.round(MONEY.junk(e.level) * (1 + (r * 2 - 1) * MONEY.spread) * (big ? MONEY.junkBoss : 1)));
  intoBody(e, { id: s.nextId++, kind: 'junk', name, level: e.level, rarity: 'poor', value, icon, suffixes: [], stats: {} }, ev);
}

/** Loose copper (MONEY.coin) into the body of one of the folk who carry it (COIN_FOLK), from a number of the kill's
 *  own (as rollJunk's). */
function rollCoin(s: State, e: Enemy) {
  if (!COIN_FOLK.has(e.type)) return;
  const big = isBoss(e.type) || !!e.rare;
  let r: number, seed = (s.seed ^ Math.imul(e.id + 7, 0x85ebca6b) ^ 0x5bd1e995) | 0;
  [r, seed] = rand(seed);
  if (!big && r >= MONEY.coinChance) return;
  [r, seed] = rand(seed);
  e.coin = Math.max(1, Math.round(MONEY.coin(e.level) * (1 + (r * 2 - 1) * MONEY.coinSpread) * (big ? MONEY.junkBoss : 1)));
}

/** Gear a mob drops goes into its body, to be looted with the rest (Steve, 2026-12-17: looted, not dropped on the ground). */
function intoBody(body: Enemy, item: Item, ev: GameEvent[]) {
  (body.items ??= []).push(item);
  ev.push({ type: 'bodyDrop', id: body.id, pos: { ...body.pos }, item });
}

/** An ordinary quest's XP (`base` of it: QUEST.xp for a whole one) at the quests' level just now; below QUEST.early, a level's at most. */
export const questXpOf = (s: State, base: number, cut = true) => { const ql = questLevelOf(s), xp = Math.round(base * mobScale(ql).xp * xpFor(ql, s.level, true) * (cut ? outgrownCut(s) : 1)); return s.level < QUEST.early ? Math.min(xp, xpToNext(s.level)) : xp; }; // (the first levels: a level a quest at most, QUEST.early)
/** XP from mobs and quests where you are, in a zone you've outgrown: `MOB.outgrown` of it (not in the city). */
export const outgrownCut = (s: State) => hereKind(s) === 'town' ? 1 : outgrownXp(baseOf(s), s.level);
/** A giver's quest's XP handed in: the table's in the quest zone (the bonus zone, QUEST.bonus × the rest), else 1 ÷ QUEST.bonus of it. */
export const giverXp = (s: State, g: Giver) => g.quest === 'letter' ? questXpOf(s, QUEST.xp * CHAIN.crumb, false) : questXpOf(s, questDef(s, g.quest).xp / (g.where === s.questZone ? 1 : QUEST.bonus)); // (the gate warden's letter: the breadcrumb's)
/** How many quests you have on (taken, or done and not yet handed in): at most QUEST.log. */
export const questsOn = (s: State) => s.givers.filter(g => g.status === 'taken' || g.status === 'done').length;

/** The weight of something `rank` places back among the recent (−1: not among them): FRESH. */
const freshness = (rank: number, floor: number) => rank < 0 ? 1 : 1 - (1 - floor) * FRESH.regrow ** rank;

/** Which of some weights a roll `r` (0..1) lands on. */
function pickWeighted(w: number[], r: number) {
  let t = r * w.reduce((a, b) => a + b, 0);
  for (let k = 0; k < w.length; k++) if ((t -= w[k]) < 0) return k;
  return w.length - 1;
}

/** Something just done goes to the front of its recent list (once), the list kept to `max`. */
const remember = <T>(l: T[], x: T, max: number) => { const k = l.indexOf(x); if (k >= 0) l.splice(k, 1); l.unshift(x); l.length = Math.min(l.length, max); };

/** Your class's trainer's building in the city (TRAINER_PIECE). */
export const trainerOf = (s: State) => townOf(s).pieces.find(q => q.kind.startsWith(TRAINER_PIECE[s.cls] ?? 't_barracks_')) ?? null;

/** Where a quest giver stands: in their zone's settlement (only there, so only while you're in that zone). */
export const giverAt = (s: State, k: number): Vec => { const g = s.givers[k], m = g && awayAt(g); return m ? contactAt(s.worldSeed, m) : zone(s.worldSeed).town?.givers[g?.at ?? k] ?? zone(s.worldSeed).flight.at; };
/** Whether a giver stands in the zone you're in. */
export const giverHere = (s: State, k: number) => !!s.givers[k] && s.givers[k].where === hereKind(s) && !!zone(s.worldSeed).town;
/** Whether you're in a zone with quest givers (any wild zone's settlement). */
export const atQuests = (s: State) => s.givers.some((_, k) => giverHere(s, k));

/** Speak to a quest giver (within reach): take the quest they offer, or hand in the one that's done (with the reward
 *  picked: `pick`). */
function talk(s: State, k: number, ev: GameEvent[], pick = 0, bagFull = false) {
  const g = s.givers[k];
  // (The visit to your class trainer: handed in at the trainer's building in the city, tapped there.)
  if (g?.quest === 'trainer' && g.status === 'done') {
    if (hereKind(s) === 'town') { handIn(s, ev, k, pick, bagFull); if (!s.givers.some(o => o.quest === 'letter')) s.givers.push({ quest: 'letter', have: 0, status: 'offer', at: 0, where: 'town', step: 1 }); layOut(s); }
    return;
  }
  const at = g && giverHere(s, k) && giverAt(s, k);
  if (!g || !at || len(sub(at, s.player.pos)) > HEARTH.talk) return;
  if (g.quest === 'trainer' && g.status === 'offer') {
    if (questsOn(s) >= QUEST.log) { ev.push({ type: 'questLogFull' }); return; }
    g.status = 'done'; g.have = 1; remember(s.recent.quests, g.quest, FRESH.quests);
    ev.push({ type: 'questAccept', id: g.quest, giver: k });
    return;
  }
  // (The gate warden's letter: carried as the breadcrumb is, delivered walking into the settlement it's for. It takes
  // no room in the log.)
  if (g.quest === 'letter') {
    if (g.status !== 'offer') return;
    g.status = 'turned'; s.crumb = 'plains'; // (Lionsford's)
    ev.push({ type: 'questAccept', id: g.quest, giver: k });
    return;
  }
  if (g.status === 'offer' && questsOn(s) >= QUEST.log) { ev.push({ type: 'questLogFull' }); return; }
  if (g.status === 'offer') {
    g.status = 'taken'; g.have = 0; remember(s.recent.quests, g.quest, FRESH.quests);
    // An errand: carried to whoever's out at a landmark well away, handed in to them (who then has quests of their own).
    if (questDef(s, g.quest).kind === 'deliver') {
      if (!g.dest) { let r: number; [r, s.seed] = rand(s.seed); g.dest = destFor(s.worldSeed, at, r) ?? undefined; }
      if (g.dest) { g.have = 1; g.status = 'done'; }
    }
    ev.push({ type: 'questAccept', id: g.quest, giver: k });
    layOut(s);
  }
  else if (g.status === 'done') handIn(s, ev, k, pick, bagFull);
}

/** Whoever a giver is now: someone out at a landmark (an errand's, taken to them to hand in), or null: one of the
 *  settlement's. Every quest is offered in the settlement (Steve 2026-12-18); only errands are handed in out there. */
export const awayAt = (g: Giver): MarkKind | null => (g.status === 'done' && g.dest) || null;

/** The things in the world for the gather and use quests you have on in the zone you're in: laid out afresh in a new
 *  layout, as many as each still wants (a gather quest's a few spare); those of quests done or given up go. */
function layOut(s: State) {
  const here = hereKind(s);
  if (s.nodes?.seed !== s.worldSeed) s.nodes = { seed: s.worldSeed, list: [] };
  const want = s.givers.filter(g => g.status === 'taken' && g.where === here && g.have < questDef(s, g.quest).need);
  // (What you plant (waymarkers, snares) stays standing while you're in the zone; the rest go once used.)
  s.nodes.list = s.nodes.list.filter(n => n.done ? questDef(s, n.quest).fx === 'plant' : want.some(g => g.quest === n.quest));
  if (here === 'town') return;
  for (const g of want) {
    const q = questDef(s, g.quest);
    if (q.kind !== 'gather' && q.kind !== 'use' && q.kind !== 'explore') continue;
    const has = s.nodes.list.filter(n => n.quest === q.id && !n.done).length, n = q.need - g.have + (q.kind === 'gather' ? NODE.spare : 0) - has;
    if (n <= 0) continue;
    let ps: Vec[]; [ps, s.seed] = layNodes(s.worldSeed, q, n, s.nodes.list.map(o => o.pos), s.seed);
    for (const pos of ps) s.nodes.list.push({ id: s.nextId++, quest: q.id, pos });
  }
}

/** The quest thing within reach of you (the nearest), if any. */
export function nodeNear(s: State): QuestNode | null {
  if (s.nodes?.seed !== s.worldSeed) return null;
  const p = s.player.pos;
  let best: QuestNode | null = null, bd = NODE.reach;
  for (const n of s.nodes.list) { const d = Math.hypot(n.pos.x - p.x, n.pos.z - p.z); if (!n.done && d <= bd && questDef(s, n.quest).kind !== 'explore') { bd = d; best = n; } }
  return best;
}

/** A landmark to scout (an Explore quest, as WoW's): reached (within NODE.scout m of its spot), it's done. */
function scout(s: State, ev: GameEvent[]) {
  if (s.nodes?.seed !== s.worldSeed) return;
  const p = s.player.pos;
  for (const n of s.nodes.list) if (!n.done && Math.hypot(n.pos.x - p.x, n.pos.z - p.z) < NODE.scout && questDef(s, n.quest).kind === 'explore') useNode(s, n, ev);
}

/** A quest's thing picked up or used (Loot by it, or it tapped): one more for its count. Using one on their things (a
 *  tent fired, a cauldron cleansed) brings the camps near down on you. */
function useNode(s: State, n: QuestNode, ev: GameEvent[]) {
  const g = s.givers.find(g => g.quest === n.quest && g.status === 'taken');
  if (!g) return;
  const q = questDef(s, n.quest);
  n.done = true; g.have++;
  ev.push({ type: 'questNode', id: n.id, quest: q.id, pos: { ...n.pos } });
  ev.push({ type: 'questItem', id: q.id, pos: { ...n.pos }, have: Math.min(g.have, q.need), need: q.need });
  if (q.kind === 'use') {
    const near = new Set(s.enemies.filter(e => alive(e) && e.camp && Math.hypot(e.pos.x - n.pos.x, e.pos.z - n.pos.z) < NODE.alarm).map(e => e.camp));
    for (const c of near) aggroCamp(s, c);
  }
  if (g.have >= q.need) { questReady(g, ev); layOut(s); }
}

/** A quest handed in: its XP, and the reward you picked, straight into your bag (or, the bag full, dropped at your
 *  feet to pick up once there's room). The giver then offers a follow-up at once (CHAIN), while the zone has fresh quests; once every giver
 *  has none left, the quests move to another zone, with a breadcrumb paid on reaching it. */
function handIn(s: State, ev: GameEvent[], k: number, pick = 0, bagFull = false) {
  const g = s.givers[k], q = questDef(s, g.quest), xp = giverXp(s, g), bonus = g.where === s.questZone;
  s.quests++;
  ev.push({ type: 'questDone', id: q.id, xp, coin: MONEY.quest(questLevelOf(s)), giver: k, where: g.where });
  // (Counted to the zone it was from: questsIn.)
  const done = s.recent.done ??= {};
  done[g.where as Ground] = (done[g.where as Ground] ?? 0) + 1;
  gainXp(s, xp, s.player.pos, ev, true);
  const reward = g.rewards?.[pick] ?? g.rewards?.[0];
  const give = (item?: Item) => bagFull ? dropItem(s, s.player.pos, ev, 0, false, s.level < LOOT.starterBelow, item, true) : take(s, item ?? rollDrop(s, 0, s.level < LOOT.starterBelow), ev);
  if (reward) give(reward);
  else for (let n = 0; n < LOOT.quest; n++) give();
  const was = g.dest; delete g.dest; // (a delivery handed in out at a landmark: the giver's next quest is still offered back in the settlement (Steve 2026-12-18: every quest starts in the zone's hub), likelier on the mobs round where it went)
  followUp(s, g, was);
  layOut(s);
  if (bonus && g.where === s.questZone && s.givers.filter(x => x.where === g.where).every(x => x.status === 'turned')) { // (not if a level gained with it has already sent them on: moveOn)
    newQuests(s); s.crumb = s.questZone;
    ev.push({ type: 'questsMoved', to: s.questZone, xp: questXpOf(s, QUEST.xp * CHAIN.crumb, false) });
  }
}

/** A giver's next quest, straight after one's handed in (up to CHAIN.steps from them), or nothing more ('turned'). */
function followUp(s: State, g: Giver, was?: MarkKind) {
  const step = g.step ?? 1, prev = questDef(s, g.quest);
  // (After an errand out to a landmark: likelier on the mobs round it. A giver's second step: maybe an errand.)
  const at = was && hereKind(s) === g.where ? contactAt(s.worldSeed, was) : null;
  const near = was ? [...markMobs(was), ...(at ? zone(s.worldSeed).camps.filter(c => Math.hypot(c.x - at.x, c.z - at.z) < CHAIN.localR).flatMap(c => c.enemies) : [])] : undefined;
  // (A new character's first giver: after the boars, off to their class trainer in the city.)
  if (g.intro && step === 1) { Object.assign(g, { quest: 'trainer', have: 0, status: 'offer', step: 2, rewards: rollRewards(s), prev: prev.id }); return; }
  const next = step < CHAIN.steps ? freshQuest(s, g.where, g.where === s.questZone ? undefined : s.worldSeed, { prev, before: g.prev ? questDef(s, g.prev) : undefined, near, deliver: step === 1 && prev.kind !== 'deliver' }) : null;
  if (!next) { g.status = 'turned'; return; }
  usedIn(s, g.where).push(next);
  Object.assign(g, { quest: next, have: 0, status: 'offer', step: step + 1, rewards: rollRewards(s), prev: prev.id });
  // (An errand: whom it's for is known from the offer, so its giver can say.)
  if (questDef(s, next).kind === 'deliver' && hereKind(s) === g.where) { let r: number; [r, s.seed] = rand(s.seed); g.dest = destFor(s.worldSeed, giverAt(s, s.givers.indexOf(g)), r) ?? undefined; }
}

/** Giving up a quest (from the quest log, anywhere): its count gone, its giver offers it again. */
function abandon(s: State, k: number, ev: GameEvent[]) {
  const g = s.givers[k];
  if (!g || (g.status !== 'taken' && g.status !== 'done')) return;
  if (questDef(s, g.quest).kind === 'boss' && s.boss !== null && g.where === hereKind(s)) { s.enemies = s.enemies.filter(e => e.camp !== 0 || lootable(e)); s.boss = null; } // (his lair empties)
  g.status = 'offer'; g.have = 0; // (an errand's someone stays the same: offered again, it goes to them)
  ev.push({ type: 'questAbandon', id: g.quest, giver: k });
  layOut(s);
}

/** The breadcrumb (Steve 2026-12-17, as WoW's letters from one zone to the next): a letter for the settlement of the
 *  zone the quests moved to, delivered walking in through its walls: its XP, and its flight master found. */
function updateCrumb(s: State, ev: GameEvent[]) {
  if (!s.crumb || hereKind(s) !== s.crumb || s.tick % 6) return;
  const z = zone(s.worldSeed);
  if (!z.town || !inTown(z.town, s.player.pos, 1)) return;
  const xp = questXpOf(s, QUEST.xp * CHAIN.crumb, false);
  ev.push({ type: 'crumb', to: s.crumb, xp, name: z.town.name });
  s.crumb = null;
  gainXp(s, xp, s.player.pos, ev, true);
  if (!knowsPath(s, hereKind(s))) { (s.recent.paths ??= []).push(hereKind(s) as Ground); ev.push({ type: 'flightPath', zone: hereKind(s), name: z.town.name }); }
}

/** The places of a zone you've found, kept for good (the zone's map grey elsewhere till then). */
export const exploredIn = (s: State, k: ZoneKind): number[] => s.recent.explored?.[k as Ground] ?? [];

/** Exploring (explore.ts): walking into a place of the zone not yet found shows it on the map for good (Steve
 *  2026-12-17: "Zone map stays grey until you've explored parts of it like in wow") and brings up "Discovered: [its
 *  name]" with some XP. Every place found: the zone explored. Looked at four times a second. */
function updateDiscover(s: State, ev: GameEvent[]) {
  if (s.tick % 15) return;
  const z = zone(s.worldSeed);
  if (z.kind === 'town') return;
  const places = placesOf(z);
  if (!places.length) return;
  const all = s.recent.explored ??= {}, areas = all[z.kind as Ground] ??= [];
  const p = s.player.pos, k = placeAt(z, p);
  if (k < 0 || areas.includes(k)) return;
  areas.push(k);
  const xp = s.level >= MAX_LEVEL ? 0 : Math.max(1, Math.round(xpToNext(s.level) * DISCOVER.xp));
  ev.push({ type: 'discover', name: places[k].name, xp, pos: { ...p } });
  gainXp(s, xp, p, ev, true);
  if (areas.length === places.length) ev.push({ type: 'explored', zone: z.kind });
}

/** A taken quest's done: back to its giver to hand it in. */
function questReady(g: State['givers'][number], ev: GameEvent[]) {
  g.status = 'done';
  ev.push({ type: 'questReady', id: g.quest });
}

/** XP goes to the character; each level (the ding) makes it a little stronger and heals it fully. */
function gainXp(s: State, amount: number, at: Vec, ev: GameEvent[], quest = false) {
  s.xpRun += amount; const was = s.level;
  ev.push({ type: 'xp', amount, pos: { ...at }, ...(quest ? { quest: true as const } : {}) });
  if (s.level >= MAX_LEVEL) return;
  s.xp += amount;
  while (s.level < MAX_LEVEL && s.xp >= xpToNext(s.level)) {
    s.xp -= xpToNext(s.level); s.level++;
    s.player.hp = s.player.maxHp = mods(s).maxHp;
    ev.push({ type: 'levelUp', level: s.level });
  }
  if (s.level >= MAX_LEVEL) s.xp = 0;
  if (s.level > was) moveOn(s, ev);
}

/** The breadcrumb to the next zone (Steve 2026-12-18: "when the player is the same level as the lowest level of the zone
 *  in the guide"): reaching the level a zone the quests have never been in opens at (`guideLevel`), the quests move
 *  there with a letter for its settlement, whatever's left where they were (still offered there, without the bonus). */
function moveOn(s: State, ev: GameEvent[]) {
  const been = s.recent.been ?? [];
  if (!ZONES.some(k => k !== s.questZone && !been.includes(k as Ground) && zoneOpen(s, k) && zoneQuests(s, k).length)) return;
  const was = s.questZone;
  newQuests(s);
  if (s.questZone === was) return;
  s.crumb = s.questZone;
  ev.push({ type: 'questsMoved', to: s.questZone, xp: questXpOf(s, QUEST.xp * CHAIN.crumb, false) });
}

/** Walking into an area or back out to the forest: its name comes up (nothing moves you: the areas are joined to the
 *  forest by their passages). */
function updateCave(s: State, ev: GameEvent[]) {
  const z = zone(s.worldSeed), here: string = z.town && inTown(z.town, s.player.pos) ? 'town' : dungeonAt(z, s.player.pos)?.kind ?? (z.woods?.length || !z.dungeons.length ? `forest:${woodAt(z, s.player.pos)}` : z.dungeons[0].kind); // (pushed past a wild zone's edge: still its ground)
  if (here === s.place) return;
  // Named once you're a few steps in (or out), so wavering at the edge doesn't flash it back and forth.
  const p = s.player.pos, inside = here !== 'town' && dungeonAt(z, p);
  if (inside ? depthIn(inside, p) < 3 : z.dungeons.some(d => d.mouths.some(m => Math.hypot(p.x - m.at.x, p.z - m.at.z) < 3))) return;
  if (here !== 'town' && z.town && inTown(z.town, p, 2.5)) return; // (just out of the gate: a few steps more)
  // (Between two stretches of forest: named once you're a few steps into the new one's chunk.)
  if (here.startsWith('forest:') && s.place?.startsWith('forest:')) { const C = CHUNKS.size, fx = (((p.x + WORLD.hw) % C) + C) % C, fz = (((p.z + WORLD.hh) % C) + C) % C; if (Math.min(fx, C - fx, fz, C - fz) < 3) return; }
  const forest = here.startsWith('forest:');
  const wasForest = s.place?.startsWith('forest:'), left = s.place === 'town';
  s.place = here;
  if (forest && wasForest) return; // (every stretch of forest goes by the zone's one name: nothing new to show)
  const name = forest ? (z.woods[woodAt(z, p)]?.name ?? z.name) : here === 'town' ? z.town!.name : z.dungeons.find(g => g.kind === here)!.name;
  ev.push({ type: 'cave', enter: !forest && here !== 'town', at: { ...s.player.pos }, name, label: here === 'town' ? (z.kind === 'town' ? BIOME_LABEL.town : BIOME_LABEL[z.kind]) : '', ...(left && { left }) });
}
/** Drop an item on the ground near `at`: a green, or (the Chieftain's, sometimes) a blue. */
function dropItem(s: State, at: Vec, ev: GameEvent[], blueChance = 0, clear = false, starter = false, given?: Item, near = false) {
  let a: number, b: number;
  [b, s.seed] = rand(s.seed);
  const item = given ?? rollDrop(s, blueChance, starter, b);
  [a, s.seed] = rand(s.seed);
  // (`near`: by your feet, a quest's reward that wouldn't fit in your bag.)
  let pos = near ? { x: at.x + Math.sin(a * 6.283) * 1.2, z: at.z + Math.cos(a * 6.283) * 1.2 } : { x: at.x + Math.sin(a * 6.283) * 2.5, z: at.z + Math.cos(a * 6.283) * 2.5 };
  // `clear`: land it out of your reach (on the far side of the mob from you), so it's picked up by walking over it, not
  // the moment it drops.
  const p = s.player.pos;
  if (clear && Math.hypot(pos.x - p.x, pos.z - p.z) < LOOT.reach + 1.2) {
    // (From a quest giver you're standing by: off to one side.)
    const l = Math.hypot(at.x - p.x, at.z - p.z), dx = l > 0.5 ? (at.x - p.x) / l : Math.sin(a * 6.283), dz = l > 0.5 ? (at.z - p.z) / l : Math.cos(a * 6.283), far = LOOT.reach + 1.6;
    pos = { x: p.x + dx * far + (a - 0.5) * 1.5, z: p.z + dz * far + (b - 0.5) * 1.5 };
  }
  collide(s.worldSeed, pos, 0.3);
  s.loot.push({ id: item.id, pos, item, ...(clear ? { reward: LOOT.rewardAfter } : {}) });
  ev.push({ type: 'drop', id: item.id, from: { x: at.x, z: at.z }, pos: { ...pos }, item });
}

/** A fresh item for you: a green, or (by `blueChance`) a blue; `b` a roll already made for it. */
function rollDrop(s: State, blueChance = 0, starter = false, b?: number): Item {
  let item: Item;
  if (b === undefined) [b, s.seed] = rand(s.seed);
  [item, s.seed] = rollItem(s.seed, gearBase(s), s.nextId++, b < blueChance ? 'blue' : 'green', s.level, s.cls ?? 'knight', s.have, starter);
  return item;
}

/** An item yours: found this run, filling in what you have, and into the bag (the UI's pickup). */
function take(s: State, item: Item, ev: GameEvent[], id = item.id) {
  s.found.push(item);
  if (usable(s.cls ?? 'knight', item)) s.have[item.kind] = Math.max(s.have[item.kind] ?? -1, heldBracket(item));
  ev.push({ type: 'pickup', id, item });
}

/** Walk over an item to pick it up. A quest's reward comes to you by itself a moment after it lands, so it's never
 *  left behind. */
function updateLoot(s: State, ev: GameEvent[], all = false, bagFull = false) {
  s.loot = s.loot.filter(l => {
    if (l.reward !== undefined) l.reward -= TICK;
    if (!all && len(sub(l.pos, s.player.pos)) > LOOT.reach && !(l.reward !== undefined && l.reward <= 0)) { l.full = false; return true; }
    // The bag full: it stays where it lies (told once, as you reach it).
    if (!all && bagFull) { if (!l.full) ev.push({ type: 'bagFull' }); l.full = true; return true; }
    take(s, l.item, ev, l.id);
    return false;
  });
}

/** Whether something of radius `r` can stand at `c` (its middle and its edges all on open ground). */
const fits = (z: ReturnType<typeof zone>, c: Vec, r: number) =>
  standable(z, c) && [[r, 0], [-r, 0], [0, r], [0, -r]].every(([dx, dz]) => standable(z, { x: c.x + dx, z: c.z + dz }));

/** A boss quest's boss rises in his lair (as you come within sight of it), an escort either side, and waits there for
 *  you like a camp. */
function spawnBoss(s: State, ev: GameEvent[], ground: Ground) {
  const z = zone(s.worldSeed), { boss, escort } = BOSSES[ground], lair = z.lairs[ground]!;
  let at = { ...lair };
  for (let k = 0; k < 24 && !fits(z, at, ENEMIES[boss].radius); k++) at = { x: lair.x + Math.sin(k * 2.4) * (1 + k * 0.4), z: lair.z + Math.cos(k * 2.4) * (1 + k * 0.4) };
  const d = ENEMIES[boss], level = bossLevel(questLevelOf(s)), hp = Math.round(d.hp * mobScale(level).hp);
  const id = s.nextId++;
  s.enemies.push({ id, type: boss, level, camp: 0, home: { ...at }, pos: { ...at }, knock: { x: 0, z: 0 }, facing: Math.PI, hp, maxHp: hp,
    state: 'spawn', t: d.spawn, cd: 1, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 });
  s.boss = id;
  ev.push({ type: 'spawn', id }, { type: 'bossRises', id, pos: { ...at } });
  // His escort rises either side of him: two of his ground's toughest, as hardy as the Chieftain's guards.
  const g = ENEMIES[escort], glevel = bossLevel(questLevelOf(s), true), ghp = Math.round(Math.max(g.hp, ENEMIES.guard.hp) * mobScale(glevel).hp);
  for (const side of [-1, 1]) {
    // Either side of him if there's room; in a narrow tunnel, in front of or behind him instead; never inside a wall.
    const tries = [[side * 2.6, 0.8], [side * 1.6, 0.6], [0, side * 2.4], [side * 1.2, side * 1.6], [0, side * 1.4]];
    const off = tries.find(([dx, dz]) => fits(z, { x: at.x + dx, z: at.z + dz }, g.radius)) ?? [0, 0];
    const pos = { x: at.x + off[0], z: at.z + off[1] };
    collide(s.worldSeed, pos, g.radius);
    const gid = s.nextId++;
    s.enemies.push({ id: gid, type: escort, level: glevel, camp: 0, home: { ...pos }, pos, knock: { x: 0, z: 0 }, facing: Math.PI, hp: ghp, maxHp: ghp,
      state: 'spawn', t: g.spawn, cd: 1.5, token: false, orbit: side, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 });
    ev.push({ type: 'spawn', id: gid });
  }
}

/** A boss quest: its boss rises in his lair as you come within sight of it, and (if you leave him be) sinks back once
 *  you're well away, to rise again when you return, whole. */
function updateLair(s: State, ev: GameEvent[]) {
  const g = s.givers.find(g => g.status === 'taken' && g.where === hereKind(s) && questDef(s, g.quest).kind === 'boss');
  if (!g || s.phase !== 'fight') return;
  const q = questDef(s, g.quest), lair = zone(s.worldSeed).lairs[q.ground!];
  if (!lair) return; // (his ground is another zone)
  const dist = len(sub(lair, s.player.pos));
  if (s.boss === null) { if (dist < CAMP.wake) spawnBoss(s, ev, q.ground!); return; }
  const mine = s.enemies.filter(e => e.camp === 0);
  if (dist > CAMP.sleep && mine.some(e => e.id === s.boss) && mine.every(e => e.state === 'idle' || e.state === 'spawn' || e.state === 'home' || e.state === 'dead')) {
    s.enemies = s.enemies.filter(e => e.camp !== 0 || lootable(e)); // (bodies with something in them stay for you)
    s.boss = null;
  }
}

/** The camp the Wanted quests' outlaws and their guards belong to (none of the zone's). */
const OUTLAW_CAMP = -2;
/** The Wanted quest taken here, if any (QuestDef.outlaw). */
const wantedHere = (s: State) => s.givers.find(g => g.status === 'taken' && g.where === hereKind(s) && questDef(s, g.quest).kind === 'wanted');
/** Where a Wanted quest's outlaw stands: by his landmark, on open ground. */
function outlawSpot(s: State, q: QuestDef): Vec | null {
  const z = zone(s.worldSeed), m = z.marks?.find(m => m.kind === q.outlaw!.mark);
  if (!m) return null;
  const r = ENEMIES[q.outlaw!.type].radius;
  for (let k = 0; k < 40; k++) { const a = m.rot + k * 2.4, d = m.r * 0.55 + k * 0.5, at = { x: m.x + Math.sin(a) * d, z: m.z + Math.cos(a) * d }; if (fits(z, at, r + 1.2)) return at; }
  return { x: m.x, z: m.z };
}

/** A Wanted quest (WANTED): its outlaw and his guard stand at his landmark as you come within sight of it, as a camp
 *  does, and go once you're well away and they're back home unhurt; his body holds his head. */
function updateOutlaw(s: State, ev: GameEvent[]) {
  const mine = s.enemies.filter(e => e.camp === OUTLAW_CAMP);
  const g = wantedHere(s);
  if (!g || s.phase !== 'fight' || g.have >= 1) {
    if (mine.some(e => alive(e))) s.enemies = s.enemies.filter(e => e.camp !== OUTLAW_CAMP || lootable(e)); // (given up, or done: they go)
    return;
  }
  const q = questDef(s, g.quest), at = outlawSpot(s, q);
  if (!at) return;
  const dist = len(sub(at, s.player.pos)), up = mine.filter(alive);
  if (!mine.some(e => e.named)) { // (him not about (nor his body): he's there as you come near)
    if (dist >= CAMP.wake) return;
    const o = q.outlaw!, level = questLevelOf(s) + WANTED.levels, d = ENEMIES[o.type], hp = Math.round(d.hp * mobScale(level).hp * WANTED.hp), id = s.nextId++;
    s.enemies.push({ id, type: o.type, level, camp: OUTLAW_CAMP, home: { ...at }, pos: { ...at }, knock: { x: 0, z: 0 }, facing: Math.PI, hp, maxHp: hp,
      state: 'spawn', t: d.spawn, cd: 1, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0, named: o.name, ...(o.torch ? { torch: true as const } : {}) });
    ev.push({ type: 'spawn', id });
    const gd = ENEMIES[o.guard], glevel = questLevelOf(s), ghp = Math.round(gd.hp * mobScale(glevel).hp), z = zone(s.worldSeed);
    const off = [[2.2, 1.2], [-2.2, 1.2], [0, 2.4], [1.6, -1.6], [-1.6, -1.6]].find(([dx, dz]) => fits(z, { x: at.x + dx, z: at.z + dz }, gd.radius)) ?? [0, 1.5];
    const pos = { x: at.x + off[0], z: at.z + off[1] }, gid = s.nextId++;
    s.enemies.push({ id: gid, type: o.guard, level: glevel, camp: OUTLAW_CAMP, home: { ...pos }, pos, knock: { x: 0, z: 0 }, facing: Math.PI, hp: ghp, maxHp: ghp,
      state: 'spawn', t: gd.spawn, cd: 1.5, token: false, orbit: -1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 });
    ev.push({ type: 'spawn', id: gid });
    return;
  }
  // Well away, and he's waiting where he stood, unhurt: they go, to be there again when you come back.
  if (dist > CAMP.sleep && up.some(e => e.named) && up.every(e => (e.state === 'idle' || e.state === 'home' || e.state === 'spawn') && e.hp >= e.maxHp))
    s.enemies = s.enemies.filter(e => e.camp !== OUTLAW_CAMP || lootable(e));
}

/** The Hearthstone's cast: a hit sets it back a little; when it's done, you're by the door of the inn it's set to
 *  (`homeOf`: Lionsford's till you pick another at a tavern; Steve 2026-12-18), wherever you were. */
function updateHearth(s: State, hp0: number, ev: GameEvent[]) {
  const p = s.player;
  if (p.hearthT <= 0) return;
  if (p.hp < hp0) p.hearthT = Math.min(HEARTH.cast, p.hearthT + HEARTH.pushback);
  p.hearthT -= TICK;
  if (p.hearthT > 0) return;
  p.hearthT = 0;
  const from = { ...p.pos };
  const home = homeOf(s);
  if (hereKind(s) !== home) travel(s, home, ev);
  const to = { ...homeTown(s).hearth };
  collide(s.worldSeed, to, 0.4);
  ev.push({ type: 'hearthed', from, to: { ...to } });
  p.pos = to; p.vel = { x: 0, z: 0 }; p.auto = false; p.target = null; p.next = null;
}

/** Off to another zone (flown from a flight master, hearthed home to the city, or walked through a pass): its camps
 *  asleep, whatever was about here is left behind (loot lying about comes with you), and you land by its flight master
 *  (or, walked over through a pass, just inside the mouth of the way back, as far across it as you were and facing on
 *  the way you were going, so you walk on without a break). Every zone is one fixed map (plans.ts). */
function travel(s: State, to: ZoneKind, ev: GameEvent[], from?: ZoneKind, out = 0, across = 0) {
  updateLoot(s, ev, true);
  const was = { ...s.player.pos };
  // (Every wild zone is one fixed map, its plan's (plans.ts; Steve 2026-12-17): the seed only names it.)
  s.worldSeed = zoneSeed(s.townSeed, to);
  if (to !== 'town') remember(s.recent.zones, to, FRESH.zones);
  const z = zone(s.worldSeed), p = s.player;
  s.camps = freshCamps(s.worldSeed, z);
  s.enemies = []; s.shots = []; s.boss = null; s.trap = null; s.place = null;
  // (Walked in through a pass from the zone next door: you arrive on the road just inside its way back.)
  const back = from ? z.exits?.find(e => e.to === from) : undefined;
  if (back) {
    // (Just where you'd be if the two zones lay side by side, mouth to mouth: as far over the line, as far across the
    // way, whose sides run opposite ways on the two sides of the edge.)
    const { n, t } = passAxes(back);
    p.pos = { x: back.at.x - n.x * out - t.x * across, z: back.at.z - n.z * out - t.z * across };
    collide(s.worldSeed, p.pos, PLAYER.radius);
  } else { p.pos = { ...z.flight.land }; p.facing = landFacing(z); }
  p.vel = { x: 0, z: 0 }; p.auto = false; p.target = null; p.next = null; p.hearthT = 0; p.action = { kind: 'none' };
  arrive(s);
  ev.push({ type: 'flew', to, name: z.name, ...(back ? { walked: true, shift: sub(p.pos, was) } : {}) });
}

/** A pass's way out (n, from its road inside to its mouth) and across it (t). */
function passAxes(e: { at: Vec; land: Vec }) {
  const d = sub(e.at, e.land), l = len(d) || 1, n = { x: d.x / l, z: d.z / l };
  return { n, t: { x: -n.z, z: n.x } };
}

/** Walking out of a zone through one of its passes (plans.ts; Steve, 2026-12-17: "entrances and exits to each zone
 *  walkable", then "remove loading screens between zones when running between them"): cross the mouth's line on the
 *  zone's edge and you're in the zone beyond, at any level (its quests wait on the level, not the road), walking on
 *  from just inside its way back. */
function walkOut(s: State, ev: GameEvent[]) {
  const here = hereKind(s), p = s.player.pos;
  for (const e of zone(s.worldSeed).exits ?? []) {
    const { n, t } = passAxes(e), r = sub(p, e.at), out = r.x * n.x + r.z * n.z, across = r.x * t.x + r.z * t.z;
    if (out > PASS.edge && out < 8 && Math.abs(across) < PASS.half) { travel(s, e.to, ev, here, out, across); return; }
  }
}

/** A zone's ground as a box (m): the city's bounds, a wild zone's area. */
export function zoneRect(z: Zone) {
  if (z.bounds) return z.bounds;
  const b = z.dungeons[0]?.box;
  return b ? { x0: b.cx0 * CELL, z0: b.cz0 * CELL, x1: (b.cx1 + 1) * CELL, z1: (b.cz1 + 1) * CELL } : { x0: -WORLD.hw, z0: -WORLD.hh, x1: WORLD.hw, z1: WORLD.hh };
}
/** How far (m) from a point inside a box along a direction to its edge. */
function toEdge(r: { x0: number; z0: number; x1: number; z1: number }, p: Vec, d: Vec) {
  const ax = d.x > 1e-6 ? (r.x1 - p.x) / d.x : d.x < -1e-6 ? (r.x0 - p.x) / d.x : Infinity;
  const az = d.z > 1e-6 ? (r.z1 - p.z) / d.z : d.z < -1e-6 ? (r.z0 - p.z) / d.z : Infinity;
  return Math.max(0, Math.min(ax, az));
}
/** Which way a zone lies from another on the world map (plans.ts WORLD_GRID; north is −z). */
export function bearing(from: ZoneKind, to: ZoneKind): Vec {
  const a = WORLD_GRID[from] ?? [0, 0], b = WORLD_GRID[to] ?? [0, 1], d = { x: b[0] - a[0], z: b[1] - a[1] }, l = len(d);
  return l ? { x: d.x / l, z: d.z / l } : { x: 0, z: -1 };
}

/** Fly from a flight master (within reach of him) to another zone: up on his gryphon, out over the zone the way the
 *  other lies on the map (Steve 2026-12-17: "have gryphons fly you there in real time, not just a loading screen"). */
function fly(s: State, to: ZoneKind, ev: GameEvent[]) {
  const z = zone(s.worldSeed), p = s.player;
  if (!flights(s).includes(to) || len(sub(z.flight.at, p.pos)) > HEARTH.talk + 1 || s.phase !== 'fight' || p.flight) return;
  const d = bearing(hereKind(s), to), from = { ...p.pos }, far = toEdge(zoneRect(z), from, d) + FLIGHT.past;
  p.flight = { to, leg: 0, from, end: { x: from.x + d.x * far, z: from.z + d.z * far }, d: 0 };
  p.vel = { x: 0, z: 0 }; p.auto = false; p.target = null; p.next = null; p.hearthT = 0; p.action = { kind: 'none' }; p.mounted = false; p.facing = angleOf(d);
  ev.push({ type: 'takeoff', to });
}

/** The gryphon's way in over a zone, flying `dir`: from out past its edge (in the clouds) to its flight master. */
export function inbound(z: Zone, dir: Vec) {
  const end = { ...z.flight.land }, far = toEdge(zoneRect(z), end, { x: -dir.x, z: -dir.z }) + FLIGHT.past;
  return { from: { x: end.x - dir.x * far, z: end.z - dir.z * far }, end };
}

/** On the gryphon: along the leg at its speed, nothing about you stirring; out past the zone's edge (in the clouds) the
 *  zone you're bound for comes in under you, without a break, and it flies on in over it to its flight master. */
function flyOn(s: State, f: Flight, ev: GameEvent[]) {
  const p = s.player, L = len(sub(f.end, f.from)) || 1, dir = { x: (f.end.x - f.from.x) / L, z: (f.end.z - f.from.z) / L };
  f.d = Math.min(L, f.d + FLIGHT.speed * TICK);
  p.pos = { x: f.from.x + dir.x * f.d, z: f.from.z + dir.z * f.d }; p.vel = { x: dir.x * FLIGHT.speed, z: dir.z * FLIGHT.speed }; p.facing = angleOf(dir);
  if (f.d < L) return;
  if (f.leg === 0) {
    const was = { ...p.pos };
    travel(s, f.to, ev);
    const { from, end: land } = inbound(zone(s.worldSeed), dir);
    p.pos = { ...from }; p.facing = angleOf(dir); p.vel = { x: dir.x * FLIGHT.speed, z: dir.z * FLIGHT.speed };
    p.flight = { to: f.to, leg: 1, from, end: land, d: 0 };
    const e = ev.find(x => x.type === 'flew'); if (e && e.type === 'flew') e.shift = sub(from, was); // (over in the clouds: on without a break)
    return;
  }
  p.flight = undefined; p.vel = { x: 0, z: 0 }; p.pos = { ...f.end };
  ev.push({ type: 'landed', to: f.to });
}

/** Whether an ability has an enemy in range to use it on (its button lit, rage or Focus permitting): in reach for the
 *  Knight's blows, Thunder Clap's radius for it, Charge's range (not too close) for it, bow range for the Archer's
 *  shots; Frost Trap any time. */
export function inRangeFor(s: State, want: AbilityId): boolean {
  const p = s.player, m = mods(s), id = TWIN[want] ?? want; // (a twin class's moves: their Warrior's or Hunter's twins')
  const near = (r: number, min = 0) => s.enemies.some(e => { const d = len(sub(e.pos, p.pos)); return targetable(e) && d <= r + ENEMIES[e.type].radius && d >= min; });
  if (id === 'trap') return SPRUNG.includes(s.cls ?? 'knight') ? near(ABILITIES.nova.radius) : true; // (Frost Nova, Psychic Scream, Howl of Terror: round them)
  if (id === 'pummel' || id === 'scatter') { // (the interrupts: at your target)
    const t = s.enemies.find(e => e.id === p.target), d = t ? len(sub(t.pos, p.pos)) - ENEMIES[t.type].radius : Infinity;
    return d <= (id === 'scatter' ? RANGED.range : m.reach + PLAYER.radius + 0.5);
  }
  if (isRanged(s.cls)) return near(RANGED.range);
  if (id === 'charge' && s.cls === 'paladin') return near(CHARGE.range); // (Hammer of Justice: thrown, close up too)
  if (id === 'charge') return near(CHARGE.range + (WEAPON_TYPES[m.weapon].reach ? 3 : 0), CHARGE.min);
  if (id === 'thunderclap') return near(ABILITIES.thunderclap.radius);
  return near(m.reach + PLAYER.radius + 0.5);
}

/** Advance one tick. */
export function step(prev: State, input: Input): { state: State; events: GameEvent[] } {
  const s: State = structuredClone(prev);
  const ev: GameEvent[] = [];
  s.tick++;
  updateChests(s);
  if (s.phase !== 'fight') { fallen(s, input, ev); return { state: s, events: ev }; }
  if (s.player.flight) { flyOn(s, s.player.flight, ev); return { state: s, events: ev }; } // (on the gryphon: the world holds still under you)
  const p = s.player, hp0 = p.hp;
  const n0 = ev.length;
  updatePlayer(s, p, input, ev);
  walkOut(s, ev);
  if (hereKind(s) !== hereKind(prev)) return { state: s, events: ev }; // (walked out into the next zone: it starts next tick)
  findPath(s, ev);
  // A twin class's moves run as their Warrior's or Hunter's (TWIN); the buttons hear back under the class's own names.
  if (s.cls && BASE_OF[s.cls] !== s.cls) for (let k = n0; k < ev.length; k++) { const e = ev[k]; if (e.type === 'ability' || e.type === 'noRage') e.id = ownMove(s.cls, e.id); }
  if (input.tame) tame(s, input.tame, ev);
  updatePet(s, ev);
  if (input.abandon !== undefined && input.abandon !== null) abandon(s, input.abandon, ev);
  if (input.talk !== undefined && input.talk !== null) talk(s, input.talk, ev, input.pick ?? 0, input.bagFull);
  if (input.fly) fly(s, input.fly, ev);
  if (input.setHome) setHome(s, ev);
  if (s.phase === 'fight') scout(s, ev);
  if (input.loot && s.phase === 'fight') loot(s, ev, input.bagRoom ?? (input.bagFull ? 0 : Infinity));
  for (const e of s.enemies) updateEnemy(s, e, ev);
  updateShots(s, ev);
  updateHearth(s, hp0, ev);
  updateTrap(s, ev);
  assignTokens(s);
  separate(s);
  s.enemies = s.enemies.filter(e => !gone(e));
  updateCamps(s, ev);
  updateLair(s, ev);
  updateOutlaw(s, ev);
  if (s.phase === 'fight') { updateLoot(s, ev, false, input.bagFull); updateCave(s, ev); updateCrumb(s, ev); updateDiscover(s, ev); }
  if (p.hp <= 0) die(s, ev);
  return { state: s, events: ev };
}

// ------------------------------------------------------------------------------------------------------- death (WoW's)

/** You fall: your body lies where you fell, and everything that was after you gives up and goes home (healing as it
 *  goes, as WoW's mobs evade). The run goes on: Release Spirit, run back as a ghost, and get up again. */
function die(s: State, ev: GameEvent[]) {
  const p = s.player;
  s.phase = 'dead'; p.hp = 0; s.corpse = { ...p.pos };
  p.auto = false; p.target = null; p.next = null; p.vel = { x: 0, z: 0 }; p.action = { kind: 'none' }; p.hearthT = 0; p.runT = 0; p.shield = 0;
  if (p.mounted) { p.mounted = false; ev.push({ type: 'mount', on: false }); }
  for (const e of s.enemies) if (alive(e) && e.state !== 'idle' && e.state !== 'lying' && e.state !== 'spawn') { evade(e); if (e.camp === 0) e.hp = e.maxHp; }
  s.shots = s.shots.filter(sh => sh.mine);
  ev.push({ type: 'die', pos: { ...s.corpse } });
}

/** Fallen or a ghost: the world goes on about you (they walk home, camps keep), but nothing sees you. Fallen, Release
 *  Spirit puts you at the zone's graveyard; a ghost runs (faster than you do) and, within reach of the corpse, comes
 *  back to life where it stands. */
function fallen(s: State, input: Input, ev: GameEvent[]) {
  const p = s.player;
  s.corpse ??= { ...p.pos };
  if (s.phase === 'dead' && input.release) {
    const z = zone(s.worldSeed), to = z.kind === 'town' ? { ...townOf(s).hearth } : { ...z.flight.land };
    collide(s.worldSeed, to, PLAYER.radius);
    ev.push({ type: 'release', from: { ...p.pos }, to: { ...to } });
    s.phase = 'ghost'; p.pos = to; p.vel = { x: 0, z: 0 };
  } else if (s.phase === 'ghost') {
    const mv = len(input.move) > 0.12 ? input.move : { x: 0, z: 0 }, moving = len(mv) > 0;
    const want = { x: mv.x * PLAYER.speed * GHOST.speed, z: mv.z * PLAYER.speed * GHOST.speed };
    const dv = sub(want, p.vel), dl = len(dv), rate = (moving ? PLAYER.accel : PLAYER.decel) * TICK;
    p.vel = dl <= rate ? want : { x: p.vel.x + dv.x / dl * rate, z: p.vel.z + dv.z / dl * rate };
    if (moving) p.facing = turnTo(p.facing, angleOf(mv), PLAYER.turn * TICK);
    p.pos = { x: p.pos.x + p.vel.x * TICK, z: p.pos.z + p.vel.z * TICK };
    collide(s.worldSeed, p.pos, PLAYER.radius);
    if (input.revive && canRevive(s)) {
      s.phase = 'fight'; s.corpse = null;
      p.hp = Math.max(1, Math.round(p.maxHp * GHOST.hp)); p.calm = 0; p.invuln = 1; p.vel = { x: 0, z: 0 };
      if (s.pet) { s.pet.pos = { x: p.pos.x + Math.sin(p.facing + 2.4) * 1.4, z: p.pos.z + Math.cos(p.facing + 2.4) * 1.4 }; s.pet.target = null; }
      ev.push({ type: 'revive', pos: { ...p.pos } });
    }
  }
  for (const e of s.enemies) updateEnemy(s, e, ev);
  updateShots(s, ev);
  separate(s);
  s.enemies = s.enemies.filter(e => !gone(e));
  if (s.phase === 'ghost') updateCave(s, ev);
}

/** A ghost close enough to its corpse to come back to life. */
export const canRevive = (s: State) => s.phase === 'ghost' && !!s.corpse && len(sub(s.player.pos, s.corpse)) <= GHOST.reach;

// ---------------------------------------------------------------------------------------------------------------- player

/** Auto-aim: the enemy nearest to you, weighted towards the direction you're pushing (or facing). */
/** An enemy that's up and after you (not asleep, lying, rising or going home). */
const hostile = (e: Enemy) => e.state !== 'idle' && e.state !== 'home' && e.state !== 'spawn' && e.state !== 'lying';

export function pickTarget(s: State, range: number, aim: number, ok: (e: Enemy) => boolean = () => true): Enemy | null {
  let best: Enemy | null = null, bestScore = Infinity;
  for (const e of s.enemies) {
    if (!targetable(e) || !ok(e)) continue;
    const d = sub(e.pos, s.player.pos), dist = len(d);
    if (dist > range) continue;
    const score = dist + Math.abs(wrap(angleOf(d) - aim)) * 1.6 + (PASSIVE.includes(e.type) && (e.state === 'idle' || e.state === 'home') ? 8 : 0); // (a grazing stag isn't struck by a swing meant for the wolf beside it)
    if (score < bestScore) { bestScore = score; best = e; }
  }
  return best;
}

/** How far a target can get before you lose it. */
const LOSE_TARGET = 14;

/** What the next and previous target buttons go round: every enemy you could tap, as near as you'd keep it as a target,
 *  but only those fighting you while any are (the camp beyond isn't in the pack you're fighting), in order round you
 *  clockwise (to the right on screen, whichever way the camera looks). Order round you, not by distance, so it holds
 *  still as you turn and walk: pressing next goes on round the pack, each once, and back to the first. */
export function cycleTargets(s: State): Enemy[] {
  const p = s.player, lose = isRanged(s.cls) ? RANGED.lose : LOSE_TARGET;
  const near = s.enemies.filter(e => targetable(e) && len(sub(e.pos, p.pos)) < lose);
  const fighting = near.filter(hostile);
  const ring = (fighting.length ? fighting : near).map(e => ({ e, a: Math.atan2(e.pos.x - p.pos.x, -(e.pos.z - p.pos.z)), d: len(sub(e.pos, p.pos)) }));
  ring.sort((u, v) => u.a - v.a || u.d - v.d || u.e.id - v.e.id);
  return ring.map(r => r.e);
}

/** The next (1) or previous (-1) target round you from yours (with none, or yours not in the ring: the nearest). */
export function cycleTarget(s: State, dir: 1 | -1): Enemy | null {
  const ring = cycleTargets(s);
  if (!ring.length) return null;
  const i = ring.findIndex(e => e.id === s.player.target);
  if (i < 0) return ring.reduce((a, b) => len(sub(b.pos, s.player.pos)) < len(sub(a.pos, s.player.pos)) ? b : a);
  return ring[(i + dir + ring.length) % ring.length];
}

function updatePlayer(s: State, p: Player, input: Input, ev: GameEvent[]) {
  const mv = len(input.move) > 0.12 ? input.move : { x: 0, z: 0 };
  const moving = len(mv) > 0;
  const aim = moving ? angleOf(mv) : p.facing;
  // The Hearthstone: its cast begins (off the horse, auto attack off); moving or using anything else stops it.
  if (input.hearth && p.hearthT <= 0) {
    p.hearthT = HEARTH.cast; p.auto = false; p.next = null;
    if (p.mounted) { p.mounted = false; p.runT = 0; ev.push({ type: 'mount', on: false }); }
    ev.push({ type: 'hearth', on: true });
  } else if (p.hearthT > 0 && (moving || input.strike || input.ability || input.swap || (input.target !== undefined && input.target !== null) || input.cycle)) {
    p.hearthT = 0; ev.push({ type: 'hearth', on: false });
  }
  p.chargeCd = Math.max(0, p.chargeCd - TICK);
  p.invuln = Math.max(0, p.invuln - TICK);
  // Out of the fight for a while, health comes back.
  p.calm += TICK;
  const m = mods(s);
  if (p.calm > m.regenAfter && p.hp > 0) p.hp = Math.min(p.maxHp, p.hp + m.regen * TICK);
  // Power Word: Shield: whole again whenever nothing is fighting her (no timer: it lasts till broken).
  if (m.knows('pwshield')) { const full = Math.round(p.maxHp * ABILITIES.pwshield.share); if ((p.shield ?? 0) < full && !s.enemies.some(e => alive(e) && hostile(e))) { p.shield = full; ev.push({ type: 'shieldUp' }); } }
  else if (p.shield) p.shield = 0;
  // Overpower (and its twins, and Rapid Fire) is for the fight it came up in: once nothing is fighting you, it goes.
  if ((p.overpowerT > 0 || p.rapidT > 0) && !s.enemies.some(e => alive(e) && hostile(e))) { p.overpowerT = 0; p.rapidT = 0; }
  // Timers: the swing timers, the GCD and cooldowns run all the time.
  p.swingT = Math.max(0, p.swingT - TICK); p.offT = Math.max(0, p.offT - TICK); p.shotT = Math.max(0, (p.shotT ?? 0) - TICK); p.trapCd = Math.max(0, (p.trapCd ?? 0) - TICK);
  p.gcd = Math.max(0, p.gcd - TICK); p.clapCd = Math.max(0, p.clapCd - TICK);
  const a = p.action;
  const busy = a.kind === 'charge' || a.kind === 'clap' || a.kind === 'ability';
  const archer = isRanged(s.cls); // (the Archer, or the Mage: the same rules from range)

  // The style button: on to the next fighting style you have the weapons (and the level) for, any time but mid-charge
  // or mid-ability. Its gear comes with it; the swing timers start afresh.
  if (input.swap && !busy) {
    const all = stylesOf(s.kit, s.level), next = all[(all.indexOf(s.style) + 1) % all.length];
    if (next && next !== s.style) {
      setStyle(s, next);
      if (p.action.kind === 'swing' || p.action.kind === 'recover') p.action = { kind: 'none' };
      p.swingT = m.swingTime * 0.5; p.offT = m.offTime;
      ev.push({ type: 'swapStyle', style: next });
    }
  }
  const mm = mods(s); // (after a switch)

  // Your target: kept while it lives and stays near; a dead or lost one gives way to the nearest enemy fighting you.
  const lose = archer ? RANGED.lose : LOSE_TARGET;
  let tgt = s.enemies.find(e => e.id === p.target && targetable(e) && len(sub(e.pos, p.pos)) < lose);
  if (!tgt && p.auto) {
    const near = pickTarget(s, AIM_RANGE, aim, e => e.state !== 'idle' && e.state !== 'home');
    p.target = near?.id ?? null; tgt = near ?? undefined;
    if (!near) { p.auto = false; p.next = null; } else ev.push({ type: 'autoOn', target: near.id });
  }
  const inReach = (e: Enemy | undefined, extra = 0) => !!e && len(sub(e.pos, p.pos)) <= mm.reach + PLAYER.radius + ENEMIES[e.type].radius + extra;
  /** Turn auto attack on at an enemy (the one asked for, or yours, or the nearest you're pushing at). */
  const attack = (e?: Enemy) => {
    const t = e ?? (tgt && (inReach(tgt, 1) || !inReach(pickTarget(s, AIM_RANGE, aim) ?? undefined)) ? tgt : pickTarget(s, AIM_RANGE, aim) ?? undefined);
    if (!t) return undefined;
    if (!p.auto || p.target !== t.id) ev.push({ type: 'autoOn', target: t.id });
    p.auto = true; p.target = t.id; tgt = t;
    return t;
  };

  // Auto attack (no button: J on a keyboard, for testing): it starts by itself once an enemy fighting you is in reach
  // (or attacks you, below).
  const tapped = input.target != null ? s.enemies.find(e => e.id === input.target && targetable(e) && len(sub(e.pos, p.pos)) < lose)
    : input.cycle ? cycleTarget(s, input.cycle) ?? undefined : undefined; // (the next or previous target button: as a tap on it)
  if (tapped) attack(tapped); // (tapped: your target now, and auto attack on it)
  else if (input.strike) attack(pickTarget(s, AIM_RANGE, aim) ?? undefined);
  else if (!p.auto && s.phase === 'fight') {
    // (the Archer: an enemy fighting her anywhere in bow range)
    const close = archer ? pickTarget(s, RANGED.range, aim, hostile) : pickTarget(s, mm.reach + 1.2, aim, e => hostile(e) && inReach(e));
    if (close) attack(close);
  }

  // Abilities (a twin class's as their Warrior's or Hunter's: the events are renamed back in step).
  const want = input.ability;
  if (want) {
    const id = TWIN[want] ?? want, cost = mm.cost(id);
    const fail = () => ev.push({ type: 'noRage', id });
    if (!mm.knows(id)) { /* not learned yet: the button isn't there */ }
    else if (archer) archerAbility(s, p, id, tgt, aim, mm, attack, fail, ev);
    else if (p.gcd > 0 || busy) { /* on the global cooldown */ }
    else if (id === 'heroic' || id === 'cleave') {
      // A blow of its own straight away, on the global cooldown (paid now; the swing timer carries on as it was).
      const t = tgt && inReach(tgt, 0.5) ? tgt : pickTarget(s, mm.reach + 1.5, aim) ?? undefined;
      if (!t || !inReach(t, 0.5) || p.rage < cost) fail();
      else {
        attack(t);
        p.rage -= cost; p.gcd = GCD; if (!moving) p.facing = angleOf(sub(t.pos, p.pos));
        p.action = { kind: 'swing', hand: 'main', t: 0, target: t.id, hit: false, with: id, n: p.swings++ };
        ev.push({ type: 'ability', id }, { type: 'swing', step: p.swings, hand: 'main', with: id });
      }
    }
    else if (id === 'charge' && s.cls === 'paladin') {
      // Hammer of Justice: Charge's numbers, thrown (no rush: Steve, paladins don't rush about): it lands a moment later.
      const t = tgt && len(sub(tgt.pos, p.pos)) <= CHARGE.range + ENEMIES[tgt.type].radius ? tgt : pickTarget(s, CHARGE.range, aim) ?? undefined;
      if (p.chargeCd > 0 || !t) fail();
      else {
        p.chargeCd = mm.chargeCd; p.gcd = GCD; p.facing = angleOf(sub(t.pos, p.pos));
        p.action = { kind: 'recover', t: 0, dur: HAMMER.recover };
        addRage(s, mm.chargeGain);
        attack(t);
        fire(s, { kind: 'hammer', mine: true, owner: 0, from: p.pos, dir: norm(sub(t.pos, p.pos)), speed: HAMMER.speed, damage: 0, ability: 'charge', target: t.id }, ev);
        ev.push({ type: 'throw' }, { type: 'ability', id });
      }
    }
    else if (id === 'charge') {
      const t = pickTarget(s, CHARGE.range + (WEAPON_TYPES[mm.weapon].reach ? 3 : 0), aim);
      if (p.chargeCd > 0 || !t || len(sub(t.pos, p.pos)) < CHARGE.min) fail();
      else {
        const dir = norm(sub(t.pos, p.pos));
        p.action = { kind: 'charge', t: 0, target: t.id, dir, hit: false };
        p.chargeCd = mm.chargeCd; p.gcd = GCD; p.facing = angleOf(dir);
        addRage(s, mm.chargeGain);
        attack(t);
        ev.push({ type: 'charge' }, { type: 'ability', id });
      }
    } else if (id === 'thunderclap') {
      if (p.rage < cost || p.clapCd > 0) fail();
      else { p.rage -= cost; p.gcd = GCD; p.clapCd = ABILITIES.thunderclap.cooldown; p.action = { kind: 'clap', t: 0, hit: false }; ev.push({ type: 'ability', id }); }
    } else if (id === 'pummel') {
      // Pummel (Kick, Rebuke, Bash): your target's spell broken off, if it's casting one in your reach.
      const t = tgt && inReach(tgt, 0.5) && casting(tgt) ? tgt : undefined;
      if (!t || p.rage < cost) fail();
      else { attack(t); p.rage -= cost; p.gcd = GCD; if (!moving) p.facing = angleOf(sub(t.pos, p.pos)); ev.push({ type: 'ability', id }); interrupt(s, t, id, ev); }
    } else {
      // Rend, Sunder Armour, Overpower, Execute: at your target (or the nearest) in reach.
      const t = tgt && inReach(tgt, 0.5) ? tgt : pickTarget(s, mm.reach + 1.5, aim) ?? undefined;
      if (id !== 'rend' && id !== 'sunder' && id !== 'overpower' && id !== 'execute') return; // (the Archer's are above)
      const ok = !!t && inReach(t, 0.5) && p.rage >= cost
        && (id !== 'overpower' || p.overpowerT > 0) && (id !== 'execute' || t.hp <= t.maxHp * ABILITIES.execute.below);
      if (!ok) fail();
      else {
        attack(t);
        p.rage -= cost; p.gcd = GCD;
        if (id === 'overpower') p.overpowerT = 0;
        if (!moving) p.facing = angleOf(sub(t!.pos, p.pos));
        p.action = { kind: 'ability', id, t: 0, target: t!.id, hit: false };
        ev.push({ type: 'ability', id });
        if (id === 'overpower') ev.push({ type: 'overpower' });
      }
    }
  }

  // Auto attack: each hand swings when its timer's up and the target's in reach (it waits at 0 till then). (Not the
  // Archer: her auto attack is Auto Shot, below; her blades are for Raptor Strike.)
  if (!archer && p.auto && tgt && p.action.kind === 'none' && inReach(tgt)) {
    const off = mm.offTime > 0 && p.offT <= 0 && p.swingT > TICK * 4;
    if (p.swingT <= 0 || off) {
      const hand = off ? 'off' : 'main', w = 'auto' as const;
      if (!moving) p.facing = angleOf(sub(tgt.pos, p.pos));
      p.action = { kind: 'swing', hand, t: 0, target: tgt.id, hit: false, with: w, n: p.swings++ };
      if (hand === 'main') p.swingT = mm.swingTime; else p.offT = mm.offTime;
      ev.push({ type: 'swing', step: p.swings, hand, with: w });
    }
  }

  // The Archer's Auto Shot: at her target anywhere in range (close up too), moving or not, when the shot timer's up.
  const inRange = (e: Enemy | undefined) => !!e && len(sub(e.pos, p.pos)) <= RANGED.range + ENEMIES[e.type].radius;
  if (archer && p.auto && tgt && (p.action.kind === 'none' || p.action.kind === 'recover') && inRange(tgt) && p.shotT <= 0) {
    p.shotT = mm.shotTime;
    fire(s, { kind: boltOf(s), mine: true, owner: 0, from: p.pos, dir: norm(sub(tgt.pos, p.pos)), speed: RANGED.arrow, damage: mm.shotDamage }, ev);
    ev.push({ type: 'shoot' });
    if (!moving) p.facing = angleOf(sub(tgt.pos, p.pos));
  }

  // Run the current action.
  const act = p.action;
  let speed = 0;
  if (act.kind === 'swing') {
    const t2 = s.enemies.find(e => e.id === act.target && targetable(e));
    act.t += TICK; if (!moving) damp(p, 0.6); // (moving, he swings on the run: below)
    if (t2 && !moving) p.facing = turnTo(p.facing, angleOf(sub(t2.pos, p.pos)), PLAYER.turn * 2 * TICK);
    if (!act.hit && act.t >= SWING.windup) {
      act.hit = true;
      if (t2) autoHit(s, p, t2, act.hand, act.with, ev);
    }
    if (act.t >= SWING.windup + SWING.recover) p.action = { kind: 'none' };
  } else if (act.kind === 'charge') {
    act.t += TICK;
    const t2 = s.enemies.find(e => e.id === act.target && alive(e));
    if (t2) act.dir = norm(sub(t2.pos, p.pos));
    p.vel = { x: act.dir.x * CHARGE.speed, z: act.dir.z * CHARGE.speed };
    p.facing = angleOf(act.dir);
    p.invuln = Math.max(p.invuln, 0.1);
    const contact = t2 && len(sub(t2.pos, p.pos)) <= PLAYER.radius + ENEMIES[t2.type].radius + 0.25;
    if (contact || act.t >= (t2 ? CHARGE.maxTime : CHARGE.noTargetDist / CHARGE.speed)) {
      if (t2 || contact) chargeImpact(s, p, ev);
      p.vel = { x: p.vel.x * 0.15, z: p.vel.z * 0.15 };
      p.action = { kind: 'recover', t: 0, dur: CHARGE.recover };
    }
  } else if (act.kind === 'ability') {
    const t2 = s.enemies.find(e => e.id === act.target && targetable(e));
    act.t += TICK; if (!moving) damp(p, 0.6);
    if (t2 && !moving) p.facing = turnTo(p.facing, angleOf(sub(t2.pos, p.pos)), PLAYER.turn * 3 * TICK);
    if (!act.hit && act.t >= STRIKE.windup) {
      act.hit = true;
      if (t2) abilityHit(s, p, t2, act.id, ev);
    }
    if (act.t >= STRIKE.windup + STRIKE.recover) p.action = { kind: 'none' };
  } else if (act.kind === 'clap') {
    const c = THUNDERCLAP, d = ABILITIES.thunderclap;
    act.t += TICK; if (!moving) damp(p, 0.6);
    if (!act.hit && act.t >= c.windup) {
      act.hit = true;
      ev.push({ type: 'thunderclap', pos: { ...p.pos }, radius: d.radius });
      let hits = 0;
      for (const e of s.enemies) {
        if (!targetable(e) || len(sub(e.pos, p.pos)) > d.radius + ENEMIES[e.type].radius) continue;
        damageEnemy(s, e, mm.unit * d.damage * mm.rank('thunderclap'), norm(sub(e.pos, p.pos)), c.knock, true, 'clap', hits ? 0 : c.hitstop, ev);
        hits++;
        if (alive(e)) e.slow = mm.clapSlow; // its attacks (everything it does) slowed
      }
      if (mm.rageHeal) p.hp = Math.min(p.maxHp, p.hp + p.maxHp * mm.rageHeal); // Fervour
      if (mm.rampage && hits >= 3) p.rage = Math.min(mm.rageMax, p.rage + 15);
    }
    if (act.t >= c.windup + c.recover) p.action = { kind: 'none' };
  } else if (act.kind === 'recover') {
    act.t += TICK; damp(p, 0.8);
    if (act.t >= act.dur) p.action = { kind: 'none' };
  }
  // Swings, instant abilities and Thunder Clap never root him (as WoW): pushing, he runs on while they play out
  // (Steve 2026-12-19: movement felt sluggish, every swing stopped him dead). Charge and its recovery still do.
  const onRun = p.action.kind === 'swing' || p.action.kind === 'ability' || p.action.kind === 'clap';
  if (p.action.kind === 'none' || (onRun && moving)) speed = PLAYER.speed * mm.move;

  // The horse: run a while (moving, not fighting) and you're mounted; fighting or being hurt puts you back on foot.
  const fighting = p.action.kind !== 'none' || input.strike || !!input.ability || (p.auto && p.target !== null), hurt = p.calm < TICK * 1.5;
  if (p.mounted && (fighting || hurt || s.phase !== 'fight')) { p.mounted = false; p.runT = 0; ev.push({ type: 'mount', on: false }); }
  else if (!p.mounted) {
    p.runT = moving && !fighting && !hurt && m.riding ? p.runT + TICK : 0; // (the horse, from level 20)
    if (p.runT >= m.mountAfter) { p.mounted = true; ev.push({ type: 'mount', on: true }); }
  }
  // Free movement: accelerate towards the stick, ease to a stop, turn smoothly. He only moves when you drag.
  const go = mv, going = moving;
  if (p.action.kind === 'none' || (onRun && going)) {
    const ride = p.mounted ? m.mountSpeed : 1;
    const want = { x: go.x * speed * ride, z: go.z * speed * ride };
    const dv = sub(want, p.vel), dl = len(dv);
    const rate = (going ? PLAYER.accel : PLAYER.decel) * TICK;
    if (dl <= rate) p.vel = want; else p.vel = { x: p.vel.x + dv.x / dl * rate, z: p.vel.z + dv.z / dl * rate };
    // Standing with a target in reach he faces it (to swing); moving, he faces the way he goes.
    if (going) p.facing = turnTo(p.facing, angleOf(go), PLAYER.turn * TICK);
    else if (p.auto && tgt && (inReach(tgt, 1) || (archer && inRange(tgt)))) p.facing = turnTo(p.facing, angleOf(sub(tgt.pos, p.pos)), PLAYER.turn * TICK);
  }
  p.pos = { x: p.pos.x + p.vel.x * TICK, z: p.pos.z + p.vel.z * TICK };
  collide(s.worldSeed, p.pos, PLAYER.radius);
}

/** An Archer's ability (tapped): her shots, instant, at her target anywhere in range (moving or not); Frost Trap at her
 *  feet. */
function archerAbility(s: State, p: Player, id: AbilityId, tgt: Enemy | undefined, aim: number, mm: ReturnType<typeof mods>,
  attack: (e?: Enemy) => Enemy | undefined, fail: () => void, ev: GameEvent[]) {
  const cost = mm.cost(id), busy = p.action.kind !== 'none' && p.action.kind !== 'recover';
  if (p.gcd > 0 || busy) return; // (on the global cooldown)
  if (id === 'concussive' && p.chargeCd > 0) { fail(); return; } // (Concussive Shot, as Charge: a cooldown, and it gives Focus)
  if (p.rage < cost) { fail(); return; }
  if (id === 'trap') {
    // Frost Trap: set at her feet (a fresh one replaces the last), waiting for the first enemy to come near. (The
    // Mage's Frost Nova: the same, sprung at once round her, if anything's in reach of it.)
    if (p.trapCd > 0) { fail(); return; }
    if (SPRUNG.includes(s.cls ?? 'knight')) {
      if (!s.enemies.some(e => targetable(e) && len(sub(e.pos, p.pos)) <= ABILITIES.nova.radius + ENEMIES[e.type].radius)) { fail(); return; }
      p.trapCd = ABILITIES.trap.cooldown; p.rage -= cost; p.gcd = GCD;
      ev.push({ type: 'ability', id });
      spring(s, p.pos, ABILITIES.nova.radius, ev);
      return;
    }
    s.trap = { ...p.pos }; p.trapCd = ABILITIES.trap.cooldown; p.rage -= cost; p.gcd = GCD;
    ev.push({ type: 'ability', id });
    return;
  }
  const inRange = (e: Enemy) => len(sub(e.pos, p.pos)) <= RANGED.range + ENEMIES[e.type].radius;
  if (id === 'scatter') {
    // Scatter Shot (Counterspell, Silence, Spell Lock, Wind Shear): your target's spell broken off, if it's casting one in range.
    if (!tgt || !inRange(tgt) || !casting(tgt)) { fail(); return; }
    attack(tgt); p.rage -= cost; p.gcd = GCD; p.facing = angleOf(sub(tgt.pos, p.pos));
    ev.push({ type: 'ability', id }); interrupt(s, tgt, id, ev);
    return;
  }
  const t = tgt && inRange(tgt) ? tgt : pickTarget(s, RANGED.range, aim) ?? undefined;
  if (!t || (id === 'rapidfire' && p.rapidT <= 0) || (id === 'killshot' && t.hp > t.maxHp * ABILITIES.killshot.below)) { fail(); return; }
  attack(t);
  p.rage -= cost; p.gcd = GCD;
  if (id === 'concussive') { p.chargeCd = mm.concCd; addRage(s, mm.concGain); } // (gives Focus, as Charge gives rage)
  if (id === 'rapidfire') p.rapidT = 0;
  if (id === 'arcane' || id === 'multishot') {
    // Arcane Shot: one hard arrow. Multi-Shot: her target and the nearest others round it (Improved Multi-Shot: more).
    const loose = (e: Enemy, damage: number) => fire(s, { kind: boltOf(s), mine: true, owner: 0, from: p.pos, dir: norm(sub(e.pos, p.pos)), speed: RANGED.arrow * 1.2, damage, ability: id, target: e.id }, ev);
    if (id === 'arcane') loose(t, mm.shotDamage + mm.shotUnit * ABILITIES.arcane.bonus * mm.rank('arcane'));
    else {
      const d = ABILITIES.multishot, near = s.enemies.filter(o => targetable(o) && o !== t && len(sub(o.pos, t.pos)) <= d.radius && inRange(o))
        .sort((a, b) => len(sub(a.pos, t.pos)) - len(sub(b.pos, t.pos))).slice(0, mm.multiTargets - 1);
      for (const o of [t, ...near]) loose(o, mm.shotDamage * d.share * mm.rank('multishot'));
    }
    ev.push({ type: 'ability', id }, { type: 'shoot' });
    if (!len(p.vel)) p.facing = angleOf(sub(t.pos, p.pos));
    return;
  }
  const shoot = (e: Enemy) => fire(s, { kind: boltOf(s), mine: true, owner: 0, from: p.pos, dir: norm(sub(e.pos, p.pos)), speed: RANGED.arrow * 1.2, damage: 0, ability: id as Shot['ability'], target: e.id }, ev);
  shoot(t);
  ev.push({ type: 'ability', id }, { type: 'shoot' });
  if (!len(p.vel)) p.facing = angleOf(sub(t.pos, p.pos));
}

/** What the player's shots are: the Archer's arrows, or the Mage's bolts (the same rules; drawn as her spells). */
const boltOf = (s: State): Shot['kind'] => (isCaster(s.cls) ? 'spell' : 'arrow');

/** Frost Trap: sprung by the first enemy fighting her (or not) to come within reach of it, slowing the attacks of all
 *  round it (as Thunder Clap does). */
function updateTrap(s: State, ev: GameEvent[]) {
  const t = s.trap, d = ABILITIES.trap;
  if (!t || !s.enemies.some(e => targetable(e) && len(sub(e.pos, t)) <= d.trigger + ENEMIES[e.type].radius)) return;
  spring(s, t, d.radius, ev);
  s.trap = null;
}

/** Frost Trap springing (or the Mage's Frost Nova): everything within `radius` of `t` slowed (Entrapment or Frostbite:
 *  stunned a moment too), and Frost Ward's (Ice Barrier's) heal. */
function spring(s: State, t: Vec, radius: number, ev: GameEvent[]) {
  const d = ABILITIES.trap, m = mods(s);
  for (const e of s.enemies) if (targetable(e) && len(sub(e.pos, t)) <= radius + ENEMIES[e.type].radius) {
    e.slow = d.slow; aggroCamp(s, e.camp);
    if (m.trapStun && !isBoss(e.type)) { e.state = 'stunned'; e.t = m.trapStun; e.token = false; } // (Entrapment)
  }
  if (m.trapHeal) s.player.hp = Math.min(s.player.maxHp, s.player.hp + s.player.maxHp * m.trapHeal); // (Frost Ward)
  ev.push({ type: 'trap', pos: { ...t }, radius });
}

/** An Archer's ability arrow landing (it can be dodged, as the Knight's blows can). */
function abilityArrow(s: State, sh: Shot, e: Enemy, ev: GameEvent[]) {
  const m = mods(s), dir = norm(sh.vel), id = sh.ability!;
  aggroCamp(s, e.camp);
  if (avoided(s, e, ev)) return;
  if (id === 'sting') {
    const d = ABILITIES.sting;
    e.bleed = d.ticks; e.bleedT = 0; e.poison = true; e.bleedDmg = Math.max(1, Math.round(m.shotUnit * d.damage * m.rank('sting') * m.out * dealtBy(e.level, s.level)));
    return;
  }
  if (id === 'concussive') { e.slow = Math.max(e.slow, m.concDaze); ev.push({ type: 'daze', id: e.id, pos: { ...e.pos } }); }
  if (id === 'arcane' && m.knows('mark')) { e.markT = ABILITIES.mark.time; ev.push({ type: 'sunder', id: e.id, pos: { ...e.pos } }); } // (Hunter's Mark: Arcane Shot marks)
  if (id === 'arcane' || id === 'multishot') {
    // Her Auto Shot, made Arcane Shot or Multi-Shot: its damage carried on the arrow; it gives no Focus (as Heroic Strike's swing gives no rage).
    damageEnemy(s, e, sh.damage, dir, RANGED.knock * (id === 'arcane' ? 2 : 1), id === 'arcane', id === 'arcane' ? 'heroic' : 'strike', id === 'arcane' ? STRIKE.hitstop * 1.4 : RANGED.hitstop, ev, { crit: m.shotCrit });
    return;
  }
  const dmg = (id === 'concussive' ? m.concDamage : id === 'rapidfire' ? m.rapidfire : ABILITIES.killshot.damage) * m.rank(id);
  const BARRAGE = ABILITIES.rapidfire.barrage;
  if (id === 'rapidfire' && m.barrage) {
    // Barrage: everything near the target too.
    ev.push({ type: 'shock', pos: { ...e.pos }, radius: BARRAGE });
    for (const o of s.enemies) if (targetable(o) && o !== e && len(sub(o.pos, e.pos)) <= BARRAGE + ENEMIES[o.type].radius) damageEnemy(s, o, m.shotUnit * dmg, norm(sub(o.pos, e.pos)), RANGED.knock, false, 'strike', 0, ev, { crit: m.shotCrit });
  }
  const big = id === 'killshot';
  damageEnemy(s, e, m.shotUnit * dmg, dir, RANGED.knock * (big ? 2 : 1), big, big ? 'heroic' : 'strike', big ? STRIKE.hitstop * 1.4 : RANGED.hitstop, ev, { crit: m.shotCrit });
}

/** A projectile landing (with its ability, if an ability's, so the view can give each its own sound). */
const shotHit = (sh: Shot): GameEvent => sh.ability ? { type: 'shotHit', kind: sh.kind, pos: { ...sh.pos }, ability: sh.ability } : { type: 'shotHit', kind: sh.kind, pos: { ...sh.pos } };

/** Launch a projectile. */
function fire(s: State, o: { kind: Shot['kind']; mine: boolean; owner: number; from: Vec; dir: Vec; speed: number; damage: number; pierce?: number; ability?: Shot['ability']; target?: number }, ev: GameEvent[]) {
  const id = s.nextId++;
  const sh: Shot = { id, kind: o.kind, mine: o.mine, owner: o.owner, pos: { x: o.from.x + o.dir.x * 0.6, z: o.from.z + o.dir.z * 0.6 },
    vel: { x: o.dir.x * o.speed, z: o.dir.z * o.speed }, damage: o.damage, life: SHOT.life, pierce: o.pierce ?? 0, hit: [] };
  if (o.ability) sh.ability = o.ability;
  if (o.target !== undefined) sh.target = o.target;
  s.shots.push(sh);
  ev.push(o.ability ? { type: 'shot', id, kind: o.kind, mine: o.mine, ability: o.ability } : { type: 'shot', id, kind: o.kind, mine: o.mine });
}

/** Move every projectile; the player's hit enemies, enemies' hit the player, who can block them (holding Block) or
 *  send them back at the shooter (Block pressed just as one arrives). */
function updateShots(s: State, ev: GameEvent[]) {
  const p = s.player, m = mods(s), keep: Shot[] = [];
  for (const sh of s.shots) {
    sh.pos = { x: sh.pos.x + sh.vel.x * TICK, z: sh.pos.z + sh.vel.z * TICK };
    sh.life -= TICK;
    let gone = sh.life <= 0;
    if (sh.mine) {
      for (const e of s.enemies) {
        if (gone || !targetable(e) || sh.hit.includes(e.id)) continue;
        if (len(sub(e.pos, sh.pos)) > ENEMIES[e.type].radius + SHOT.radius) continue;
        if (sh.kind === 'hammer') {
          // Hammer of Justice: for its own target (it passes others by); lands as Charge does, round where it strikes.
          if (sh.target !== undefined && sh.target !== e.id && s.enemies.some(o => o.id === sh.target && targetable(o))) continue;
          gone = true; aggroCamp(s, e.camp);
          ev.push({ type: 'shotHit', kind: sh.kind, pos: { ...sh.pos } });
          chargeImpact(s, p, ev, { ...e.pos });
          continue;
        }
        if (sh.kind === 'arrow' || sh.kind === 'spell') {
          // The Archer's arrow: Auto Shot's like a swing (it can be dodged; it gives Focus), only the first enemy it meets;
          // an ability's (for its own target, if it has one) does what the ability does.
          if (sh.target !== undefined && sh.target !== e.id && s.enemies.some(o => o.id === sh.target && targetable(o))) continue;
          // Piercing Shots: an Auto Shot arrow carries on through its first enemy into the next, for half.
          const through = !sh.ability && !sh.through && m.knows('pierce');
          gone = !through; sh.hit.push(e.id);
          if (sh.through) {
            ev.push(shotHit(sh));
            damageEnemy(s, e, sh.damage * ABILITIES.pierce.share, norm(sh.vel), RANGED.knock, false, 'strike', 0, ev, { crit: m.shotCrit });
            gone = true; continue;
          }
          if (through) sh.through = true;
          ev.push(shotHit(sh));
          if (sh.ability) { abilityArrow(s, sh, e, ev); continue; }
          if (avoided(s, e, ev)) continue;
          addRage(s, RAGE.swing * m.shotTime * m.speed);
          damageEnemy(s, e, sh.damage, norm(sh.vel), RANGED.knock, false, 'strike', RANGED.hitstop, ev, { crit: m.shotCrit });
          continue;
        }
        if (sh.owner === PET_SHOT) { // (the Imp's firebolt: its own target, a pet's blow, no taunt)
          if (sh.target !== undefined && sh.target !== e.id && s.enemies.some(o => o.id === sh.target && targetable(o))) continue;
          gone = true; ev.push({ type: 'shotHit', kind: sh.kind, pos: { ...sh.pos } });
          damageEnemy(s, e, sh.damage, norm(sh.vel), 1, false, 'pet', 0, ev);
          continue;
        }
        damageEnemy(s, e, sh.damage, norm(sh.vel), 4, true, 'strike', 0.08, ev);
        sh.hit.push(e.id);
        ev.push(shotHit(sh));
        if (sh.pierce-- <= 0) gone = true;
      }
    } else if (!gone && len(sub(p.pos, sh.pos)) < PLAYER.radius + SHOT.radius && s.phase === 'fight') {
      if (p.action.kind === 'charge' || p.invuln > 0) { keep.push(sh); continue; }
      gone = true;
      const shooter = s.enemies.find(e => e.id === sh.owner), def = defence(s, shooter?.level ?? s.level); // (armour against the shooter's level)
      const how = defend(s, false, (shooter?.level ?? s.level) - s.level);
      if (how === 'dodge') ev.push({ type: 'dodge', id: sh.owner });
      else if (how === 'block') {
        const dmg = Math.round(sh.damage * def * (1 - m.blockReduce) * m.taken);
        p.hp -= absorb(s, dmg, ev); p.calm = 0; p.facing = angleOf({ x: -sh.vel.x, z: -sh.vel.z });
        addRage(s, RAGE.taken * dmg / p.maxHp);
        ev.push({ type: 'blocked', id: sh.owner, damage: dmg });
      } else {
        const dmg = Math.round(sh.damage * def * m.taken);
        p.hp -= absorb(s, dmg, ev); p.invuln = PLAYER.hurtInvuln; p.calm = 0;
        addRage(s, RAGE.taken * dmg / p.maxHp);
        ev.push({ type: 'hurt', damage: dmg }, shotHit(sh));
      }
    }
    if (!gone) keep.push(sh);
  }
  s.shots = keep;
}

/** Where the arrow points: the Chieftain while he's up, otherwise the nearest camp you haven't cleared. */
/** Where the guide arrow points: the Chieftain while he's up, else the nearest of the quest's mobs (one already up, or a
 *  camp of them that isn't cleared), found along the paths and through the areas' mouths (`route`). Gives the target
 *  and a point 12 m down the way there (what the arrow points at), or null if there's nothing to find. */
/** Where the quest can be done: the boss if he's up, his lair for a boss quest, else the camps (not cleared) with its
 *  mobs. (Also what the maps mark.) */
export function objectives(s: State, mobs = true): Vec[] {
  if (s.phase !== 'fight' && s.corpse) return [{ ...s.corpse }]; // (a ghost: the way back to your body)
  const z = zone(s.worldSeed);
  const boss = s.boss === null ? undefined : s.enemies.find(e => e.id === s.boss && alive(e));
  if (boss) return [boss.pos];
  const out: Vec[] = [];
  const here = hereKind(s);
  // (Off to your class trainer: in the city, their building's door.)
  if (here === 'town' && s.givers.some(g => g.quest === 'trainer' && g.status === 'done')) { const t = trainerOf(s); if (t) out.push(doorOf(t)); }
  // (In the city, all there is to do is fly out: the flight master.)
  if (!out.length && !atQuests(s)) return [onward(s, z)];
  for (const g of s.givers) {
    if (g.status !== 'taken' || g.where !== here) continue;
    const q = questDef(s, g.quest);
    if (q.kind === 'boss') { out.push(z.lairs[q.ground!]!); continue; }
    if (q.kind === 'wanted') { const o = s.enemies.find(e => e.named === q.outlaw!.name && (alive(e) || lootable(e))), at = o ? o.pos : outlawSpot(s, q); if (at && g.have < 1) out.push({ ...at }); continue; }
    if (q.kind === 'gather' || q.kind === 'use' || q.kind === 'explore') { if (s.nodes?.seed === s.worldSeed) out.push(...s.nodes.list.filter(n => n.quest === q.id && !n.done).map(n => ({ ...n.pos }))); continue; }
    if (mobs) out.push(...s.enemies.filter(e => alive(e) && e.state !== 'home' && q.from.includes(e.type)).map(e => e.pos));
    out.push(...s.camps.filter(c => c.status !== 'cleared').map(c => z.camps.find(x => x.id === c.id)!).filter(d => d.enemies.some(e => q.from.includes(e))).map(d => ({ x: d.x, z: d.z })));
  }
  // A quest done: back to its giver. Nothing taken (or nothing left to find): the givers with quests on offer.
  s.givers.forEach((g, k) => { if (g.status === 'done' && g.quest !== 'trainer' && giverHere(s, k)) out.push(giverAt(s, k)); });
  if (!out.length && questsOn(s) < QUEST.log) s.givers.forEach((g, k) => { if (g.status === 'offer' && giverHere(s, k)) out.push(giverAt(s, k)); });
  if (!out.length) return [onward(s, z)]; // (nothing more here: fly on, or walk on to a zone whose flight master you've not found)
  return out;
}

export function objective(s: State): { at: Vec; target: Vec } | null {
  const z = zone(s.worldSeed), p = s.player.pos;
  const targets = objectives(s);
  if (!targets.length) return null;
  const r = route(z, p, targets);
  if (!r) return { at: { ...targets[0] }, target: { ...targets[0] } };
  return { at: along(p, r.way, 12), target: { ...r.target } };
}

/** The nearest enemy that can be hit. */
export function nearest(s: State): Enemy | null {
  let best: Enemy | null = null, bd = Infinity;
  for (const e of s.enemies) {
    if (!targetable(e)) continue;
    const d = len(sub(e.pos, s.player.pos));
    if (d < bd) { bd = d; best = e; }
  }
  return best;
}

const damp = (p: Player, k: number) => { p.vel = { x: p.vel.x * k, z: p.vel.z * k }; };
const norm = (v: Vec): Vec => { const l = len(v) || 1; return { x: v.x / l, z: v.z / l }; };

/** A melee swing: everything in its reach and arc, nearest first, up to `most` of them (Strike: one, more with Cleave). */
/** Fight in another style: its weapons' stats come in (and its block, combo, Overpower and Charge); health keeps its
 *  share of the most. */
export function setStyle(s: State, style: State['style']) {
  const p = s.player, before = p.maxHp;
  s.style = style;
  s.gear = gearFxOf(s.kit, style);
  s.fx = addFx(talentFx(s.talents, s.cls ?? 'knight'), s.gear);
  p.maxHp = mods(s).maxHp;
  p.hp = Math.max(1, Math.min(p.maxHp, Math.round(p.hp * p.maxHp / before)));
}

/** A hit's extras: + chance to crit, a stagger (seconds) whatever its poise (not a boss), and whether the enemy can
 *  dodge or parry it (your swings and Rend and Execute: yes; Overpower, Charge, Thunder Clap: no). */
interface HitExtra { crit?: number; stagger?: number; glance?: boolean }

/** Your blows against an enemy, as Classic WoW's hit table (LEVEL_GAP): a swing's, an arrow's or a caster's spell's
 *  chance to miss (a spell's to be resisted), and the enemy's to dodge and, armed, parry (Expertise takes off each); the higher it is above you, the likelier. */
export const mobAvoid = (e: Enemy, s: Pick<State, 'level' | 'cls' | 'fx'>) => {
  const t = hitTable(e.level - s.level, isCaster(s.cls) ? 'spell' : isRanged(s.cls) ? 'ranged' : 'melee', ARMED.includes(e.type)), x = s.fx.expertise ?? 0;
  return { miss: Math.max(0, t.miss - x), dodge: Math.max(0, t.dodge - x), parry: Math.max(0, t.parry - x) };
};
/** Your blow against an enemy's hit table: missed (resisted, a spell), dodged, parried (armed enemies) or landed. A
 *  dodge or parry readies Overpower (once you know it). */
function avoided(s: State, e: Enemy, ev: GameEvent[]): boolean {
  const t = mobAvoid(e, s);
  let r: number; [r, s.seed] = rand(s.seed);
  const how = r < t.miss ? (isCaster(s.cls) ? 'resist' : 'miss') : r < t.miss + t.dodge ? 'dodge' : r < t.miss + t.dodge + t.parry ? 'parry' : null;
  if (!how) return false;
  ev.push({ type: 'miss', id: e.id, pos: { ...e.pos }, how });
  aggroCamp(s, e.camp);
  if (how === 'miss' || how === 'resist') return true;
  if (mods(s).knows('overpower') && s.player.overpowerT <= 0) { s.player.overpowerT = 1; ev.push({ type: 'overpowerReady' }); }
  return true;
}

/** An auto-attack swing landing (or Heroic Strike's or Cleave's in its place). */
function autoHit(s: State, p: Player, e: Enemy, hand: 'main' | 'off', w: 'auto' | 'heroic' | 'cleave', ev: GameEvent[]) {
  const m = mods(s), base = hand === 'main' ? m.swingDamage : m.offDamage, dir = norm(sub(e.pos, p.pos));
  // (Heroic Strike and Cleave were paid as they were used; their blows give no rage.)
  const kind = w;
  if (w === 'auto') addRage(s, RAGE.swing * (hand === 'main' ? m.swingTime : m.offTime * 0.5) * m.speed);
  if (kind === 'cleave') {
    // Cleave: the target and the nearest others in reach, each the swing and a bit.
    const near = s.enemies.filter(o => targetable(o) && o !== e && len(sub(o.pos, p.pos)) <= ABILITIES.cleave.radius + ENEMIES[o.type].radius)
      .sort((a, b) => len(sub(a.pos, p.pos)) - len(sub(b.pos, p.pos))).slice(0, m.cleaveTargets - 1);
    for (const [k, o] of [e, ...near].entries()) if (!avoided(s, o, ev)) damageEnemy(s, o, base + m.unit * ABILITIES.cleave.bonus * m.rank('cleave'), norm(sub(o.pos, p.pos)), SWING.knock * 1.5, true, 'cleave', k ? 0 : SWING.hitstop * 1.6, ev);
    return;
  }
  if (avoided(s, e, ev)) return;
  const heroic = kind === 'heroic';
  // A glancing blow (an auto-attack swing only): more often, and weaker, the higher the enemy is above you; never a crit.
  const gl = glancing(e.level - s.level), glance = !heroic && gl.chance > 0 && rnd(s) < gl.chance, share = glance ? gl.lo + rnd(s) * (gl.hi - gl.lo) : 1;
  if (heroic && m.knows('sunder')) { e.sunderT = ABILITIES.sunder.time; ev.push({ type: 'sunder', id: e.id, pos: { ...e.pos } }); } // (Sunder Armour: Heroic Strike sunders)
  damageEnemy(s, e, base * share + (heroic ? m.unit * ABILITIES.heroic.bonus * m.rank('heroic') : 0), dir, heroic ? SWING.knock * 2 : SWING.knock, heroic, heroic ? 'heroic' : 'strike', heroic ? SWING.hitstop * 1.8 : SWING.hitstop, ev, { crit: m.swingCrit, stagger: m.swingStagger && rnd(s) < m.swingStagger ? 0.8 : 0, glance });
  // Two-handed swings, and axes, catch others in reach for half.
  if (hand === 'main' && m.splash > 0) {
    const others = s.enemies.filter(o => targetable(o) && o !== e && len(sub(o.pos, p.pos)) <= m.reach + PLAYER.radius + ENEMIES[o.type].radius)
      .sort((a, b) => len(sub(a.pos, p.pos)) - len(sub(b.pos, p.pos))).slice(0, m.splash);
    for (const o of others) damageEnemy(s, o, base * 0.5, norm(sub(o.pos, p.pos)), SWING.knock, false, 'strike', 0, ev);
  }
}
const rnd = (s: State) => { let r: number; [r, s.seed] = rand(s.seed); return r; };

/** Rend, Overpower or Execute landing. */
function abilityHit(s: State, p: Player, e: Enemy, id: 'rend' | 'sunder' | 'overpower' | 'execute', ev: GameEvent[]) {
  const m = mods(s), dir = norm(sub(e.pos, p.pos));
  if (id === 'overpower') {
    // Can't be dodged or parried; Sweeping Strikes takes it all the way round.
    const all = m.sweep ? s.enemies.filter(o => targetable(o) && len(sub(o.pos, p.pos)) <= m.reach + 1 + PLAYER.radius + ENEMIES[o.type].radius) : [e];
    if (m.sweep) ev.push({ type: 'shock', pos: { ...p.pos }, radius: m.reach + 1 });
    all.forEach((o, k) => damageEnemy(s, o, m.unit * m.overpower * m.rank('overpower'), norm(sub(o.pos, p.pos)), STRIKE.knock * 2, true, 'overpower', k ? 0 : STRIKE.hitstop * 1.4, ev, { crit: ABILITIES.overpower.crit }));
    return;
  }
  if (avoided(s, e, ev)) return;
  if (id === 'execute') { damageEnemy(s, e, m.unit * ABILITIES.execute.damage * m.rank('execute'), dir, STRIKE.knock * 2, true, 'execute', STRIKE.hitstop * 1.6, ev); return; }
  // Sunder Armour: its armour cracked, it takes more from everything for a while (a fresh one starts it again).
  if (id === 'sunder') { e.sunderT = ABILITIES.sunder.time; aggroCamp(s, e.camp); ev.push({ type: 'sunder', id: e.id, pos: { ...e.pos } }); return; }
  // Rend: a bleed, ticking every few seconds (a fresh one replaces it).
  const d = ABILITIES.rend;
  e.bleed = d.ticks; e.bleedT = 0; e.poison = false; e.bleedDmg = Math.max(1, Math.round(m.unit * d.damage * m.rank('rend') * m.out * dealtBy(e.level, s.level))); // (the first tick at once)
  aggroCamp(s, e.camp);
}

function chargeImpact(s: State, p: Player, ev: GameEvent[], at: Vec = p.pos) {
  let first = true;
  const m = mods(s), shock = m.shock;
  // Shockwave: everything near where you land (or the hammer does) is stunned too.
  if (shock) {
    for (const e of s.enemies) if (targetable(e) && len(sub(e.pos, at)) < shock.radius) { e.state = 'stunned'; e.t = shock.stun; e.token = false; }
    ev.push({ type: 'shock', pos: { ...at }, radius: shock.radius });
  }
  for (const e of s.enemies) {
    if (!targetable(e)) continue;
    const d = sub(e.pos, at), from = sub(e.pos, p.pos);
    if (len(d) > CHARGE.splash + ENEMIES[e.type].radius) continue;
    damageEnemy(s, e, m.chargeDamage * m.rank('charge'), norm(len(d) > 0.01 ? d : from), CHARGE.knock, true, 'charge', first ? CHARGE.hitstop : 0, ev);
    if (alive(e)) { e.state = 'stunned'; e.t = m.chargeStun; e.token = false; }
    first = false;
  }
}


/** Add rage (Unbridled Wrath adds more), up to the most you can hold. */
/** Rage (the Archer's Focus): none at all until there's something to spend it on (Heroic Strike or Arcane Shot, level
 *  2), so it starts from nothing then. */
function addRage(s: State, amount: number) {
  const m = mods(s);
  if (!m.knows(isRanged(s.cls) ? 'arcane' : 'heroic')) { s.player.rage = 0; return; }
  s.player.rage = Math.min(m.rageMax, s.player.rage + amount * m.rageGain);
}

function damageEnemy(s: State, e: Enemy, damage: number, dir: Vec, knock: number, heavy: boolean, kind: HitKind, hitstop: number, ev: GameEvent[], extra: HitExtra = {}) {
  const d = ENEMIES[e.type], m = mods(s);
  aggroCamp(s, e.camp);
  // Still fighting it: its camp's leash runs from here now, so you can kite it as far as you keep hitting it.
  for (const o of s.enemies) if (o === e || e.camp !== 0 && o.camp === e.camp) o.fought = { ...s.player.pos };
  // Keen Edge: a chance to hit twice as hard. Bloodthirst: heal a little on every hit.
  let r: number; [r, s.seed] = rand(s.seed);
  const crit = kind !== 'thorns' && kind !== 'bleed' && !extra.glance && r < m.crit + (extra.crit ?? 0) - LEVEL_GAP.critPer * Math.max(0, e.level - s.level); // (a crit 1% a level less likely on one above you)
  if (kind !== 'bleed') damage = Math.round(damage * m.out * dealtBy(e.level, s.level) * (crit ? m.critMult : 1));
  // Rapid Fire: an Archer's crit readies another quick shot.
  if (crit && kind !== 'pet' && m.archer && m.knows('rapidfire') && s.player.rapidT <= 0) { s.player.rapidT = 1; ev.push({ type: 'overpowerReady' }); } // (harder on lower-level mobs, softer on higher; a bleed was worked out when applied)
  if (e.sunderT > 0) damage = Math.round(damage * (1 + ABILITIES.sunder.bonus));
  if ((e.markT ?? 0) > 0) damage = Math.round(damage * (1 + ABILITIES.mark.bonus)); // (Hunter's Mark: the same, the Archer's) // (Sunder Armour: everything hits it harder)
  if (kind !== 'thorns' && kind !== 'bleed' && kind !== 'pet' && m.leech) s.player.hp = Math.min(s.player.maxHp, s.player.hp + m.leech);
  e.hp -= damage;
  const k = knock * d.knockScale;
  e.knock = { x: e.knock.x + dir.x * k, z: e.knock.z + dir.z * k };
  ev.push({ type: 'hit', id: e.id, damage, pos: { ...e.pos }, heavy: heavy || crit, hitstop: crit ? Math.max(hitstop, 0.07) : hitstop, kind, crit });
  if (e.hp <= 0) {
    e.hp = 0; e.state = 'dead'; e.t = 0; e.token = false;
    e.knock = { x: e.knock.x * 1.6, z: e.knock.z * 1.6 };
    ev.push({ type: 'kill', id: e.id, pos: { ...e.pos } });
    // It comes back on its own spot a while later, wherever you are (CAMP.respawn).
    const camp = e.camp && e.slot !== undefined ? s.camps.find(o => o.id === e.camp) : undefined;
    if (camp) { let j: number; [j, s.seed] = rand(s.seed); (camp.down ??= {})[e.slot!] = CAMP.respawn * (1 + (j * 2 - 1) * CAMP.jitter); }
    if (e.rare) { // (a rare elite: always a blue; and gone from the maps)
      intoBody(e, rollDrop(s, 1), ev);
      const c = s.camps.find(o => o.id === e.camp); if (c) delete c.rare;
    }
    rollEpic(s, e, ev, e.rare ? EPIC.rare : EPIC.kill);
    rollJunk(s, e, ev);
    rollCoin(s, e);
    s.kills++;
    s.killsBy[e.type] = (s.killsBy[e.type] ?? 0) + 1;
    const xp = Math.round(XP[e.type] * mobScale(e.level).xp * xpFor(e.level, s.level) * outgrownCut(s)); // (a zone outgrown: a fifth)
    if (xp > 0) gainXp(s, Math.max(1, xp), e.pos, ev); // (grey mobs give none)
    // The quest: a collect quest's mobs each have a chance of giving one of its items; a slay quest counts its kills; a
    // boss quest ends with him. With them all (or him dead), it's done.
    // (Every quest taken counts: two on the same mobs both go up.)
    // A collect quest's item goes into the body, to be looted (Steve, 2026-12-17): only while you still need more than
    // the bodies lying about already hold.
    for (const g of s.givers) {
      const q = questDef(s, g.quest);
      if (g.status !== 'taken' || !killQuest(q) || g.have >= q.need || !q.from.includes(e.type) || g.where !== hereKind(s)) continue; // (only its own zone's)
      if (q.kind === 'collect' && g.have + s.enemies.filter(o => o.loot?.includes(q.id)).length >= q.need) continue;
      let r = 0;
      if (q.chance < 1) [r, s.seed] = rand(s.seed);
      if (r >= q.chance) continue;
      if (q.kind === 'collect') { (e.loot ??= []).push(q.id); continue; }
      g.have++;
      ev.push({ type: 'questItem', id: q.id, pos: { ...e.pos }, have: g.have, need: q.need }); // (a slay quest's kill pops up like an item: "Bat slain 2/12")
      if (g.have >= q.need) questReady(g, ev);
    }
    // A Wanted outlaw: his head (or the like) into his body, to be looted.
    if (e.named) { const g = wantedHere(s); if (g && g.have < 1 && questDef(s, g.quest).outlaw?.name === e.named) (e.loot ??= []).push(g.quest); }
    // A boss: a strong mob like any other (his quest, handed in, gives the reward).
    if (isBoss(e.type) && e.id === s.boss) {
      s.boss = null;
      ev.push({ type: 'bossDown', pos: { ...e.pos }, boss: e.type });
      const g = s.givers.find(g => g.status === 'taken' && g.where === hereKind(s) && questDef(s, g.quest).kind === 'boss');
      if (g) { g.have = 1; questReady(g, ev); }
    }
    return;
  }
  // A stagger (a mace's finisher, Overpower's) holds it still, poise or not; bosses only take the damage.
  const st = extra.stagger ?? 0;
  if (st && !isBoss(e.type) && e.state !== 'stunned' && !(e.state === 'staggered' && e.t > st)) { e.state = 'staggered'; e.t = st; e.token = false; return; }
  // A hit interrupts a wind-up, unless the enemy has poise; stuns and staggers keep running. A spell isn't broken off
  // by a hit, only pushed back (CAST).
  if (e.state === 'stunned' || e.state === 'staggered') return;
  if (e.state === 'windup' && e.castT) { e.t = Math.min(e.castT, e.t + CAST.pushback); return; }
  if (d.poise && (e.state === 'windup' || e.state === 'strike')) return;
  e.state = 'hurt'; e.t = d.hurt * (heavy ? 1.6 : 1);
  if (d.poise) e.t = d.hurt;
}

/** Whether an enemy is casting a spell (CAST), for an interrupt to break off. */
export const casting = (e: Enemy) => e.state === 'windup' && !!e.castT;
/** An interrupt lands: the spell broken off, and the caster locked out of its spells a while (it fights in melee). */
function interrupt(s: State, e: Enemy, by: AbilityId, ev: GameEvent[]) {
  e.state = 'chase'; e.t = 0; e.castT = 0; e.lockT = (ABILITIES[by as 'pummel'] ?? ABILITIES.pummel).lock;
  e.cd = Math.max(e.cd, ENEMIES[e.type].cooldown * 0.5);
  ev.push({ type: 'interrupted', id: e.id, by: ownMove(s.cls, by) });
}

/** The Priest's Power Word: Shield takes what it can of a blow first (what's left goes on her health). */
function absorb(s: State, dmg: number, ev: GameEvent[]) {
  const p = s.player, sh = p.shield ?? 0;
  if (sh <= 0 || dmg <= 0) return dmg;
  const took = Math.min(sh, dmg);
  p.shield = sh - took;
  ev.push({ type: 'shieldHit', left: p.shield });
  return dmg - took;
}

// ------------------------------------------------------------------------------------------------------------------- pet

/** A shot's owner when the Warlock's Imp threw it (not an enemy's id). */
const PET_SHOT = -1;

/** Whether the Hunter has her pet out: tamed, and from the level she learns Tame Beast. */
export const petOut = (s: State) => s.cls === 'archer' ? !!s.petFamily && !PET_FAMILIES[s.petFamily]?.demon && s.level >= ABILITIES.pet.level
  : s.cls === 'warlock' ? s.level >= ABILITIES.demon.level : s.cls === 'shaman' && s.level >= ABILITIES.searing.level;
/** Which pet is out: the Hunter's beast, or the Warlock's demon (his Imp till he summons another his level allows). */
const familyOf = (s: State): PetFamily => s.cls === 'shaman' ? 'searing' : s.cls === 'warlock' && !(s.petFamily && PET_FAMILIES[s.petFamily]?.demon && s.level >= demonLevel(s.petFamily)) ? 'imp' : s.petFamily!;
/** The pet, if it's out and on its feet. */
const petUp = (s: State): Pet | null => (s.pet && s.pet.state !== 'down' && petOut(s) ? s.pet : null);
/** Where it trots when it has nothing to bite: behind her, a little to her right. */
const followSpot = (p: Player): Vec => { const a = p.facing + Math.PI - 0.6; return { x: p.pos.x + Math.sin(a) * PET.follow, z: p.pos.z + Math.cos(a) * PET.follow }; };
const petMaxHp = (s: State, family: PetFamily) => Math.round(mods(s).maxHp * PET.hp * PET_FAMILIES[family].hp);

/** A beast picked at the stable master: her pet from now on (only the Hunter, in the city). */
function tame(s: State, family: PetFamily, ev: GameEvent[]) {
  if (hereKind(s) !== 'town' || !PET_FAMILIES[family] || !(s.cls === 'archer' && !PET_FAMILIES[family].demon || s.cls === 'warlock' && PET_FAMILIES[family].demon && s.level >= demonLevel(family))) return;
  s.petFamily = family; s.pet = null;
  ev.push({ type: 'tamed', family });
}

function petDown(s: State, pet: Pet, ev: GameEvent[]) {
  pet.hp = 0; pet.state = 'down'; pet.target = null;
  for (const e of s.enemies) e.onPet = false; // (all back on her)
  ev.push({ type: 'petDown' });
}

/** The pet: at her side, going for her target (or whatever is biting it), biting on its own timer. */
function updatePet(s: State, ev: GameEvent[]) {
  if (!petOut(s)) { s.pet = null; return; }
  const p = s.player, family = familyOf(s), f = PET_FAMILIES[family];
  if (!s.pet || s.pet.family !== family) {
    const hp = petMaxHp(s, family);
    s.pet = { family, pos: followSpot(p), facing: p.facing, hp, maxHp: hp, state: 'follow', target: null, biteT: 0, calm: 99, charged: [] };
  }
  const pet = s.pet, maxHp = petMaxHp(s, family);
  if (maxHp !== pet.maxHp) { pet.hp = pet.hp * maxHp / pet.maxHp; pet.maxHp = maxHp; } // (she levelled, or changed gear)
  // Fallen: it lies there till nothing is fighting her, then gets up.
  if (pet.state === 'down') {
    if (s.enemies.some(e => alive(e) && hostile(e))) return;
    pet.state = 'follow'; pet.hp = Math.max(pet.hp, pet.maxHp * PET.getUp);
    ev.push({ type: 'petUp' });
  }
  pet.calm += TICK; pet.biteT = Math.max(0, pet.biteT - TICK);
  if (pet.calm > PET.regenAfter) pet.hp = Math.min(pet.maxHp, pet.hp + pet.maxHp * PET.regen * TICK);
  // Whom to bite: her target, else whatever is fighting it, else what it was already on.
  const near = (e: Enemy | undefined) => (e && targetable(e) && len(sub(e.pos, p.pos)) < PET.range ? e : undefined);
  let tgt = p.auto && p.target !== null ? near(s.enemies.find(e => e.id === p.target)) : undefined;
  tgt ??= s.enemies.filter(e => e.onPet && hostile(e) && near(e)).sort((a, b) => len(sub(a.pos, pet.pos)) - len(sub(b.pos, pet.pos)))[0];
  if (!tgt && pet.target !== null) { const o = near(s.enemies.find(e => e.id === pet.target)); if (o && hostile(o)) tgt = o; }
  pet.target = tgt?.id ?? null; pet.state = tgt ? 'attack' : 'follow';
  // The Searing Totem: planted where he fights; nothing to throw at, it's at his side again.
  if (f.totem) {
    if (!tgt || len(sub(tgt.pos, pet.pos)) > (f.ranged ?? 0) + 4) { if (!s.enemies.some(e => alive(e) && hostile(e)) || len(sub(p.pos, pet.pos)) > PET.range) pet.pos = followSpot(p); }
    if (tgt) pet.facing = angleOf(sub(tgt.pos, pet.pos));
    if (tgt && len(sub(tgt.pos, pet.pos)) <= (f.ranged ?? 0) + ENEMIES[tgt.type].radius && pet.biteT <= 0) bite(s, pet, tgt, ev);
    return;
  }
  // Far behind (a flight, the Hearthstone, a gallop): at her side at once.
  const dp = len(sub(p.pos, pet.pos));
  if (dp > PET.teleport) pet.pos = followSpot(p);
  const goal = tgt ? tgt.pos : followSpot(p), stop = tgt ? (f.ranged ?? f.radius + ENEMIES[tgt.type].radius + PET.reach * 0.8) : 0.3; // (the Imp keeps its distance)
  const g = sub(goal, pet.pos), gl = len(g);
  const sp = PET.speed * f.speed * (tgt ? 1 : Math.min(2, 1 + Math.max(0, dp - 4) / 6) * (p.mounted ? 1 + MOUNT.speed : 1));
  if (gl > stop) {
    const m = Math.min(sp * TICK, gl - stop);
    pet.pos = { x: pet.pos.x + g.x / gl * m, z: pet.pos.z + g.z / gl * m };
    pet.facing = turnTo(pet.facing, angleOf(g), 10 * TICK);
  } else if (tgt) pet.facing = turnTo(pet.facing, angleOf(g), 10 * TICK);
  else if (len(p.vel) < 0.5) pet.facing = turnTo(pet.facing, p.facing, 3 * TICK);
  collide(s.worldSeed, pet.pos, f.radius);
  if (tgt && gl <= stop + PET.reach && pet.biteT <= 0) bite(s, pet, tgt, ev);
}

/** A bite: a share of her Auto Shot's damage a second, its family's trait, and Growl (what it bites turns on it). */
function bite(s: State, pet: Pet, e: Enemy, ev: GameEvent[]) {
  const f = PET_FAMILIES[pet.family], mm = mods(s);
  pet.biteT = PET.swing;
  const caster = !!ENEMIES[e.type].ranged, lock = pet.family === 'felhound' && caster; // (the Felhunter's Spell Lock)
  const dmg = mm.shotDamage / mm.shotTime * PET.swing * PET.share * f.damage * (lock ? PET.spellLock : 1), dir = norm(sub(e.pos, pet.pos));
  ev.push({ type: 'petBite', target: e.id });
  if (f.ranged) { fire(s, { kind: 'fireball', mine: true, owner: PET_SHOT, from: pet.pos, dir, speed: PET.bolt, damage: dmg, target: e.id }, ev); return; } // (the Imp's firebolt: lands in updateShots)
  const first = !pet.charged.includes(e.id);
  damageEnemy(s, e, dmg, dir, 1, false, 'pet', 0, ev);
  const growl = (o: Enemy) => { if (alive(o) && !ENEMIES[o.type].ranged) o.onPet = true; };
  growl(e);
  if (!alive(e)) return;
  if ((pet.family === 'boar' || pet.family === 'succubus') && first) { // (the boar's charge stuns; the Succubus's Seduction holds it still longer)
    pet.charged = [...pet.charged.slice(-15), e.id];
    if (!isBoss(e.type)) { e.state = 'stunned'; e.t = pet.family === 'succubus' ? PET.seduce : PET.stun; e.token = false; }
  }
  if (lock && (e.state === 'windup' || e.state === 'strike')) { e.state = 'hurt'; e.t = ENEMIES[e.type].hurt; } // (poise or not)
  if (pet.family === 'raptor' && e.bleed <= 0) { e.bleed = ABILITIES.rend.ticks; e.bleedT = ABILITIES.rend.every; e.bleedDmg = Math.round(dmg * PET.bleed * mm.out); e.poison = false; }
  if (pet.family === 'spider') e.slow = Math.max(e.slow, PET.slow);
  if (pet.family === 'bat') {
    const o = s.enemies.find(o => o !== e && hostile(o) && targetable(o) && len(sub(o.pos, e.pos)) < 2);
    if (o) { damageEnemy(s, o, dmg / 2, norm(sub(o.pos, pet.pos)), 1, false, 'pet', 0, ev); growl(o); }
  }
  if (pet.family === 'bear' || pet.family === 'voidwalker') for (const o of s.enemies) if (o !== e && hostile(o) && len(sub(o.pos, e.pos)) < PET.growl) growl(o);
}

// --------------------------------------------------------------------------------------------------------------- enemies

/** The player is within a town's walls (your city, or a wild zone's settlement): mobs don't follow you in. */
export const sheltered = (s: State) => { const t = zone(s.worldSeed).town; return !!t && inTown(t, s.player.pos); };

/** Gives up the fight and goes home (WoW's evade): healing as it goes, and whole again when it gets there. */
function evade(e: Enemy) { e.state = 'home'; e.token = false; e.onPet = false; e.bolting = false; e.fought = undefined; }

function updateEnemy(s: State, e: Enemy, ev: GameEvent[]) {
  const d = ENEMIES[e.type], p = s.player;
  // Knockback slides and fades.
  e.pos = { x: e.pos.x + e.knock.x * TICK, z: e.pos.z + e.knock.z * TICK };
  const fade = Math.pow(0.0015, TICK);
  e.knock = { x: e.knock.x * fade, z: e.knock.z * fade };
  collide(s.worldSeed, e.pos, d.radius);
  // Slowed: everything it does runs at a little over half speed.
  const pace = e.slow > 0 ? SLOWED : 1;
  e.slow = Math.max(0, e.slow - TICK);
  // Rend: a bleed ticking every few seconds.
  if (e.sunderT > 0) e.sunderT = Math.max(0, e.sunderT - TICK);
  if ((e.markT ?? 0) > 0) e.markT = Math.max(0, e.markT! - TICK);
  if (e.bleed > 0 && e.state !== 'dead') {
    e.bleedT -= TICK;
    if (e.bleedT <= 0) { e.bleed--; e.bleedT = ABILITIES.rend.every; damageEnemy(s, e, e.bleedDmg, { x: 0, z: 0 }, 0, false, 'bleed', 0, ev); if (!alive(e)) return; }
  }
  e.t -= TICK * pace; e.cd -= TICK * pace;
  if ((e.lockT ?? 0) > 0) e.lockT = Math.max(0, e.lockT! - TICK);
  // A spell broken off (a stun, a stagger, an interrupt, a fall): its cast bar says so.
  if (e.castT && e.state !== 'windup' && e.state !== 'strike' && e.state !== 'recover') { e.castT = 0; if (e.state !== 'dead') ev.push({ type: 'interrupted', id: e.id }); }
  if (e.state === 'dead') { e.t += TICK * (1 + pace); return; } // (a second a second: how long it has lain, CORPSE)
  // Whom it's after: you, or the Hunter's pet once it has bitten it (Growl), till the pet falls.
  const pet = e.onPet ? petUp(s) : null;
  if (e.onPet && !pet) e.onPet = false;
  const to = sub(pet ? pet.pos : p.pos, e.pos), dist = len(to), face = angleOf(to);
  const touch = d.radius + (pet ? PET_FAMILIES[pet.family].radius : PLAYER.radius);
  // You're inside a city's or settlement's walls: whatever was after you gives up (WoW's evade), drops your pet too,
  // and walks home healing; nothing out there takes you on till you come out again.
  const safe = sheltered(s);
  if (safe && e.state !== 'idle' && e.state !== 'home' && e.state !== 'lying' && e.state !== 'spawn') { evade(e); return; }
  switch (e.state) {
    case 'lying':
      // On the crypt floor among the bones: you come close and the whole camp gets up.
      if (s.phase === 'fight' && dist < AWAKEN.range) for (const o of s.enemies) if (o.camp === e.camp && o.state === 'lying') {
        let r: number; [r, s.seed] = rand(s.seed);
        o.state = 'spawn'; o.t = AWAKEN.time + r * AWAKEN.stagger;
        ev.push({ type: 'awaken', id: o.id });
      }
      break;
    case 'spawn': if (e.t <= 0) { e.state = 'idle'; e.facing = face; } break; // (then waits: a camp, or a boss in his lair)
    case 'idle':
      // Waiting at camp until you come close, pacing about its spot (a boss waits still in his lair).
      if (s.phase === 'fight' && !safe && dist < CAMP.aggro * (s.cls === 'rogue' ? STEALTH : 1) && !PASSIVE.includes(e.type)) { aggroCamp(s, e.camp, false); e.wander = undefined; break; } // (wild things that leave you be don't)
      if (e.camp === 0 || isBoss(e.type) || d.rooted) break; // (a tentacle stays where it reaches up)
      if (e.wander) {
        const g = sub(e.wander, e.pos), gl = len(g);
        if (gl < 0.15) { let r: number; [r, s.seed] = rand(s.seed); e.wander = undefined; e.t = WANDER.wait + r * WANDER.waitMore; break; }
        const m = Math.min(WANDER.speed * pace * TICK, gl);
        e.pos = { x: e.pos.x + g.x / gl * m, z: e.pos.z + g.z / gl * m };
        e.facing = turnTo(e.facing, angleOf(g), 5 * TICK);
      } else if (e.t <= 0) {
        let a: number, r: number, w: number; [a, s.seed] = rand(s.seed); [r, s.seed] = rand(s.seed); [w, s.seed] = rand(s.seed);
        const rr = (campsOf(zone(s.worldSeed)).get(e.camp)?.area !== undefined ? SPREAD.wander : WANDER.radius) * (WANDER.near + (1 - WANDER.near) * Math.sqrt(r)), to = { x: e.home.x + Math.cos(a * Math.PI * 2) * rr, z: e.home.z + Math.sin(a * Math.PI * 2) * rr };
        if (w < 0.25 || !standable(zone(s.worldSeed), to) || !roadFree(zone(s.worldSeed).dungeons[0]?.road, e.pos, to)) e.t = WANDER.wait * w * 2; // (now and then it stays put a while longer; not into a wall, nor across a road)
        else e.wander = to;
      }
      break;
    case 'home': {
      // Gave up the chase: walk home, healing on the way.
      const g = sub(e.home, e.pos), gl = len(g);
      e.onPet = false;
      e.hp = Math.min(e.maxHp, e.hp + e.maxHp * 0.5 * TICK);
      if (gl < 0.3) { e.state = 'idle'; e.hp = e.maxHp; break; }
      const m = Math.min(d.speed * 1.2 * TICK, gl);
      e.pos = { x: e.pos.x + g.x / gl * m, z: e.pos.z + g.z / gl * m };
      e.facing = turnTo(e.facing, angleOf(g), 8 * TICK);
      break;
    }
    case 'hurt': case 'stunned': case 'staggered': if (e.t <= 0) { e.state = 'chase'; e.cd = Math.max(e.cd, 0.3); } break;
    case 'chase': {
      if (s.phase !== 'fight') { e.state = 'home'; e.token = false; break; }
      // You've run off (not hurting it) too far from where it was last fought, or from home if it never was: the whole
      // camp gives up and goes back. Kite it, hitting as you go, and it follows (Steve, 2026-12-17).
      const from = e.fought ?? e.home;
      if (e.camp !== 0 && Math.hypot(p.pos.x - from.x, p.pos.z - from.z) > CAMP.leash) {
        for (const o of s.enemies) if (o.camp === e.camp && o.state === 'chase') evade(o);
        break;
      }
      if (d.ranged && !e.lockT) {
        // Ranged: keep your distance (back off if too close, close in if too far), then shoot.
        const want = d.ranged.range, off = dist - want;
        let mv: Vec = { x: 0, z: 0 };
        if (off > 1) mv = { x: to.x / dist, z: to.z / dist };
        else if (off < -2) mv = { x: -to.x / dist, z: -to.z / dist };
        else mv = { x: -to.z / dist * e.orbit * 0.5, z: to.x / dist * e.orbit * 0.5 };
        const sp = d.speed * pace * TICK;
        e.pos = { x: e.pos.x + mv.x * sp, z: e.pos.z + mv.z * sp };
        e.facing = turnTo(e.facing, face, 8 * TICK);
        if (e.cd <= 0 && dist < want + 4) { e.state = 'windup'; e.t = d.windup; e.facing = face; if (spellOf(e.type)) e.t = e.castT = d.windup * CAST.time; ev.push({ type: 'windup', id: e.id }); }
        break;
      }
      // A bolt (a thunder lizard's lightning): out of its reach but in range, it throws one as it comes.
      if (d.bolt && !pet && e.cd <= 0 && dist > d.reach + touch + 1 && dist < d.bolt.range) { e.state = 'windup'; e.t = d.windup; e.facing = face; e.bolting = true; ev.push({ type: 'windup', id: e.id }); break; }
      let goal: Vec;
      if (e.token) {
        if (dist <= d.reach * 0.8 + touch - 0.4 && e.cd <= 0) { e.state = 'windup'; e.t = d.windup; e.facing = face; e.bolting = false; ev.push({ type: 'windup', id: e.id }); break; }
        goal = dist > d.reach * 0.7 + touch - 0.4 ? p.pos : e.pos;
      } else {
        // Wait your turn: hold a ring around the player, drifting round it.
        const ang = Math.atan2(-to.x, -to.z) + e.orbit * 0.35;
        goal = { x: p.pos.x + Math.sin(ang) * CIRCLE_DIST, z: p.pos.z + Math.cos(ang) * CIRCLE_DIST };
      }
      const g = sub(goal, e.pos), gl = len(g);
      const sp = d.speed * pace * (e.token ? 1 : 0.55);
      if (gl > 0.15) { const m = Math.min(sp * TICK, gl); e.pos = { x: e.pos.x + g.x / gl * m, z: e.pos.z + g.z / gl * m }; }
      e.facing = turnTo(e.facing, face, 8 * TICK);
      break;
    }
    case 'windup':
      // Tracks you for most of the wind-up, then commits: that's your moment to dodge or parry.
      if (e.t > d.windup * 0.35) e.facing = turnTo(e.facing, face, 6 * TICK);
      if (e.t <= 0) { e.state = 'strike'; e.t = d.active; enemyStrike(s, e, ev); }
      break;
    case 'strike': if (e.t <= 0) { e.state = 'recover'; e.t = d.recover; } break;
    case 'recover': if (e.t <= 0) { e.state = 'chase'; let r: number; [r, s.seed] = rand(s.seed); e.cd = Math.max(0.3, d.cooldown - (e.castT ? e.castT - d.windup : 0)) + r * 0.5; e.castT = 0; } break; // (a spell's longer cast comes off its cooldown)
  }
}

function enemyStrike(s: State, e: Enemy, ev: GameEvent[]) {
  const d = ENEMIES[e.type], p = s.player;
  ev.push({ type: 'enemySwing', id: e.id });
  // Attacked: auto attack turns on at the attacker, if it wasn't already on.
  if (!p.auto && s.phase === 'fight') { p.auto = true; p.target = e.id; ev.push({ type: 'autoOn', target: e.id }); }
  const shot = (e.lockT ? undefined : d.ranged) ?? (e.bolting ? d.bolt : undefined); // (locked out of its spells: a blow)
  // At the Hunter's pet: its blow lands on the pet (no dodge, parry or block: her armour is its armour).
  const pet = e.onPet ? petUp(s) : null;
  if (pet && !shot) {
    const f = PET_FAMILIES[pet.family], to = sub(pet.pos, e.pos);
    if (len(to) > d.reach + f.radius || Math.abs(wrap(angleOf(to) - e.facing)) > d.arc / 2) return;
    const dmg = Math.max(1, Math.round(d.damage * mobScale(e.level).damage * (e.rare ? RARE.damage : e.named ? WANTED.damage : 1) * takenFrom(e.level, s.level) * defence(s, e.level) * f.taken));
    pet.hp -= dmg; pet.calm = 0;
    ev.push({ type: 'petHurt', damage: dmg, by: e.id });
    if (pet.hp <= 0) petDown(s, pet, ev);
    return;
  }
  if (shot) {
    // Shoot where you are now (it's up to you to block, parry or step aside).
    e.bolting = false;
    fire(s, { kind: shot.shot, mine: false, owner: e.id, from: e.pos, dir: norm(sub(p.pos, e.pos)), speed: shot.speed, damage: d.damage * mobScale(e.level).damage * (e.rare ? RARE.damage : e.named ? WANTED.damage : 1) * takenFrom(e.level, s.level) }, ev);
    return;
  }
  const to = sub(p.pos, e.pos), dist = len(to);
  if (dist > d.reach + PLAYER.radius || Math.abs(wrap(angleOf(to) - e.facing)) > d.arc / 2) return;
  if (p.action.kind === 'charge' || p.invuln > 0) return;
  const m = mods(s), hit = d.damage * mobScale(e.level).damage * (e.rare ? RARE.damage : e.named ? WANTED.damage : 1) * takenFrom(e.level, s.level) * defence(s, e.level); // (harder from higher-level mobs; armour and damage reduction take some off)
  // Your hit table: dodge, parry, block (with a shield), or it lands. A parry knocks it off balance for a moment.
  const how = defend(s, true, e.level - s.level);
  if (how === 'dodge') { ev.push({ type: 'dodge', id: e.id }); return; }
  if (how === 'parry') {
    p.facing = angleOf(sub(e.pos, p.pos));
    e.state = 'staggered'; e.t = PARRY.stagger; e.token = false;
    ev.push({ type: 'parry', id: e.id, pos: { ...e.pos } });
    return;
  }
  if (how === 'block') {
    p.facing = angleOf(sub(e.pos, p.pos));
    const dmg = Math.round(hit * (1 - m.blockReduce) * m.taken);
    p.hp -= absorb(s, dmg, ev); p.calm = 0;
    // Spiked Shield: blocked hits hurt the attacker.
    if (m.thorns) damageEnemy(s, e, m.thorns, norm(sub(e.pos, p.pos)), 1, false, 'thorns', 0, ev);
    const away = norm(sub(p.pos, e.pos)), push = d.poise ? 4 : 1.5;
    p.vel = { x: p.vel.x + away.x * push, z: p.vel.z + away.z * push };
    addRage(s, RAGE.taken * dmg / p.maxHp);
    ev.push({ type: 'blocked', id: e.id, damage: dmg });
    return;
  }
  // A crushing blow, from one three or more levels above you (Classic WoW's): half as hard again.
  const crush = crushing(e.level - s.level) > 0 && rnd(s) < crushing(e.level - s.level);
  const dmg = Math.round(hit * m.taken * (crush ? LEVEL_GAP.crushMult : 1));
  p.hp -= absorb(s, dmg, ev); p.invuln = PLAYER.hurtInvuln; p.calm = 0;
  const away = norm(sub(p.pos, e.pos)), push = d.poise ? 6 : 2;
  p.vel = { x: p.vel.x + away.x * push, z: p.vel.z + away.z * push };
  addRage(s, RAGE.taken * dmg / p.maxHp);
  ev.push({ type: 'hurt', damage: dmg, ...(crush ? { crush: true as const } : {}) });
}

/** Your hit table against an enemy's blow (a shot can't be parried): dodge, parry, block, or null (it lands). */
function defend(s: State, melee: boolean, gap: number): 'dodge' | 'parry' | 'block' | null {
  const m = mods(s), r = rnd(s), less = LEVEL_GAP.avoidPer * Math.max(0, gap); // (a little less against one above you)
  const dodge = Math.max(0, m.dodge - less), parry = Math.max(0, m.parry - less), block = m.blockChance > 0 ? Math.max(0, m.blockChance - less) : 0;
  if (r < dodge) return 'dodge';
  if (melee && r < dodge + parry) return 'parry';
  if (r < dodge + (melee ? parry : 0) + block) return 'block';
  return null;
}

/** The nearest few enemies get to attack; the rest wait. Anyone mid-swing keeps their turn. */
function assignTokens(s: State) {
  const p = s.player;
  const ready = s.enemies.filter(e => alive(e) && e.state !== 'spawn' && e.state !== 'lying');
  // (Those fighting the Hunter's pet all go at it, and take none of the turns at you.)
  const mine = ready.filter(e => !e.onPet);
  const keep = mine.filter(e => e.token && (e.state === 'windup' || e.state === 'strike' || e.state === 'recover'));
  const rest = mine.filter(e => !keep.includes(e) && e.state === 'chase' && (!ENEMIES[e.type].ranged || !!e.lockT)) // (a caster locked out of its spells: in melee)
    .sort((a, b) => len(sub(a.pos, p.pos)) - len(sub(b.pos, p.pos)));
  for (const e of ready) e.token = keep.includes(e) || !!e.onPet;
  for (const e of rest.slice(0, Math.max(0, ATTACKERS - keep.length))) e.token = true;
}

/** Nobody overlaps: enemies push each other apart, and the player shoves them. */
function separate(s: State) {
  const bodies = s.enemies.filter(e => alive(e) && e.state !== 'spawn' && e.state !== 'lying');
  for (let i = 0; i < bodies.length; i++) {
    const a = bodies[i], ra = ENEMIES[a.type].radius;
    for (let j = i + 1; j < bodies.length; j++) {
      const b = bodies[j], d = sub(b.pos, a.pos), dist = len(d) || 0.01, min = ra + ENEMIES[b.type].radius;
      if (dist < min) {
        // (Something rooted doesn't budge: the other takes the whole push.)
        const ka = ENEMIES[a.type].rooted ? 0 : ENEMIES[b.type].rooted ? 1 : 0.5, push = min - dist;
        a.pos.x -= d.x / dist * push * ka; a.pos.z -= d.z / dist * push * ka; b.pos.x += d.x / dist * push * (1 - ka); b.pos.z += d.z / dist * push * (1 - ka);
      }
    }
    const p = s.player, d = sub(a.pos, p.pos), dist = len(d) || 0.01, min = ra + PLAYER.radius;
    if (dist < min && p.action.kind !== 'charge' && s.phase !== 'ghost') { // (a ghost passes through)
      const push = min - dist, k = ENEMIES[a.type].rooted ? 0 : 0.75;
      a.pos.x += d.x / dist * push * k; a.pos.z += d.z / dist * push * k;
      p.pos.x -= d.x / dist * push * (1 - k); p.pos.z -= d.z / dist * push * (1 - k);
    }
  }
}

// ----------------------------------------------------------------------------------------------------------------- camps

/** Wake camps you come near (their enemies rise from the ground), put untouched ones back to sleep when you leave,
 *  notice when one is cleared, and bring cleared ones back after a while once you're out of sight. */
/** The dead that lie in the ground (bones, the rotting and the gnawing) till you come close. */
const RISEN: EnemyType[] = ['minion', 'archer', 'skelmage', 'brute', 'zombie', 'ghoul'];
/** A zone's camps by id (looked up every tick: a zone of lone wanderers has a couple of hundred). */
const campIndex = new WeakMap<Zone, Map<number, CampDef>>();
function campsOf(z: Zone) {
  let m = campIndex.get(z);
  if (!m) { m = new Map(z.camps.map(c => [c.id, c])); campIndex.set(z, m); }
  return m;
}
/** A camp's rare elite (RARE), if it has one, decided as the camp is laid out or comes back so the maps can show it
 *  before you're near (Steve): never at a boss's lair, nor a beast that leaves you be. From numbers of its own (the
 *  world's seed, the camp, `gen`), so the run's own come out as they would. */
function rareFor(worldSeed: number, def: CampDef, gen: number): CampState['rare'] {
  const can = def.boss ? [] : def.enemies.map((t, k) => ({ t, k })).filter(({ t }) => !isBoss(t) && !PASSIVE.includes(t));
  if (!can.length) return undefined;
  let sd = (Math.imul(worldSeed, 31) ^ Math.imul(def.id + 1, 0x9e3779b1) ^ Math.imul(gen + 1, 0x85ebca6b)) | 0, a: number, b: number, n: number;
  [, sd] = rand(sd); [a, sd] = rand(sd); [b, sd] = rand(sd); [n, sd] = rand(sd);
  if (a >= RARE.chance * (def.area !== undefined ? SPREAD.rare : 1)) return undefined;
  return { slot: can[Math.floor(b * can.length)].k, name: RARE.names[Math.floor(n * RARE.names.length)] };
}
/** A zone's camps as you arrive: all asleep, some with a rare elite among them. */
function freshCamps(worldSeed: number, z: Zone): CampState[] {
  return z.camps.map(c => { const rare = rareFor(worldSeed, c, 0); return { id: c.id, status: 'dormant' as const, timer: 0, ...(rare ? { rare } : {}) }; });
}
/** One of a camp's enemies (its `k`th) on its spot: as the camp wakes out of sight (simply standing there, or lying in
 *  the ground), or `rising` back up in sight once its time is up (CAMP.respawn). */
function spawnSlot(s: State, c: CampState, def: CampDef, k: number, ev: GameEvent[], lying: boolean, rising = false) {
  const type = def.enemies[k], a = (k / def.enemies.length) * Math.PI * 2 + 0.4;
  let r: number; [r, s.seed] = rand(s.seed);
  const ring = isBoss(type) || def.area !== undefined ? 0 : 2.4 + r * 1.2; // (a lone wanderer stands on its own spot)
  const home = { x: def.x + Math.sin(a) * ring, z: def.z + Math.cos(a) * ring };
  const d = ENEMIES[type], level = campLevel(baseOf(s), def.tier, !!d.poise), hp = Math.round(d.hp * mobScale(level).hp);
  const e: Enemy = { id: s.nextId++, type, level, camp: c.id, slot: k, home: { ...home }, pos: { ...home }, knock: { x: 0, z: 0 }, facing: r * 6.28,
    hp, maxHp: hp, state: rising ? 'spawn' : lying && RISEN.includes(type) ? 'lying' : 'idle', t: rising ? CAMP.rise : 0, cd: 0.5 + r * 0.5, token: false, orbit: r < 0.5 ? -1 : 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 };
  s.enemies.push(e);
  // Now and then one of them is a rare elite (RARE), decided already (rareFor) so the maps show it.
  if (c.rare?.slot === k) {
    e.rare = c.rare.name; e.level += RARE.levels;
    e.hp = e.maxHp = Math.round(d.hp * mobScale(e.level).hp * RARE.hp);
    ev.push({ type: 'rare', id: e.id, name: e.rare });
  }
  if (rising) ev.push({ type: 'spawn', id: e.id });
}
function updateCamps(s: State, ev: GameEvent[]) {
  const z = zone(s.worldSeed), p = s.player, defs = campsOf(z), living = new Map<number, Enemy[]>();
  for (const e of s.enemies) if (e.camp && alive(e)) living.set(e.camp, [...(living.get(e.camp) ?? []), e]);
  for (const c of s.camps) {
    const def = defs.get(c.id)!;
    const dist = Math.hypot(p.pos.x - def.x, p.pos.z - def.z);
    const mine = living.get(c.id) ?? [];
    const ground = def.cave ? dungeonAt(z, def)?.kind : undefined, lying = ground === 'crypt' || ground === 'haunted' || ground === 'plague'; // the graveyard's dead lie in the ground till you come close (its spirits and the living drift about)
    // The killed come back one by one as their time is up, wherever you are (Steve, 2026-12-17: by time, not distance):
    // in sight they rise where they stood (their bodies gone); out of sight the camp simply has them again.
    const back: number[] = [];
    // (Not while its body still holds something of yours: nothing earned runs out with time.)
    if (c.down) for (const k of Object.keys(c.down)) { if ((c.down[+k] = Math.max(0, c.down[+k] - TICK)) <= 0 && !s.enemies.some(e => e.camp === c.id && e.slot === +k && lootable(e))) { delete c.down[+k]; back.push(+k); } }
    if (back.length) {
      s.enemies = s.enemies.filter(e => !(e.camp === c.id && e.state === 'dead' && e.slot !== undefined && back.includes(e.slot)));
      if (c.status !== 'dormant' && dist < CAMP.wake && s.phase === 'fight') { for (const k of back) spawnSlot(s, c, def, k, ev, false, true); c.status = 'awake'; continue; }
      if (c.status === 'cleared') c.status = 'dormant';
    }
    if (c.status === 'dormant' && dist < CAMP.wake && s.phase === 'fight') {
      def.enemies.forEach((_, k) => { if (c.down?.[k] === undefined) spawnSlot(s, c, def, k, ev, lying); });
      // (No spawning in: the camp wakes out of sight, so they're simply standing there when you come into view.)
      c.status = 'awake';
      ev.push({ type: 'campWoke', id: c.id });
    } else if (c.status === 'awake') {
      if (!mine.length) {
        // Every one of them down (each on its way back: any without a time yet, gets one).
        c.down ??= {};
        def.enemies.forEach((_, k) => { c.down![k] ??= CAMP.respawn; });
        c.status = 'cleared'; c.timer = Math.max(...Object.values(c.down));
        // (Its next rare elite, if it has one, is decided now: the maps show it once it's back.)
        const rare = rareFor(s.worldSeed, def, s.tick);
        if (rare) c.rare = rare; else delete c.rare;
        // (A lone wanderer's area cheers once all of it is down.)
        const area = def.area, whole = area === undefined || s.camps.every(o => o.status === 'cleared' || defs.get(o.id)!.area !== area);
        if (whole) ev.push({ type: 'campCleared', id: c.id, boss: !!def.boss });
        // Sometimes a green (now and then a blue).
        let r: number; [r, s.seed] = rand(s.seed);
        if (r < LOOT.campChance(s.level) * (area !== undefined ? SPREAD.loot : 1)) {
          // (In the body of the last of them to fall; on the ground only if no body's left.)
          const last = s.enemies.filter(e => e.camp === c.id && e.state === 'dead').sort((a, b) => a.t - b.t)[0];
          if (last) intoBody(last, rollDrop(s, LOOT.blueChance), ev); else dropItem(s, def, ev, LOOT.blueChance);
        }
      }
      else if (dist > CAMP.sleep && mine.every(e => e.state === 'idle' || e.state === 'spawn' || e.state === 'home' || e.state === 'lying')) {
        s.enemies = s.enemies.filter(e => e.camp !== c.id || lootable(e)); // (bodies with quest items in them stay for you)
        c.status = 'dormant';
      }
    } else if (c.status === 'cleared') {
      c.timer -= TICK;
      if (c.timer <= 0 && !Object.keys(c.down ?? {}).length) c.status = 'dormant';
    }
  }
}

/** Loot (Steve, 2026-12-17): by a body with quest items in it, every such body near gives them up at once (AoE loot,
 *  as WoW's), counting towards their quests; looted, they sink away soon after. */
function loot(s: State, ev: GameEvent[], room = Infinity) {
  const p = s.player.pos, near = (e: Enemy, r: number) => lootable(e) && Math.hypot(e.pos.x - p.x, e.pos.z - p.z) <= r;
  if (!s.enemies.some(e => near(e, CORPSE.reach))) { // (no body by you: a treasure chest, or a quest's thing)
    const c = chestNear(s);
    if (c) { openChest(s, c.at, ev, room); return; }
    const n = nodeNear(s); if (n) useNode(s, n, ev); return;
  }
  const bodies = s.enemies.filter(e => near(e, CORPSE.aoe));
  let full = false, coin = 0;
  for (const e of bodies) {
    coin += e.coin ?? 0; e.coin = 0;
    for (const id of e.loot ?? []) {
      const g = s.givers.find(g => g.quest === id && g.status === 'taken');
      if (!g) continue; // (given up since)
      const q = questDef(s, id);
      if (g.have >= q.need) continue;
      g.have++;
      ev.push({ type: 'questItem', id, pos: { ...e.pos }, have: g.have, need: q.need });
      if (g.have >= q.need) questReady(g, ev);
    }
    e.loot = [];
    // Its gear, as far as your bag has room (what's left stays in it: "Bag full").
    const items = e.items ?? [], took = items.splice(0, Math.max(0, room));
    room -= took.length;
    for (const item of took) take(s, item, ev);
    if (items.length) full = true;
    if (!lootable(e)) e.t = 0; // (it lies a moment longer, then sinks away)
  }
  if (full) ev.push({ type: 'bagFull' });
  if (coin) ev.push({ type: 'coin', amount: coin, pos: { ...p } });
  ev.push({ type: 'looted', ids: bodies.map(e => e.id), pos: { ...p } });
}

/** Whether Loot would do anything where you stand (the button shows then). */
export const canLoot = (s: State) => s.phase === 'fight' && (s.enemies.some(e => lootable(e) && Math.hypot(e.pos.x - s.player.pos.x, e.pos.z - s.player.pos.z) <= CORPSE.reach) || !!chestNear(s) || !!nodeNear(s));

// --------------------------------------------------------------------------------------------- treasure chests

/** The chests' own rolls, from a number of their own (so the run's other rolls come out as they did). */
function chestRolls(s: State): () => number {
  let seed = (s.townSeed ^ Math.imul(s.tick + 1, 0x9e3779b1) ^ Math.imul(ZONES.indexOf(hereKind(s) as never) + 7, 0x85ebca6b)) | 0;
  return () => { let r: number; [r, seed] = rand(seed); return r; };
}

/** How long till the next chest might appear (CHEST.cooldown, give or take CHEST.jitter of it). */
const chestWait = (r: () => number) => CHEST.cooldown * (1 + (r() * 2 - 1) * CHEST.jitter);

/** Treasure chests (Steve, 2026-12-18): every zone's wait counts down wherever you are; in the zone you're in, once it's
 *  run out there's CHEST.chance of a chest at one of its spots (chests.ts) other than the last one's, else another wait.
 *  A zone you come to for the first time rolls straight away. */
function updateChests(s: State) {
  const all = (s.chests ??= {});
  for (const c of Object.values(all)) if (c && c.at < 0 && c.t > 0) c.t -= TICK;
  const k = hereKind(s);
  if (k === 'town' || s.player.flight) return;
  const spots = chestSpots(s.worldSeed);
  if (!spots.length) return;
  const c = (all[k] ??= { at: -1, last: -1, t: 0 });
  if (c.at >= spots.length) c.at = -1; // (the zone's spots changed since)
  if (c.at >= 0 || c.t > 0) return;
  const r = chestRolls(s);
  if (r() >= CHEST.chance) { c.t = chestWait(r); return; }
  const free = spots.map((_, n) => n).filter(n => n !== c.last || spots.length === 1);
  c.at = free[Math.min(free.length - 1, Math.floor(r() * free.length))];
}

/** The treasure chest within reach of you (CHEST.reach), if one's standing in the zone you're in. */
export function chestNear(s: State): { at: number; pos: Vec } | null {
  const c = s.chests?.[hereKind(s)];
  if (!c || c.at < 0) return null;
  const pos = chestSpots(s.worldSeed)[c.at];
  return pos && Math.hypot(pos.x - s.player.pos.x, pos.z - s.player.pos.z) <= CHEST.reach ? { at: c.at, pos } : null;
}

/** Open a chest: its one item (a green, or a blue by CHEST.blue) into your bag, and the wait for the next begins. With no
 *  room in the bag it stays shut ("Bag full"). */
function openChest(s: State, at: number, ev: GameEvent[], room = Infinity) {
  if (room <= 0) { ev.push({ type: 'bagFull' }); return; }
  const k = hereKind(s), c = s.chests![k]!, pos = { ...chestSpots(s.worldSeed)[at] };
  const item = rollDrop(s, CHEST.blue);
  c.last = at; c.at = -1; c.t = chestWait(chestRolls(s));
  take(s, item, ev);
  ev.push({ type: 'chest', zone: k, at, pos, item });
}

/** A camp's enemies all join in once one of them notices you or gets hit; the wild things that leave you be (PASSIVE)
 *  only once one of the camp is hit (`provoked`). */
function aggroCamp(s: State, camp: number, provoked = true) {
  const def = camp ? campsOf(zone(s.worldSeed)).get(camp) : undefined, area = def?.area;
  const pulled = s.enemies.filter(e => e.camp === camp && (e.state === 'idle' || e.state === 'home') && (provoked || !PASSIVE.includes(e.type)));
  for (const e of pulled) e.state = 'chase';
  // A lone wanderer brings any of its area's that wandered close (WoW's social pull), and they theirs.
  if (area === undefined || !pulled.length) return;
  const defs = campsOf(zone(s.worldSeed));
  for (const o of s.enemies) if (o.camp !== camp && o.state === 'idle' && !PASSIVE.includes(o.type) && defs.get(o.camp)?.area === area
    && pulled.some(e => Math.hypot(o.pos.x - e.pos.x, o.pos.z - e.pos.z) < SPREAD.link)) aggroCamp(s, o.camp, provoked);
}

export type { EnemyType };
