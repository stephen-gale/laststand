import { describe, expect, it } from 'vitest';
import { awayAt, baseOf, questLevelOf, questTier, hereKind as hereKindOf, canLoot, exploredIn, freshQuest, zoneQuests, cycleTargets, flights, giverAt, giverXp, mobAvoid, questsOn, questsIn, questXpOf, outgrownCut, townOf, homeTown, homeOf, innNear, carryOver, newGame as freshGame, nextZone, trainerOf, objective, objectives, questDef, setStyle, step, zoneLock, zoneOpen } from './sim';
/** A game whose character has found every flight master (most tests fly about; flight paths have their own test). */
/** A level from when the cap was 30, on today's scale for what unlocks at it (2L − 2: Rend 6 → 10). */
const lv = (old: number) => (old <= 1 ? 1 : 2 * old - 2);
const newGame = (...a: Parameters<typeof freshGame>) => { const s = freshGame(...a); if (!a[2]?.recent?.paths) s.recent.paths = [...ZONES] as never; return s; };
import { route } from './nav';
import { type QuestId, crushing, glancing, killQuest, ARCHER_TALENTS, MAGE_TALENTS, CLASS_TALENTS, ROGUE_TALENTS, addFx, MOB, QUESTS, RUN, campLevel, con, dealtBy, mobScale, questLevel, takenFrom, xpFor, TALENTS, XP, canLearn, pointsAt, talent, mods, abilityFigure, rankGain, runScale, mobBase, DIFFICULTY, NORMAL, talentFx, validTalents, weaponFactor, xpToNext, zoneBand } from './talents';
import { type ClassId, BRACKETS_OF, CLASSES, EPIC, EPIC_SETS, epicItem, epicsLeft, LOOT, OWN_RATING, SUFFIXES, armourFor, bracketOf, ownerOf, itemFx, kitOf, ratingFor, rollItem, sellPrice, stylesOf, usable, type Item } from './loot';
import { CELL, WORLD, ZONES, cellProps, collide, dungeonAt, standable, zone, zoneAreas, BY_WATER, zoneKind, zoneSeed, type ZoneKind } from './world';
import { CITY_NAME, SETTLEMENT, SIDE_OUT, WALLED, doorOf, inTown } from './town';
import { BIOME_LABEL, SETTLEMENT_NAME } from './names';
import { MARK_NAMES } from './landmarks';
import { landingPlace, placesOf } from './explore';
import { CAST, OVERLOOK, spellOf, TWIN, LEVELLING, RANK, pace, rankLevels, ranksAt, CLASS_ABILITIES, JUNK, MONEY, GHOST, HEARTH, PASSIVE, ZONE_LEVEL, QUEST, CHAIN, RARE, ABILITIES, ABILITY_IDS, AUTO, AWAKEN, CAMP, CORPSE, CHARGE, DEFENCE, ENEMIES, BOSSES, GCD, MOUNT, MOUNT_LEVEL, PLAYER, RAGE, STYLE_LEVEL, SWING, THUNDERCLAP, STEALTH, SPREAD, TICK, WANDER, WEAPON_TYPES, PET, DEMON_IDS, demonLevel, isBoss, type AbilityId, type EnemyType } from './tuning';
import type { Enemy, GameEvent, Giver, Input, State } from './types';

const idle: Input = { move: { x: 0, z: 0 }, strike: false, ability: null };

/** A fight in the middle of a cleared camp's clearing (open ground), with the given enemies placed exactly relative
 *  to the warrior, already risen and chasing. Every camp is cleared, so nothing else wakes. */
// The test arena: the forest camp nearest the middle of the default world (clear of its edges).
// (One with nothing solid within 8 m of its middle: no tent or crate in the way.)
const clearAround = (c: { x: number; z: number }) => { for (let a = 0; a < 16; a++) for (const d of [3, 6, 9]) if (!standable(zone(7), { x: c.x + Math.sin(a / 16 * 6.28) * d, z: c.z + Math.cos(a / 16 * 6.28) * d })) return false; for (let cx = Math.floor((c.x - 9) / 4); cx <= Math.floor((c.x + 9) / 4); cx++) for (let cz = Math.floor((c.z - 9) / 4); cz <= Math.floor((c.z + 9) / 4); cz++) if (cellProps(7, cx, cz).some(p => p.r > 0 && Math.hypot(p.x - c.x, p.z - c.z) < 8)) return false; return true; };
// (Nor near a landmark: finding one gives XP, and a level-up heals.)
const farFromMarks = (c: { x: number; z: number }) => (zone(7).marks ?? []).every(m => Math.hypot(m.x - c.x, m.z - c.z) > m.r + 30);
const C3 = [...zone(7).camps].filter(c => !c.boss && farFromMarks(c)).sort((a, b) => Math.hypot(a.x, a.z) - Math.hypot(b.x, b.z)).find(clearAround)!, CI = C3.id - 1, O = { x: C3.x, z: C3.z };
function arena(...placed: [EnemyType, number, number][]): State {
  const s = newGame(1);
  s.recent.explored = { [zone(s.worldSeed).kind]: placesOf(zone(s.worldSeed)).map((_, k) => k) }; // (the zone explored: no discovery XP unless a test wants it)
  for (const c of s.camps) { c.status = 'cleared'; c.timer = 999; }
  s.player.pos = { ...O }; s.player.facing = Math.PI;
  s.enemies = placed.map(([type, x, z], k): Enemy => ({ id: k + 1, type, level: s.level, camp: C3.id, home: { x: O.x + x, z: O.z + z }, pos: { x: O.x + x, z: O.z + z }, knock: { x: 0, z: 0 }, facing: 0, hp: ENEMIES[type].hp, maxHp: ENEMIES[type].hp, state: 'chase', t: 0, cd: 99, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 }));
  return s;
}

function run(s: State, ticks: number, input: Partial<Input> | ((k: number) => Partial<Input>) = {}) {
  const all: GameEvent[] = [];
  for (let k = 0; k < ticks; k++) {
    const r = step(s, { ...idle, ...(typeof input === 'function' ? input(k) : input) });
    s = r.state; all.push(...r.events);
  }
  return { s, events: all };
}
const secs = (t: number) => Math.ceil(t / TICK);
/** Ask the flight master for a zone and ride the gryphon all the way there (a real flight, a few seconds of ticks). */
function land(s: State, k: ZoneKind) {
  let r = run(s, 1, { fly: k });
  const all = [...r.events];
  for (let n = 0; r.s.player.flight && n < secs(120); n++) { r = run(r.s, 1); all.push(...r.events); }
  return { s: r.s, events: all };
}
/** Kill the first enemy: one hit is enough (auto attack, a few seconds; sure to land, whatever its level). */
const kill = (s: State) => { s.enemies[0].hp = 1; s.fx = { ...s.fx, expertise: 1 }; return run(s, secs(5), { strike: true }); };
/** Kill it, then loot its body (a collect quest's items are in it): the events of both. */
const killLoot = (s: State) => { const k = kill(s), l = run(k.s, 1, { loot: true }); return { s: l.s, events: [...k.events, ...l.events] }; };
/** No chance in it: the enemies can't dodge or parry (three levels below you) and you can't dodge, parry or block. */
const sure = (s: State) => { for (const e of s.enemies) e.level = s.level - 3; s.fx = { ...s.fx, dodge: -1, parry: -1, block: -1, expertise: 1 }; return s; };
/** A character of `level` (abilities known by level), in the arena. */
const at = (level: number, ...placed: [EnemyType, number, number][]) => { const s = arena(...placed); s.level = level; for (const e of s.enemies) e.level = level; return s; };
/** Take a quest from the first giver (the others' left on offer), `have` of it done already. */
const take = (s: State, id: QuestId, have = 0, where = QUESTS.find(q => q.id === id)!.ground ?? 'forest') => { s.questZone = where; s.givers = [{ ...s.givers[0], quest: id, have, status: 'taken', where, at: 0 }, ...s.givers.slice(1).map((g, k) => ({ ...g, status: 'offer' as const, where, at: k + 1 }))]; return s; };
/** In the quest zone (or another, `to`), as if flown there, by its settlement: its givers are only spoken to there. */
const there = (s: State, to = s.questZone) => { if (zone(s.worldSeed).kind !== to) { s.worldSeed = zoneSeed(s.townSeed, to); s.camps = []; s.loot = []; } return s; };
/** Speak to a giver (in their zone first). */
const talkTo = (s: State, k: number, pick = 0) => { there(s, s.givers[k].where); s.player.pos = { ...giverAt(s, k) }; s.enemies = []; return run(s, 1, { talk: k, pick }); };
const home = (s: State) => { if (zone(s.worldSeed).kind !== 'town') { s.worldSeed = zoneSeed(s.townSeed, 'town'); s.camps = []; s.loot = []; } return s; };
const press = (id: Input['ability']) => (k: number): Partial<Input> => ({ ability: k === 0 ? id : null });

describe('the Hinterlands (the Verdant Fells)', () => {
  it('holds the highland mobs on every map (forest trolls, gryphons, owlbeasts, Silvermane Wolves), and the plains none of them', () => {
    for (let seed = 1; seed <= 6; seed++) {
      const mobs = zone(zoneSeed(seed, 'hinterlands')).camps.flatMap(c => c.enemies);
      for (const t of ['foresttroll', 'gryphon', 'owlbeast', 'silvermane'] as const) expect(mobs.includes(t), `seed ${seed} ${t}`).toBe(true);
      const plains = zone(zoneSeed(seed, 'plains')).camps.flatMap(c => c.enemies);
      for (const t of ['gryphon', 'owlbeast', 'silvermane'] as const) expect(plains.includes(t), `seed ${seed} ${t}`).toBe(false);
    }
  });
  it('has the great crag behind the gryphons\' aerie', () => {
    for (let seed = 1; seed <= 6; seed++) {
      const z = zone(zoneSeed(seed, 'hinterlands')), a = z.marks!.find(m => m.kind === 'aerie')!;
      expect(z.dungeons[0].peak).toEqual({ x: a.x, z: a.z, r: 46 });
    }
  });
});

describe('combat', () => {
  it('left alone, the warrior never moves; he attacks by himself only once an enemy fighting him is in reach, or attacks him', () => {
    const s = arena(['brute', 0, -5]); s.enemies[0].state = 'stunned'; s.enemies[0].t = 99;
    const { events, s: after } = run(s, secs(2));
    expect(after.player.pos).toEqual(O);
    expect(events.some(e => e.type === 'swing')).toBe(false);
    // One comes up to him: auto attack starts.
    const c = sure(arena(['goblin', 0, -4])); c.enemies[0].cd = 99; c.enemies[0].hp = 999;
    const cr = run(c, secs(3));
    expect(cr.s.player.pos).toEqual(O);
    expect(cr.events.some(e => e.type === 'autoOn')).toBe(true); expect(cr.events.some(e => e.type === 'swing')).toBe(true);
    // An archer shoots at him: auto attack is on, at the archer.
    const a = arena(['archer', 0, -8]); a.enemies[0].cd = 0;
    const ar = run(a, secs(3));
    expect(ar.s.player.auto).toBe(true); expect(ar.s.player.target).toBe(1);
  });

  it('Attack starts auto attack on the nearest enemy: a swing on its timer while it is in reach, and none out of reach', () => {
    const s = sure(arena(['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.enemies[0].cd = 99;
    const r = run(s, secs(AUTO.shield.speed * 3 - 0.1), k => ({ strike: k === 0 }));
    expect(r.s.player.auto).toBe(true); expect(r.s.player.target).toBe(1);
    expect(r.events.filter(e => e.type === 'swing')).toHaveLength(3); // at 0, 1.8 and 3.6 s
    expect(r.events.filter(e => e.type === 'hit').map(e => (e as { damage: number }).damage)[0]).toBe(Math.round(AUTO.shield.damage * dealtBy(s.level - 3, s.level)));
    // Out of reach: no swings, though auto attack stays on.
    const e = r.s.enemies[0]; e.pos = { x: O.x, z: O.z - 6 }; e.state = 'stunned'; e.t = 99;
    const away = run(r.s, secs(4));
    expect(away.events.some(x => x.type === 'swing')).toBe(false); expect(away.s.player.auto).toBe(true);
  });

  it('tapping an enemy makes it your target and turns auto attack on at it', () => {
    const s = sure(arena(['goblin', 0, -1.4], ['goblin', 1.1, -1.1])); s.enemies.forEach(e => { e.cd = 99; e.hp = 999; });
    let r = run(s, secs(0.5), k => ({ strike: k === 0 }));
    expect(r.s.player.target).toBe(1);
    r = run(r.s, secs(2), k => ({ target: k === 0 ? 2 : null }));
    expect(r.s.player.target).toBe(2); expect(r.s.player.auto).toBe(true);
    expect(r.events.some(e => e.type === 'hit' && e.id === 2)).toBe(true);
  });

  it('the next and previous target buttons go round the pack you are fighting, left to right on screen, and back to the first', () => {
    // Four goblins round you (screen up is -z): ahead-left, ahead, ahead-right, and one behind; a fifth asleep further off.
    const s = sure(arena(['goblin', -3, -3], ['goblin', 0, -4], ['goblin', 3, -3], ['goblin', 0, 4], ['goblin', 8, 0]));
    s.enemies.forEach(e => { e.cd = 99; e.hp = 9999; e.pos = { ...e.home }; }); s.enemies[4].state = 'idle';
    expect(cycleTargets(s).map(e => e.id)).toEqual([1, 2, 3, 4]); // (left to right ahead, then the one behind: the sleeper isn't in it)
    const press = (st: State, cycle: 1 | -1) => { st.enemies[4].state = 'idle'; return run(st, 1, { cycle }).s; }; // (kept asleep)
    let t = press(s, 1);
    expect(t.player.target).toBe(2); expect(t.player.auto).toBe(true); // (none yet: the nearest)
    const seen: number[] = [];
    for (let k = 0; k < 4; k++) { t = press(t, 1); seen.push(t.player.target!); }
    expect(seen).toEqual([3, 4, 1, 2]); // (each once, then round again)
    t = press(t, -1); expect(t.player.target).toBe(1);
    t = press(t, -1); expect(t.player.target).toBe(4);
    // Nobody fighting you: the sleeping ones near enough are in it.
    const calm = sure(arena(['goblin', -3, -3], ['goblin', 3, -3], ['goblin', 30, 0]));
    calm.enemies.forEach(e => { e.state = 'idle'; e.cd = 99; });
    expect(cycleTargets(calm).map(e => e.id)).toEqual([1, 2]);
  });

  it('with the target dead, auto attack turns on the next enemy fighting you, or stops', () => {
    const s = sure(arena(['goblin', 0, -1.4], ['goblin', 1.2, -1.2])); s.enemies.forEach(e => { e.cd = 99; }); s.enemies[0].hp = 1; s.enemies[1].hp = 9999;
    const r = run(s, secs(1), k => ({ strike: k === 0 }));
    expect(r.s.enemies[0].hp).toBeLessThanOrEqual(0); expect(r.s.player.target).toBe(2); expect(r.s.player.auto).toBe(true);
    const lone = sure(arena(['goblin', 0, -1.4])); lone.enemies[0].hp = 1;
    expect(run(lone, secs(1), k => ({ strike: k === 0 })).s.player.auto).toBe(false);
  });

  it('a hit interrupts a goblin\'s wind-up, but not a brute\'s', () => {
    let s = sure(arena(['goblin', 0, -1.4])); s.enemies[0].state = 'windup'; s.enemies[0].t = 0.6; s.enemies[0].hp = 999;
    s = run(s, secs(SWING.windup + 0.02), k => ({ strike: k === 0 })).s;
    expect(s.enemies[0].state).toBe('hurt');
    s = sure(arena(['brute', 0, -1.6])); s.enemies[0].state = 'windup'; s.enemies[0].t = 0.6; s.enemies[0].hp = 999;
    s = run(s, secs(SWING.windup + 0.02), k => ({ strike: k === 0 })).s;
    expect(s.enemies[0].state).toBe('windup');
  });

  it('only three enemies attack at once; the rest wait their turn', () => {
    const s = arena(['goblin', 0, -3], ['goblin', 1, -3], ['goblin', -1, -3], ['goblin', 2, -3], ['goblin', -2, -3]);
    expect(run(s, 30).s.enemies.filter(e => e.token)).toHaveLength(3);
  });
});

describe('the hit table', () => {
  it('as Classic WoW\'s: you miss and enemies dodge, more the higher their level above yours; armed ones parry too; well below you, rarely', () => {
    const e = (type: EnemyType, level: number) => ({ type, level } as Enemy), me = (level: number, cls: ClassId = 'knight') => ({ level, cls, fx: {} });
    expect(mobAvoid(e('wolf', 5), me(5))).toEqual({ miss: 0.05, dodge: 0.05, parry: 0 });
    expect(mobAvoid(e('goblin', 5), me(5)).parry).toBeCloseTo(0.05);
    const up3 = mobAvoid(e('goblin', 8), me(5)); expect(up3.miss).toBeCloseTo(0.08); expect(up3.dodge).toBeCloseTo(0.065); expect(up3.parry).toBeCloseTo(0.14); // (a level-63 boss to a 60)
    expect(mobAvoid(e('goblin', 9), me(5)).miss).toBeCloseTo(0.1);
    expect(mobAvoid(e('wolf', 1), me(5)).dodge).toBeCloseTo(DEFENCE.mobMin); // (even well below you, now and then)
    // Spells: resisted 4%, 5%, 6%, then 17%, 28%; never dodged or parried. Arrows can be dodged, not parried.
    expect([0, 1, 2, 3, 4].map(g => +mobAvoid(e('goblin', 5 + g), me(5, 'mage')).miss.toFixed(3))).toEqual([0.04, 0.05, 0.06, 0.17, 0.28]);
    expect(mobAvoid(e('goblin', 8), me(5, 'mage')).dodge).toBe(0);
    expect(mobAvoid(e('goblin', 8), me(5, 'archer')).parry).toBe(0);
    // Glancing blows: 10% even (about 95% of the hit), 40% three above (about 65%); crushing blows from three above.
    const g0 = glancing(0), g3 = glancing(3);
    expect(g0.chance).toBeCloseTo(0.1); expect((g0.lo + g0.hi) / 2).toBeCloseTo(0.95);
    expect(g3.chance).toBeCloseTo(0.4); expect((g3.lo + g3.hi) / 2).toBeCloseTo(0.65);
    expect(glancing(-1).chance).toBeCloseTo(0);
    expect(crushing(2)).toBe(0); expect(crushing(3)).toBeCloseTo(0.15); expect(crushing(4)).toBeCloseTo(0.25);
    // Over many swings at a same-level goblin (armed): dodges and parries both turn up; a wolf only dodges.
    const tally = (type: EnemyType) => {
      const s = arena([type, 0, -1.4]); s.fx = { dodge: -1, parry: -1, block: -1 }; s.enemies[0].hp = 99999; s.enemies[0].maxHp = 99999; s.enemies[0].cd = 99;
      const r = run(s, secs(160), k => ({ strike: k === 0 }));
      return { dodge: r.events.filter(x => x.type === 'miss' && x.how === 'dodge').length, parry: r.events.filter(x => x.type === 'miss' && x.how === 'parry').length, swings: r.events.filter(x => x.type === 'swing').length };
    };
    const g = tally('goblin'), w = tally('wolf');
    expect(g.dodge).toBeGreaterThan(0); expect(g.parry).toBeGreaterThan(0); expect(w.parry).toBe(0);
    expect(g.dodge / g.swings).toBeLessThan(0.15);
  });

  it('you dodge (more with Agility), parry (by style) and block (with a shield, stopping most of the hit)', () => {
    const s = arena(); expect(mods(s).dodge).toBeCloseTo(DEFENCE.dodge); expect(mods(s).parry).toBeCloseTo(DEFENCE.parry.shield); expect(mods(s).blockChance).toBeGreaterThan(0);
    // One blow, over many seeds; each chance pushed to its cap (30% for dodge and parry, 50% for block).
    const hit = (fx: object, seed: number) => { const t = arena(['goblin', 0, -1.3]); t.seed = Math.imul(seed, 0x9e3779b9); t.fx = { dodge: -1, parry: -1, block: -1, ...fx }; const e = t.enemies[0]; e.state = 'windup'; e.t = 0.05; return run(t, 10); };
    const seeds = Array.from({ length: 80 }, (_, k) => k + 1);
    const share = (fx: object, type: GameEvent['type']) => seeds.map(k => hit(fx, k)).filter(r => r.events.some(e => e.type === type));
    const d = share({ dodge: 2 }, 'dodge'); expect(d.length / 80).toBeGreaterThan(0.15); expect(d.length / 80).toBeLessThan(0.45); expect(d.every(r => r.s.player.hp === 100)).toBe(true);
    const p = share({ parry: 2 }, 'parry'); expect(p.length / 80).toBeGreaterThan(0.15); expect(p.every(r => r.s.player.hp === 100)).toBe(true);
    const b = share({ block: 2 }, 'blocked'); expect(b.length / 80).toBeGreaterThan(0.3); expect(b.length / 80).toBeLessThan(0.7);
    const gob = ENEMIES.goblin.damage * mobScale(1).damage; // (a level-1 goblin: Run I's gentler)
    expect(100 - b[0].s.player.hp).toBe(Math.round(gob * defencePct(b[0].s) * (1 - DEFENCE.blockReduce)));
    const full = hit({}, 1); expect(100 - full.s.player.hp).toBe(Math.round(gob * defencePct(full.s)));
    // Only a shield blocks.
    const two = arena(); two.kit = kitOf({ two: { id: 1, kind: 'two', name: 'x', level: 1, weapon: 'axe', damage: 10, suffixes: [], stats: {} } }); two.level = 12; setStyle(two, 'two');
    expect(mods(two).blockChance).toBe(0); expect(mods(two).parry).toBeLessThan(mods(arena()).parry); // (the shield parries most: two-handed is the riskier style)
  });
});
const defencePct = (s: State) => 1 - mods(s).armour / (mods(s).armour + DEFENCE.armourK);

describe('abilities', () => {
  it('learned by level, as WoW orders them: Charge 1, Heroic Strike 2, Rend 4, Thunder Clap 6, Overpower 12, Sunder Armour 14, Cleave 22, Pummel 26, Execute 34; the horse at 40', () => {
    expect(Object.fromEntries([...ABILITY_IDS, 'sunder' as const].map(k => [k, ABILITIES[k].level]))).toEqual({ heroic: 2, charge: 1, cleave: 22, rend: 4, sunder: 14, overpower: 12, thunderclap: 6, execute: 34, pummel: 26 });
    const s = at(ABILITIES.heroic.level - 1, ['goblin', 0, -1.4]); s.player.rage = 100;
    expect(run(s, 5, press('heroic')).events.some(e => e.type === 'ability')).toBe(false);
    expect(run(at(ABILITIES.heroic.level, ['goblin', 0, -1.4]), 1, k => ({ ability: k === 0 ? 'heroic' : null })).events.some(e => e.type === 'noRage')).toBe(true); // (no rage)
    const h = at(ABILITIES.heroic.level, ['goblin', 0, -1.4]); h.player.rage = 100;
    const r = run(h, 1, press('heroic'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'heroic')).toBe(true); expect(r.s.player.gcd).toBeGreaterThan(0); // (straight away, on the global cooldown)
    expect(mods(at(19)).riding).toBe(false); expect(mods(at(MOUNT_LEVEL)).riding).toBe(true);
    // Training (Steve, 2026-12-17): an ability past level 1 only once trained; riding only once bought.
    const u = at(ABILITIES.thunderclap.level); u.trained = [];
    expect(mods(u).knows('heroic')).toBe(ABILITIES.heroic.level <= 1);
    expect(mods(u).knows('thunderclap')).toBe(false);
    u.trained = ['thunderclap']; expect(mods(u).knows('thunderclap')).toBe(true);
    const nr = at(MOUNT_LEVEL); nr.rides = false; expect(mods(nr).riding).toBe(false);
    nr.rides = true; expect(mods(nr).riding).toBe(true);
    expect(newGame(1, 7, { level: 12, xp: 0, trained: ['thunderclap'], rides: false }).trained).toEqual(['thunderclap']);
  });

  it('ranks (Steve 2026-12-18): a new one every RANK.every levels; the rank carries the growth (each hits as halfway to the next), so one untrained falls behind', () => {
    expect(rankLevels('heroic')).toEqual([2, 8, 16, 24, 32, 40, 48, 56]); // (WoW's own; Rend's at 4 as WoW's, 12, 20 …, so something every two levels: Steve 2026-12-19)
    expect(rankLevels('rend')).toEqual([4, 12, 20, 28, 36, 44, 52, 60]); expect(rankLevels('sinister')).toEqual(rankLevels('heroic')); expect(rankLevels('ignite')).toEqual(rankLevels('rend'));
    // Every skill and rank to train comes at an even level (Steve 2026-12-18), those learnt at level 1 too.
    expect(rankLevels('charge')).toEqual([1, 10, 18, 26, 34, 42, 50, 58]);
    for (const id of Object.keys(ABILITIES) as AbilityId[]) for (const l of rankLevels(id)) if (l > 1) expect(l % 2, `${id} at ${l}`).toBe(0);
    for (const l of [...Object.values(STYLE_LEVEL), ...DEMON_IDS.map(demonLevel), MOUNT_LEVEL]) if (l > 1) expect(l % 2).toBe(0);
    expect(rankLevels('trap')).toEqual([ABILITIES.trap.level]); expect(rankLevels('psychicscream')).toHaveLength(1); expect(rankLevels('sunder')).toHaveLength(1);
    expect(ranksAt('heroic', 30)).toBe(4); expect(ranksAt('execute', ABILITIES.execute.level - 1)).toBe(0);
    // Every class has something new to train every two levels from 2 to 60 (Steve 2026-12-19), its moves in WoW's order.
    for (const [c, ids] of Object.entries(CLASS_ABILITIES)) {
      const at = new Set((ids as readonly AbilityId[]).flatMap(id => rankLevels(id)));
      for (let l = 2; l <= 60; l += 2) expect(at.has(l), `${c} ${l}`).toBe(true);
    }
    const s = at(30); s.ranks = {}; s.trained = [...CLASS_ABILITIES.knight];
    expect(mods(s).rank('heroic')).toBeLessThan(0.6); // (rank 1 of 4 open: hits as at level 6)
    expect(mods(s).rank('heroic')).toBeCloseTo(Math.pow(RUN.hp, (pace(6) - pace(30)) / 6));
    s.ranks = { heroic: 4 }; expect(mods(s).rank('heroic')).toBeCloseTo(Math.pow(RUN.hp, (pace(28) - pace(30)) / 6)); // (the newest rank: as at level 28)
    s.ranks = { heroic: 3 }; expect(mods(s).rank('heroic')).toBeCloseTo(Math.pow(RUN.hp, (pace(20) - pace(30)) / 6));
    // A new rank is a clear step up: about a third more.
    expect(Math.pow(RUN.hp, (pace(32) - pace(24)) / 6)).toBeGreaterThan(1.25);
    // The trainer shows it as gear comparisons do (Steve 2026-12-18): what a rank adds to the one before, at any level.
    expect(rankGain('heroic', 4)).toBeCloseTo(mods({ ...s, ranks: { heroic: 4 } }).rank('heroic') / mods({ ...s, ranks: { heroic: 3 } }).rank('heroic') - 1);
    expect(rankGain('heroic', 4)).toBeGreaterThan(0.25); expect(rankGain('heroic', 1)).toBe(0); expect(rankGain('trap', 2)).toBe(0);
    // And in numbers, with your gear as it stands (Steve 2026-12-18): every ranked move deals some, each rank more.
    for (const id of CLASS_ABILITIES.knight) if (rankLevels(id).length > 1) expect(abilityFigure(s, id, 2)!.amount, id).toBeGreaterThan(abilityFigure(s, id, 1)!.amount);
    // Ranks lengthen Charge's stun and Thunder Clap's slow, and Charge gives more rage (Steve 2026-12-18, as WoW's).
    expect(mods({ ...s, ranks: { charge: 3 } }).chargeStun).toBeCloseTo(CHARGE.stun + 2 * RANK.extra.stun);
    expect(mods({ ...s, ranks: { thunderclap: 2 } }).clapSlow).toBe(ABILITIES.thunderclap.slow + RANK.extra.slow);
    expect(mods({ ...s, ranks: { charge: 2 } }).chargeGain).toBe(-ABILITIES.charge.rage + RANK.extra.gain); expect(mods({ ...s, ranks: undefined }).chargeStun).toBe(CHARGE.stun);
    // A rank's figure is its own, as WoW's tooltips: the same at any level (Steve 2026-12-18: "just show what WoW shows").
    expect(abilityFigure(at(50), 'heroic', 3)).toEqual(abilityFigure(s, 'heroic', 3));
    expect(abilityFigure(s, 'rend', 1)!.over).toBe(ABILITIES.rend.ticks * ABILITIES.rend.every); expect(abilityFigure(s, 'trap')).toBeNull();
    s.ranks = undefined; expect(mods(s).rank('heroic')).toBe(1); // (none given: as before ranks)
    // A twin class's move answers for its own ranks: the Rogue's Sinister Strike for Heroic Strike.
    const r = at(30); r.cls = 'rogue'; r.ranks = { sinister: 4 }; expect(mods(r).rank('heroic')).toBeCloseTo(Math.pow(RUN.hp, (pace(28) - pace(30)) / 6)); r.ranks = {}; expect(mods(r).rank('heroic')).toBeLessThan(1);
    // Heroic Strike's extra lands held back while untrained.
    const hit = (ranks: State['ranks']) => { const h = sure(at(30, ['brute', 0, -1.6])); h.ranks = ranks; h.enemies[0].hp = 99999; h.enemies[0].cd = 99; h.player.rage = 100;
      const ev = run(h, secs(0.5), k => ({ strike: k === 0, ability: k === 0 ? 'heroic' : null })).events.find(e => e.type === 'hit' && e.kind === 'heroic'); return ev && ev.type === 'hit' ? ev.damage : 0; };
    expect(hit({ heroic: 1 })).toBeLessThan(hit({ heroic: 4 }));
  });

  it('Heroic Strike: a blow of its own at once (more damage), paid when used, on the global cooldown; it gives no rage', () => {
    const s = sure(at(4, ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.enemies[0].cd = 99; s.player.rage = 50;
    const r = run(s, secs(0.5), k => ({ strike: k === 0, ability: k === 0 ? 'heroic' : null }));
    const hit = r.events.find(e => e.type === 'hit') as { damage: number; kind: string };
    expect(hit.kind).toBe('heroic');
    expect(hit.damage).toBe(Math.round((AUTO.shield.damage + 43 * ABILITIES.heroic.bonus) * dealtBy(s.level - 3, s.level) * mods(s).out));
    expect(r.s.player.rage).toBeCloseTo(50 - ABILITIES.heroic.rage);
    // Out of reach, nothing (and nothing paid).
    const far = sure(at(4, ['brute', 0, -9])); far.player.rage = 50;
    const f = run(far, 5, k => ({ ability: k === 0 ? 'heroic' : null }));
    expect(f.s.player.rage).toBe(50); expect(f.events.some(e => e.type === 'noRage')).toBe(true);
    // A plain swing gives rage.
    const p = sure(at(4, ['brute', 0, -1.6])); p.enemies[0].hp = 9999; p.enemies[0].cd = 99;
    expect(run(p, secs(0.5), k => ({ strike: k === 0 })).s.player.rage).toBeCloseTo(RAGE.swing * AUTO.shield.speed);
  });

  it('Cleave: the next main-hand swing hits two (more with Improved Cleave)', () => {
    const make = (cleave = 0) => { const s = sure(at(ABILITIES.cleave.level, ['goblin', 0, -1.3], ['goblin', 1, -1], ['goblin', -1, -1])); s.enemies.forEach(e => { e.hp = 999; e.cd = 99; }); s.player.rage = 50; if (cleave) s.fx = { ...s.fx, ...talentFx({ cleave }) }; return s; };
    const hits = (s: State) => run(s, secs(0.5), k => ({ strike: k === 0, ability: k === 0 ? 'cleave' : null })).events.filter(e => e.type === 'hit' && e.kind === 'cleave').length;
    expect(hits(make())).toBe(2); expect(hits(make(1))).toBe(3);
  });

  it('the global cooldown: an instant ability starts it, and no other goes until it is over', () => {
    const s = sure(at(lv(18), ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.enemies[0].cd = 99; s.player.rage = 100; s.player.overpowerT = 1;
    let r = run(s, 2, press('rend'));
    expect(r.s.player.gcd).toBeGreaterThan(GCD - 0.1);
    r = run(r.s, 2, press('overpower'));
    expect(r.events.some(e => e.type === 'overpower')).toBe(false);
    r = run(r.s, secs(GCD));
    expect(run(r.s, 2, press('overpower')).events.some(e => e.type === 'overpower')).toBe(true);
  });

  it('Rend: a bleed, three ticks three seconds apart', () => {
    const s = sure(at(lv(8), ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.enemies[0].maxHp = 9999; s.enemies[0].cd = 99; s.player.rage = 50;
    const first = run(s, 2, press('rend'));
    expect(first.s.player.rage).toBeCloseTo(50 - ABILITIES.rend.rage);
    const r = run(first.s, secs(7));
    expect([...first.events, ...r.events].filter(e => e.type === 'hit' && e.kind === 'bleed')).toHaveLength(ABILITIES.rend.ticks);
  });

  it('Sunder Armour (a passive): Heroic Strike makes its target take more from everything for a while', () => {
    const s = sure(at(ABILITIES.sunder.level, ['brute', 0, -1.6])); s.enemies[0].hp = 99999; s.enemies[0].maxHp = 99999; s.enemies[0].cd = 99; s.player.rage = 50;
    const r = run(s, secs(2.5), press('heroic'));
    expect(r.events.some(e => e.type === 'sunder')).toBe(true);
    expect(r.s.enemies[0].sunderT).toBeGreaterThan(ABILITIES.sunder.time - 3);
    const before = sure(at(ABILITIES.sunder.level - 1, ['brute', 0, -1.6])); before.enemies[0].hp = 99999; before.enemies[0].cd = 99; before.player.rage = 50;
    expect(run(before, secs(2.5), press('heroic')).events.some(e => e.type === 'sunder')).toBe(false);
    // A swing on it hits harder by the bonus.
    const hitOn = (sundered: boolean) => { const t = sure(at(1, ['brute', 0, -1.6])); t.enemies[0].hp = 99999; t.enemies[0].cd = 99; t.enemies[0].sunderT = sundered ? 10 : 0; return (run(t, secs(0.4), k => ({ strike: k === 0 })).events.find(e => e.type === 'hit') as { damage: number }).damage; };
    expect(hitOn(true)).toBe(Math.round(hitOn(false) * (1 + ABILITIES.sunder.bonus)));
    expect(run(r.s, secs(ABILITIES.sunder.time)).s.enemies[0].sunderT).toBe(0);
  });

  it('Thunder Clap: damage to everything near you and slowed attacks; a short cooldown', () => {
    const s = sure(at(ABILITIES.thunderclap.level, ['goblin', 0, -2], ['brute', 3, 1], ['goblin', 0, 8])); s.enemies.forEach(e => { e.hp = 999; e.cd = 99; }); s.player.rage = 60;
    const r = run(s, secs(THUNDERCLAP.windup + 0.1), press('thunderclap'));
    expect(r.events.filter(e => e.type === 'hit' && e.kind === 'clap')).toHaveLength(2);
    expect(r.s.enemies[0].slow).toBeGreaterThan(5); expect(r.s.enemies[2].slow).toBe(0);
    expect(r.s.player.rage).toBeCloseTo(60 - ABILITIES.thunderclap.rage);
    expect(r.s.player.clapCd).toBeGreaterThan(0);
  });

  it('Overpower: ready once your target dodges or parries, can\'t be dodged, keeps until used', () => {
    const s = sure(at(ABILITIES.overpower.level, ['minion', 0, -1.5])); s.enemies[0].hp = 999; s.enemies[0].cd = 99; s.player.rage = 50;
    expect(run(s, 3, press('overpower')).events.some(e => e.type === 'overpower')).toBe(false);
    s.player.overpowerT = 1;
    const r = run(s, secs(0.5), press('overpower'));
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'overpower')).toBe(true);
    expect(r.s.player.overpowerT).toBe(0);
    // A dodge readies it (once you know it), and it waits.
    const d = arena(['wolf', 0, -1.4]); d.level = lv(14); d.enemies[0].level = lv(30); d.enemies[0].hp = 99999; d.enemies[0].cd = 99;
    const dr = run(d, secs(30), k => ({ strike: k === 0 }));
    expect(dr.events.some(e => e.type === 'overpowerReady')).toBe(true);
    expect(dr.s.player.overpowerT).toBe(1);
    // Out of the fight (nothing left fighting you), it goes.
    dr.s.enemies = [];
    expect(run(dr.s, 2, () => ({})).s.player.overpowerT).toBe(0);
  });

  it('Execute: only on a target under 20% health, for a heavy blow', () => {
    const s = sure(at(ABILITIES.execute.level, ['brute', 0, -1.6])); s.enemies[0].hp = 999; s.enemies[0].maxHp = 999; s.enemies[0].cd = 99; s.player.rage = 50;
    expect(run(s, 3, press('execute')).events.some(e => e.type === 'hit')).toBe(false);
    s.enemies[0].hp = 150;
    const r = run(s, secs(0.5), press('execute'));
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'execute')).toBe(true);
  });

  it('Charge rushes an enemy (however close), stuns everyone near the impact, gives rage and goes on cooldown', () => {
    const s = sure(at(4, ['minion', 0, -6], ['minion', 1, -6.6], ['minion', 4, 6])); s.enemies.forEach(e => { e.hp = 999; e.cd = 99; });
    const { s: after, events } = run(s, secs(0.6), press('charge'));
    expect(events.filter(x => x.type === 'hit' && x.kind === 'charge')).toHaveLength(2);
    expect(after.enemies.filter(e => e.state === 'stunned')).toHaveLength(2);
    expect(after.player.pos.z).toBeLessThan(O.z - 4.5);
    expect(after.player.rage).toBeGreaterThanOrEqual(ABILITIES.heroic.rage); // (costs none, gives enough for a Heroic Strike)
    expect(after.player.chargeCd).toBeGreaterThan(CHARGE.cooldown - 1);
    expect(after.player.auto).toBe(true);
    const near = at(4, ['minion', 0, -1.5]);
    expect(run(near, 3, press('charge')).events.some(x => x.type === 'charge')).toBe(true);
  });
});

describe('the world', () => {
  const near = (s: State, id: number, d: number) => { const c = zone(s.worldSeed).camps.find(x => x.id === id)!; s.player.pos = { x: c.x, z: c.z + d }; return c; };
  const sleep = (s: State) => { for (const c of s.camps) { c.status = 'cleared'; c.timer = 999; } return s; };

  it('starts in your town, a zone of its own, by its flight master; one hand-built city, the same whatever the seed', () => {
    const s = newGame(3, zoneSeed(3, 'town'));
    expect(zone(s.worldSeed).kind).toBe('town'); expect(s.townSeed).toBe(3);
    expect(s.player.pos).toEqual(zone(s.worldSeed).start);
    expect(s.enemies).toHaveLength(0); expect(s.camps).toHaveLength(0);
    const names = new Set<string>(), colours = new Set<string>();
    for (let seed = 1; seed < 4; seed++) {
      const ws = zoneSeed(seed * 31, 'town'), z = zone(ws), t = z.town!;
      expect(z.kind).toBe('town'); expect(z.camps).toHaveLength(0);
      names.add(t.name); colours.add(t.colour);
      expect([t.wide, t.deep]).toEqual([96, 64]); // (grown with its buildings, 2026-12-17)
      // Inside the walls, on open ground, the flight master beside you, buildings in sight (within 14 m).
      expect(inTown(t, z.start, -4)).toBe(true);
      for (const g of t.gates) expect(t.pieces.some(p => (g.side === 'n' ? p.kind === 'lm_city_gate' : p.kind === 't_gate_shut') && Math.hypot(p.x - g.at.x, p.z - g.at.z) < 0.5) || g.side === 's').toBe(true); // (a shut gate on each side but the grand north one)
      const v = { ...z.start }; collide(ws, v, PLAYER.radius); expect(Math.hypot(v.x - z.start.x, v.z - z.start.z)).toBeLessThan(0.3);
      expect(z.flight).toBe(t.flight); expect(inTown(t, z.flight.at, -1)).toBe(true);
      expect(Math.hypot(z.flight.at.x - z.start.x, z.flight.at.z - z.start.z)).toBeLessThan(4);
      // (His gryphon beside him, perched in its bed of hay: Steve, 2026-12-17.)
      const ro = t.flight.roost!; expect(Math.hypot(ro.at.x - t.flight.at.x, ro.at.z - t.flight.at.z)).toBeLessThan(3.5);
      expect(t.pieces.some(p => p.kind === 'lm_hay_roost' && p.x === ro.at.x && p.z === ro.at.z && p.r > 0)).toBe(true);
      expect(t.pieces.filter(p => /^t_(home|tavern|blacksmith|church|market|well|windmill|lumbermill)/.test(p.kind) && Math.hypot(p.x - z.start.x, p.z - z.start.z) < 14).length).toBeGreaterThanOrEqual(2);
      expect(t.pieces.filter(p => /^t_(home|tavern|blacksmith|church|market|well|windmill|lumbermill)/.test(p.kind)).length).toBeGreaterThanOrEqual(18);
      expect(t.pieces.filter(p => p.kind.startsWith('t_tavern'))).toHaveLength(1);
    }
    expect([...names]).toEqual([CITY_NAME]); expect([...colours]).toEqual(['blue']); // (one city, Steve 2026-12-16)
    // The same seed, the same town.
    expect(JSON.stringify(zone(zoneSeed(77, 'town')).town!.pieces.slice(0, 40))).toBe(JSON.stringify(zone(zoneSeed(77, 'town')).town!.pieces.slice(0, 40)));
  });

  it('names every zone after its WoW namesake, the same every visit, and its settlement after that zone\'s town', () => {
    for (const seed of [3, 41]) for (const k of ZONES) {
      const z = zone(zoneSeed(seed * 37, k));
      expect(z.name).toBe(BIOME_LABEL[k]);
      expect(z.town!.name).toBe(SETTLEMENT_NAME[k]);
      if (k === 'forest') expect(z.woods.every(w => w.name === BIOME_LABEL.forest)).toBe(true);
      else expect(z.dungeons[0].name).toBe(z.name);
    }
    expect(new Set(ZONES.map(k => BIOME_LABEL[k])).size).toBe(ZONES.length);
  }, 30000);

  it('arriving in the forest names its settlement, with the zone under it, and walking out of the gate the zone', () => {
    const z = zone(7), s = newGame(1, 7); s.enemies = []; s.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
    const r = run(s, 2), e = r.events.find(x => x.type === 'cave');
    expect(e).toMatchObject({ name: 'Starplume Hold', label: 'The Highbough Wilds' });
    r.s.player.pos = { ...z.town!.start };
    const g = z.town!.gates[0], out = run(r.s, secs(4), { move: SIDE_OUT[g.side] }).events.find(x => x.type === 'cave');
    if (out?.type !== 'cave') throw new Error('no name on the way out');
    expect(out.name).toBe('The Highbough Wilds'); expect(out.label).toBe('');
  });

  it('every wild zone has a small settlement where you land (walled where its WoW town is): the flight master inside, its gates open (you can walk out) toward its passes, three quest givers', () => {
    for (const k of ZONES) for (const seed of [11, 12]) {
      const z = zone(zoneSeed(seed, k)), t = z.town!;
      expect(t, k).toBeTruthy(); expect([t.wide, t.deep]).toEqual([48, 32]);
      expect(t.givers).toHaveLength(3); expect(t.folk.filter(f => f.giver !== undefined)).toHaveLength(3);
      for (const g of t.givers) expect(inTown(t, g, -1), `${k} ${seed}`).toBe(true);
      expect(inTown(t, z.flight.at, -1)).toBe(true); expect(inTown(t, z.start, -1)).toBe(true);
      expect(t.flight.roost && t.pieces.some(p => p.kind === 'lm_hay_roost')).toBe(true); // (the flight master's gryphon)
      expect(t.pieces.filter(p => /^t_(home|tavern|blacksmith|church|lumbermill|windmill)_/.test(p.kind)).length, `${k} ${seed}`).toBeGreaterThanOrEqual(4);
      if (WALLED[k]) expect(t.pieces.some(p => p.kind.startsWith('t_wall')), k).toBe(true); else expect(t.pieces.some(p => p.kind.startsWith('t_wall') || p.kind.startsWith('t_tower')), k).toBe(false);
      // (A gate for each pass, where the way to it leaves the settlement (Steve 2026-12-19): its road runs from the pass
      // to one of the gates.)
      const road = z.dungeons[0].road!;
      for (const e of z.exits ?? []) {
        const k0 = `${Math.floor(e.land.x / 4)},${Math.floor(e.land.z / 4)}`, seen = new Set([k0]), todo = [k0];
        while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) { const n = `${x + dx},${y + dy}`; if (road.has(n) && !seen.has(n)) { seen.add(n); todo.push(n); } } }
        expect(t.gates.some(g => [...seen].some(c => { const [x, y] = c.split(',').map(Number); return Math.hypot((x + 0.5) * 4 - g.at.x, (y + 0.5) * 4 - g.at.z) < 8; })), `${k} -> ${e.to}`).toBe(true);
      }
      const s = newGame(1, zoneSeed(seed, k)); s.enemies = []; s.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
      s.player.pos = { ...t.start };
      expect(inTown(t, run(s, secs(4), { move: SIDE_OUT[t.gates[0].side] }).s.player.pos), `${k} ${seed}`).toBe(false);
      // (No camp inside or right outside its walls.)
      for (const c of z.camps) expect(inTown(t, c, 6), `${k} ${seed}`).toBe(false);
    }
  });

  it('your city has barracks, an archery range (drawn bigger) and a Wizard\'s Sanctum, watchtowers along its walls, its gates shut', () => {
    for (const seed of [5, 6, 7, 8, 9]) {
      const t = zone(zoneSeed(seed, 'town')).town!;
      for (const k of ['barracks', 'archery']) { const b = t.pieces.find(p => p.kind.startsWith(`t_${k}_`)); expect(b, `${seed} ${k}`).toBeTruthy(); expect(b!.scale).toBeGreaterThan(4); }
      expect(t.pieces.filter(p => p.kind.startsWith('t_watch_')).length).toBeGreaterThanOrEqual(4);
      // A path from each building's door to a street.
      const houses = t.pieces.filter(p => /^t_(home|tavern|blacksmith|church|windmill|lumbermill|barracks|archery|sanctum|hall|lodge)(_|$)/.test(p.kind));
      // The Wizard's Sanctum (the Mage's trainer) and the Shadowed Hall (the Warlock's), each clear of every other building.
      for (const k of ['t_sanctum_', 't_hall_', 't_grove_']) {
        const sanc = t.pieces.filter(p => p.kind.startsWith(k));
        expect(sanc, `${seed} ${k}`).toHaveLength(1);
        for (const h of houses) if (h !== sanc[0]) expect(Math.hypot(h.x - sanc[0].x, h.z - sanc[0].z), `${seed} ${h.kind}`).toBeGreaterThan(sanc[0].r + h.r);
      }
      // The Shadowed Hall small and tucked into a north corner; no Shaman's tent (the Horde's, out for now); nothing built
      // in front of the barracks' door.
      const hall = t.pieces.find(p => p.kind.startsWith('t_hall_'))!;
      expect(hall.scale).toBeLessThan(1); expect(hall.z - (t.z - t.deep / 2), `${seed}`).toBeLessThan(8);
      expect(Math.min(Math.abs(hall.x - (t.x - t.wide / 2)), Math.abs(hall.x - (t.x + t.wide / 2))), `${seed}`).toBeLessThan(14);
      expect(t.pieces.some(p => p.kind.startsWith('t_lodge_'))).toBe(false);
      const bar = t.pieces.find(p => p.kind.startsWith('t_barracks_'))!, door = { x: bar.x + Math.sin(bar.rot) * (bar.r / 0.85 + 2), z: bar.z + Math.cos(bar.rot) * (bar.r / 0.85 + 2) };
      for (const h of t.pieces.filter(p => p.r > 0.6 && p !== bar && !p.kind.startsWith('_'))) expect(Math.hypot(h.x - door.x, h.z - door.z), `${seed} ${h.kind}`).toBeGreaterThan(h.r + 1);
      expect(t.lanes).toHaveLength(houses.length);
      for (const [door, to] of t.lanes) expect(t.streets.some(([a, b]) => Math.abs(Math.hypot(b.x - a.x, b.z - a.z) - Math.hypot(to.x - a.x, to.z - a.z) - Math.hypot(b.x - to.x, b.z - to.z)) < 1e-6)).toBe(true), expect(Math.hypot(door.x - to.x, door.z - to.z)).toBeLessThan(40);
      expect(t.gates.map(g => g.side)).toEqual(['n']); // (the grand north gate open on to the Goldmeadows)
      // (The old south, east and west gates walled up, Steve 2026-12-18: no gates, banners, guards or streets by those walls.)
      const byWall = (p: { x: number; z: number }, d: number) => t.z + t.deep / 2 - p.z < d || Math.abs(p.x - t.x) > t.wide / 2 - d;
      expect(t.pieces.filter(p => (p.kind.startsWith('t_flag_') && byWall(p, 4)) || p.kind.startsWith('t_gate')), `${seed}`).toHaveLength(0);
      expect(t.folk.filter(f => f.kind === 'folk_guard_human' && f.giver === undefined)).toHaveLength(0);
      expect(t.streets.some(([a, b]) => byWall(a, 4) || byWall(b, 4)), `${seed}`).toBe(false);
      // (One quest giver, the gate warden just inside the grand north gate; the rest are out in the settlements.)
      const north = t.gates.find(g => g.side === 'n')!;
      expect(t.givers).toHaveLength(1); expect(t.givers[0].z - north.at.z).toBeGreaterThan(3); expect(Math.hypot(t.givers[0].x - north.at.x, t.givers[0].z - north.at.z)).toBeLessThan(10);
      expect(t.folk.filter(f => f.giver !== undefined).map(f => f.kind)).toEqual(['folk_guard_human']);
      // Its zone is just the walls and the forest round them (on the maps; no scenery past what you'd see).
      const z = zone(zoneSeed(seed, 'town'));
      expect(z.bounds!.x1 - z.bounds!.x0).toBeLessThan(140); expect(inTown(t, { x: (z.bounds!.x0 + z.bounds!.x1) / 2, z: (z.bounds!.z0 + z.bounds!.z1) / 2 })).toBe(true);
      expect(cellProps(zoneSeed(seed, 'town'), Math.floor((z.bounds!.x1 + 60) / 4), Math.floor(t.z / 4))).toHaveLength(0);
    }
  });

  it('from level 20, running 3 s mounts the horse (60% faster); attacking or being hurt puts you back on foot', () => {
    const open = (riding = 1) => { const s = newGame(1, 7); s.level = riding ? MOUNT_LEVEL : MOUNT_LEVEL - 1; s.enemies = []; s.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; }); s.player.pos = { x: 0, z: 0 }; return s; };
    const away = { move: { x: 1, z: 0 } };
    // Not without it.
    expect(run(open(0), secs(5), away).s.player.mounted).toBe(false);
    let r = run(open(), secs(2.9), away);
    expect(r.s.player.mounted).toBe(false);
    r = run(r.s, secs(0.2), away);
    expect(r.s.player.mounted).toBe(true);
    expect(r.events.filter(e => e.type === 'mount' && e.on)).toHaveLength(1);
    r = run(r.s, secs(1), away);
    expect(Math.hypot(r.s.player.vel.x, r.s.player.vel.z)).toBeCloseTo(PLAYER.speed * mods(r.s).move * (1 + MOUNT.speed), 1);
    // Standing still, you stay up; a Strike puts you down.
    r = run(r.s, secs(0.5));
    expect(r.s.player.mounted).toBe(true);
    r = run(r.s, 2, { strike: true });
    expect(r.s.player.mounted).toBe(false);
    expect(r.events.some(e => e.type === 'mount' && !e.on)).toBe(true);
    // Stopping resets the count.
    r = run(open(), secs(2), away); r = run(r.s, secs(0.3)); r = run(r.s, secs(2), away);
    expect(r.s.player.mounted).toBe(false);
  });

  it('the town\'s gates are shut: walking any way, you stay inside its walls', () => {
    for (const ts of [7, 101, 202]) {
      const ws = zoneSeed(ts, 'town'), t = zone(ws).town!;
      for (const o of [{ x: 0, z: -1 }, { x: 0, z: 1 }, { x: 1, z: 0 }, { x: -1, z: 0 }]) {
        const s = newGame(1, ws); s.player.pos = { x: t.x, z: t.z + 4 };
        expect(inTown(t, run(s, secs(25), { move: o }).s.player.pos), `${ts}`).toBe(true);
      }
    }
  });

  it('a thunder lizard throws lightning from beyond its reach, still coming (never backing off), and butts up close', () => {
    const s = arena(['thunderlizard', 0, 9]); s.enemies[0].cd = 0;
    const far = (x: State) => Math.hypot(x.enemies[0].pos.x - x.player.pos.x, x.enemies[0].pos.z - x.player.pos.z);
    const d0 = far(s);
    let r = run(s, secs(1.5));
    expect(r.s.shots.some(sh => sh.kind === 'lightning')).toBe(true); // (a bolt, thrown from out of reach)
    expect(far(r.s)).toBeLessThanOrEqual(d0);
    r = run(r.s, secs(6));
    expect(far(r.s)).toBeLessThan(5); // (it came on, to butt)
  });

  it('a camp wakes as you approach: its enemies rise and wait until you come close, then all of them come', () => {
    let s = sleep(newGame(1));
    const id = zone(s.worldSeed).camps.find(x => x.enemies.every(e => !PASSIVE.includes(e)))!.id; // (one that comes for you)
    s.camps[id - 1].status = 'dormant';
    const c = near(s, id, 20);
    let r = run(s, 1);
    expect(r.events.some(e => e.type === 'campWoke')).toBe(true);
    expect(r.s.enemies.map(e => e.type)).toEqual(c.enemies);
    r = run(r.s, secs(2.5));
    expect(r.s.enemies.every(e => e.state === 'idle')).toBe(true);
    s = r.s; s.player.pos = { x: c.x, z: c.z + CAMP.aggro - 2.5 };
    const st = run(s, 2).s.enemies; // (a caster already in range has begun its first cast)
    expect(st.every(e => e.state === 'chase' || (!!(ENEMIES[e.type].ranged || ENEMIES[e.type].bolt) && e.state === 'windup')), st.map(e => e.type + ':' + e.state).join()).toBe(true);
  });

  it('chase too far from their camp and they give up and walk home, healing', () => {
    const s = arena(['goblin', 0, -1.5]);
    s.enemies[0].hp = 5; s.enemies[0].home = { x: O.x, z: O.z - 30 };
    const after = run(s, 2).s.enemies[0];
    expect(after.state).toBe('home');
    expect(after.hp).toBeGreaterThan(5);
  });

  it('kited, hit as you go, they follow however far from camp; run off without hitting and they give up', () => {
    const s = arena(['goblin', 0, -1.5]);
    s.enemies[0].home = { x: O.x, z: O.z - 60 };
    s.enemies[0].hp = 999; s.enemies[0].maxHp = 999;
    const kited = run(sure(s), secs(3), { strike: true }).s;
    expect(kited.enemies[0].fought).toBeDefined();
    expect(kited.enemies[0].state).not.toBe('home');
    kited.enemies[0].fought = { x: O.x, z: O.z + 30 }; // (last hit far back the way you came)
    kited.enemies[0].state = 'chase';
    expect(run(kited, 2).s.enemies[0].state).toBe('home');
  });

  it('follow you into a settlement and they give up at the gate, walk home and heal, and none there take you on', () => {
    const s = arena(['goblin', 0, -1.5], ['goblin', 2, 0]);
    const t = zone(s.worldSeed).town!, g = t.gates[0].at;
    s.player.pos = { x: t.x, z: t.z };
    s.enemies[0].hp = 5; s.enemies[0].pos = { x: g.x, z: g.z }; s.enemies[0].home = { x: g.x, z: g.z - 6 }; // (well within its leash)
    s.enemies[1].state = 'idle'; s.enemies[1].pos = s.enemies[1].home = { x: t.x + 3, z: t.z };
    const after = run(s, 30).s.enemies;
    expect(after[0].state).toBe('home');
    expect(after[0].hp).toBeGreaterThan(5);
    expect(after[1].state).toBe('idle');
    s.player.pos = { x: g.x, z: g.z - 12 }; s.enemies[0].pos = { x: g.x, z: g.z - 14 };
    expect(run(s, 30).s.enemies[0].state).not.toBe('home'); // (outside the walls it fights on)
  });

  it('clearing a camp says so; each of it comes back on its own spot a minute after it fell, in sight or not', () => {
    const s = arena(['goblin', 0, -1.2]);
    s.camps[CI].status = 'awake'; s.enemies[0].hp = 1;
    const cleared = run(sure(s), secs(0.4), { strike: true });
    expect(cleared.events.some(e => e.type === 'campCleared' && e.id === C3.id)).toBe(true);
    const c = cleared.s.camps[CI];
    expect(c.status).toBe('cleared');
    expect(Object.keys(c.down!).length).toBe(C3.enemies.length);
    for (const k of Object.keys(c.down!)) c.down![+k] = 0.01;
    const back = run(cleared.s, 3); // (still in sight: they rise where they stood)
    expect(back.s.camps[CI].status).toBe('awake');
    expect(back.s.enemies.filter(e => e.camp === C3.id && e.state !== 'dead').map(e => e.type).sort()).toEqual([...C3.enemies].sort());
    expect(back.events.filter(e => e.type === 'spawn').length).toBe(C3.enemies.length);
    // Out of sight, the camp simply has them again for when you come.
    const far = structuredClone(cleared.s); far.player.pos = { x: O.x + (O.x < 0 ? 1 : -1) * (CAMP.wake + 20), z: O.z };
    expect(run(far, 3).s.camps[CI].status).toBe('dormant');
  });

  it('one killed comes back by itself after a while, not when you walk away and back', () => {
    const s = sleep(newGame(1));
    const id = zone(s.worldSeed).camps.find(x => x.enemies.every(e => !PASSIVE.includes(e)))!.id;
    s.camps[id - 1].status = 'dormant';
    const c = near(s, id, 20);
    let r = run(s, 1);
    const mine = (st: State) => st.enemies.filter(e => e.camp === id && e.state !== 'dead');
    expect(mine(r.s)).toHaveLength(c.enemies.length);
    const one = mine(r.s)[0];
    one.hp = 0; one.state = 'dead'; one.t = 0; r.s.camps[id - 1].down = { [one.slot!]: CAMP.respawn };
    one.items = [{ id: 999, kind: 'head', name: 'Cap', level: 1, stats: {} } as unknown as Item]; // (its body holds something)
    // Walk off and come back: it's still gone.
    r.s.player.pos = { x: c.x + CAMP.sleep + 10, z: c.z };
    r = run(r.s, secs(3));
    r.s.player.pos = { x: c.x, z: c.z + 20 };
    r = run(r.s, secs(3));
    expect(mine(r.s)).toHaveLength(c.enemies.length - 1);
    // Its body still holding something of yours, it waits (nothing earned runs out with time)...
    r = run(r.s, secs(CAMP.respawn));
    expect(mine(r.s)).toHaveLength(c.enemies.length - 1);
    expect(r.s.enemies.find(e => e.id === one.id)?.items).toHaveLength(1);
    // ...and once it's empty, it rises again on its spot, in sight.
    r.s.enemies.find(e => e.id === one.id)!.items = [];
    r = run(r.s, secs(1));
    expect(mine(r.s)).toHaveLength(c.enemies.length);
  });

  it('you can\'t leave the zone', () => {
    // Every wild zone (The Highbough Wilds too) is closed by its rim: nowhere near the world's edge can be stood on.
    for (const k of ZONES) for (const seed of [7, 101]) {
      const z = zone(zoneSeed(seed, k));
      for (let t = 0; t < 40; t++) {
        const f = t / 40, side = [{ x: WORLD.hw - 2, z: -WORLD.hh + f * 2 * WORLD.hh }, { x: -WORLD.hw + 2, z: -WORLD.hh + f * 2 * WORLD.hh }, { x: -WORLD.hw + f * 2 * WORLD.hw, z: -WORLD.hh + 2 }, { x: -WORLD.hw + f * 2 * WORLD.hw, z: WORLD.hh - 2 }];
        // (Save at a pass's mouth (plans.ts), where walking on takes you into the zone next door.)
        for (const p of side) if (!z.exits?.some(e => Math.hypot(e.at.x - p.x, e.at.z - p.z) < 8)) expect(standable(z, p), `${k} ${seed}`).toBe(false);
      }
    }
  });

  it('health comes back after a few seconds out of the fight', () => {
    const s = arena(); s.player.hp = 40; s.player.calm = 0;
    expect(run(s, secs(3)).s.player.hp).toBe(40);
    expect(run(s, secs(8)).s.player.hp).toBeGreaterThan(60);
  });

  it('falling leaves your corpse where you fell, and everything after you goes home', () => {
    const s = arena(['brute', 0, -1.5], ['goblin', 1.5, 0]);
    s.player.hp = 0;
    const dead = run(s, 1);
    expect(dead.events.some(e => e.type === 'die')).toBe(true);
    expect(dead.s.phase).toBe('dead');
    expect(dead.s.corpse).toEqual(s.player.pos);
    expect(dead.s.enemies.every(e => e.state === 'home')).toBe(true);
    // Lying there, nothing happens till you release (and they walk home, whole again).
    const later = run(dead.s, secs(10));
    expect(later.s.phase).toBe('dead');
    expect(later.s.enemies.every(e => e.state === 'idle' && e.hp === e.maxHp)).toBe(true);
  });

  it('Release Spirit: a ghost at the zone\'s graveyard (its flight master), running back faster, unseen', () => {
    const s = arena(['goblin', 0, -1.5]); s.player.hp = 0;
    const r = run(run(s, 1).s, 1, { release: true });
    expect(r.s.phase).toBe('ghost');
    expect(r.events.some(e => e.type === 'release')).toBe(true);
    const land = zone(r.s.worldSeed).flight.land;
    expect(Math.hypot(r.s.player.pos.x - land.x, r.s.player.pos.z - land.z)).toBeLessThan(1.5);
    // Faster than alive, on open ground by the corpse.
    const g = r.s; g.player.pos = { x: O.x, z: O.z + 6 }; g.player.vel = { x: 0, z: 0 };
    const alive = arena(); alive.player.pos = { ...g.player.pos };
    const ran = (x: State) => { const e = run(x, secs(1), { move: { x: 0, z: -1 } }).s.player.pos; return Math.hypot(e.x - O.x, e.z - O.z - 6); };
    expect(ran(structuredClone(g))).toBeGreaterThan(ran(alive) * 1.3);
    // Walking through their camp, they don't see you.
    const after = run(g, secs(2), { move: { x: 0, z: -0.5 } }).s;
    expect(after.enemies.every(e => e.state !== 'chase' && e.state !== 'windup')).toBe(true);
    expect(after.player.hp).toBe(0);
  });

  it('a ghost comes back to life by its corpse, with half its health; not from far off', () => {
    const s = arena(); s.player.hp = 0;
    const g = run(run(s, 1).s, 1, { release: true }).s;
    expect(run(g, 1, { revive: true }).s.phase).toBe('ghost'); // (at the graveyard: too far)
    // (Somewhere open just within reach of the corpse: nothing solid there to push you off it.)
    const at = Array.from({ length: 16 }, (_, a) => ({ x: O.x + Math.cos(a / 16 * 6.28) * (GHOST.reach - 1), z: O.z + Math.sin(a / 16 * 6.28) * (GHOST.reach - 1) }))
      .find(p => standable(zone(7), p) && [-1, 0, 1].every(i => [-1, 0, 1].every(j => !cellProps(7, Math.floor(p.x / 4) + i, Math.floor(p.z / 4) + j).some(q => q.r > 0 && Math.hypot(q.x - p.x, q.z - p.z) < q.r + 1.5))))!;
    g.player.pos = { ...at };
    const r = run(g, 1, { revive: true });
    expect(r.s.phase).toBe('fight');
    expect(r.events.some(e => e.type === 'revive')).toBe(true);
    expect(r.s.player.hp).toBe(Math.round(r.s.player.maxHp * GHOST.hp));
    expect(r.s.corpse).toBeNull();
    expect(Math.hypot(r.s.player.pos.x - at.x, r.s.player.pos.z - at.z)).toBeLessThan(0.2); // (where you stand)
  });

  it('the sim is deterministic for a seed', () => {
    const a = run(newGame(42), 600, k => ({ move: { x: 0.2, z: -1 }, strike: k % 40 < 5 })).s;
    const b = run(newGame(42), 600, k => ({ move: { x: 0.2, z: -1 }, strike: k % 40 < 5 })).s;
    expect(a).toEqual(b);
  });
});

describe('a run', () => {

  it('starts at level 1; kills give XP', () => {
    const s = arena(['goblin', 0, -1.2]);
    expect(s.level).toBe(1);
    const r = kill(s);
    expect(r.s.xp).toBe(XP.goblin);
    expect(r.s.kills).toBe(1);
  });

  it('a level-up is the ding: it heals fully and makes the character stronger, and the fight carries on', () => {
    const s = arena(['goblin', 0, -1.2], ['goblin', 3, -3]);
    s.xp = xpToNext(1) - 1; s.player.hp = 40;
    const r = kill(s);
    expect(r.events.some(e => e.type === 'levelUp' && e.level === 2)).toBe(true);
    expect(r.s.level).toBe(2);
    expect(r.s.player.maxHp).toBe(102);
    expect(r.s.player.hp).toBe(102);
    expect(mods(r.s).out / weaponFactor(OWN_RATING, 2)).toBeCloseTo(Math.pow(RUN.hp, (pace(2) - 1) / 6)); // level power keeps pace with the run levels' health (×1.5 every six levels; his own sword falls behind)
    expect(run(r.s, 30, { move: { x: 1, z: 0 } }).s.player.pos).not.toEqual(r.s.player.pos);
  });

  it('level and XP carry over from the character into the run, and XP gained is counted', () => {
    const s = newGame(1, 7, { level: 9, xp: 120 });
    expect(s.level).toBe(9); expect(s.xp).toBe(120);
    expect(s.player.maxHp).toBe(116);
  });
  it('quest names are each their own (the Chieftain\'s aren\'t all "The Chieftain\'s …")', () => {
    expect(new Set(QUESTS.map(q => q.name.split(' ')[0])).size).toBeGreaterThan(QUESTS.length / 2);
    expect(QUESTS.filter(q => q.kind === 'slay').every(q => !q.name.startsWith('The Chieftain'))).toBe(true);
  });

  it('a collect quest: its last item makes it done (nothing yet); handed in to its giver, its XP and a reward; all three handed in, three new quests in another zone', () => {
    const q = QUESTS.find(x => x.id === 'ears')!;
    let r!: ReturnType<typeof run>;
    for (let seed = 1; seed < 60; seed++) {
      const s = arena(['goblin', 0, -1.2]); s.seed = seed;
      take(s, 'ears', questDef(s, 'ears').need - 1); // (Run I asks half)
      r = killLoot(s);
      if (r.events.some(e => e.type === 'questReady')) break;
    }
    expect(r.s.givers[0].status).toBe('done');
    expect(r.events.some(e => e.type === 'questDone' || e.type === 'drop')).toBe(false);
    expect(objectives(r.s)).toEqual([giverAt(r.s, 0)]); // back to the giver, in the settlement
    expect(objectives(home(structuredClone(r.s)))).toEqual([zone(home(structuredClone(r.s)).worldSeed).flight.at]); // (from the city: the flight master)
    let h = talkTo(r.s, 0);
    const done = h.events.find(e => e.type === 'questDone');
    expect(done && done.type === 'questDone' && done.xp).toBe(Math.min(xpToNext(1), Math.round(q.xp * mobScale(questLevelOf(r.s)).xp * xpFor(questLevelOf(r.s), 1, true)))); // (its level's XP, by how it compares with yours; a level's at most this early: QUEST.early)
    expect(h.events.filter(e => e.type === 'pickup')).toHaveLength(LOOT.quest);
    expect(h.s.quests).toBe(1);
    const drop = h.events.find(e => e.type === 'pickup');
    expect(drop && drop.type === 'pickup' && drop.item.id).toBe(r.s.givers[0].rewards![0].id); // (the reward picked: the first, by default)
    // A follow-up from them straight away: a fresh quest of the zone, with rewards of its own.
    expect(h.s.givers[0].status).toBe('offer'); expect(h.s.givers[0].step).toBe(2); expect(h.s.questZone).toBe('forest');
    expect(h.s.givers[0].quest).not.toBe('ears'); expect(h.s.givers.map(g => g.quest)).toHaveLength(new Set(h.s.givers.map(g => g.quest)).size);
    expect(h.s.givers[0].rewards).toHaveLength(CHAIN.rewards);
    expect(h.events.some(e => e.type === 'bossRises' || e.type === 'questsMoved')).toBe(false);
    // The last of a giver's follow-ups handed in: nothing more from them.
    h.s.givers[0].status = 'done'; h.s.givers[0].step = CHAIN.steps; h = talkTo(h.s, 0);
    expect(h.s.givers[0].status).toBe('turned');
    expect(talkTo(h.s, 0).events.filter(e => e.type !== 'cave')).toHaveLength(0); // (nothing from them: a place's name coming up is the walk's)
    h.s.givers[1].status = 'done'; h.s.givers[1].step = CHAIN.steps; h = talkTo(h.s, 1);
    expect(h.events.some(e => e.type === 'questsMoved')).toBe(false);
    h.s.givers[2].status = 'done'; h.s.givers[2].step = CHAIN.steps; const third = h.s.givers[2].rewards![2]; h = talkTo(h.s, 2, 2);
    const picked = h.events.find(e => e.type === 'pickup');
    expect(picked && picked.type === 'pickup' && picked.item).toEqual(third); // (the one picked)
    const moved = h.events.find(e => e.type === 'questsMoved');
    expect(moved && moved.type === 'questsMoved' && moved.to).toBe(h.s.questZone); expect(h.s.questZone).not.toBe('forest');
    expect(h.s.crumb).toBe(h.s.questZone); // (a breadcrumb: paid on reaching it)
    expect(h.s.givers).toHaveLength(3); expect(new Set(h.s.givers.map(g => g.quest)).size).toBe(3);
    expect(h.s.givers.every(g => g.status === 'offer' && g.where === h.s.questZone)).toBe(true);
    expect(h.s.givers.filter(g => QUESTS.find(q => q.id === g.quest)!.kind === 'boss').length).toBeLessThanOrEqual(1);
    expect(objectives(h.s)).toEqual([zone(h.s.worldSeed).flight.at]); // (off to the flight master: the quests are elsewhere now)
    expect(h.s.quests).toBe(4);
  });

  it('reaching the lowest level of the next zone in the Guide sends a letter there; the zone you were in keeps its offers (Steve 2026-12-18)', () => {
    for (const difficulty of [0, NORMAL, 2]) {
      const s = newGame(7, zoneSeed(7, 'plains'), { level: 1, xp: 0, cls: 'knight', difficulty });
      expect(s.questZone).toBe('plains');
      const from = zoneBand('haunted', difficulty).from;
      s.level = from - 1; s.xp = xpToNext(from - 1) - 1;
      const k = s.givers.findIndex(g => g.where === 'plains' && g.status === 'offer'), other = s.givers.findIndex((g, i) => i !== k && g.where === 'plains');
      s.givers[k].status = 'done';
      const h = talkTo(s, k);
      expect(h.s.level).toBe(from);
      const moved = h.events.find(e => e.type === 'questsMoved');
      expect(moved && moved.type === 'questsMoved' && moved.to).toBe('haunted');
      expect(h.s.questZone).toBe('haunted'); expect(h.s.crumb).toBe('haunted');
      expect(h.s.givers.some(g => g.where === 'plains' && g.at === s.givers[other].at && g.status === 'offer')).toBe(true); // (still offered where you are)
      expect(h.s.givers.filter(g => g.where === 'haunted')).toHaveLength(3);
      // A level short of it: nothing.
      const t = newGame(7, zoneSeed(7, 'plains'), { level: 1, xp: 0, cls: 'knight', difficulty });
      t.level = from - 2; t.xp = xpToNext(from - 2) - 1; t.givers[k].status = 'done';
      const u = talkTo(t, k);
      expect(u.s.level).toBe(from - 1); expect(u.s.questZone).toBe('plains'); expect(u.s.crumb ?? null).toBeNull();
    }
  });

  it('XP from mobs and quests in a zone you\'ve outgrown (past the top of its Guide levels) is heavily cut (Steve 2026-12-18)', () => {
    const top = zoneBand('plains', NORMAL).to;
    const at = (level: number) => ({ s: newGame(7, zoneSeed(7, 'plains'), { level, xp: 0, cls: 'knight' }) });
    const xpAt = (level: number) => questXpOf(at(level).s, QUEST.xp);
    expect(xpAt(top + 1)).toBe(Math.round(QUEST.xp * mobScale(top).xp * xpFor(top, top + 1, true) * MOB.outgrown));
    expect(xpAt(top)).toBe(Math.round(QUEST.xp * mobScale(top).xp * xpFor(top, top, true))); // (still in its band: the full)
    expect(outgrownCut(at(top + 1).s)).toBe(MOB.outgrown); expect(outgrownCut(at(top).s)).toBe(1);
    const city = newGame(7, zoneSeed(7, 'town'), { level: 30, xp: 0, cls: 'knight' }); expect(outgrownCut(city)).toBe(1); // (not the city)
  });

  it('a quest card shows a choice of rewards from the start, of your own class and different pieces; walking into the settlement of the zone the quests moved to delivers the letter (a breadcrumb)', () => {
    const s = newGame(7, zoneSeed(7, 'town'), { level: 12, xp: 0, cls: 'mage' });
    for (const g of s.givers) {
      expect(g.rewards).toHaveLength(CHAIN.rewards);
      expect(g.rewards!.every(i => usable('mage', i))).toBe(true);
      expect(new Set(g.rewards!.map(i => i.kind)).size).toBeGreaterThan(1);
    }
    const t = structuredClone(s); there(t); t.crumb = t.questZone; t.enemies = [];
    t.player.pos = { x: zone(t.worldSeed).town!.x + 60, z: zone(t.worldSeed).town!.z }; // (in the zone but not yet at its settlement: nothing)
    expect(run(t, 12).events.some(e => e.type === 'crumb')).toBe(false);
    t.player.pos = { ...zone(t.worldSeed).flight.at }; // (the letter's for the settlement)
    const r = run(t, 6), paid = r.events.find(e => e.type === 'crumb');
    expect(paid && paid.type === 'crumb' && paid.xp).toBeGreaterThan(0); expect(r.s.crumb).toBeNull();
    expect(run(r.s, 1).events.some(e => e.type === 'crumb')).toBe(false); // (once)
  });

  it('a new character starts in Lionsford by its Marshal, boars first; then their trainer in the city, handed in at the building; then the gate warden sends them back (Steve 2026-12-18)', () => {
    const s = freshGame(7, zoneSeed(7, 'town'), { level: 1, xp: 0, cls: 'knight', intro: true });
    expect(zoneKind(s.worldSeed)).toBe('plains'); expect(s.recent.paths).toContain('plains');
    const k = s.givers.findIndex(g => g.intro);
    expect(s.givers[k]).toMatchObject({ quest: 'chiefBoars', where: 'plains', at: 0, status: 'offer' });
    expect(new Set(s.givers.map(g => g.quest)).size).toBe(s.givers.length);
    // (Only him to start (Steve 2026-12-19): one quest, then the trainer, then back; the other two once you're back.)
    expect(s.givers.filter(g => g.where === 'plains')).toHaveLength(1);
    const at = giverAt(s, k);
    // (At the back of the settlement, all three givers ahead in view: Steve 2026-12-19, not straight out into the wild.
    // Lionsford stands at the crossroads with a gate on every side (as Goldshire), so the back is a corner between two:
    // at least half the settlement's depth from each gate.)
    const town = zone(s.worldSeed).town!, me = s.player.pos, f = s.player.facing;
    for (const g of town.gates) expect(Math.hypot(g.at.x - me.x, g.at.z - me.z)).toBeGreaterThan(Math.min(Math.hypot(g.at.x - town.x, g.at.z - town.z) - 1, SETTLEMENT.deep / 2));
    for (const g of town.givers) {
      const off = Math.atan2(g.x - me.x, g.z - me.z) - f;
      expect(Math.abs(Math.atan2(Math.sin(off), Math.cos(off)))).toBeLessThan(OVERLOOK.ahead + 0.01);
      expect(Math.hypot(g.x - me.x, g.z - me.z)).toBeLessThan(OVERLOOK.far);
    }
    // Boars close by (the nearest camp of them in the next fields).
    const z = zone(s.worldSeed), boars = z.camps.filter(c => c.enemies.includes('boar')).map(c => Math.hypot(c.x - at.x, c.z - at.z));
    expect(Math.min(...boars)).toBeLessThan(75); // (the next fields over)
    // Taken and done (as if the boars were slain), handed in: level 2 by then, and the visit to the trainer offered.
    s.player.pos = { x: at.x + 1, z: at.z }; // (walked up to him)
    let r = run(s, 1, { talk: k }); expect(r.s.givers[k].status).toBe('taken');
    r.s.givers[k].have = questDef(r.s, 'chiefBoars').need; r.s.givers[k].status = 'done'; r.s.level = 2; r.s.xp = 8; // (ten boars' XP: level 2, as Steve's playtester)
    r = run(r.s, 1, { talk: k, pick: 0 });
    // (One level for it, not three: Steve 2026-12-19, a playtester went from 2 to 5. The coins for a first ability, though:
    // Steve 2026-12-18.)
    const first = Math.min(...(CLASS_ABILITIES.knight as readonly AbilityId[]).map(a => ABILITIES[a].level).filter(l => l > 1));
    expect(r.s.level).toBe(3);
    const coin = r.events.find(e => e.type === 'questDone'); expect(coin && coin.type === 'questDone' && coin.coin).toBeGreaterThanOrEqual(MONEY.train(4));
    expect(r.s.givers[k]).toMatchObject({ quest: 'trainer', status: 'offer', step: 2 });
    r = run(r.s, 1, { talk: k }); expect(r.s.givers[k].status).toBe('done'); // (carried: done at once)
    expect(objectives(r.s)).not.toContainEqual(giverAt(r.s, k)); // (not back to him)
    // Tapping the trainer's building does nothing out here; in the city, the guide leads to its door and it hands it in.
    expect(run(r.s, 1, { talk: k }).s.givers[k].status).toBe('done');
    const t = structuredClone(r.s); home(t); t.player.pos = { ...zone(t.worldSeed).flight.at };
    const door = doorOf(trainerOf(t)!); expect(objectives(t)).toEqual([door]);
    const h = run(t, 1, { talk: k });
    expect(h.events.some(e => e.type === 'questDone' && e.id === 'trainer')).toBe(true);
    expect(h.s.level).toBe(4); expect(h.s.level).toBeGreaterThanOrEqual(first); // (the letter handed in: level 4 at the trainer's door, the first ability there to train)
    expect(h.s.givers[k]).toMatchObject({ status: 'offer', step: 3, where: 'plains' }); // (more from the Marshal, back in Lionsford)
    // The gate warden, inside the grand north gate: back to Lionsford, by the road or the gryphon.
    const w = h.s.givers.findIndex(g => g.quest === 'letter'), north = zone(h.s.worldSeed).town!.gates.find(g => g.side === 'n')!;
    expect(h.s.givers[w]).toMatchObject({ where: 'town', status: 'offer' });
    expect(Math.hypot(giverAt(h.s, w).x - north.at.x, giverAt(h.s, w).z - north.at.z)).toBeLessThan(10);
    expect(objectives(h.s)).toEqual([giverAt(h.s, w)]);
    h.s.player.pos = { ...giverAt(h.s, w) };
    const l = run(h.s, 1, { talk: w });
    expect(l.s.crumb).toBe('plains'); expect(l.s.givers[w].status).toBe('turned'); expect(questsOn(l.s)).toBe(0);
    // Back in Lionsford (by gryphon here): all three givers with work, the Marshal's part 3 among them.
    l.s.player.pos = { ...zone(l.s.worldSeed).flight.at }; const back = land(l.s, 'plains').s;
    expect(zoneKind(back.worldSeed)).toBe('plains');
    const there = back.givers.filter(g => g.where === 'plains');
    expect(there).toHaveLength(3); expect(there.every(g => g.status === 'offer')).toBe(true); expect(there.filter(g => g.intro)).toHaveLength(1);
    // Without `intro` (anyone else), the city as ever.
    expect(zoneKind(freshGame(7, zoneSeed(7, 'town')).worldSeed)).toBe('town');
    expect(zoneKind(freshGame(7, zoneSeed(7, 'town'), { level: 3, xp: 0, intro: true }).worldSeed)).toBe('town');
  });

  it('exploring: each place found once for good, for XP and its name, then the zone explored', () => {
    const seed = zoneSeed(7, 'moonwood'), z = zone(seed), places = placesOf(z);
    expect(places.length).toBeGreaterThanOrEqual(15);
    expect(new Set(places.map(p => p.name)).size).toBe(places.length); // (no two of one name)
    // (Somewhere open in a place, nearest its middle.)
    const inPlace = (p: typeof places[number]) => [...z.dungeons[0].open].map(k => k.split(',').map(Number)).map(([cx, cz]) => ({ x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL }))
      .filter(q => q.x >= p.x0 && q.x < p.x1 && q.z >= p.z0 && q.z < p.z1).sort((a, b) => Math.hypot(a.x - (p.x0 + p.x1) / 2, a.z - (p.z0 + p.z1) / 2) - Math.hypot(b.x - (p.x0 + p.x1) / 2, b.z - (p.z0 + p.z1) / 2))[0];
    const m = z.marks![0], withMark = places.find(p => m.x >= p.x0 && m.x < p.x1 && m.z >= p.z0 && m.z < p.z1)!;
    expect(withMark.name).toBe(MARK_NAMES[m.kind]);
    let s = newGame(7, seed); s.enemies = []; s.camps = [];
    s = run(s, 16).s;
    expect(exploredIn(s, z.kind)).toContain(landingPlace(z)); // (where you stand found at once)
    // (A new character's finds give just 1 XP: walking out of the city mustn't level you, Steve 2026-12-17.)
    const fresh = structuredClone(s); fresh.player.pos = inPlace(withMark);
    const early = run(fresh, 16).events.find(e => e.type === 'discover');
    expect(early && early.type === 'discover' && early.xp).toBe(1);
    s.level = 10;
    const k = places.indexOf(withMark);
    s.player.pos = inPlace(withMark);
    const r = run(s, 16), found = r.events.find(e => e.type === 'discover');
    expect(found && found.type === 'discover' && found.name).toBe(withMark.name);
    expect(found && found.type === 'discover' && found.xp).toBeGreaterThan(0);
    expect(found && found.type === 'discover' && found.xp).toBeLessThan(xpToNext(10) / 50); // (very small)
    expect(exploredIn(r.s, z.kind)).toContain(k);
    expect(run(r.s, 32).events.some(e => e.type === 'discover')).toBe(false);
    // (Every other place: the zone explored, once.)
    let t = r.s, explored = 0;
    for (const p of places) { t.player.pos = inPlace(p); const q = run(t, 16); explored += q.events.filter(e => e.type === 'explored').length; t = q.s; }
    expect(exploredIn(t, z.kind).length).toBe(places.length);
    expect(explored).toBe(1);
  });

  it('epic set pieces drop only at level 60, from kills (likelier from a rare elite, which always drops a blue) and quests, never one you hold', () => {
    const at30 = (have = {}) => { const s = newGame(7, zoneSeed(7, 'town'), { level: 60, xp: 0, cls: 'knight', have }); there(s); s.enemies = []; return s; };
    expect(EPIC_SETS.knight.pieces.head).toBeDefined();
    // A rare elite at 1 hp: a blue always, an epic EPIC.rare of the time.
    let epics = 0, blues = 0;
    for (let seed = 1; seed <= 50; seed++) {
      const s = at30(); s.seed = seed;
      s.enemies = [{ id: 900, type: 'goblin', camp: 5, home: { ...s.player.pos }, pos: { x: s.player.pos.x, z: s.player.pos.z - 1.2 }, knock: { x: 0, z: 0 }, facing: 0, hp: 1, maxHp: 50, state: 'chase', t: 0, cd: 99, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0, level: 60, rare: 'Gorefang' }];
      const r = run(s, 40, { strike: true }), drops = r.events.filter(e => e.type === 'bodyDrop').map(e => (e as { item: Item }).item);
      if (!r.events.some(e => e.type === 'kill')) continue;
      blues += drops.filter(i => i.rarity === 'blue').length; epics += drops.filter(i => i.rarity === 'epic').length;
    }
    expect(blues).toBeGreaterThan(40); expect(epics).toBeGreaterThan(0); expect(epics).toBeLessThan(20);
    // Holding every piece: none drops.
    const all = Object.fromEntries(Object.keys(EPIC_SETS.knight.pieces).map(k => [k, EPIC.bracket]));
    expect(epicsLeft('knight', all)).toEqual([]);
    // Below level 60: no quest offers one; at 60 some do, and never two of the same piece at once.
    const lowQ = newGame(7, zoneSeed(7, 'town'), { level: 59, xp: 0 });
    expect(lowQ.givers.flatMap(g => g.rewards!).some(i => i.rarity === 'epic')).toBe(false);
    let offered = 0; // (one city for every seed: building a fresh city each time took ~1 s apiece and timed the test out)
    for (let seed = 1; seed <= 30; seed++) { const g = newGame(seed, zoneSeed(7, 'town'), { level: 60, xp: 0 }).givers.flatMap(g => g.rewards!).filter(i => i.rarity === 'epic'); offered += g.length; expect(new Set(g.map(i => i.kind)).size).toBe(g.length); }
    expect(offered).toBeGreaterThan(0);
    const piece = epicItem('mage', 'chest', 1);
    expect(piece.rarity).toBe('epic'); expect(piece.level).toBe(60); expect(piece.stats.int).toBeGreaterThan(0); expect(usable('mage', piece)).toBe(true);
  });

  it('a rare elite now and then among a camp waking: its own name, tougher', () => {
    let found = 0;
    for (let seed = 1; seed <= 60 && !found; seed++) {
      const s = newGame(seed, zoneSeed(seed, 'moonwood'), { level: 12, xp: 0 });
      for (const c of zone(s.worldSeed).camps.slice(0, 40)) {
        const off = [30, -30, 26, -26, 34, -34].map(d => ({ x: c.x, z: c.z + d })).find(p => standable(zone(s.worldSeed), p)); // (30 m off, on open ground)
        if (!off) continue;
        const t = structuredClone(s); t.player.pos = off;
        const r = run(t, 2), rare = r.events.find(e => e.type === 'rare');
        if (rare && rare.type === 'rare') { const e = r.s.enemies.find(x => x.id === rare.id)!; expect(RARE.names).toContain(e.rare); expect(e.maxHp).toBeGreaterThan(ENEMIES[e.type].hp * 2); found++; break; }
      }
    }
    expect(found).toBe(1);
  });

  it('three givers each offer a quest of their own; one is taken by speaking to them from close by, and any number can be on at once', () => {
    for (const seed of [7, 101, 202]) {
      const s = newGame(seed, zoneSeed(seed, 'town'));
      expect(s.givers).toHaveLength(3);
      expect(new Set(s.givers.map(g => g.quest)).size).toBe(3);
      expect(s.givers.every(g => g.status === 'offer' && QUESTS.find(q => q.id === g.quest)!.kind !== 'boss')).toBe(true); // (a run starts on ordinary quests)
      expect(new Set(s.givers.map(g => g.where))).toEqual(new Set([s.questZone])); // (all in one zone)
      expect(objectives(s)).toEqual([zone(s.worldSeed).flight.at]); // (from the city: the flight master, to fly there)
      there(s);
      expect(objectives(s)).toEqual(s.givers.map((_, k) => giverAt(s, k))); // (there, nothing taken yet: the givers)
    }
    const s = there(newGame(7, zoneSeed(7, 'town'))); s.level = 6;
    { // (just out of reach, somewhere open: not pushed back toward them out of a house)
      const g = giverAt(s, 1), d = HEARTH.talk + 1;
      s.player.pos = [{ x: g.x + d, z: g.z }, { x: g.x - d, z: g.z }, { x: g.x, z: g.z + d }, { x: g.x, z: g.z - d }].find(p => { const v = { ...p }; collide(s.worldSeed, v, PLAYER.radius); return Math.hypot(v.x - p.x, v.z - p.z) < 0.01; })!;
    }
    expect(run(s, 1, { talk: 1 }).s.givers[1].status).toBe('offer'); // (too far)
    let r = talkTo(s, 1);
    expect(r.s.givers[1].status).toBe('taken'); expect(r.events.some(e => e.type === 'questAccept')).toBe(true);
    r = talkTo(r.s, 0); r = talkTo(r.s, 2);
    expect(r.s.givers.every(g => g.status === 'taken')).toBe(true);
    // Speaking again to one whose quest isn't done does nothing.
    const again = talkTo(r.s, 1);
    expect(again.s.givers[1]).toEqual(r.s.givers[1]); expect(again.events.some(e => e.type === 'questDone')).toBe(false);
  });

  it("a collect quest's items are in the bodies: one Loot by any of them takes them from every body near, which then sink away", () => {
    let r!: ReturnType<typeof run>, s!: State;
    for (let seed = 1; seed < 60; seed++) {
      s = sure(arena(['goblin', 0, -1.2], ['goblin', 1.5, -1.2], ['goblin', -1.5, -1.2])); s.seed = seed;
      take(s, 'ears');
      for (const e of s.enemies) e.hp = 1;
      r = run(s, secs(8), { strike: true });
      if (r.s.enemies.filter(e => e.loot?.length).length >= 2) break;
    }
    const bodies = r.s.enemies.filter(e => e.loot?.length);
    expect(bodies.length).toBeGreaterThanOrEqual(2);
    expect(r.s.givers[0].have).toBe(0); // (nothing till looted)
    expect(r.events.some(e => e.type === 'questItem')).toBe(false);
    r = run(r.s, secs(10)); // (unlooted, they lie there)
    expect(r.s.enemies.filter(e => e.loot?.length)).toHaveLength(bodies.length);
    expect(canLoot(r.s)).toBe(true);
    const l = run(r.s, 1, { loot: true });
    expect(l.s.givers[0].have).toBe(bodies.length);
    expect(l.events.filter(e => e.type === 'questItem')).toHaveLength(bodies.length);
    expect(l.events.find(e => e.type === 'looted')).toMatchObject({ ids: expect.arrayContaining(bodies.map(b => b.id)) });
    expect(canLoot(l.s)).toBe(false);
    expect(run(l.s, secs(CORPSE.fade + 0.5)).s.enemies.filter(e => e.state === 'dead')).toHaveLength(0);
    // Out of reach of every body, Loot does nothing.
    const far = structuredClone(r.s); far.player.pos = { x: O.x + 20, z: O.z };
    expect(run(far, 1, { loot: true }).s.givers[0].have).toBe(0);
  });

  it('a kill counts for every quest taken that wants it (not those only on offer)', () => {
    const s = sure(arena(['goblin', 0, -1.2]));
    s.givers = [{ quest: 'chiefGoblins', have: 0, status: 'taken', where: 'forest' }, { quest: 'chiefWolves', have: 0, status: 'taken', where: 'forest' }, { quest: 'ears', have: 0, status: 'offer', where: 'forest' }];
    expect(killLoot(s).s.givers.map(g => g.have)).toEqual([1, 0, 0]);
    let both = false;
    for (let seed = 1; seed < 40 && !both; seed++) {
      const t = structuredClone(s); t.seed = seed; t.givers[2].status = 'taken';
      const h = killLoot(t).s.givers.map(g => g.have);
      expect(h[0]).toBe(1);
      both = h[2] === 1;
    }
    expect(both).toBe(true);
  });

  it('the Hearthstone: a cast, then by the inn it\'s set to (Lionsford\'s till set), wherever you were; moving stops it, a hit sets it back, and it can be used again straight away', () => {
    const s = arena(), z = zone(s.worldSeed);
    let r = run(s, 1, { hearth: true });
    expect(r.s.player.hearthT).toBeGreaterThan(HEARTH.cast - 0.1);
    r = run(r.s, secs(HEARTH.cast - 0.5));
    expect(r.s.player.pos).toEqual(O); // (still casting)
    r = run(r.s, secs(0.6));
    expect(r.events.some(e => e.type === 'hearthed')).toBe(true);
    expect(zone(r.s.worldSeed).kind).toBe('plains'); expect(z.kind).toBe('forest');
    expect(Math.hypot(r.s.player.pos.x - homeTown(r.s).hearth.x, r.s.player.pos.z - homeTown(r.s).hearth.z)).toBeLessThan(1.5);
    expect(inTown(homeTown(r.s), r.s.player.pos)).toBe(true);
    // Moving stops it; it can be cast again at once (no cooldown).
    const m = run(run(s, 1, { hearth: true }).s, 2, { move: { x: 1, z: 0 } });
    expect(m.s.player.hearthT).toBe(0); expect(m.events.some(e => e.type === 'hearth' && !e.on)).toBe(true);
    expect(run(m.s, 1, { hearth: true }).s.player.hearthT).toBeGreaterThan(0);
    // A hit sets it back.
    const g = sure(arena(['goblin', 0, -1.2])); g.enemies[0].cd = 0; g.fx = { ...g.fx, dodge: -1, parry: -1, block: -1 };
    let c = run(g, 1, { hearth: true });
    c = run(c.s, secs(3));
    expect(c.events.some(e => e.type === 'hurt')).toBe(true);
    expect(c.s.player.hearthT).toBeGreaterThan(HEARTH.cast - 3 + 0.5);
  });

  it('below level 10 a quest asks half as many (rounded up)', () => {
    const s = arena();
    expect(questDef(s, 'tails').need).toBe(5); s.level = lv(6); expect(questDef(s, 'tails').need).toBe(10);
  });

  it('a slay quest counts its kills and finishes on the last, with no boss', () => {
    const q = QUESTS.find(x => x.id === 'chiefWolves')!;
    const s = arena(['wolf', 0, -1.2]); take(s, q.id, questDef(s, q.id).need - 1);
    const r = kill(s);
    expect(r.events.some(e => e.type === 'bossRises')).toBe(false);
    expect(r.events.some(e => e.type === 'questReady')).toBe(true);
    expect(r.s.boss).toBeNull();
  });

  it('a boss quest: he waits in his lair (the forest\'s in the ruins) with two guards, rising as you near it; defeating him finishes it, and the run goes on', () => {
    const q = QUESTS.find(x => x.id === 'bossForest')!, z = zone(7);
    const s = take(newGame(1, 7), q.id);
    s.camps.forEach(c => { c.status = 'cleared'; c.timer = 999; });
    const far = run(s, 2);
    expect(far.s.boss).toBeNull(); // (not while you're far off)
    expect(objective(far.s)!.target).toEqual(z.lairs.forest!); // the arrow leads to his lair
    s.player.pos = { x: z.lairs.forest!.x, z: z.lairs.forest!.z + 20 };
    let r = run(s, 2);
    expect(r.events.some(e => e.type === 'bossRises')).toBe(true);
    const boss = r.s.enemies.find(e => e.id === r.s.boss)!;
    expect(boss.type).toBe('chieftain');
    expect(Math.hypot(boss.pos.x - z.lairs.forest!.x, boss.pos.z - z.lairs.forest!.z)).toBeLessThan(10);
    const guards = r.s.enemies.filter(e => e.type === 'guard');
    expect(guards).toHaveLength(2);
    for (const g of guards) { expect(g.maxHp).toBeGreaterThan(ENEMIES.brute.hp); expect(g.maxHp).toBeLessThan(boss.maxHp / 2); }
    // He waits for you rather than coming for you.
    r = run(r.s, secs(3));
    expect(['spawn', 'idle']).toContain(r.s.enemies.find(e => e.id === r.s.boss)!.state);
    // Leave him be and he sinks back; come back and he's there again.
    const distant = [...z.camps].sort((a, b) => Math.hypot(b.x - z.lairs.forest!.x, b.z - z.lairs.forest!.z) - Math.hypot(a.x - z.lairs.forest!.x, a.z - z.lairs.forest!.z))[0];
    const away = run({ ...r.s, player: { ...r.s.player, pos: { x: distant.x, z: distant.z } } }, 2); // (well away: the camp furthest from the lair)
    expect(away.s.boss).toBeNull(); expect(away.s.enemies.filter(e => e.camp === 0)).toHaveLength(0);
    const t = r.s, lvl = t.level; t.enemies = [{ ...boss, pos: { x: t.player.pos.x, z: t.player.pos.z - 1.6 }, state: 'chase', hp: 1 }]; t.fx = { ...t.fx, expertise: 1 }; // (sure to land: he's far above a new character)
    r = run(t, secs(5), { strike: true });
    expect(r.events.some(e => e.type === 'bossDown')).toBe(true);
    expect(r.events.some(e => e.type === 'questReady')).toBe(true);
    expect(r.events.filter(e => (e.type === 'drop' || e.type === 'bodyDrop') && e.item.kind !== 'junk')).toHaveLength(0); // nothing of his own but junk: the quest's reward comes from its giver
    expect(r.s.boss).toBeNull();
    expect(r.s.phase).toBe('fight');
    const h = talkTo(structuredClone(r.s), 0), done = h.events.find(e => e.type === 'questDone');
    expect([0, 1, 2, 3, 4, 5, 6].map(k => Math.min(lvl + k < QUEST.early ? xpToNext(lvl + k) : Infinity, Math.round(q.xp * mobScale(questLevel(baseOf(t), lvl + k)).xp * xpFor(questLevel(baseOf(t), lvl + k), lvl + k, true))))).toContain(done && done.type === 'questDone' && done.xp);
    expect(h.s.givers[0].status).not.toBe('done');
    expect(run(r.s, 30, { move: { x: 1, z: 0 } }).s.player.pos).not.toEqual(r.s.player.pos);
  });

  it('every wild zone is one map, the same whatever the seed (its plan, plans.ts; Steve 2026-12-17)', () => {
    const a = zone(101), b = zone(202), a2 = zone(101);
    expect(a.camps.map(c => [Math.round(c.x), Math.round(c.z)])).toEqual(b.camps.map(c => [Math.round(c.x), Math.round(c.z)]));
    expect(a2.camps).toEqual(a.camps);
    for (const z of [a, b]) {
      expect(z.camps.length).toBeGreaterThanOrEqual(10);
      for (const c of z.camps) if (!c.cave) { expect(Math.abs(c.x)).toBeLessThan(WORLD.hw - 7); expect(Math.abs(c.z)).toBeLessThan(WORLD.hh - 7); expect(dungeonAt(z, c)).toBeUndefined(); }
      expect(z.dungeons.map(d => d.kind)).toEqual(['forest']); // (The Highbough Wilds, a zone like the rest: its one area, itself)
      expect(z.town?.wide).toBe(48); // (a settlement: the city is a zone of its own)
      expect(Math.hypot(z.flight.at.x - z.start.x, z.flight.at.z - z.start.z)).toBeLessThan(4);
    }
    // Each biome's zone too: the same from any seed.
    for (const k of ZONES.slice(1)) {
      const c = zone(zoneSeed(101, k)), d = zone(zoneSeed(202, k));
      expect(c.kind).toBe(k); expect(c.town?.givers).toHaveLength(3);
      expect([...c.dungeons[0].open].sort()).toEqual([...d.dungeons[0].open].sort());
    }
  });
});


describe('rage', () => {
  it('your swings give rage, and so does being hit; it never drains', () => {
    const s = sure(at(4, ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.enemies[0].cd = 99;
    expect(run(s, secs(0.4), k => ({ strike: k === 0 })).s.player.rage).toBeCloseTo(RAGE.swing * AUTO.shield.speed);
    const h = at(4, ['goblin', 0, -1.2]); h.fx = { dodge: -1, parry: -1, block: -1 }; h.enemies[0].cd = 0; h.enemies[0].token = true;
    const hr = run(h, secs(1.5));
    expect(hr.s.player.hp).toBeLessThan(100);
    expect(hr.s.player.rage).toBeGreaterThanOrEqual(RAGE.taken * (100 - hr.s.player.hp) / 100 - 0.01); // (and he hits back, which gives more)
    const k = arena(); k.player.rage = 50;
    expect(run(k, secs(60)).s.player.rage).toBe(50);
  });

  it('Battle Fury adds damage only at half rage or more', () => {
    const s = arena(); s.fx = talentFx({ battleFury: 3 });
    s.player.rage = 49; const low = mods(s).out;
    s.player.rage = 50; expect(mods(s).out).toBeCloseTo(low * 1.15);
  });
});

describe('talents', () => {
  it('a point every level from 10, as WoW\'s (51 by 60); rows of three, each opening after 5 points per row above (so a row opens all at once); some talents need every rank of one above', () => {
    expect(TALENTS.every(x => TALENTS.filter(y => y.tier === x.tier).length === 3)).toBe(true);
    expect(TALENTS.every(x => !x.level)).toBe(true); // (nothing on a row waits for a level of its own)
    expect(pointsAt(9)).toBe(0); expect(pointsAt(10)).toBe(1); expect(pointsAt(11)).toBe(2); expect(pointsAt(60)).toBe(51);
    expect(canLearn({}, 9, 'cruelty')).toBe(false); // no point before level 10
    expect(canLearn({}, 10, 'cruelty')).toBe(true); // the first at level 10
    expect(canLearn({ cruelty: 4 }, 20, 'flurry')).toBe(false); // row 2 needs 5 points above
    expect(canLearn({ cruelty: 2, toughness: 3 }, 20, 'flurry')).toBe(true); // (any of the rows above count)
    expect(canLearn({ cruelty: 2, toughness: 3 }, 14, 'flurry')).toBe(false); // (only five points by level 14)
    expect(talent('cleave')!.max).toBe(3);
    // Impale needs every rank of Cruelty.
    const base = { toughness: 5, flurry: 5, cleave: 3, bloodCraze: 2 };
    expect(canLearn({ ...base, cruelty: 4 }, 60, 'impale')).toBe(false);
    expect(canLearn({ ...base, cruelty: 5 }, 60, 'impale')).toBe(true);
    expect(canLearn({ cruelty: 5 }, 40, 'cruelty')).toBe(false);
    expect(validTalents({ cruelty: 2, whirlwind: 1 }, 24)).toEqual({ cruelty: 2 }); // (talents that went are given back)
  });

  it('there are more ranks than points, so the tree is a choice', () => {
    expect(TALENTS.reduce((a, t) => a + t.max, 0)).toBeGreaterThan(pointsAt(60));
  });

  it('talents do what they say', () => {
    const fx = talentFx({ toughness: 5, cruelty: 3 });
    expect(fx.hp).toBe(40); expect(fx.crit).toBeCloseTo(0.06);
    const s = newGame(1, 7, { level: 28, xp: 0, talents: { toughness: 5 } });
    expect(s.player.maxHp).toBe(100 + 40 + 53); // (level 28's Stamina)
  });

  it('Shockwave: Charge stuns everything near where you land', () => {
    const s = sure(at(4, ['brute', 0, -6], ['minion', 2.2, -6.5])); s.fx = { ...s.fx, ...talentFx({ shockwave: 1 }) };
    s.enemies[1].cd = 99;
    const r = run(s, secs(0.6), press('charge'));
    expect(r.events.some(e => e.type === 'shock')).toBe(true);
    expect(r.s.enemies[1].state).toBe('stunned');
  });

  it('Sweeping Strikes: Overpower hits everything around you', () => {
    const s = sure(at(lv(14), ['minion', 0, -1.6], ['minion', 0, 1.6])); s.fx = { ...s.fx, ...talentFx({ sweep: 1 }) };
    s.enemies.forEach(e => { e.hp = 999; e.cd = 99; });
    s.player.overpowerT = 1; s.player.rage = 50;
    const r = run(s, secs(0.5), press('overpower'));
    expect(r.events.filter(e => e.type === 'hit' && e.kind === 'overpower')).toHaveLength(2);
  });
});

describe('the guide in a biome\'s zone', () => {
  it('from the flight point, it finds the way over open ground to the lair, and every camp', () => {
    for (const seed of [7, 42]) for (const k of ZONES.slice(1)) {
      const z = zone(zoneSeed(seed, k));
      expect(standable(z, z.start)).toBe(true);
      for (const t of [z.lairs[k]!, ...z.camps]) {
        const r = route(z, z.start, [t]);
        expect(r, `${seed} ${k}`).not.toBeNull();
        for (const p of r!.way) expect(standable(z, p)).toBe(true);
      }
    }
  });
});

describe('fighting styles and weapon types', () => {
  const weapon = (kind: 'one' | 'two', w: 'sword' | 'axe' | 'mace' | 'spear', id = 1): Item => ({ id, kind, name: 'x', level: 1, weapon: w, damage: ratingFor(1), suffixes: [], stats: {} });

  it('two-handed and dual wield deal more and take more than weapon and shield', () => {
    const s = arena(); s.level = 18; s.kit = kitOf({ two: { id: 1, kind: 'two', name: 'x', level: 1, weapon: 'sword', damage: 10, suffixes: [], stats: {} }, off: { id: 2, kind: 'one', name: 'y', level: 1, weapon: 'sword', damage: 10, suffixes: [], stats: {} } });
    const at = (st: 'shield' | 'two' | 'dual') => { setStyle(s, st); const m = mods(s); return { out: m.out, taken: m.taken, parry: m.parry, block: m.blockChance }; };
    const sh = at('shield');
    for (const st of ['two', 'dual'] as const) {
      const x = at(st);
      expect(x.out, st).toBeGreaterThan(sh.out); expect(x.taken, st).toBeGreaterThan(sh.taken);
      expect(x.parry, st).toBeLessThan(sh.parry); expect(x.block, st).toBe(0);
    }
  });

  it('every style and weapon deals the same auto-attack damage over time', () => {
    const base = AUTO.shield.damage / AUTO.shield.speed;
    for (const style of ['shield', 'two', 'dual'] as const) for (const w of ['sword', 'axe', 'mace', 'spear'] as const) {
      const a = AUTO[style], wt = WEAPON_TYPES[w];
      const dps = a.damage * wt.speed / (a.speed * wt.speed) + (a.off ? a.off / a.speed : 0);
      expect(dps / base, `${style} ${w}`).toBeGreaterThan(0.98); expect(dps / base, `${style} ${w}`).toBeLessThan(1.02);
    }
  });

  it('the style button switches to the next style you have the weapons and the level for', () => {
    const s = arena(); s.kit = kitOf({ two: weapon('two', 'axe'), off: weapon('one', 'mace', 2) });
    expect(run(s, 2, k => ({ swap: k === 0 })).s.style).toBe('shield'); // (level 1: neither yet)
    s.level = STYLE_LEVEL.two;
    let r = run(s, 2, k => ({ swap: k === 0 }));
    expect(r.s.style).toBe('two'); expect(r.events.some(e => e.type === 'swapStyle')).toBe(true);
    r = run(r.s, 2, k => ({ swap: k === 0 })); expect(r.s.style, `${r.s.level} ${JSON.stringify(stylesOf(r.s.kit, r.s.level))}`).toBe('shield'); // (dual wield waits for level 30)
    r.s.level = STYLE_LEVEL.dual;
    r = run(r.s, 2, k => ({ swap: k === 0 })); r = run(r.s, 2, k => ({ swap: k === 0 })); expect(r.s.style).toBe('dual');
    expect(mods(r.s).offTime).toBeGreaterThan(0);
  });

  it('dual wield swings the off hand too, for half', () => {
    const s = at(18, ['brute', 0, -1.6]); s.kit = kitOf({ off: weapon('one', 'sword') }); setStyle(s, 'dual'); sure(s); s.enemies[0].hp = 99999; s.enemies[0].cd = 99;
    const r = run(s, secs(4), k => ({ strike: k === 0 }));
    expect(r.events.filter(e => e.type === 'swing' && e.hand === 'off').length).toBeGreaterThan(1);
  });

  it('two-handed swings catch a second enemy in reach for half; a spear reaches further', () => {
    const s = at(10, ['goblin', 0, -1.3], ['goblin', 0.9, -1.1]); s.kit = kitOf({ two: weapon('two', 'sword') }); setStyle(s, 'two'); sure(s); s.enemies.forEach(e => { e.hp = 999; e.cd = 99; }); // (sure after the style: it sets the effects afresh)
    expect(run(s, secs(0.4), k => ({ strike: k === 0 })).events.filter(e => e.type === 'hit')).toHaveLength(2);
    expect(mods((() => { const t = at(10); t.kit = kitOf({ two: weapon('two', 'spear') }); setStyle(t, 'two'); return t; })()).reach).toBeGreaterThan(mods(arena()).reach);
  });
});

describe('gear', () => {
  it('no two-handed weapons drop before level 18, when you can use them', () => {
    let seed = 5, two = 0;
    for (let k = 0; k < 400; k++) { let it; [it, seed] = rollItem(seed, 2, k, 'green', 17); if (it.kind === 'two') two++; }
    expect(two).toBe(0);
    for (let k = 0; k < 400; k++) { let it; [it, seed] = rollItem(seed, 2, k, 'green', 18); if (it.kind === 'two') two++; }
    expect(two).toBeGreaterThan(0);
  });
  it('drops favour the pieces you don\'t hold yet in the class dropping', () => {
    const have = { head: 5, shoulders: 5, chest: 5, hands: 5, legs: 5, one: 5, shield: 5, two: 5 } as const;
    let seed = 7, feet = 0, feet0 = 0;
    for (let k = 0; k < 600; k++) { let it; [it, seed] = rollItem(seed, 12, k, 'green', 20, 'knight', have); if (it.kind === 'feet') feet++; }
    seed = 7;
    for (let k = 0; k < 600; k++) { let it; [it, seed] = rollItem(seed, 12, k, 'green', 20, 'knight', { ...have, feet: 5 }); if (it.kind === 'feet') feet0++; }
    expect(feet).toBeGreaterThan(feet0 * 2);
  });
  it('no helms or shoulders drop before level 20, as WoW (Steve 2026-12-18)', () => {
    for (const cls of CLASSES) {
      let seed = 11, early = 0, late = 0;
      for (let k = 0; k < 300; k++) { let it; [it, seed] = rollItem(seed, 10, k, 'green', 19, cls, {}); if (it.kind === 'head' || it.kind === 'shoulders') early++; }
      for (let k = 0; k < 300; k++) { let it; [it, seed] = rollItem(seed, 18, k, 'green', 20, cls, {}); if (it.kind === 'head' || it.kind === 'shoulders') late++; }
      expect(early, cls).toBe(0); expect(late, cls).toBeGreaterThan(0);
    }
  });
  it('quests below level 10 reward Recruit\'s pieces you\'re missing', () => {
    const have: Partial<Record<string, number>> = {};
    let seed = 3;
    for (let k = 0; k < 6; k++) {
      let it; [it, seed] = rollItem(seed, 4, k, 'green', 4, 'knight', have, true);
      expect(bracketOf(it.level)).toBe(0); expect(have[it.kind]).toBeUndefined();
      have[it.kind] = 0;
    }
  });

  it('greens: within six item levels from the bottom of the mobs\' band, stats from the suffix, weapons with more', () => {
    let seed = 5;
    for (let k = 0; k < 200; k++) {
      const base = 1 + 5 * (k % 5);
      let it; [it, seed] = rollItem(seed, base, k);
      expect(it.level).toBeGreaterThanOrEqual(base);
      expect(it.level).toBeLessThan(base + 6);
      expect(Object.keys(it.stats).length).toBeGreaterThan(0);
      expect(it.name).toMatch(/ of /);
      expect(it.name.startsWith(BRACKETS_OF[ownerOf(it.kind, it.weapon, it.material)][bracketOf(it.level)])).toBe(true); // its class, by item level (every five)
      expect(it.suffixes).toHaveLength(1);
      if (it.kind === 'one' || it.kind === 'two' || it.kind === 'ranged') { expect(it.weapon).toBeDefined(); expect(it.damage).toBe(ratingFor(it.level)); }
      else if (it.kind !== 'quiver' && it.kind !== 'orb') expect(it.armour).toBe(armourFor(it.kind, it.level, it.material)); // (a quiver: its stats alone)
      if (it.kind === 'one') expect(it.weapon).not.toBe('spear'); // (spears are two-handed only)
    }
  });

  it('blues: two different suffixes, a name of their own, more points than a green', () => {
    let seed = 9; const names = new Set<string>();
    for (let k = 0; k < 120; k++) {
      let b, g; [b, seed] = rollItem(seed, 2, k, 'blue'); const s2 = seed; [g] = rollItem(s2, 2, k);
      expect(b.rarity).toBe('blue'); expect(b.name).not.toMatch(/ of /);
      expect(b.suffixes).toHaveLength(2); expect(b.suffixes[0]).not.toBe(b.suffixes[1]);
      names.add(b.name);
      const pts = (it: typeof b) => Object.values(it.stats).reduce((a, x) => a + x, 0);
      if (g.kind === b.kind && g.level === b.level) expect(pts(b)).toBeGreaterThan(pts(g));
    }
    expect(names.size).toBeGreaterThan(40);
  });

  it('a quest\'s reward is never a blue (Steve 2026-12-18: blues only from mobs)', () => {
    let blues = 0, n = 0;
    const base = newGame(1);
    for (let seed = 1; seed <= 300; seed++) {
      const s = structuredClone(base); s.seed = seed; s.givers[0] = { quest: 'ears', have: 6, status: 'done', where: 'forest' };
      const r = talkTo(s, 0);
      const drops = r.events.filter(e => e.type === 'pickup');
      if (!drops.length) continue;
      n++; expect(drops).toHaveLength(LOOT.quest);
      if (drops.some(e => e.type === 'pickup' && e.item.rarity === 'blue')) blues++;
    }
    expect(n).toBeGreaterThan(250);
    expect(blues).toBe(0);
    const s = arena(['chieftain', 0, -1.8]); s.enemies[0].hp = 1; // (not the quest's: just a strong mob)
    expect(run(s, secs(0.5), { strike: true }).events.some(e => e.type === 'drop' || e.type === 'bodyDrop')).toBe(false);
  });

  it('stats turn into effects; armour cuts hits; only the style in use counts its weapons', () => {
    const helm: Item = { id: 1, kind: 'head', name: 'Recruit\'s Helm of the Bear', level: 3, armour: 60, suffixes: ['of the Bear'], stats: { str: 2, sta: 3 } };
    const fx = itemFx(helm);
    expect(fx.hp).toBe(6); expect(fx.damage).toBeCloseTo(0.02); expect(fx.armour).toBe(60);
    const axe: Item = { id: 2, kind: 'two', name: 'Iron Greataxe of the Bull', level: 8, weapon: 'axe', damage: ratingFor(8), suffixes: ['of Strength'], stats: { str: 5 } };
    const kit = kitOf({ head: helm, two: axe });
    expect(Object.keys(kit.styles).sort()).toEqual(['shield', 'two']);
    const s = arena(['goblin', 0, -1.3]); s.kit = kit;
    setStyle(s, 'two'); expect(s.fx.damage).toBeCloseTo(0.07);
    setStyle(s, 'shield'); expect(s.fx.damage).toBeCloseTo(0.02); expect(s.fx.armour).toBe(60);
    // Armour (60, a lot for level 1) against a same-level hit: about a third off.
    s.fx = { ...s.fx, dodge: -1, parry: -1, block: -1 };
    const e = s.enemies[0]; e.state = 'windup'; e.t = 0.05;
    const before = s.player.hp, hurt = before - run(s, 10).s.player.hp;
    const gd = ENEMIES.goblin.damage * mobScale(1).damage;
    expect(hurt).toBeLessThan(gd * 0.8); expect(hurt).toBeGreaterThan(gd * 0.5);
  });

  it('every suffix gives one attribute or two different ones', () => {
    for (const s of SUFFIXES) { expect(s.stats.length).toBeGreaterThan(0); expect(new Set(s.stats).size).toBe(s.stats.length); }
  });

  it('foxes, stags and tallgrass striders leave you be till one of their camp is hit; wolves come for you', () => {
    for (const type of ['fox', 'stag', 'strider'] as EnemyType[]) {
      const s = arena([type, 0, -3], [type, 2, -4]); for (const e of s.enemies) e.state = 'idle';
      let r = run(s, secs(3));
      expect(r.s.enemies.every(e => e.state === 'idle'), type).toBe(true);
      expect(r.s.player.hp).toBe(r.s.player.maxHp);
      const f = r.s.enemies[0]; r.s.player.pos = { x: f.pos.x, z: f.pos.z + 1.3 }; f.hp = f.maxHp = 999; // (walked up to one, and struck)
      r = run(r.s, secs(3), { strike: true });
      expect(r.s.enemies.filter(e => e.state !== 'dead').every(e => e.state !== 'idle'), type).toBe(true); // (the whole camp comes)
    }
    const w = arena(['wolf', 0, -3]); w.enemies[0].state = 'idle';
    expect(run(w, secs(1)).s.enemies[0].state).not.toBe('idle');
  });

  it('camp mobs waiting for you pace about their spot, never far from it', () => {
    let s = arena(['goblin', 0, 0], ['wolf', 3, -1]);
    for (const e of s.enemies) e.state = 'idle';
    s.player.pos = { x: O.x, z: O.z + 30 }; // (out of their notice: they wait in their clearing)
    s = run(s, 1).s; for (const e of s.enemies) { e.home = { ...e.pos }; e.wander = undefined; } // (settled: out of any scenery they were put in)
    let far = 0, moved = false;
    for (let k = 0; k < 30; k++) {
      s = run(s, 60).s;
      for (const e of s.enemies) {
        expect(e.state).toBe('idle');
        const d = Math.hypot(e.pos.x - e.home.x, e.pos.z - e.home.z);
        far = Math.max(far, d); if (d > 0.3) moved = true;
      }
    }
    expect(moved).toBe(true);
    expect(far).toBeLessThanOrEqual((C3.area !== undefined ? SPREAD.wander : WANDER.radius) + 0.6); // (a little give: bodies push each other apart; a lone wanderer goes further)
  });
  it('some kills leave grey junk in the body, named for what it was, worth more the higher the mob; a boss always does', () => {
    let junk = 0;
    for (let seed = 1; seed <= 100; seed++) {
      const s = arena(['wolf', 0, -1.2]); s.seed = seed;
      const r = kill(s), d = r.events.find(e => e.type === 'bodyDrop' && e.item.kind === 'junk');
      if (!d || d.type !== 'bodyDrop') continue;
      junk++;
      expect(d.item.rarity).toBe('poor');
      expect(JUNK.find(j => j.match.test('wolf'))!.items.map(([n]) => n)).toContain(d.item.name);
      expect(d.item.value).toBeGreaterThan(0);
      expect(usable(r.s.cls, d.item)).toBe(false); // (worn nowhere: sold)
    }
    expect(junk).toBeGreaterThan(100 * MONEY.junkChance * 0.6); expect(junk).toBeLessThan(100 * MONEY.junkChance * 1.4);
    expect(sellPrice({ id: 1, kind: 'junk', name: 'x', level: 10, value: 33, suffixes: [], stats: {} })).toBe(33);
    expect(sellPrice({ id: 1, kind: 'head', name: 'x', level: 20, suffixes: [], stats: {}, rarity: 'blue' })).toBeGreaterThan(sellPrice({ id: 1, kind: 'head', name: 'x', level: 20, suffixes: [], stats: {} }));
  });
  it('the folk who carry money leave copper in the body, looted all at once with the rest; beasts carry none (Steve 2026-12-18)', () => {
    let coins = 0;
    for (let seed = 1; seed <= 60; seed++) {
      const s = arena(['woodbandit', 0, -1.2]); s.seed = seed;
      const r = killLoot(s), c = r.events.find(e => e.type === 'coin');
      if (!c || c.type !== 'coin') continue;
      coins++;
      expect(c.amount).toBeGreaterThan(0);
      expect(r.s.enemies.find(e => e.id === 1)?.coin ?? 0).toBe(0);
    }
    expect(coins).toBeGreaterThan(60 * MONEY.coinChance * 0.7);
    for (let seed = 1; seed <= 20; seed++) { const s = arena(['wolf', 0, -1.2]); s.seed = seed; expect(killLoot(s).events.some(e => e.type === 'coin')).toBe(false); }
  });
  it('a Wanted quest: the outlaw and his guard stand by his landmark as you come near; his body holds his head (Steve 2026-12-18)', () => {
    const s = there(take(newGame(3), 'wantedEdric', 0, 'plains'), 'plains'); s.enemies = [];
    const m = zone(s.worldSeed).marks!.find(m => m.kind === 'windmill')!;
    s.player.pos = { x: m.x + 30, z: m.z };
    let r = run(s, 2);
    const o = r.s.enemies.find(e => e.named === 'Edric Vane')!;
    expect(o).toBeTruthy();
    expect(r.s.enemies.filter(e => e.camp === o.camp)).toHaveLength(2);
    expect(Math.hypot(o.pos.x - m.x, o.pos.z - m.z)).toBeLessThan(m.r + 20);
    expect(objectives(r.s).some(p => Math.hypot(p.x - o.pos.x, p.z - o.pos.z) < 1)).toBe(true);
    // Slain and looted: the quest's done.
    r.s.player.pos = { x: o.pos.x, z: o.pos.z - 1.2 }; r.s.enemies = [o, ...r.s.enemies.filter(e => e !== o)];
    for (const e of r.s.enemies) e.state = 'chase';
    const k = killLoot(r.s);
    expect(k.events.some(e => e.type === 'questItem' && e.id === 'wantedEdric')).toBe(true);
    expect(k.s.givers[0].status).toBe('done');
    expect(zoneQuests(newGame(3), 'plains').some(q => q.id === 'wantedEdric')).toBe(true);
  });
  it('cleared camps sometimes give a green, in the last body to fall: looted, it is yours; with a full bag it stays in the body', () => {
    let drops = 0, full = false;
    const N = C3.area !== undefined ? 400 : 200; // (a lone wanderer drops SPREAD.loot × as often as a pack's camp: more tries for the odds)
    for (let seed = 1; seed <= N; seed++) {
      const s = arena(['goblin', 0, -1.2]); s.seed = seed;
      s.camps[CI].status = 'awake';
      const r = kill(s);
      expect(r.events.some(e => e.type === 'drop')).toBe(false); // (never on the ground)
      const d = r.events.find(e => e.type === 'bodyDrop' && e.item.kind !== 'junk'); // (grey junk aside: rollJunk)
      if (!d || d.type !== 'bodyDrop') continue;
      drops++;
      expect(r.s.enemies.find(e => e.id === d.id)?.items?.filter(i => i.kind !== 'junk')).toEqual([d.item]);
      expect(r.s.found).toHaveLength(0); // (not till looted)
      if (!full) {
        full = true;
        const f = run(structuredClone(r.s), 1, { loot: true, bagRoom: 0 });
        expect(f.events.some(e => e.type === 'bagFull')).toBe(true); expect(f.s.found).toHaveLength(0);
        expect(run(f.s, secs(CORPSE.fade + 1)).s.enemies.find(e => e.id === d.id)?.items?.filter(i => i.kind !== 'junk')).toHaveLength(1); // (it lies there, still holding it)
      }
      const p = run(r.s, 1, { loot: true });
      expect(p.events.filter(e => e.type === 'pickup' && e.item.kind !== 'junk')).toHaveLength(1);
      expect(p.s.found.filter(i => i.kind !== 'junk')).toHaveLength(1);
    }
    const chance = LOOT.campChance(arena(['goblin', 0, -1.2]).level) * (C3.area !== undefined ? SPREAD.loot : 1);
    expect(drops).toBeGreaterThan(N * chance * 0.5);
    expect(drops).toBeLessThan(N * chance * 1.6);
  }, 40000);
});

/** Fly from the town's flight master to a zone. */
const flyTo = (s: State, k: ZoneKind) => { s.player.pos = { ...zone(s.worldSeed).flight.at }; if (k !== 'town' && !zoneOpen(s, k)) { s.level = Math.max(s.level, ZONE_LEVEL[k as keyof typeof ZONE_LEVEL]); (s.recent.been ??= []).push(k as never); } // (up to the zone's level, and counted as been in: zoneLock)
  return land(s, k); };

describe('quests in every zone (Steve 2026-12-17)', () => {
  it('landing anywhere, its settlement\'s three givers each offer a quest of that zone; the quest zone\'s stay on offer', () => {
    const s = newGame(7, zoneSeed(7, 'town'), { level: 12, xp: 0 }), bonus = s.questZone;
    const other = ZONES.find(k => k !== bonus && ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] <= 12 && k !== 'plains')!;
    const r = flyTo(s, other), here = r.s.givers.filter(g => g.where === other);
    expect(here.length).toBe(3); expect(here.every(g => g.status === 'offer')).toBe(true);
    expect(new Set(here.map(g => g.at))).toEqual(new Set([0, 1, 2]));
    expect(r.s.givers.filter(g => g.where === bonus)).toHaveLength(3); // (the bonus zone's still waiting)
    expect(objectives(r.s)).toEqual(here.map(g => giverAt(r.s, r.s.givers.indexOf(g))));
    // Taken here and flown on: it goes with you; this zone's other offers don't.
    const k = r.s.givers.indexOf(here[0]); const t = talkTo(r.s, k).s;
    expect(t.givers[k].status).toBe('taken');
    const away = flyTo(t, 'town').s;
    expect(away.givers.filter(g => g.where === other).map(g => g.status)).toEqual(['taken']);
    const back = flyTo(away, other).s, again = back.givers.filter(g => g.where === other);
    expect(again).toHaveLength(3); expect(again.filter(g => g.status === 'taken')).toHaveLength(1);
    expect(new Set(again.map(g => g.quest)).size).toBe(3); // (none twice)
  });

  it('the quest zone\'s quests pay the table\'s XP; anywhere else two thirds of it', () => {
    const s = newGame(7, zoneSeed(7, 'town'), { level: 9, xp: 0 });
    const g = s.givers[0], other = { ...g, where: ZONES.find(k => k !== s.questZone)! };
    const full = questXpOf(s, questDef(s, g.quest).xp);
    expect(giverXp(s, g)).toBe(full);
    expect(giverXp(s, other)).toBe(questXpOf(s, questDef(s, g.quest).xp / QUEST.bonus));
    expect(giverXp(s, other) / full).toBeCloseTo(1 / 1.5, 1);
    s.givers[0] = { ...g, status: 'done', have: questDef(s, g.quest).need };
    const done = talkTo(s, 0).events.find(e => e.type === 'questDone');
    expect(done && done.type === 'questDone' && done.xp).toBe(full);
  });

  it('at most six quests on at once; one can be given up from the log, anywhere, and its giver offers it again', () => {
    const s = there(newGame(7, zoneSeed(7, 'town'), { level: 12, xp: 0 }));
    const filler = (n: number): Giver => ({ quest: QUESTS[n].id, have: 0, status: n % 2 ? 'taken' : 'done', where: 'jungle', at: n % 3 });
    s.givers.push(...[0, 1, 2, 3, 4, 5].map(filler));
    expect(questsOn(s)).toBe(QUEST.log);
    let r = talkTo(s, 0);
    expect(r.s.givers[0].status).toBe('offer'); expect(r.events.some(e => e.type === 'questLogFull')).toBe(true);
    r = run(home(r.s), 1, { abandon: 3 }); // (from the city)
    expect(r.s.givers[3].status).toBe('offer'); expect(r.s.givers[3].have).toBe(0);
    expect(r.events.some(e => e.type === 'questAbandon')).toBe(true);
    expect(questsOn(r.s)).toBe(QUEST.log - 1);
    r = talkTo(r.s, 0);
    expect(r.s.givers[0].status).toBe('taken');
    expect(run(r.s, 1, { abandon: 1 }).s.givers[1].status).toBe('offer'); // (only on offer: nothing to give up)
  });
});

describe('mob areas (WoW-style, Steve 2026-12-16)', () => {
  it('no packs: every wild zone is areas of one kind each, some ten of them wandering alone, spread apart', () => {
    for (const k of ZONES) {
      const z = zone(zoneSeed(3, k)), areas = new Map<number, typeof z.camps>();
      // (A planned zone's quiet ground has only a few lone wildlife, plans.ts LONE: its pockets are what count here.)
      for (const c of z.camps) if (c.area !== undefined) { expect(c.boss).toBeFalsy(); expect(c.enemies, k).toHaveLength(1); if (!c.lone) areas.set(c.area!, [...(areas.get(c.area!) ?? []), c]); }
      expect(areas.size, k).toBeGreaterThanOrEqual(8);
      const sizes = [...areas.values()].map(a => a.length);
      expect(sizes.filter(n => n >= SPREAD.count - 3).length, k).toBeGreaterThanOrEqual(areas.size * 0.65); // (the cove's shallows are tight; spread wider since 2026-12-18, a few areas run short of room)
      for (const a of areas.values()) {
        const tier = Math.max(...a.map(c => c.tier)); expect(a.every(c => c.tier === tier || c.tier === 0), k).toBe(true); // (those by the way in to the zone the easiest: WAY_IN)
        const near = a.map(c => Math.min(...a.filter(o => o !== c).map(o => Math.hypot(o.x - c.x, o.z - c.z))));
        expect(near.filter(d => d >= SPREAD.gap * 0.5).length, k).toBeGreaterThanOrEqual(a.length * (k === 'cove' || BY_WATER.includes(a[0].enemies[0]) ? 0.5 : 0.6)); // (mostly well apart; the cove's shore chunks are tight, and an area there only spreads out when its kind takes to the shallows; the murlocs keep to the water's edge)
      }
    }
  });
  it('pulling one brings only it (and any of its area that wandered within reach), not the next one along', () => {
    const s = flyTo(newGame(7, 7), 'plains').s, z = zone(s.worldSeed);
    // (A wanderer with room round it to come at it from a side where no other of its area can see you.)
    const ring = (c: { x: number; z: number }) => Array.from({ length: 16 }, (_, k) => ({ x: c.x + Math.sin(k / 16 * 6.28) * CAMP.aggro * 0.8, z: c.z + Math.cos(k / 16 * 6.28) * CAMP.aggro * 0.8 }));
    const sibOf = (c: typeof z.camps[number]) => z.camps.filter(o => o.area === c.area && o !== c);
    const clearOf = (c: typeof z.camps[number], p: { x: number; z: number }) => sibOf(c).slice(1).every(o => Math.hypot(o.x - p.x, o.z - p.z) > CAMP.aggro + 1);
    const c = z.camps.find(c => c.area !== undefined && !PASSIVE.includes(c.enemies[0]) && sibOf(c).length > 1 && ring(c).some(p => clearOf(c, p)))!, sib = sibOf(c);
    s.enemies = [c, ...sib].map((d, k): Enemy => ({ id: 900 + k, type: d.enemies[0], level: s.level, camp: d.id, home: { x: d.x, z: d.z }, pos: { x: d.x, z: d.z }, knock: { x: 0, z: 0 }, facing: 0,
      hp: 50, maxHp: 50, state: 'idle', t: 99, cd: 99, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 }));
    for (const x of s.camps) x.status = [c, ...sib].some(d => d.id === x.id) ? 'awake' : 'cleared';
    // One stands right beside it: it comes too; the rest, further off, stay.
    s.enemies[1].pos = { x: c.x + SPREAD.link * 0.5, z: c.z }; s.enemies[1].home = { ...s.enemies[1].pos };
    // (You come at it from the side away from the rest.)
    s.player.pos = ring(c).filter(p => clearOf(c, p))
      .sort((a, b) => Math.min(...sib.map(o => Math.hypot(o.x - b.x, o.z - b.z))) - Math.min(...sib.map(o => Math.hypot(o.x - a.x, o.z - a.z))))[0];
    const r = run(s, 2).s;
    expect(r.enemies[0].state).toBe('chase'); expect(r.enemies[1].state).toBe('chase');
    expect(r.enemies.slice(2).every(e => e.state === 'idle' || Math.hypot(e.pos.x - c.x, e.pos.z - c.z) < SPREAD.link + 1)).toBe(true);
  });
});

describe('zones', () => {
  it("the Plaguelands' skeletons and the rotting dead lie in the ground (out of reach) until you come close, then all get up", () => {
    const s = flyTo(newGame(7, 7), 'plague').s, z = zone(s.worldSeed), crypt = z.dungeons[0];
    const camp = z.camps.find(k => k.enemies.every(e => ['zombie', 'ghoul'].includes(e)))!;
    // Somewhere open, near enough to wake the camp but not to stir it.
    const spot = [...crypt.open].map(k => k.split(',').map(Number)).map(([cx, cz]) => ({ x: (cx + 0.5) * 4, z: (cz + 0.5) * 4 }))
      .find(p => { const d = Math.hypot(p.x - camp.x, p.z - camp.z); return d > AWAKEN.range + 5 && d < CAMP.wake - 2 && z.camps.every(c => Math.hypot(p.x - c.x, p.z - c.z) > AWAKEN.range + 5); })!;
    s.player.pos = spot;
    s.enemies = [];
    let r = run(s, 2);
    const mine = r.s.enemies.filter(e => e.camp === camp.id);
    expect(mine.length).toBe(camp.enemies.length);
    expect(mine.every(e => e.state === 'lying')).toBe(true);
    expect(r.events.some(e => e.type === 'awaken')).toBe(false);
    // Walk up: they all start to get up, and stand ready once the awakening is done.
    r.s.player.pos = { x: camp.x, z: camp.z + AWAKEN.range - 1 };
    r = run(r.s, 2);
    const ids = new Set(mine.map(e => e.id)); // (a neighbouring wanderer may get up too)
    expect(r.events.filter(e => e.type === 'awaken' && ids.has(e.id))).toHaveLength(camp.enemies.length);
    expect(r.s.enemies.filter(e => e.camp === camp.id).every(e => e.state === 'spawn')).toBe(true);
    r = run(r.s, secs(AWAKEN.time + AWAKEN.stagger + 0.2));
    expect(r.s.enemies.filter(e => e.camp === camp.id).every(e => e.state !== 'lying' && e.state !== 'spawn')).toBe(true);
  });

  it('each biome is a zone of its own, as big as the forest: dozens of camps of its own mobs, harder further from the flight point, all reachable from it', () => {
    const MOBS: Record<string, string[]> = {
      cave: ['goblin', 'hobgoblin', 'goblincaster', 'rat', 'spider', 'bat', 'nightwing', 'spikeooze', 'mushnub', 'mushbrute', 'kobold', 'rockcaller', 'rockelemental', 'trogg', 'troggcaster'], swamp: ['wasp', 'snake', 'serpent', 'frog', 'ooze', 'tarooze', 'mirefin', 'murloc', 'tideseer', 'crocolisk', 'orc', 'orccaster', 'fencreeper', 'whelp', 'drake', 'raptor'], desert: ['airelemental', 'scorpid', 'silithid', 'silithidreaver', 'silithidwasp', 'bandit', 'prickling', 'thornhulk', 'raptor', 'sandtroll', 'sandtrollhexer', 'vulture', 'roc', 'ogre', 'ogremage', 'hyena'],
      snow: ['snowling', 'raider', 'yeti', 'gnome', 'sparkwright', 'radguard', 'bear', 'icetroll', 'icetrollhexer', 'furbolg', 'furbolgshaman', 'chimaera', 'frostsaber', 'moonkin', 'moonkincaster'], peaks: ['whelp', 'drake', 'golemling', 'golem', 'drakonid', 'drakonidcaster', 'ironguard', 'firebinder', 'orc', 'orccaster', 'blackwhelp', 'blackdrake', 'blackdrakonid', 'blackflamecaller', 'ogre', 'ogremage'], haunted: ['bat', 'nightwing', 'mossflayer', 'mosscannibal', 'cryptfiend', 'mossflayer', 'mosscannibal', 'plaguehound', 'grub', 'grubdevourer', 'abomination', 'abomspewer', 'gargoyle', 'plaguebear', 'plagueboar', 'worg', 'worgen', 'worgencaster', 'banshee', 'gravewarden', 'plaguebrewer', 'necromancer', 'deathstalker', 'ghost', 'wraith', 'witch', 'bat', 'zombie', 'ghoul', 'minion', 'archer', 'skelmage', 'brute', 'spider'], plains: ['harvestgolem', 'harvestwatcher', 'boar', 'wolf', 'woodbandit', 'banditmage', 'gnoll', 'gnollmystic', 'gnollbrute', 'kobold', 'rockcaller', 'murloc', 'tideseer'], barrens: ['thunderlizard', 'lion', 'lioness', 'strider', 'kodo', 'centaur', 'centaurcaster', 'centaurbrute', 'hyena', 'raptor', 'quilboar', 'earthcaller', 'harpy', 'harpycaster'],
      jungle: ['tiger', 'tribal', 'birb', 'armabee', 'monkroose', 'troll', 'trollaxe', 'trollhexer', 'panther', 'gorilla', 'silverback', 'basilisk', 'raptor', 'goblin', 'goblincaster', 'hobgoblin', 'shredder', 'buccaneer', 'magus'], hinterlands: ['foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'gryphon', 'owlbeast', 'silvermane', 'ogre', 'ogremage', 'jadeooze', 'footpad', 'shadowmage', 'raptor'], crater: ['velociraptor', 'trex', 'sailback', 'pterrordax', 'tarooze', 'tarbeast', 'golemling', 'golem', 'gorilla', 'silverback', 'triceratops', 'stegosaurus', 'parasaurolophus', 'apatosaurus', 'silithid', 'silithidreaver', 'silithidwasp'], crypt: ['minion', 'archer', 'skelmage', 'brute', 'zombie', 'ghoul', 'ghost', 'wraith'], plague: ['crusader', 'inquisitor', 'zombie', 'ghoul', 'minion', 'archer', 'skelmage', 'brute', 'plaguebear', 'plagueboar', 'plaguehound', 'gargoyle', 'abomination', 'abomspewer', 'grub', 'cryptfiend'],
      cove: ['giant', 'buccaneer', 'magus', 'crab', 'corsair', 'finback', 'jawbrute', 'drowned', 'gunner', 'tentacle', 'naga', 'nagacaster', 'waterelemental', 'turtle', 'makrura', 'makrurabrute', 'satyr', 'satyrcaster'], canyons: ['trogg', 'troggcaster', 'rockelemental', 'goblin', 'goblincaster', 'hobgoblin', 'shredder', 'chimaera', 'giant', 'chimaera', 'kodo', 'chimaera', 'basilisk', 'windserpent', 'skycoil', 'harpy', 'harpycaster', 'tauren', 'taurencaster', 'canyonwolf', 'centaur', 'centaurcaster', 'centaurbrute'], moonwood: ['apparition', 'faerie', 'owl', 'dryad', 'dryadthorn', 'hippogryph', 'nightelf', 'nightelfdruid', 'spiderlurker', 'furbolg', 'furbolgshaman', 'moonkin', 'moonkincaster', 'stag', 'fox', 'wolf', 'orc', 'orccaster'], felwood: ['bogbeast', 'dreadlord', 'infernal', 'felhound', 'satyr', 'satyrcaster', 'satyrrogue', 'imp', 'succubus', 'felguard', 'pactwarlock', 'pactenforcer', 'voidwalker', 'deadfurbolg'] };
    for (const seed of [7, 101]) {
      for (const k of ZONES.slice(1)) {
        const z = zone(zoneSeed(seed, k)), c = z.dungeons[0];
        expect(z.dungeons).toHaveLength(1); expect(c.kind).toBe(k);
        expect((c.box.cx1 - c.box.cx0 + 1) * 4).toBe(WORLD.hw * 2); // (the whole grid)
        expect(z.camps.length).toBeGreaterThanOrEqual(40);
        expect(new Set(z.camps.map(x => x.tier))).toEqual(new Set([0, 1, 2, 3]));
        // Everything inside is reachable from where you land.
        const key = (p: { x: number; z: number }) => `${Math.floor(p.x / 4)},${Math.floor(p.z / 4)}`;
        const seen = new Map([[key(c.start), 0]]), todo = [key(c.start)];
        for (let i = 0; i < todo.length; i++) {
          const [x, y] = todo[i].split(',').map(Number);
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = `${x + dx},${y + dy}`; if (c.open.has(n) && !seen.has(n)) { seen.set(n, seen.get(todo[i])! + 1); todo.push(n); } }
        }
        // Harder further off: the nearest camps (on foot) the easiest.
        const near = [...z.camps].sort((a, b) => (seen.get(key(a)) ?? 1e9) - (seen.get(key(b)) ?? 1e9)).slice(0, 3);
        expect(near.every(x => x.tier <= 1), `${seed} ${k} ${JSON.stringify(near.map(x => [x.tier, x.enemies[0], Math.round(x.x), Math.round(x.z)]))}`).toBe(true);
        for (const x of [...z.camps, z.lairs[k]!, z.flight.land]) expect(seen.has(key(x)), `${seed} ${k}`).toBe(true);
        if (k === 'peaks') { expect(c.lava.size).toBeGreaterThan(50); for (const l of c.lava) expect(c.open.has(l)).toBe(false); for (const x of z.camps) expect(c.lava.has(key(x))).toBe(false); }
        if (k === 'swamp') { expect(c.water.size).toBeGreaterThan(50); for (const w of c.water) expect(c.open.has(w)).toBe(true); }
        if (k === 'cove') {
          // The sea along the south and west and in lagoons (not walkable), the shallows along it (walkable), the water elementals out in
          // the shallows, and the naga's camps half in them, half on the sand (the pirates left with their shacks, 2026-12-14).
          expect(c.lava.size).toBeGreaterThan(400); for (const l of c.lava) expect(c.open.has(l)).toBe(false);
          for (let cx = c.box.cx0; cx <= c.box.cx1; cx++) expect(c.lava.has(`${cx},${c.box.cz1}`)).toBe(true);
          for (let cz = c.box.cz0; cz <= c.box.cz1; cz++) expect(c.lava.has(`${c.box.cx0},${cz}`)).toBe(true);
          expect(c.water.size).toBeGreaterThan(100); for (const w of c.water) expect(c.open.has(w)).toBe(true);
          const elem = z.camps.filter(x => x.enemies.includes('waterelemental'));
          expect(elem.length).toBeGreaterThan(5); expect(elem.filter(x => c.water.has(key(x))).length).toBeGreaterThan(elem.length * 0.6);
          const naga = z.camps.filter(x => x.enemies.includes('naga'));
          expect(naga.length).toBeGreaterThan(5); expect(naga.filter(x => c.water.has(key(x))).length).toBeGreaterThan(naga.length * 0.3);
          for (const b of c.built) expect(c.open.has(b)).toBe(false);
        }
        if (k === 'canyons') {
          // Laid out from its hand-built chunks (Steve, 2026-12-16): a maze of canyons between red rock, the landing on
          // the south edge, the road through every chunk, chasms you can't walk into, and every landmark in.
          const inside = (c.box.cx1 - c.box.cx0 + 1) * (c.box.cz1 - c.box.cz0 + 1);
          expect(c.open.size).toBeLessThan(inside * 0.8);
          expect(c.chunks!.placed).toHaveLength(20);
          expect(c.chunks!.placed.find(p => p.id === 'settle')!.j).toBe(3);
          expect(c.road!.size).toBeGreaterThan(200); for (const r of c.road!) expect(seen.has(r)).toBe(true);
          for (const l of c.chasm!) { expect(c.open.has(l)).toBe(false); expect(c.lava.has(l)).toBe(true); }
          expect(new Set(z.marks!.map(m => m.kind))).toEqual(new Set(['roost', 'greattotem', 'wolfden', 'kodograve', 'crystals', 'digsite', 'greatlift', 'racetrack']));
          expect(z.camps.some(x => x.enemies.includes('harpy'))).toBe(true);
        }
        expect(z.camps.flatMap(x => x.enemies).every(e => MOBS[k].includes(e)), k).toBe(true);
      }
      const f = zone(seed);
      expect(f.camps.flatMap(k => k.enemies).every(e => ['treant', 'treantcaster', 'hippogryph', 'faerie', 'wolf', 'woodbandit', 'banditmage', 'ogre', 'ogremage', 'stag', 'fox', 'gnoll', 'gnollmystic', 'gnollbrute', 'yeti', 'gorilla', 'silverback'].includes(e))).toBe(true);
      // Wild beasts keep to their own packs: no wolf, stag or fox in with goblins or bandits.
      for (const k of f.camps) if (k.enemies.some(e => ['shredder', 'goblin', 'goblincaster', 'hobgoblin', 'woodbandit', 'banditmage', 'ogre', 'ogremage', 'gnoll', 'gnollmystic', 'gnollbrute'].includes(e))) expect(k.enemies.some(e => ['wolf', 'stag', 'fox'].includes(e)), k.enemies.join()).toBe(false);
    }
  });

  it('the flight master flies you to any zone (only from beside him), laid out afresh every time; you land by its own, its camps asleep, its name comes up; the Hearthstone (or a flight) brings you home to the same town', () => {
    const town = zoneSeed(5, 'town'), s = newGame(5, town); s.player.pos = { ...zone(s.worldSeed).flight.at, z: zone(s.worldSeed).flight.at.z + 12 };
    expect(land(s, 'jungle').s.worldSeed).toBe(town); // (too far from him)
    for (const k of ZONES) {
      let r = flyTo(newGame(5, town, { level: 30, xp: 0, recent: { zones: [], quests: [], been: [...ZONES] as never } }), k); // (level 30, been everywhere: every zone open)
      const z = zone(r.s.worldSeed);
      expect(z.kind).toBe(k); expect(r.events.some(e => e.type === 'flew' && e.to === k && e.name === z.name)).toBe(true);
      expect(r.s.player.pos).toEqual(z.flight.land);
      expect(r.s.camps).toHaveLength(z.camps.length); expect(r.s.camps.filter(c => c.status !== 'dormant').length).toBeLessThan(40); // (only those near enough to wake)
      const landed = r.events; r = run(r.s, secs(0.5));
      expect([...landed, ...r.events].some(e => e.type === 'cave' && e.name === z.town!.name)).toBe(true); // (its settlement)
      // On to another zone, and the Hearthstone home.
      const on = ZONES.find(x => x !== k)!;
      r = land(r.s, on); expect(zone(r.s.worldSeed).kind).toBe(on);
      r = land(r.s, 'town'); expect(r.s.worldSeed).toBe(town);
    }
    { // (Out in a zone, the Hearthstone brings you to the inn it's set to: here the city's.)
      const c = flyTo(newGame(5, town), 'jungle').s; c.enemies = []; c.recent.home = 'town';
      const r = run(c, secs(HEARTH.cast + 0.5), (n: number) => ({ hearth: n === 0 }));
      expect(r.s.worldSeed).toBe(town);
      expect(Math.hypot(r.s.player.pos.x - townOf(r.s).hearth.x, r.s.player.pos.z - townOf(r.s).hearth.z)).toBeLessThan(1.5);
    }
    { // (Every settlement has an inn; by its tavern, the innkeeper sets your Hearthstone there, and it brings you back
      // there from anywhere after (Steve 2026-12-18). Away from it, nothing.)
      for (const k of ZONES) for (const b of ['t_tavern_', 't_market_']) expect(zone(zoneSeed(town, k)).town!.pieces.filter(q => q.kind.startsWith(b)), `${k} ${b}`).toHaveLength(1); // (an inn, and a market: the only place to sell)
      let c = flyTo(newGame(5, town), 'snow').s; c.enemies = [];
      expect(homeOf(c)).toBe('plains');
      expect(step(c, { move: { x: 0, z: 0 }, strike: false, setHome: true }).state.recent.home).toBeUndefined(); // (by the flight master: no inn near)
      const tav = zone(c.worldSeed).town!.pieces.find(q => q.kind.startsWith('t_tavern_'))!;
      c.player.pos = { ...zone(c.worldSeed).town!.hearth }; expect(innNear(c)).toBe(tav);
      const set = step(c, { move: { x: 0, z: 0 }, strike: false, setHome: true });
      expect(set.state.recent.home).toBe('snow'); expect(set.events.some(e => e.type === 'homeSet' && e.at === 'snow' && e.name === SETTLEMENT_NAME.snow)).toBe(true);
      c = flyTo(set.state, 'desert').s; c.enemies = [];
      const r = run(c, secs(HEARTH.cast + 0.5), (n: number) => ({ hearth: n === 0 }));
      expect(zone(r.s.worldSeed).kind).toBe('snow');
      expect(inTown(homeTown(r.s), r.s.player.pos)).toBe(true);
      expect(newGame(5, town, { recent: r.s.recent } as never).recent.home).toBe('snow'); // (kept with the character)
    }
    // The same zone twice: the same map each time (its plan: Steve 2026-12-17); and the flight master flies you home too.
    const a = flyTo(newGame(5, town), 'plains').s, b = flyTo(flyTo(a, 'town').s, 'plains').s;
    expect(flyTo(structuredClone(a), 'town').s.worldSeed).toBe(town);
    expect(b.worldSeed).toBe(a.worldSeed); expect(zone(b.worldSeed).kind).toBe('plains');
    expect(zone(b.worldSeed).camps.map(c => c.x)).toEqual(zone(a.worldSeed).camps.map(c => c.x));
  }, 20000); // (lays out every zone in turn)

  it('flown to, a quest\'s zone has enough of its mobs (a few layouts tried for one that does)', () => {
    let short = 0;
    for (let seed = 1; seed < 25; seed++) {
      const s = newGame(seed, zoneSeed(seed, 'town'));
      for (const g of s.givers) {
        const q = questDef(s, g.quest);
        if (!killQuest(q)) continue; // (things in the world, an errand: no mobs needed)
        const t = structuredClone(s); t.givers = [{ ...g, status: 'taken' }];
        const r = flyTo(t, g.where), most = Math.max(...zoneAreas(r.s.worldSeed).map(a => a.filter(e => q.from.includes(e)).length));
        expect(zone(r.s.worldSeed).kind).toBe(g.where);
        if (most < q.need / q.chance) short++;
      }
    }
    expect(short).toBe(0);
  }, 30000);

  it('a giver\'s quests are of the camps at your level (RAMP, Steve: "based on my current level")', () => {
    const s0 = newGame(3, zoneSeed(3, 'town'));
    // (At a zone's entry level: its easiest camps, every zone.)
    for (const k of ZONES) {
      const sd = zoneSeed(s0.townSeed, k), qs = zoneQuests(s0, k, sd), s = structuredClone(s0);
      Object.assign(s, { questZone: k, zoneQuests: [], givers: [], quests: 5, level: ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] });
      for (let n = 0; n < 3; n++) { const id = freshQuest(s, k)!; s.zoneQuests!.push(id); expect(questTier(qs.find(q => q.id === id)!, sd), `${k} ${id}`).toBe(0); }
    }
    // (Higher: the camps of your level, back in a zone you've outgrown too (not level 1 boars).)
    for (const [k, level, want] of [['plains', 12, 3], ['haunted', 13, 1], ['haunted', 16, 2]] as const) {
      const sd = zoneSeed(s0.townSeed, k), qs = zoneQuests(s0, k, sd), s = structuredClone(s0);
      Object.assign(s, { questZone: k, zoneQuests: [], givers: [], quests: 5, level });
      for (let n = 0; n < 3; n++) { const id = freshQuest(s, k)!; s.zoneQuests!.push(id); const q = qs.find(x => x.id === id)!; if (killQuest(q)) expect(questTier(q, sd), `${k} ${level} ${id}`).toBeGreaterThanOrEqual(n < 2 ? want : want - 1); }
    }
  }, 30000);

  it('a giver\'s next quest is never on the mobs of the one before (Steve: "slay kobolds then next loot candle sticks")', () => {
    const s0 = newGame(3, zoneSeed(3, 'town'));
    let checked = 0;
    for (const k of ZONES) {
      const qs = zoneQuests(s0, k).filter(q => killQuest(q));
      for (const level of [ZONE_LEVEL[k as keyof typeof ZONE_LEVEL], ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] + 6]) for (const prev of qs) for (let n = 0; n < 4; n++) {
        const s = structuredClone(s0);
        Object.assign(s, { questZone: k, zoneQuests: [prev.id], givers: [], quests: 5, level, seed: n * 7919 + 1 });
        const id = freshQuest(s, k, undefined, { prev });
        if (!id) continue;
        const q = QUESTS.find(x => x.id === id)!;
        expect(q.from.filter(e => prev.from.includes(e)), `${k} L${level} ${prev.id} -> ${q.id}`).toEqual([]);
        checked++;
      }
    }
    expect(checked).toBeGreaterThan(100);
    // (The Goldmeadows' first quests: no flowers to pick (Steve 2026-12-19), and kobolds by Lionsford as well as boars.)
    const plains = zoneQuests(s0, 'plains'), sd = zoneSeed(s0.townSeed, 'plains');
    expect(plains.map(q => q.id)).not.toContain('meadowbloom');
    expect(plains.filter(q => q.kind === 'slay' && questTier(q, sd) === 0).map(q => q.id).sort()).toEqual(['chiefBoars', 'chiefKobolds']);
  }, 60000);

  it('a quest names its zone: only kills there count, and away from it the guide leads to the flight master', () => {
    const s = take(arena(['canyonwolf', 0, -1.2]), 'dustpelts', 0, 'canyons');
    expect(objectives(s)).toEqual([zone(s.worldSeed).flight.at]);
    s.enemies[0].hp = 1;
    expect(run(s, secs(5), { strike: true }).s.givers[0].have).toBe(0); // (a canyon wolf in the forest doesn't count)
    const r = flyTo(take(newGame(1, 7), 'dustpelts', 0, 'canyons'), 'canyons'), z = zone(r.s.worldSeed);
    expect(objectives(r.s).length).toBeGreaterThan(1); // (the canyons' wolf packs: fewer as more kinds share the canyons)
    for (const o of objectives(r.s)) expect(z.camps.some(c => c.x === o.x && c.z === o.z && c.enemies.includes('canyonwolf')) || r.s.enemies.some(e => e.type === 'canyonwolf' && e.pos.x === o.x && e.pos.z === o.z)).toBe(true); // (a pack by the landing may already be up and about)
    // Done there: back to its giver, in the canyons' settlement.
    r.s.givers[0].status = 'done';
    expect(objectives(r.s)).toEqual([giverAt(r.s, 0)]);
  });

  it('the rock is solid: you can\'t walk out of the cave\'s open cells', () => {
    const s = flyTo(newGame(1), 'cave').s, c = zone(s.worldSeed).dungeons[0];
    for (const dir of [{ x: 1, z: 0 }, { x: -1, z: 0 }, { x: 0, z: 1 }]) {
      const p = run(structuredClone(s), secs(4), { move: dir }).s.player.pos;
      expect(c.open.has(`${Math.floor(p.x / 4)},${Math.floor(p.z / 4)}`)).toBe(true);
    }
  });

  it('each zone\'s boss waits in its far room with two of its toughest, only for his own quest, only in his own zone', () => {
    for (const k of ZONES.slice(1)) {
      const q = QUESTS.find(x => x.kind === 'boss' && x.ground === k)!;
      if (!q || q.off) continue; // (not rebuilt WoW-style yet, so not offered)
      const s = flyTo(take(newGame(1, 7), q.id), k).s, z = zone(s.worldSeed);
      s.camps.forEach(c => { c.status = 'cleared'; c.timer = 999; });
      s.player.pos = { ...z.lairs[k]! };
      const r = run(s, 2);
      const boss = r.s.enemies.find(e => e.id === r.s.boss)!;
      expect(boss.type).toBe(BOSSES[k].boss);
      expect(r.s.enemies.filter(e => e.type === BOSSES[k].escort && e.camp === 0)).toHaveLength(2);
      expect(Math.hypot(z.lairs[k]!.x - z.start.x, z.lairs[k]!.z - z.start.z)).toBeGreaterThan(100); // (far off)
    }
    const s = take(newGame(1, 7), 'bossCave'); s.player.pos = { ...zone(7).lairs.forest! };
    expect(run(s, 2).s.boss).toBeNull();
  });
});

describe('levelling pace', () => {
  it('the first levels come quickly; then a grind: about three pairs of quests a level up to level 22, more after', () => {
    expect(xpToNext(1)).toBeLessThanOrEqual(8 * 4 * XP.goblin); // (a few camps of goblins to level 2)
    // A pair of quests at the run level meant for you (one of each kind): their XP, the Chieftain and the kills they take
    // (about need / chance of each quest's mobs, plus as many others on the way), at that run level's XP.
    const collect = QUESTS[1], chief = QUESTS.find(q => q.id === 'chiefGoblins')!;
    const pairXp = (level: number) => {
      const n = Math.min(5, Math.floor((pace(level) - 1) / 6) + 1), kills = 2 * (collect.need / collect.chance + chief.need);
      return (collect.xp + chief.xp + XP.chieftain + kills * XP.goblin) * runScale(n).xp;
    };
    const runs = (level: number) => xpToNext(level) / pairXp(level);
    for (let l = 11; l <= 22; l++) { expect(runs(l), `level ${l}`).toBeGreaterThan(1.1 * LEVELLING.times); expect(runs(l), `level ${l}`).toBeLessThan(2.4 * LEVELLING.times); } // (each level LEVELLING.times as long as one was at the same pace: Steve 2026-12-18, levels were too quick)
    expect(runs(24)).toBeGreaterThan(runs(22) * 0.95);
    expect(runs(40)).toBeGreaterThan(runs(22) * 1.4);
    expect(runs(56)).toBeGreaterThan(runs(40));
  });

  it('kills give little XP: the quest is most of a run', () => {
    const q = QUESTS[1], kills = 2 * q.need / q.chance;
    expect(kills * XP.goblin).toBeLessThan(q.xp / 2);
  });

  it('every map\'s first quests are ones their zones have the mobs for, and the guide arrow always points to the nearest of their mobs', () => {
    for (const seed of [7, 101, 202, 303]) {
      const s = newGame(seed, seed);
      expect(s.questZone).toBe('plains'); expect(s.givers.every(g => g.where === 'plains')).toBe(true); // (a new character's first in the starting zone)
      for (const g of s.givers) {
        const q = QUESTS.find(x => x.id === g.quest)!;
        if (!killQuest(q)) continue; // (objects, places and errands want no mobs)
        expect(Math.max(...zoneAreas(zoneSeed(seed, g.where)).map(a => a.filter(e => q.from.includes(e)).length))).toBeGreaterThanOrEqual(q.need / q.chance);
      }
      expect(objective(s)).not.toBeNull(); // (shown from the start, to find them)
      expect(objective(take(s, s.givers[0].quest))).not.toBeNull();
    }
    const s = take(arena(['goblin', 0, -1.4]), 'ears');
    s.enemies[0].hp = 999; s.enemies[0].maxHp = 999; s.enemies[0].cd = 99;
    let r = run(s, secs(0.3), { strike: true });
    expect(objective(r.s)!.target).toEqual(r.s.enemies[0].pos); // fighting one: it still points to it (the screen hides it when it's in view)
  });

  it('mob levels, as in WoW: the gap to yours colours its level and changes the fight both ways (and the XP)', () => {
    expect(con(1, 11)).toBe('grey'); expect(con(2, 11)).toBe('green'); expect(con(8, 11)).toBe('green');
    expect(con(9, 11)).toBe('white'); expect(con(13, 11)).toBe('white'); expect(con(14, 11)).toBe('red');
    expect(con(20, 11)).toBe('red'); expect(con(21, 11)).toBe('skull');
    expect(dealtBy(10, 10)).toBe(1); expect(takenFrom(10, 10)).toBe(1);
    expect(dealtBy(5, 10)).toBeGreaterThan(1.7); expect(takenFrom(5, 10)).toBeLessThan(0.6); // green: easy
    expect(dealtBy(15, 10)).toBeLessThan(0.6); expect(takenFrom(15, 10)).toBeGreaterThan(1.7); // red: hard
    expect(dealtBy(25, 10)).toBe(MOB.dealt[0]); expect(takenFrom(25, 10)).toBe(MOB.taken[1]); // skull: no chance
    const at = (level: number, mob: number) => {
      const s = newGame(1, 7, { level, xp: 0 });
      // (Out in the arena, not inside the settlement's walls where it would evade; nothing else about, the zone explored.)
      s.recent.explored = { [zone(s.worldSeed).kind]: placesOf(zone(s.worldSeed)).map((_, k) => k) }; for (const c of s.camps) { c.status = 'cleared'; c.timer = 999; }
      s.player.pos = { ...O };
      const p = s.player.pos; s.enemies = [{ id: 900, type: 'brute', level: mob, camp: 0, home: { ...p }, pos: { x: p.x, z: p.z - 1.6 }, knock: { x: 0, z: 0 }, facing: 0, hp: 1, maxHp: 130, state: 'chase', t: 0, cd: 99, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 }];
      return run(s, secs(6), { strike: true }).s.xpRun;
    };
    expect(at(5, 5)).toBe(Math.round(XP.brute * mobScale(5).xp));
    expect(at(5, 8)).toBeGreaterThan(at(5, 5)); // higher: more
    expect(at(10, 5)).toBeLessThan(Math.round(XP.brute * mobScale(5).xp)); // lower: less
    expect(at(15, 5)).toBe(0); // grey: none
    // Farming a lower run's quests isn't worth it: a quest two run levels down (grey) gives a twentieth, one run level
    // down (green) well under half.
    expect(xpFor(3, 14, true)).toBe(MOB.greyQuest);
    expect(xpFor(4, 14 + 1, true)).toBeLessThan(0.5);
  });

  it('a fight with a mob of your own level is about the same at every level (Easy\'s a little below you, Hard\'s above), gentler for a new character', () => {
    // Hits for a goblin of your level on the difficulty, by a character of `me` level with a weapon of his level (combo damage).
    const hits = (me: number, difficulty = NORMAL) => {
      const s = newGame(1, 7, { level: me, xp: 0, difficulty, kit: kitOf({ main: { id: 1, kind: 'one', name: 'x', level: me, weapon: 'sword', damage: ratingFor(me), suffixes: [], stats: {} } }) }), lv = mobBase(me, difficulty);
      return ENEMIES.goblin.hp * mobScale(lv).hp / (mods(s).out * dealtBy(lv, me) * 12);
    };
    for (const l of [24, 36, 48, 60]) expect(hits(l)).toBeCloseTo(hits(16), 0);
    expect(hits(2)).toBeLessThan(hits(16) * 0.9); expect(hits(9)).toBeLessThan(hits(16) * 0.8); // (mobs of levels 1–9 gentler, to learn on)
    expect(hits(32, 0)).toBeLessThan(hits(32)); expect(hits(32, 2)).toBeGreaterThan(hits(32)); // (Easy, Hard)
  });

});

describe('difficulty', () => {
  it('the mobs keep their zone\'s levels whatever yours (Steve 2026-12-18): Easy two below, Hard two above; Normal by default', () => {
    expect(DIFFICULTY.map(d => d.name)).toEqual(['Easy', 'Normal', 'Hard']);
    expect(newGame(1, 7).difficulty).toBe(NORMAL);
    const camp = (level: number, difficulty: number) => {
      const s = newGame(1, 7, { level, xp: 0, difficulty }), c = zone(7).camps[0];
      s.camps[0].status = 'dormant'; s.player.pos = { x: c.x, z: c.z + 10 };
      return run(s, 2).s.enemies.filter(e => e.camp === c.id)[0];
    };
    const tier = zone(7).camps[0].tier, heavy = !!ENEMIES[camp(10, NORMAL).type].poise;
    const zl = ZONE_LEVEL[hereKindOf(newGame(1, 7)) as keyof typeof ZONE_LEVEL];
    for (const [lv, d] of [[10, 0], [10, 1], [10, 2], [20, 1], [3, 0]] as const) expect(camp(lv, d).level, `${lv} ${d}`).toBe(campLevel(mobBase(zl, d), tier, heavy));
    expect(mobBase(10, 0)).toBe(8); expect(mobBase(10, 1)).toBe(10); expect(mobBase(10, 2)).toBe(12); expect(mobBase(1, 0)).toBe(1);
    expect(camp(40, NORMAL).level).toBe(camp(20, NORMAL).level); // (levelling no longer brings the world up with you)
  });
});

describe('shots', () => {
  const incoming = (s: State, distance: number) => {
    s.shots.push({ id: 99, kind: 'bolt', mine: false, owner: 1, pos: { x: O.x, z: O.z - distance }, vel: { x: 0, z: 13 }, damage: 8, life: 3, pierce: 0, hit: [] });
    return s;
  };

  it('an arrow that reaches you hurts (unless you dodge it, or block it with a shield: it can\'t be parried)', () => {
    for (let seed = 1; seed < 20; seed++) {
      const s = incoming(arena(['archer', 0, -9]), 3); s.seed = seed; s.fx = { dodge: -1, parry: 2, block: -1 };
      expect(run(s, secs(0.4)).s.player.hp).toBe(100 - 8);
    }
    const blocked = Array.from({ length: 20 }, (_, k) => { const b = incoming(arena(['archer', 0, -9]), 3); b.seed = Math.imul(k + 1, 0x9e3779b9); b.fx = { dodge: -1, parry: -1, block: 2 }; return run(b, secs(0.4)); })
      .filter(r => r.events.some(e => e.type === 'blocked'));
    expect(blocked.length).toBeGreaterThan(3);
    expect(blocked[0].s.player.hp).toBe(100 - Math.round(8 * (1 - DEFENCE.blockReduce)));
  });

  it('archers keep their distance and shoot', () => {
    const s = arena(['archer', 0, -3]);
    s.enemies[0].cd = 0;
    const r = run(s, secs(2.5));
    const a = r.s.enemies[0];
    expect(Math.hypot(a.pos.x - r.s.player.pos.x, a.pos.z - r.s.player.pos.z)).toBeGreaterThan(4);
    expect(r.events.some(e => e.type === 'shot' && e.kind === 'bolt')).toBe(true);
  });

});

describe('saving a run', () => {
  it('the state survives JSON (as the run save stores it): a reloaded run plays on exactly the same', () => {
    let s = newGame(5, 5);
    const input = (k: number): Partial<Input> => ({ move: { x: Math.sin(k / 50), z: -0.6 }, strike: k % 30 === 0, ability: k % 97 === 0 ? 'heroic' : null });
    s = run(s, secs(20), input).s; // walk north into a camp, fighting
    const copy = JSON.parse(JSON.stringify(s)) as State;
    expect(copy).toEqual(s);
    const a = run(s, secs(10), k => input(k + 1200)).s, b = run(copy, secs(10), k => input(k + 1200)).s;
    expect(JSON.parse(JSON.stringify(b))).toEqual(JSON.parse(JSON.stringify(a))); // (the same values; a field set again may come back in another order)
  });
  it('a save from an older version is carried over: same place, health, resource and quests (Steve: "pick right back up where I was")', () => {
    const ws = zoneSeed(5, 'plains');
    let s = newGame(5, ws);
    s = run(s, secs(8), { move: { x: 0.4, z: -1 } }).s; // (walked out a way)
    const g = s.givers.find(g => g.where === 'plains')!;
    g.status = 'taken'; g.have = 2;
    s.player.hp = Math.round(s.player.maxHp * 0.6); s.player.rage = 37; s.quests = 4; s.kills = 9;
    const old = JSON.parse(JSON.stringify(s)) as Record<string, unknown>;
    delete old.camps; (old as { brandNew?: number }).brandNew = 1; // (shapes changed: something gone, something unknown)
    (old.givers as Giver[]).push({ quest: 'noSuchQuest' as QuestId, have: 0, status: 'taken', where: 'plains' });
    const c = carryOver(freshGame(5, ws, { level: s.level, xp: s.xp }), old as Partial<State>);
    expect(c.worldSeed).toBe(ws);
    expect(c.player.pos).toEqual(s.player.pos);
    expect(c.player.hp).toBe(s.player.hp);
    expect(c.player.rage).toBe(37);
    expect(c.givers).toEqual(s.givers); // (the unknown quest dropped)
    expect(c.questZone).toBe(s.questZone);
    expect([c.quests, c.kills]).toEqual([4, 9]);
    run(c, secs(2), idle); // (and it plays on)
  });
  it('a carried-over spot now inside a wall falls back to the zone\'s landing place; a ghost stays a ghost', () => {
    const ws = zoneSeed(5, 'plains'), z = zone(ws);
    const fresh = freshGame(5, ws, { level: 10, xp: 0 }), start = { ...fresh.player.pos };
    let bad = { x: 0, z: 0 };
    for (let x = -200; x < 200 && standable(z, bad); x += 3) for (let zz = -200; zz < 200; zz += 3) { const p = { x, z: zz }; const q = { ...p }; collide(ws, q, PLAYER.radius); if (!standable(z, q)) { bad = p; break; } }
    if (!standable(z, (() => { const q = { ...bad }; collide(ws, q, PLAYER.radius); return q; })())) {
      const c = carryOver(freshGame(5, ws, { level: 10, xp: 0 }), { player: { ...fresh.player, pos: bad } });
      expect(c.player.pos).toEqual(start);
    }
    const ghost = carryOver(freshGame(5, ws, { level: 10, xp: 0 }), { phase: 'ghost', corpse: { x: 3, z: 4 }, player: { ...fresh.player, hp: 0 } });
    expect(ghost.phase).toBe('ghost'); expect(ghost.corpse).toEqual({ x: 3, z: 4 });
  });
});

describe('the ways into the areas', () => {
  it('walking up the trail into a mouth takes you in (both mouths of every area, on several maps)', () => {
    for (const ws of [7, 101, 202]) {
      const z = zone(ws);
      for (const d of z.dungeons) for (const { at, dir } of d.mouths) for (const off of [-1.2, 0, 1.2]) {
        const s = newGame(1, ws); s.enemies = []; s.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
        s.player.pos = { x: at.x - dir.x * 9 + dir.z * off, z: at.z - dir.z * 9 + dir.x * off };
        const r = run(s, 300, { move: { x: dir.x, z: dir.z } });
        expect(dungeonAt(z, r.s.player.pos), `${ws} ${d.kind} ${at.x},${at.z} ${off}`).toBe(d);
      }
    }
  });
});

describe('quest rewards', () => {
  it('go straight into your bag as the quest is handed in', () => {
    const s = newGame(1); s.givers[0] = { quest: 'ears', have: 6, status: 'done', where: 'forest' };
    const r = talkTo(s, 0);
    expect(r.events.some(e => e.type === 'drop')).toBe(false);
    expect(r.events.filter(e => e.type === 'pickup')).toHaveLength(LOOT.quest);
    expect(r.s.loot).toHaveLength(0);
  });
  it('with the bag full, land at your feet and stay there till there\'s room', () => {
    const s = newGame(1); s.givers[0] = { quest: 'ears', have: 6, status: 'done', where: 'forest' };
    there(s, 'forest'); s.player.pos = { ...giverAt(s, 0) }; s.enemies = [];
    const r = run(s, 1, { talk: 0, bagFull: true });
    expect(r.events.some(e => e.type === 'pickup')).toBe(false);
    expect(r.s.loot).toHaveLength(LOOT.quest);
    const wait = run(r.s, secs(3), { bagFull: true });
    expect(wait.events.some(e => e.type === 'pickup')).toBe(false);
    expect([...r.events, ...wait.events].filter(e => e.type === 'bagFull')).toHaveLength(1); // (told once)
    expect(wait.s.loot).toHaveLength(LOOT.quest);
    const room = run(wait.s, 1);
    expect(room.events.some(e => e.type === 'pickup')).toBe(true);
    expect(room.s.loot).toHaveLength(0);
  });
});

describe('finding the way', () => {
  it('routes follow the paths and the areas\' passages: every camp can be reached, and no leg cuts across an area\'s wall or a ridge', () => {
    for (const seed of [7, 101, 202, 303]) {
      const z = zone(seed);
      for (const c of z.camps) {
        const r = route(z, z.start, [{ x: c.x, z: c.z }]);
        expect(r, `${seed} camp ${c.id}`).not.toBeNull();
        let at = z.start;
        for (const p of r!.way) {
          // Each leg: sampled along, never inside an area it isn't walking through (on its open cells), never across a
          // ridge.
          for (let k = 1; k <= 20; k++) {
            const q = { x: at.x + (p.x - at.x) * k / 20, z: at.z + (p.z - at.z) * k / 20 }, dg = dungeonAt(z, q);
            if (dg) expect(dg.open.has(`${Math.floor(q.x / 4)},${Math.floor(q.z / 4)}`), `${seed} ${c.id} in ${dg.kind} at ${q.x},${q.z}`).toBe(true);
          }
          for (const rg of z.ridges) if (!rg.gap) for (let k = 1; k < rg.pts.length; k++) expect(crosses(at, p, rg.pts[k - 1], rg.pts[k]), `${seed} ${c.id} crosses a ridge`).toBe(false);
          at = p;
        }
      }
    }
  });
});
function crosses(a: { x: number; z: number }, b: { x: number; z: number }, c: { x: number; z: number }, d: { x: number; z: number }) {
  const o = (p: typeof a, q: typeof a, r: typeof a) => Math.sign((q.x - p.x) * (r.z - p.z) - (q.z - p.z) * (r.x - p.x));
  return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0;
}

describe('the Archer', () => {
  /** An Archer of `level` in the arena, with a bow of her level. */
  const archer = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'archer';
    s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'bow', level, weapon: 'bow', damage: ratingFor(level), suffixes: [], stats: {} } }, 'archer');
    setStyle(s, 'shield'); s.fx = { ...s.fx, expertise: 1 }; return s; // (never dodged: the tests check what lands)
  };
  it('Auto Shot: by herself at an enemy fighting her anywhere in range, close up too, moving or not', () => {
    for (const z of [-1.4, -12]) {
      const s = archer(5, ['brute', 0, z]); s.enemies[0].hp = 99999;
      const { events } = run(s, secs(3), { move: { x: 1, z: 0 } });
      expect(events.filter(e => e.type === 'shoot').length, `at ${-z} m`).toBeGreaterThanOrEqual(1);
      expect(events.some(e => e.type === 'hit' && e.id === 1), `at ${-z} m`).toBe(true);
      expect(events.some(e => e.type === 'swing')).toBe(false); // (no melee: her auto attack is Auto Shot)
    }
  });
  it('knows only her own moves, by level (Concussive Shot first); Arcane Shot fires an instant arrow that hits hard', () => {
    expect(mods(archer(1)).knows('concussive')).toBe(true); expect(mods(archer(1)).knows('arcane')).toBe(false);
    const s = archer(4, ['brute', 0, -10]); s.enemies[0].hp = 99999; s.player.rage = 100;
    expect(mods(s).knows('arcane')).toBe(true); expect(mods(s).knows('heroic')).toBe(false);
    const r = run(s, secs(3), press('arcane')); // (at once, on the global cooldown)
    expect(r.s.player.rage).toBeLessThan(100);
    expect(r.events.some(e => e.type === 'hit' && e.id === 1 && e.kind === 'heroic')).toBe(true);
  });
  it('Frost Trap waits at her feet till an enemy comes near, then slows all round it', () => {
    const s = archer(ABILITIES.trap.level, ['brute', 0, -9], ['goblin', 2, -10]); s.player.rage = 100;
    for (const e of s.enemies) { e.hp = 99999; e.state = 'stunned'; e.t = 0.5; }
    const r = run(s, 2, press('trap'));
    expect(r.s.trap).toBeTruthy();
    const after = run(r.s, secs(6));
    expect(after.events.some(e => e.type === 'trap')).toBe(true);
    expect(after.s.trap).toBeNull();
  });
  it('Concussive Shot, as Charge: gives Focus, slows its target, has a cooldown', () => {
    const s = archer(4, ['brute', 0, -8]); s.enemies[0].hp = 99999;
    const r = run(s, secs(0.6), press('concussive'));
    expect(r.s.player.rage).toBeGreaterThanOrEqual(-ABILITIES.concussive.rage);
    expect(r.s.enemies[0].slow).toBeGreaterThan(0);
    expect(r.s.player.chargeCd).toBeGreaterThan(0);
  });
  it('Tame Beast (from 10): her tamed pet at her side, none before or untamed', () => {
    for (const [lv, fam, want] of [[5, 'wolf', false], [6, null, false], [6, 'wolf', true]] as const) { // (levels 8 and 10)
      const s = archer(lv); s.petFamily = fam;
      expect(!!run(s, 2).s.pet, `level ${lv}, ${fam}`).toBe(want);
    }
  });
  it('her pet bites her target, and what it bites turns on it (Growl)', () => {
    const s = archer(10, ['brute', 0, -5]); s.petFamily = 'wolf'; s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    const r = run(s, secs(8));
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'pet' && e.id === 1)).toBe(true);
    expect(r.events.some(e => e.type === 'petHurt')).toBe(true); // (the brute fights the wolf)
    expect(r.events.some(e => e.type === 'hurt')).toBe(false); // (and leaves her be)
  });
  it('a fallen pet lies there till the fight is over, then gets up (no timers)', () => {
    const s = archer(10, ['brute', 0, -5]); s.petFamily = 'wolf'; s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    let r = run(s, 2); r.s.pet!.hp = 1;
    r = run(r.s, secs(8));
    expect(r.events.some(e => e.type === 'petDown')).toBe(true);
    expect(r.s.pet!.state).toBe('down');
    expect(run(r.s, secs(30)).s.pet!.state).toBe('down'); // (still fighting her)
    for (const e of r.s.enemies) { e.state = 'dead'; e.t = 99; }
    const up = run(r.s, 3);
    expect(up.events.some(e => e.type === 'petUp')).toBe(true);
    expect(up.s.pet!.hp).toBeGreaterThanOrEqual(up.s.pet!.maxHp * 0.5 - 1);
  });
  it('a pet adds about a third of her Auto Shot damage', () => {
    const s = archer(10, ['brute', 0, -5]); s.petFamily = 'wolf';
    for (const e of s.enemies) { e.hp = e.maxHp = 999999; e.state = 'stunned'; e.t = 999; e.level = lv(7); }
    s.player.auto = true; s.player.target = 1;
    const ev = run(s, secs(60)).events.filter(e => e.type === 'hit') as Extract<GameEvent, { type: 'hit' }>[];
    const pet = ev.filter(e => e.kind === 'pet').reduce((a, e) => a + e.damage, 0), shots = ev.filter(e => e.kind !== 'pet').reduce((a, e) => a + e.damage, 0);
    expect(pet / shots).toBeGreaterThan(0.28); expect(pet / shots).toBeLessThan(0.42);
  });
  it('only a Hunter can tame, only in the city', () => {
    const s = archer(10); s.petFamily = null;
    expect(run(s, 1, { tame: 'bear' }).s.petFamily).toBe(null); // (out in the forest)
  });
  it("Hunter's Mark (a passive from 8): Arcane Shot marks its target", () => {
    const s = archer(8, ['brute', 0, -8]); s.enemies[0].hp = 99999; s.player.rage = 100;
    expect(run(s, secs(3), press('arcane')).s.enemies[0].markT).toBeGreaterThan(0);
  });
  it('Kill Shot only at a target under 20% health', () => {
    const s = archer(18, ['brute', 0, -8]); s.player.rage = 100; s.enemies[0].hp = 99999; s.enemies[0].maxHp = 99999;
    expect(run(s, 2, press('killshot')).s.player.rage).toBe(100);
    const t = archer(18, ['brute', 0, -8]); t.player.rage = 100; t.enemies[0].hp = 100; t.enemies[0].maxHp = 1000;
    expect(run(t, 2, press('killshot')).s.player.rage).toBe(100 - ABILITIES.killshot.rage);
  });
  it('can only wear leather and use bows and crossbows (and a quiver from 30); the Knight not those', () => {
    const leather = { id: 1, kind: 'head', name: 'h', level: lv(1), material: 'leather', suffixes: [], stats: {} } as Item;
    const plate = { id: 2, kind: 'head', name: 'h', level: lv(1), suffixes: [], stats: {} } as Item;
    const xbow = { id: 3, kind: 'ranged', name: 'x', level: lv(1), weapon: 'crossbow', suffixes: [], stats: {} } as Item;
    const sword = { id: 4, kind: 'one', name: 's', level: lv(1), weapon: 'sword', suffixes: [], stats: {} } as Item;
    const quiver = { id: 5, kind: 'quiver', name: 'q', level: lv(1), suffixes: [], stats: {} } as Item;
    expect([leather, plate, xbow, sword].map(i => usable('archer', i))).toEqual([true, false, true, false]);
    expect([leather, plate, xbow, sword].map(i => usable('knight', i))).toEqual([false, true, false, true]);
    expect([29, 30].map(l => usable('archer', quiver, l))).toEqual([false, true]);
  });
  it('Agility is her damage, Strength the Knight\'s', () => {
    expect(itemFx({ id: 1, kind: 'head', name: 'h', level: 1, suffixes: [], stats: { agi: 10 } }, 'archer').damage).toBeCloseTo(0.1);
    expect(itemFx({ id: 1, kind: 'head', name: 'h', level: 1, suffixes: [], stats: { str: 10 } }, 'knight').damage).toBeCloseTo(0.1);
    expect(itemFx({ id: 1, kind: 'head', name: 'h', level: 1, suffixes: [], stats: { agi: 10 } }, 'knight').damage ?? 0).toBe(0);
  });
  it('her own talent tree, the Knight\'s slot for slot; its talents work on her moves', () => {
    expect(ARCHER_TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}`)).toEqual(TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}`));
    expect(validTalents({ cruelty: 5, lethalShots: 3 }, 28, 'archer')).toEqual({ lethalShots: 3 }); // (the Knight's don't carry over)
    const s = archer(4, ['brute', 0, -8], ['goblin', 1, -9], ['goblin', -1, -9], ['goblin', 0, -10]); s.player.rage = 100;
    for (const e of s.enemies) { e.hp = 99999; e.state = 'stunned'; e.t = 99; }
    s.talents = { impMultishot: 1 }; s.fx = addFx(talentFx(s.talents, 'archer'), s.gear);
    const r = run(s, secs(3), press('multishot')); // (at once)
    expect(new Set(r.events.filter(e => e.type === 'hit').map(e => (e as { id: number }).id)).size).toBe(ABILITIES.multishot.targets + 1);
  });
  it('drops: all her own class\'s', () => {
    let seed = 3, own = 0;
    for (let k = 0; k < 400; k++) { let it; [it, seed] = rollItem(seed, 2, k, 'green', 20, 'archer'); if (usable('archer', it)) own++; }
    expect(own).toBe(400);
  });
});

describe('the Mage', () => {
  /** A Mage of `level` in the arena, with a wand of her level. */
  const mage = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'mage';
    s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'wand', level, weapon: 'wand', damage: ratingFor(level), suffixes: [], stats: {} } }, 'mage');
    setStyle(s, 'shield'); s.fx = { ...s.fx, expertise: 1 }; return s; // (never dodged: the tests check what lands)
  };
  it('Shoot: by herself at an enemy fighting her anywhere in range, moving or not (her bolts, the Archer\'s Auto Shot)', () => {
    const s = mage(5, ['brute', 0, -12]); s.enemies[0].hp = 99999;
    const { events } = run(s, secs(3), { move: { x: 1, z: 0 } });
    expect(events.some(e => e.type === 'shot' && e.mine && e.kind === 'spell')).toBe(true);
    expect(events.some(e => e.type === 'hit' && e.id === 1)).toBe(true);
    expect(events.some(e => e.type === 'swing')).toBe(false);
  });
  it('her spells by level (Frostbolt first), each answering under its own name; Fire Blast hits hard', () => {
    expect(mods(mage(1)).knows('frostbolt')).toBe(true); expect(mods(mage(1)).knows('fireblast')).toBe(false); expect(mods(mage(4)).knows('arcane')).toBe(true);
    const s = mage(4, ['brute', 0, -10]); s.enemies[0].hp = 99999; s.player.rage = 100;
    const r = run(s, secs(3), press('fireblast'));
    expect(r.s.player.rage).toBeLessThan(100);
    expect(r.events.some(e => e.type === 'ability' && e.id === 'fireblast')).toBe(true);
    expect(r.events.some(e => e.type === 'hit' && e.id === 1 && e.kind === 'heroic')).toBe(true);
    const f = run(mage(4, ['brute', 0, -8]), secs(0.6), press('frostbolt'));
    expect(f.s.player.rage).toBeGreaterThanOrEqual(-ABILITIES.frostbolt.rage); expect(f.s.enemies[0].slow).toBeGreaterThan(0); expect(f.s.player.chargeCd).toBeGreaterThan(0);
  });
  it('the same damage as the Archer, move for move', () => {
    const dealt = (cls: 'archer' | 'mage', id: AbilityId) => {
      const s = mage(18, ['brute', 0, -8]); s.cls = cls; s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'w', level: 18, weapon: cls === 'mage' ? 'wand' : 'bow', damage: ratingFor(18), suffixes: [], stats: {} } }, cls);
      s.player.rage = 100; s.enemies[0].hp = 99999; s.enemies[0].maxHp = 99999; s.enemies[0].state = 'stunned'; s.enemies[0].t = 99; s.fx = { expertise: 1, crit: -1 };
      return run(s, secs(2), press(id)).events.filter(e => e.type === 'hit').reduce((a, e) => a + (e as { damage: number }).damage, 0);
    };
    for (const [m, a] of [['fireblast', 'arcane'], ['frostbolt', 'concussive'], ['missiles', 'multishot']] as const) expect(dealt('mage', m), m).toBe(dealt('archer', a));
  });
  it('Arcane Missiles hit her target and those beside it, as Multi-Shot; Frost Nova chills everything near her at once', () => {
    const s = mage(14, ['brute', 0, -3], ['goblin', 1, -4], ['goblin', -1, -4], ['goblin', 0, -5], ['goblin', 0, -14]); s.player.rage = 100;
    for (const e of s.enemies) { e.hp = 99999; e.maxHp = 99999; e.state = 'stunned'; e.t = 99; }
    const r = run(s, secs(0.5), press('missiles'));
    expect(r.events.filter(e => e.type === 'shot' && e.mine && e.kind === 'spell').length).toBeGreaterThanOrEqual(ABILITIES.multishot.targets);
    const n = run(r.s, secs(1.5)), nova = run(n.s, secs(0.3), press('nova'));
    expect(nova.events.some(e => e.type === 'ability' && e.id === 'nova')).toBe(true);
    expect(nova.s.enemies.filter(e => e.slow > 0).length).toBeGreaterThanOrEqual(4);
    expect(nova.s.enemies.find(e => e.id === 5)!.slow).toBe(0); // (too far)
  });
  it('can only wear cloth and use staves and wands (and an orb from 30); Intellect is her damage', () => {
    const cloth = { id: 1, kind: 'head', name: 'h', level: lv(1), material: 'cloth', suffixes: [], stats: {} } as Item;
    const staff = { id: 3, kind: 'ranged', name: 'x', level: lv(1), weapon: 'staff', suffixes: [], stats: {} } as Item;
    const bow = { id: 4, kind: 'ranged', name: 'b', level: lv(1), weapon: 'bow', suffixes: [], stats: {} } as Item;
    const orb = { id: 5, kind: 'orb', name: 'o', level: lv(1), suffixes: [], stats: {} } as Item;
    expect([cloth, staff, bow].map(i => usable('mage', i))).toEqual([true, true, false]);
    expect([cloth, staff].map(i => usable('archer', i) || usable('knight', i))).toEqual([false, false]);
    expect([29, 30].map(l => usable('mage', orb, l))).toEqual([false, true]);
    expect(itemFx({ id: 1, kind: 'head', name: 'h', level: lv(1), suffixes: [], stats: { int: 10 } }, 'mage').damage).toBeCloseTo(0.1);
  });
  it('her own talent tree, the Archer\'s slot for slot with the same effects', () => {
    expect(MAGE_TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`)).toEqual(ARCHER_TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`));
  });
  it('drops: all her own class\'s, her gear with Intellect and never Strength', () => {
    let seed = 3, own = 0;
    for (let k = 0; k < 400; k++) {
      let it; [it, seed] = rollItem(seed, 2, k, 'green', 20, 'mage'); if (usable('mage', it)) { own++; expect(it.stats.str).toBeUndefined(); }
    }
    expect(own).toBe(400);
  });
});

describe('the Priest', () => {
  const priest = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'priest';
    s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'wand', level, weapon: 'wand', damage: ratingFor(level), suffixes: [], stats: {} } }, 'priest');
    setStyle(s, 'shield'); s.fx = { ...s.fx, expertise: 1 }; return s;
  };
  it('her spells by level (Mind Flay first), each answering under its own name, dealing what the Hunter\'s twin deals', () => {
    expect(mods(priest(1)).knows('smite')).toBe(true); expect(mods(priest(1)).knows('mindblast')).toBe(false);
    const s = priest(4, ['brute', 0, -10]); s.enemies[0].hp = 99999; s.player.rage = 100;
    const r = run(s, secs(3), press('mindblast'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'mindblast')).toBe(true);
    expect(r.events.some(e => e.type === 'ability' && e.id === 'arcane')).toBe(false);
    const dealt = (cls: 'archer' | 'priest', id: AbilityId) => {
      const t = priest(18, ['brute', 0, -8]); t.cls = cls; t.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'w', level: 18, weapon: cls === 'priest' ? 'wand' : 'bow', damage: ratingFor(18), suffixes: [], stats: {} } }, cls);
      t.player.rage = 100; t.enemies[0].hp = 99999; t.enemies[0].maxHp = 99999; t.enemies[0].state = 'stunned'; t.enemies[0].t = 99; t.fx = { expertise: 1, crit: -1 };
      return run(t, secs(2), press(id)).events.filter(e => e.type === 'hit').reduce((a, e) => a + (e as { damage: number }).damage, 0);
    };
    for (const [m, a] of [['mindblast', 'arcane'], ['smite', 'concussive'], ['holynova', 'multishot']] as const) expect(dealt('priest', m), m).toBe(dealt('archer', a));
  });
  it('Psychic Scream goes off round her at once, as Frost Nova', () => {
    const s = priest(14, ['brute', 0, -3], ['goblin', 1, -3], ['goblin', 0, -14]); s.player.rage = 100;
    for (const e of s.enemies) { e.hp = 99999; e.maxHp = 99999; }
    const r = run(s, secs(0.3), press('psychicscream'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'psychicscream')).toBe(true);
    expect(r.s.enemies.filter(e => e.slow > 0).length).toBe(2);
  });
  it('Power Word: Shield (from 4): a tenth of her health, full when nothing fights her, taking blows before her health', () => {
    const s = priest(4, ['brute', 0, -1.5]); s.enemies[0].hp = 99999; s.enemies[0].state = 'idle';
    const a = run(s, 2);
    expect(a.s.player.shield).toBe(Math.round(a.s.player.maxHp * ABILITIES.pwshield.share));
    expect(a.events.some(e => e.type === 'shieldUp')).toBe(true);
    a.s.enemies[0].state = 'chase'; a.s.enemies[0].cd = 0; a.s.fx = { ...a.s.fx, dodge: -1 };
    const b = run(a.s, secs(4)); // (it fights her)
    expect(b.events.some(e => e.type === 'shieldHit')).toBe(true);
    expect(run(priest(3), 2).s.player.shield ?? 0).toBe(0);
  });
  it('cloth, wands and staves; her own tree the Hunter\'s slot for slot', () => {
    const cloth = { id: 1, kind: 'head', name: 'h', level: 1, material: 'cloth', suffixes: [], stats: {} } as Item;
    const bow = { id: 4, kind: 'ranged', name: 'b', level: 1, weapon: 'bow', suffixes: [], stats: {} } as Item;
    expect([cloth, bow].map(i => usable('priest', i))).toEqual([true, false]);
    for (const c of ['priest', 'warlock', 'shaman'] as const) expect(CLASS_TALENTS[c].map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`), c).toEqual(ARCHER_TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`));
  });
});

describe('the Warlock', () => {
  const warlock = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'warlock'; s.petFamily = null;
    s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'wand', level, weapon: 'wand', damage: ratingFor(level), suffixes: [], stats: {} } }, 'warlock');
    setStyle(s, 'shield'); s.fx = { ...s.fx, expertise: 1 }; return s;
  };
  it('his Imp from level 1, by itself: it keeps its distance and throws firebolts, never drawing enemies off him', () => {
    const s = warlock(1, ['brute', 0, -6]); s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    const r = run(s, secs(8));
    expect(r.s.pet?.family).toBe('imp');
    expect(r.events.some(e => e.type === 'shot' && e.mine && e.kind === 'fireball')).toBe(true);
    expect(r.s.enemies[0].onPet).toBeFalsy();
    expect(r.events.some(e => e.type === 'shot' && e.mine && e.kind === 'spell')).toBe(true); // (and his own Shoot)
  });
  it('his other demons answer him by level (Voidwalker 10, Succubus 20, Felhunter 30), summoned at the Shadowed Hall', () => {
    expect([1, 10, 20, 30].map(l => DEMON_IDS.filter(f => demonLevel(f) <= l))).toEqual([['imp'], ['imp', 'voidwalker'], ['imp', 'voidwalker', 'succubus'], ['imp', 'voidwalker', 'succubus', 'felhound']]);
    const town = (level: number) => newGame(7, zoneSeed(7, 'town'), { level, xp: 0, cls: 'warlock' });
    expect(run(town(9), 2, { tame: 'voidwalker' }).s.petFamily).toBeNull(); // (not yet)
    expect(run(town(10), 2, { tame: 'voidwalker' }).s.pet?.family).toBe('voidwalker');
    expect(run(town(19), 2, { tame: 'succubus' }).s.petFamily).toBeNull();
    expect(run(town(20), 2, { tame: 'succubus' }).s.pet?.family).toBe('succubus');
    expect(run(town(29), 2, { tame: 'felhound' }).s.petFamily).toBeNull();
    expect(run(town(30), 2, { tame: 'felhound' }).s.pet?.family).toBe('felhound');
    const low = warlock(5); low.petFamily = 'succubus'; low.enemies = []; // (a demon above his level: the Imp till then)
    expect(run(low, 2).s.pet?.family).toBe('imp');
  });
  it('the Voidwalker tanks, drawing his foes off him', () => {
    const s = warlock(10, ['brute', 0, -6]); s.petFamily = 'voidwalker'; s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    const r = run(s, secs(8));
    expect(r.s.pet?.family).toBe('voidwalker');
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'pet' && e.id === 1)).toBe(true);
  });
  it('the Succubus seduces each foe with her first lash (it stands still a while)', () => {
    const s = warlock(20, ['brute', 0, -4]); s.petFamily = 'succubus'; s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    let stunned = 0, bit = false;
    let st = s;
    for (let i = 0; i < secs(8) && !(bit && stunned); i++) { const r = step(st, idle); st = r.state; if (r.events.some(e => e.type === 'petBite')) bit = true; if (bit && st.enemies[0].state === 'stunned') stunned = st.enemies[0].t; }
    expect(stunned).toBeGreaterThan(PET.stun);
  });
  it('the Felhunter bites casters harder', () => {
    const hit = (type: EnemyType) => { const s = warlock(30, [type, 0, -4]); s.petFamily = 'felhound'; s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 99; s.player.auto = true; s.player.target = 1;
      const r = run(s, secs(6)); return Math.max(0, ...r.events.filter(e => e.type === 'hit' && e.kind === 'pet').map(e => (e as { damage: number }).damage)); };
    const caster = (Object.keys(ENEMIES) as EnemyType[]).find(t => ENEMIES[t].ranged && !isBoss(t))!;
    expect(hit(caster)).toBeGreaterThan(hit('brute') * 1.2);
  });
  it('the Imp: bound at his Shadowed Hall in the city (no Hunter can), it keeps its distance and throws firebolts, never drawing enemies off him', () => {
    const s = warlock(10); s.enemies = [];
    expect(run(s, 1, { tame: 'imp' }).s.petFamily).toBeNull(); // (out in the forest)
    const t = newGame(7, zoneSeed(7, 'town'), { level: 10, xp: 0, cls: 'warlock' });
    const b = run(t, 2, { tame: 'imp' });
    expect(b.s.petFamily).toBe('imp'); expect(b.s.pet?.family).toBe('imp');
    const f = warlock(10, ['brute', 0, -6]); f.petFamily = 'imp'; f.enemies[0].hp = f.enemies[0].maxHp = 99999; f.enemies[0].cd = 0;
    f.player.auto = true; f.player.target = 1;
    const r = run(f, secs(8));
    expect(r.s.pet?.family).toBe('imp');
    expect(r.events.some(e => e.type === 'shot' && e.mine && e.kind === 'fireball')).toBe(true);
    expect(r.s.enemies[0].onPet).toBeFalsy();
    expect(run(newGame(7, zoneSeed(7, 'town'), { level: 10, xp: 0, cls: 'archer' }), 1, { tame: 'imp' }).s.petFamily).toBeNull();
    expect(run(b.s, 1, { tame: 'wolf' }).s.petFamily).toBe('imp');
  });
  it('his spells as the Hunter\'s moves, under their own names', () => {
    const s = warlock(4, ['brute', 0, -10]); s.enemies[0].hp = 99999; s.player.rage = 100;
    const r = run(s, secs(3), press('shadowbolt'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'shadowbolt')).toBe(true);
    expect(r.events.some(e => e.type === 'hit' && e.id === 1 && e.kind === 'heroic')).toBe(true);
  });
});

describe('the Druid', () => {
  const weapon = (id: number, level: number, kind: 'one' | 'two' = 'one'): Item => ({ id, kind, name: 'm', level, weapon: kind === 'two' ? 'spear' : 'mace', damage: ratingFor(level), suffixes: [], stats: {} });
  const druid = (level: number, ...placed: [EnemyType, number, number][]) => {
    const s = at(level, ...placed); s.cls = 'druid';
    s.kit = kitOf({ main: weapon(9, level) }, 'druid'); setStyle(s, 'shield'); return s;
  };
  it('her forms are her styles: Bear Form (one weapon) from 1, Cat Form (a two-hander) from 10; no shield, no two weapons, never a block', () => {
    expect(stylesOf(kitOf({ main: weapon(1, 20), two: weapon(2, 20, 'two') }, 'druid'), 20)).toEqual(['shield', 'two']);
    expect(stylesOf(kitOf({ main: weapon(1, 9), two: weapon(2, 9, 'two') }, 'druid'), 9)).toEqual(['shield']);
    expect(usable('druid', { id: 3, kind: 'shield', name: 's', level: 1, suffixes: [], stats: {} })).toBe(false);
    expect(mods(druid(10)).blockChance).toBe(0);
  });
  it('her moves as the Warrior\'s, under their own names', () => {
    const s = sure(druid(4, ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.player.rage = 50;
    const r = run(s, secs(0.5), press('claw'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'claw')).toBe(true);
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'heroic')).toBe(true);
    const p = run(druid(1, ['brute', 0, -9]), secs(1), press('pounce'));
    expect(p.events.some(e => e.type === 'ability' && e.id === 'pounce')).toBe(true);
  });
});

describe('the Shaman', () => {
  const shaman = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'shaman'; s.petFamily = null;
    s.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'staff', level, weapon: 'staff', damage: ratingFor(level), suffixes: [], stats: {} } }, 'shaman');
    setStyle(s, 'shield'); s.fx = { ...s.fx, expertise: 1 }; return s;
  };
  it('his Searing Totem from 10: planted, it throws fire at his target, and nothing fights it', () => {
    expect(run(shaman(5), 2).s.pet).toBeNull(); // (level 8)
    const s = shaman(10, ['brute', 0, -8]); s.enemies[0].hp = s.enemies[0].maxHp = 99999; s.enemies[0].cd = 0;
    s.player.auto = true; s.player.target = 1;
    const a = run(s, 2), at0 = { ...a.s.pet!.pos };
    const r = run(a.s, secs(6), k => (k < secs(1) ? { move: { x: 1, z: 0 } } : {}));
    expect(r.s.pet?.family).toBe('searing');
    expect(Math.hypot(r.s.pet!.pos.x - at0.x, r.s.pet!.pos.z - at0.z)).toBeLessThan(0.01); // (it never walks)
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'pet' && e.id === 1)).toBe(true);
    expect(r.s.enemies[0].onPet).toBeFalsy();
  });
  it('mail and staves; his spells under their own names', () => {
    const mail = { id: 1, kind: 'head', name: 'h', level: 1, material: 'mail', suffixes: [], stats: {} } as Item;
    const plate = { id: 2, kind: 'head', name: 'h', level: 1, suffixes: [], stats: {} } as Item;
    expect([mail, plate].map(i => usable('shaman', i))).toEqual([true, false]);
    let seed = 3;
    for (let k = 0; k < 60; k++) { let it; [it, seed] = rollItem(seed, 2, k, 'green', 20, 'shaman'); if (['head', 'chest', 'legs'].includes(it.kind)) expect(it.material).toBe('mail'); }
    const s = shaman(4, ['brute', 0, -10]); s.enemies[0].hp = 99999; s.player.rage = 100;
    expect(run(s, secs(3), press('lightningbolt')).events.some(e => e.type === 'ability' && e.id === 'lightningbolt')).toBe(true);
  });
});

describe('the Paladin', () => {
  const mace = (id: number, level: number, kind: 'one' | 'two' = 'one'): Item => ({ id, kind, name: 'm', level, weapon: 'mace', damage: ratingFor(level), suffixes: [], stats: {} });
  const paladin = (level: number, ...placed: [EnemyType, number, number][]) => {
    const s = at(level, ...placed); s.cls = 'paladin';
    s.kit = kitOf({ main: mace(9, level), shield: { id: 8, kind: 'shield', name: 's', level, armour: 10, suffixes: [], stats: {} } }, 'paladin'); setStyle(s, 'shield'); return s;
  };
  it('Hammer of Justice is thrown: he stays put, it flies, stuns where it lands and gives Mana', () => {
    const s = paladin(4, ['brute', 0, -9]); s.enemies[0].hp = 99999; s.player.rage = 0;
    const r = run(s, secs(1), press('hammerjustice'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'hammerjustice')).toBe(true);
    expect(r.events.some(e => e.type === 'shot' && e.mine && e.kind === 'hammer')).toBe(true);
    expect(Math.hypot(r.s.player.pos.x - s.player.pos.x, r.s.player.pos.z - s.player.pos.z)).toBeLessThan(0.5);
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'charge')).toBe(true);
    expect(r.s.player.rage).toBeGreaterThan(0);
    expect(run(paladin(4, ['brute', 0, -1.5]), secs(1), press('hammerjustice')).events.some(e => e.type === 'ability' && e.id === 'hammerjustice')).toBe(true); // (close up too)
  });
  it('the Warrior\'s numbers move for move; plate, maces and swords, a shield or a two-hander, never two weapons', () => {
    const dealt = (cls: 'knight' | 'paladin', id: AbilityId) => {
      const t = sure(paladin(30, ['brute', 0, -1.6])); t.cls = cls; t.kit = kitOf({ main: mace(9, 30) }, cls); setStyle(t, 'shield');
      t.player.rage = 100; t.enemies[0].maxHp = 99999; t.enemies[0].hp = 99999; t.enemies[0].state = 'stunned'; t.enemies[0].t = 99; t.fx = { ...t.fx, crit: -1 };
      return run(t, secs(0.6), press(id)).events.filter(e => e.type === 'hit').reduce((a, e) => a + (e as { damage: number }).damage, 0);
    };
    for (const [m, w] of [['judgement', 'heroic'], ['sealcommand', 'cleave']] as const) expect(dealt('paladin', m), m).toBe(dealt('knight', w));
    expect(usable('paladin', { id: 1, kind: 'head', name: 'h', level: 1, suffixes: [], stats: {} })).toBe(true);
    expect(stylesOf(kitOf({ main: mace(1, 20), off: mace(2, 20) }, 'paladin'), 20)).not.toContain('dual');
    expect(CLASS_TALENTS.paladin.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`)).toEqual(TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`));
  });
});

describe('the Rogue', () => {
  const blade = (id: number, level: number, weapon: 'sword' | 'mace' | 'dagger' = 'sword'): Item => ({ id, kind: 'one', name: 'b', level, weapon, damage: ratingFor(level), suffixes: [], stats: {} });
  /** A Rogue (or, for comparing, a Warrior) of `level` in the arena, a sword of her level in hand. */
  const rogue = (old: number, ...placed: [EnemyType, number, number][]) => { const level = lv(old); // (levels as they were with the cap at 30)
    const s = at(level, ...placed); s.cls = 'rogue';
    s.kit = kitOf({ main: blade(9, level) }, 'rogue'); setStyle(s, 'shield'); return s;
  };
  it('her moves by level (Cheap Shot first, then as WoW orders them), each answering under its own name', () => {
    expect(mods(rogue(1)).knows('cheapshot')).toBe(true); expect(mods(rogue(1)).knows('sinister')).toBe(false); expect(mods(rogue(4)).knows('heroic')).toBe(true);
    const knows = (id: AbilityId, l: number) => { const g = at(l); g.cls = 'rogue'; return mods(g).knows(id); }; // (her own levels, in WoW's order: Steve 2026-12-19)
    for (const id of ['garrote', 'eviscerate'] as const) { expect(knows(id, ABILITIES[id].level - 1)).toBe(false); expect(knows(id, ABILITIES[id].level)).toBe(true); }
    const s = sure(rogue(18, ['brute', 0, -1.6])); s.enemies[0].hp = 9999; s.player.rage = 50;
    const r = run(s, secs(0.5), press('sinister'));
    expect(r.events.some(e => e.type === 'ability' && e.id === 'sinister')).toBe(true);
    expect(r.events.some(e => e.type === 'hit' && e.kind === 'heroic')).toBe(true);
  });
  it('the same damage as the Warrior, move for move', () => {
    const dealt = (cls: 'knight' | 'rogue', id: AbilityId) => {
      const s = sure(rogue(18, ['brute', 0, -1.6])); s.cls = cls; s.kit = kitOf({ main: blade(9, 18) }, cls); setStyle(s, 'shield');
      s.player.rage = 100; s.enemies[0].maxHp = 99999; s.enemies[0].hp = id === 'execute' || id === 'eviscerate' ? 15000 : 99999; // (under 20%: the Warrior's Execute needs it) s.enemies[0].state = 'stunned'; s.enemies[0].t = 99; s.fx = { ...s.fx, crit: -1, block: -1 };
      return run(s, secs(0.6), press(id)).events.filter(e => e.type === 'hit').reduce((a, e) => a + (e as { damage: number }).damage, 0);
    };
    // (within a few per cent: her Strength adds a little damage as the Hunter's does, where the Warrior's Agility adds crit)
    for (const [r, w] of [['sinister', 'heroic'], ['bladeflurry', 'cleave'], ['eviscerate', 'execute']] as const) expect(dealt('rogue', r) / dealt('knight', w), r).toBeGreaterThan(0.97), expect(dealt('rogue', r) / dealt('knight', w), r).toBeLessThan(1.04);
  });
  it('Eviscerate finishes as Execute: only on a target under 20% health', () => {
    const s = rogue(18, ['brute', 0, -1.6]); s.enemies[0].maxHp = 99999; s.enemies[0].hp = 99999; s.player.rage = 100; s.fx = { ...s.fx, expertise: 1 };
    expect(run(structuredClone(s), 3, press('eviscerate')).events.some(e => e.type === 'ability' && e.id === 'eviscerate')).toBe(false);
    s.enemies[0].hp = 15000;
    expect(run(s, secs(0.6), press('eviscerate')).events.some(x => x.type === 'hit' && x.kind === 'execute')).toBe(true);
  });
  it('wears leather and fights with one-handed swords and maces only: one blade, or two from level 18', () => {
    const leather = { id: 1, kind: 'head', name: 'h', level: lv(1), material: 'leather', suffixes: [], stats: {} } as Item;
    const plate = { id: 2, kind: 'head', name: 'h', level: lv(1), suffixes: [], stats: {} } as Item;
    const axe = { ...blade(3, 1), weapon: 'axe' } as Item, two = { ...blade(4, 1), kind: 'two' } as Item, shield = { id: 5, kind: 'shield', name: 's', level: lv(1), suffixes: [], stats: {} } as Item;
    expect([leather, blade(6, 1), blade(7, 1, 'mace')].map(i => usable('rogue', i))).toEqual([true, true, true]);
    expect([plate, axe, two, shield].map(i => usable('rogue', i))).toEqual([false, false, false, false]);
    const dagger = { ...blade(8, 1), weapon: 'dagger' } as Item;
    expect([usable('rogue', dagger), usable('knight', dagger)]).toEqual([true, false]); // (daggers: hers alone)
    const kit = kitOf({ main: blade(1, 10), off: blade(2, 10) }, 'rogue');
    expect(stylesOf(kit, 17)).toEqual(['shield']); expect(stylesOf(kit, 18)).toEqual(['shield', 'dual']);
    expect(stylesOf(kitOf({ main: blade(1, 10), off: blade(2, 10) }, 'knight'), 18)).toEqual(['shield']); // (the Warrior's at 30)
    expect(kit.styles.shield!.block).toBe(0); // (no shield, no block)
    expect(itemFx({ id: 1, kind: 'head', name: 'h', level: lv(1), suffixes: [], stats: { agi: 10 } }, 'rogue').damage).toBeCloseTo(0.1);
  });
  it('stealth: a camp notices her only at half the distance', () => {
    const wakes = (cls: 'knight' | 'rogue', d: number) => {
      const s = at(5, ['goblin', 0, -d]); s.cls = cls; s.enemies[0].state = 'idle'; s.enemies[0].camp = C3.id; s.camps[CI].status = 'awake';
      return run(s, 3).s.enemies[0].state !== 'idle';
    };
    const mid = CAMP.aggro * (1 + STEALTH) / 2;
    expect(wakes('knight', mid)).toBe(true); expect(wakes('rogue', mid)).toBe(false);
    expect(wakes('rogue', CAMP.aggro * STEALTH * 0.8)).toBe(true);
  });
  it('her own talent tree, the Warrior\'s slot for slot with the same effects', () => {
    expect(ROGUE_TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx)}`)).toEqual(TALENTS.map(x => `${x.tier}${x.col}${x.max}${x.req ? 'r' : ''}${JSON.stringify(x.fx).replace('block', 'dodge')}`)); // (dodging for blocking: she has no shield)
  });
  it('drops: all her own class\'s, her gear with Agility and never Intellect', () => {
    let seed = 5, own = 0;
    for (let k = 0; k < 400; k++) { let it; [it, seed] = rollItem(seed, 2, k, 'green', 20, 'rogue'); if (usable('rogue', it)) { own++; expect(it.stats.int).toBeUndefined(); } }
    expect(own).toBe(400);
  });
});

describe('fresh quests', () => {
  it('remembers the zones flown to and the quests taken, most recent first, and carries them into the next run', () => {
    let s = newGame(7, 7); home(s);
    s = flyTo(s, 'jungle').s; s = flyTo(s, 'desert').s; s = flyTo(s, 'jungle').s; s = flyTo(s, 'town').s;
    expect(s.recent.zones).toEqual(['jungle', 'desert']); // (the town isn't a zone you're sent to)
    const q = s.givers[0].quest; s = talkTo(s, 0).s;
    expect(s.recent.quests[0]).toBe(q);
    const next = newGame(8, 7, { level: 1, xp: 0, recent: s.recent });
    expect(next.recent).toEqual(s.recent);
    expect(freshGame(8, 7, { level: 1, xp: 0, recent: { zones: ['nowhere' as 'jungle', 'jungle'], quests: ['gone' as QuestId] } }).recent).toEqual({ zones: ['jungle'], quests: [], been: ['jungle', 'plains'], done: {}, paths: [], explored: {} }); // (level 1: the quests in the starting zone, never been in before);
  });

  it('finds a flight master by walking up to him, flies only to those found, and walks you on towards the quests (Steve 2026-12-17)', () => {
    let s = freshGame(5, zoneSeed(5, 'town'), { level: 1, xp: 0 });
    expect(flights(s)).toEqual([]); // (a new character: no flight paths, the city's road north the way out)
    s.questZone = 'plains';
    const city = zone(s.worldSeed), gate = city.exits!.find(e => e.to === 'plains')!;
    expect(objectives(s)).toEqual([gate.at]); // (the guide leads out of the north gate)
    s.player.pos = { ...city.flight.at }; expect(zoneKind(land(s, 'plains').s.worldSeed)).toBe('town'); // (he won't fly you there yet)
    // Walked to the Goldmeadows and up to its flight master: found, and it stays found.
    s = freshGame(5, zoneSeed(5, 'plains'), { level: 1, xp: 0 }); s.enemies = [];
    const z = zone(s.worldSeed); s.player.pos = { x: z.flight.at.x + 2, z: z.flight.at.z };
    const r = run(s, 12);
    expect(r.events.some(e => e.type === 'flightPath' && e.zone === 'plains')).toBe(true);
    expect(r.s.recent.paths).toEqual(['plains']);
    expect(freshGame(5, zoneSeed(5, 'town'), { level: 1, xp: 0, recent: r.s.recent }).recent.paths).toEqual(['plains']);
    // The way on foot to a zone: the next zone over, by the fewest passes.
    expect(nextZone('town', 'barrens')).toBe('plains'); expect(['haunted', 'swamp']).toContain(nextZone('plains', 'barrens')); expect(nextZone('haunted', 'barrens')).toBe('barrens'); // (two passes either way)
    for (const k of ZONES) expect(nextZone('town', k), k).not.toBeNull(); // (every zone can be walked to from the city)
  });

  it('offers quests in a zone from its level, in WoW\'s order (ZONE_LEVEL), but flies to every zone at any level (Steve 2026-12-17)', () => {
    expect(Object.keys(ZONE_LEVEL).sort()).toEqual([...ZONES].sort()); // (every wild zone has its level)
    expect(ZONE_LEVEL.plains).toBe(1); expect(ZONE_LEVEL.plague).toBeGreaterThanOrEqual(50); expect(ZONE_LEVEL.plague).toBeGreaterThanOrEqual(ZONE_LEVEL.snow);
    const town = zoneSeed(5, 'town'), s = newGame(5, town, { level: 1, xp: 0, recent: { zones: [], quests: [], paths: [...ZONES] } });
    expect(flights(s)).toHaveLength(ZONES.length); // (the city's flight master: every wild zone found, at level 1)
    s.player.pos = { ...zone(s.worldSeed).flight.at }; expect(zoneKind(land(s, 'jungle').s.worldSeed)).toBe('jungle'); // (no quests there yet, but he flies)
    expect(zoneLock(s, 'jungle')).toEqual({ level: 30 }); expect(zoneOpen(s, 'plains')).toBe(true);
    // No chain of quests in the zone before: only the level counts.
    const six = newGame(5, town, { level: 14, xp: 0, recent: { zones: ['plains'], quests: [], been: ['plains'] } });
    expect(zoneOpen(six, 'barrens')).toBe(true); expect(zoneOpen(six, 'haunted')).toBe(true); expect(zoneOpen(six, 'canyons')).toBe(false);
    // Level 1–9: only the starting zone has quests, so they stay there.
    for (let seed = 1; seed <= 20; seed++) expect(newGame(seed, 7, { level: 9, xp: 0, recent: { zones: ['plains'], quests: [], been: ['plains'] } }).questZone).toBe('plains');
    // Just reached, never quested in: the quests go there, every time.
    for (let seed = 1; seed <= 20; seed++) {
      const g = newGame(seed, 7, { level: 10, xp: 0, recent: { zones: ['plains'], quests: [], been: ['plains'] } });
      expect(g.questZone).toBe('haunted'); expect(g.recent.been).toEqual(['plains', 'haunted']); // (Duskpine next door first, Steve 2026-12-17)
    }
    for (let seed = 1; seed <= 20; seed++) expect(newGame(seed, 7, { level: 14, xp: 0, recent: { zones: ['haunted', 'plains'], quests: [], been: ['plains', 'haunted'] } }).questZone).toBe('barrens');
    // Never offered quests in a zone above your level.
    for (let seed = 1; seed <= 40; seed++) { const g = newGame(seed, 7, { level: 22, xp: 0, recent: { zones: ['moonwood'], quests: [], been: ['plains', 'barrens', 'haunted', 'canyons', 'moonwood'] } }); expect(ZONE_LEVEL[g.questZone as keyof typeof ZONE_LEVEL]).toBeLessThanOrEqual(22); }
    // Hand-ins are still counted per zone (questsIn).
    const p = flyTo(six, 'plains').s, k = p.givers.findIndex(g => g.where === 'plains');
    Object.assign(p.givers[k], { status: 'done', have: 99, step: CHAIN.steps });
    expect(questsIn(talkTo(p, k).s, 'plains')).toBe(1);
  });

  it('leans offers towards zones not flown to lately and quests not taken lately, at random rather than in a round', () => {
    const offers = (recent?: { zones: ZoneKind[]; quests: QuestId[] }) => {
      const where: Record<string, number> = {}, quests: Record<string, number> = {};
      for (let seed = 1; seed <= 1200; seed++) { const s = newGame(seed, 7, { level: 60, xp: 0, recent: { ...recent, been: [...ZONES] } as never }); /* (level 60, been everywhere: no zone newly open) */ where[s.questZone] = (where[s.questZone] ?? 0) + 1; for (const g of s.givers) quests[g.quest] = (quests[g.quest] ?? 0) + 1; }
      return { where, quests };
    };
    // (Each set of quests is in one zone; a character never flown anywhere starts in the Highbough Wilds, so both have flown once.)
    // (The quest taken lately: the one offered most, a zone's easiest being the first offered: RAMP.)
    const plain = offers({ zones: ['cove'], quests: [] }), top = Object.entries(plain.quests).sort((a, b) => b[1] - a[1])[0][0] as QuestId;
    const lately = offers({ zones: ['jungle', 'desert', 'swamp', 'cove'], quests: [top, 'ears'] });
    // The last zone flown to is offered far less, the one before a little more, a zone not flown to lately more often.
    expect(lately.where.jungle).toBeLessThan(plain.where.jungle * 0.4);
    expect(lately.where.desert).toBeLessThan(plain.where.desert * 0.75);
    expect(lately.where.desert).toBeGreaterThan(lately.where.jungle);
    const others = (w: Record<string, number>) => Object.entries(w).filter(([k]) => !['jungle', 'desert', 'swamp', 'cove'].includes(k)).reduce((a, [, n]) => a + n, 0);
    expect(others(lately.where)).toBeGreaterThan(others(plain.where)); // (summed: one zone alone can tie by chance)
    // Never ruled out: the zone just flown to and the quest just taken still come up now and then.
    expect(lately.where.jungle).toBeGreaterThan(0);
    expect(lately.quests[top] ?? 0).toBeLessThan(plain.quests[top] * 0.4);
    expect(lately.quests[top]).toBeGreaterThan(0);
  }, 60000); // (2,400 new games: fewer can tie the desert with the cave by chance)
});

describe('landing', () => {
  it('faces the settlement gate on landing in a wild zone', () => {
    const s = newGame(5, zoneSeed(77, 'swamp'));
    const z = zone(s.worldSeed), g = z.town!.gates[0].at, p = s.player;
    const want = Math.atan2(g.x - p.pos.x, g.z - p.pos.z);
    expect(Math.abs(Math.atan2(Math.sin(p.facing - want), Math.cos(p.facing - want)))).toBeLessThan(1e-6);
  });
});

describe('objects in the world and errands (Steve, 2026-12-17)', () => {
  /** A character in `where`'s settlement, its first giver offering `id` (at step `step`), the rest offering others. */
  const offer = (id: QuestId, where: ZoneKind, step = 1) => {
    const s = newGame(3); s.questZone = where;
    s.givers = [0, 1, 2].map(k => ({ quest: k ? (['ears', 'pelts'] as QuestId[])[k - 1] : id, have: 0, status: 'offer' as const, where, at: k, step: k ? 1 : step }));
    there(s, where); s.enemies = [];
    return s;
  };

  it('only one gather quest at a time: while one is on, the others offered are to slay or loot from the slain', () => {
    for (let n = 0; n < 60; n++) {
      const s = offer('stolencrates', 'plains'); s.seed = 1000 + n * 7919;
      const id = freshQuest(s, 'plains');
      expect(id && questDef(s, id).kind).not.toBe('gather');
    }
  });

  it('a gather quest lays its things about the zone (a few spare), each picked up by Loot beside it; the last makes it done and the rest go', () => {
    const s = offer('meadowbloom', 'plains'), q = questDef(s, 'meadowbloom');
    let r = talkTo(s, 0);
    expect(r.s.givers[0].status).toBe('taken');
    const nodes = r.s.nodes!.list;
    expect(r.s.nodes!.seed).toBe(r.s.worldSeed);
    expect(nodes.length).toBe(q.need + 2);
    const z = zone(r.s.worldSeed);
    for (const n of nodes) { expect(standable(z, n.pos)).toBe(true); expect(inTown(z.town!, n.pos)).toBe(false); }
    expect(objectives(r.s, false).length).toBe(nodes.length); // (the maps show where they are)
    // Not by one: Loot does nothing.
    r.s.player.pos = { ...z.flight.at }; expect(canLoot(r.s)).toBe(false);
    for (let k = 0; k < q.need; k++) {
      const n = r.s.nodes!.list.find(o => !o.done)!;
      r.s.player.pos = { x: n.pos.x + 1, z: n.pos.z };
      expect(canLoot(r.s)).toBe(true);
      r = run(r.s, 1, { loot: true });
      expect(r.events.some(e => e.type === 'questNode' && e.id === n.id)).toBe(true);
      expect(r.s.givers[0].have).toBe(k + 1);
    }
    expect(r.events.some(e => e.type === 'questReady')).toBe(true);
    expect(r.s.givers[0].status).toBe('done'); expect(r.s.nodes!.list).toHaveLength(0);
  });

  it('a use quest\'s things lie round the camps of its mobs; using one brings the camp near down on you', () => {
    const s = offer('torchtents', 'barrens'), q = questDef(s, 'torchtents'), z = zone(s.worldSeed);
    const r = talkTo(s, 0), nodes = r.s.nodes!.list;
    expect(nodes.length).toBe(q.need); // (none spare: each is a camp's own)
    for (const n of nodes) expect(z.camps.some(c => c.enemies.some(e => q.from.includes(e)) && Math.hypot(c.x - n.pos.x, c.z - n.pos.z) < 12)).toBe(true);
    const n = nodes[0], t = r.s;
    t.player.pos = { x: n.pos.x + 1, z: n.pos.z };
    t.enemies = [{ id: 900, type: 'centaur', level: t.level, camp: 5, home: { x: n.pos.x + 6, z: n.pos.z }, pos: { x: n.pos.x + 6, z: n.pos.z }, knock: { x: 0, z: 0 }, facing: 0, hp: 50, maxHp: 50, state: 'idle', t: 0, cd: 99, token: false, orbit: 1, slow: 0, bleed: 0, bleedT: 0, bleedDmg: 0, sunderT: 0 }];
    const u = run(t, 1, { loot: true });
    expect(u.s.givers[0].have).toBe(1);
    expect(u.s.enemies[0].state).not.toBe('idle');
  });

  it('flying away and back lays a gather quest\'s things out, as many as it still wants', () => {
    const s = offer('stolencrates', 'plains');
    const r = talkTo(s, 0); r.s.givers[0].have = 1;
    const t = flyTo(flyTo(r.s, 'town').s, 'plains').s;
    expect(t.nodes!.seed).toBe(t.worldSeed);
    // (Every zone is one fixed map now (plans.ts): flown back to, it's the same layout, so the things laid out there are
    // where you left them, none added while there are already as many as it wants.)
    expect(t.nodes!.list.map(n => n.pos)).toEqual(r.s.nodes!.list.map(n => n.pos));
    expect(t.nodes!.list.length).toBeGreaterThanOrEqual(questDef(t, 'stolencrates').need - 1 + 2);
  });

  it('an errand: taken, it goes to someone out at a landmark well away; handed in to them, the next quest is offered back in the settlement (Steve 2026-12-18)', () => {
    const s = offer('dispatch', 'plains', 2), z = zone(s.worldSeed), home = giverAt(s, 0);
    const r = talkTo(s, 0), g = r.s.givers[0];
    expect(g.status).toBe('done'); expect(g.dest).toBeDefined();
    const at = giverAt(r.s, 0), m = z.marks!.find(o => o.kind === g.dest)!;
    expect(Math.hypot(at.x - home.x, at.z - home.z)).toBeGreaterThan(40); // (out in the zone)
    expect(Math.hypot(at.x - m.x, at.z - m.z)).toBeLessThan(m.r + 10); // (by the landmark)
    expect(standable(z, at)).toBe(true);
    const h = talkTo(r.s, 0);
    expect(h.events.some(e => e.type === 'questDone')).toBe(true);
    const after = h.s.givers[0];
    expect(after.dest).toBeUndefined();
    expect(after.status).toBe('offer'); expect(after.step).toBe(3); expect(QUESTS.find(q => q.id === after.quest)!.kind).not.toBe('deliver');
    expect(giverAt(h.s, 0)).toEqual(home); // (back in the settlement, with their quest)
    expect(awayAt(after)).toBeNull();
  });

  it('an Explore quest (as WoW\'s): a landmark well out from where you land, done just by reaching it', () => {
    const s = offer('waymarkers', 'plains'), z = zone(s.worldSeed);
    let r = talkTo(s, 0);
    const n = r.s.nodes!.list[0];
    expect(Math.hypot(n.pos.x - z.flight.at.x, n.pos.z - z.flight.at.z)).toBeGreaterThan(60);
    expect(objectives(r.s, false)).toContainEqual(n.pos); // (the maps lead there)
    r.s.player.pos = { x: n.pos.x + 30, z: n.pos.z }; r = run(r.s, 1);
    expect(r.s.givers[0].have).toBe(0);
    r.s.player.pos = { x: n.pos.x + 4, z: n.pos.z }; expect(canLoot(r.s)).toBe(false); // (no button: arriving does it)
    r = run(r.s, 1);
    expect(r.s.givers[0].status).toBe('done');
  });

  it('killing a use or gather quest\'s mobs counts nothing for it: only doing the thing does (Steve: snares done with none set)', () => {
    const s = arena(['centaur', 0, -1.2]); take(s, 'torchtents', 0);
    const r = kill(s);
    expect(r.s.givers.find(g => g.quest === 'torchtents')!.have).toBe(0);
    expect(r.events.some(e => e.type === 'questItem')).toBe(false);
  });

  it('only WoW\'s own kinds of objective are offered (Steve: no made-up ones)', () => {
    for (const id of ['snares', 'proclamations', 'holywater', 'felcauldrons', 'charges']) expect(QUESTS.find(q => q.id === id)!.off).toBe(true);
    const s = newGame(3);
    for (const k of ZONES) expect(zoneQuests(s, k).some(q => q.off)).toBe(false);
  });

  it('about 3 quests in 4 are to slay mobs or loot their bodies (Steve, 2026-12-17)', () => {
    const s = newGame(3); s.questZone = 'plains'; there(s, 'plains'); s.level = 6; // (mid-zone: RAMP offers its middle camps' work)
    let fights = 0, all = 0;
    for (let k = 1; k <= 600; k++) {
      s.seed = k * 7919; s.givers = [];
      for (const deliver of [false, true, false]) { // (a giver's three steps: the second may be an errand)
        const id = freshQuest(s, 'plains', undefined, { deliver })!, q = questDef(s, id);
        all++; if (killQuest(q) || q.kind === 'boss' || q.kind === 'wanted') fights++;
      }
    }
    expect(fights / all).toBeGreaterThan(0.7); expect(fights / all).toBeLessThan(0.82);
  });

  it('given up, an errand goes back to its giver; errands are never a giver\'s first quest', () => {
    const s = offer('letters', 'plains', 2), r = talkTo(s, 0);
    const a = run(r.s, 1, { abandon: 0 });
    expect(a.s.givers[0].status).toBe('offer'); expect(a.s.givers[0].dest).toBe(r.s.givers[0].dest); // (offered again, to the same someone)
    expect(giverAt(a.s, 0)).toEqual(zone(a.s.worldSeed).town!.givers[0]);
    for (let seed = 1; seed < 30; seed++) {
      const t = newGame(seed, zoneSeed(seed, 'town'));
      expect(t.givers.every(g => QUESTS.find(q => q.id === g.quest)!.kind !== 'deliver')).toBe(true);
    }
  });
});

describe('the quests\' story (Steve, 2026-12-17)', () => {
  it('every quest that can be given has its giver\'s words, offering it and on its handing in; every zone its three named givers', async () => {
    const { STORY, GIVERS, contactOf, questStory } = await import('./story');
    for (const q of QUESTS.filter(q => !q.off)) { expect(STORY[q.id], q.id).toBeDefined(); expect(STORY[q.id]![0].length).toBeGreaterThan(30); }
    for (const k of ZONES) { expect(GIVERS[k], k).toHaveLength(3); expect(new Set(GIVERS[k]!.map(p => p.name)).size).toBe(3); }
    expect(contactOf('plains', 'mill')).toEqual(contactOf('plains', 'mill')); // (always the same one there)
    const t = questStory(QUESTS.find(q => q.id === 'dispatch')!, { name: 'Brynja', cls: 'Warrior', zone: 'The Goldmeadows', settlement: 'Lionsford', to: 'Scout Edda Rook', mark: 'the lumber mill' });
    expect(t.tell).toContain('Scout Edda Rook'); expect(t.tell).toContain('the lumber mill'); expect(t.tell).not.toContain('{');
    // (Every placeholder filled, {class} too, in every quest's words.)
    const c = { name: 'Brynja', cls: 'Warrior', zone: 'The Goldmeadows', settlement: 'Lionsford', to: 'Scout Edda Rook', mark: 'the lumber mill' };
    for (const q of QUESTS) { const w = questStory(q, c, 2); expect(w.tell + w.wait + w.done, q.id).not.toContain('{'); }
  });

  it('a settlement\'s givers are drawn as themselves, the same figures every visit', async () => {
    const { giverOf } = await import('./story');
    for (const seed of [3, 4]) {
      const z = zone(zoneSeed(seed, 'plains'));
      for (let k = 0; k < 3; k++) expect(z.town!.folk.find(f => f.giver === k)!.kind).toBe(giverOf('plains', k).look);
    }
  });
});

describe('enemy spells and interrupts (Steve 2026-12-18, the WoW way)', () => {
  /** A Warrior of level 12 with a bandit mage casting at him from `z` m away (its whole cast still to come). */
  const casting = (z: number) => {
    const s = at(Math.max(ABILITIES.pummel.level, ABILITIES.scatter.level), ['banditmage', 0, z]), e = s.enemies[0];
    e.state = 'windup'; e.t = e.castT = ENEMIES.banditmage.windup * CAST.time; e.hp = 99999; e.cd = 0; s.player.rage = 100; s.player.target = e.id;
    return s;
  };
  it('a caster\'s spell winds up twice its wind-up, in a cast bar (castT), and comes off its cooldown', () => {
    const s = at(12, ['banditmage', 0, -8]), e = s.enemies[0]; e.cd = 0; e.hp = 99999;
    const r = run(s, 2);
    const c = r.s.enemies[0];
    expect(c.state).toBe('windup'); expect(c.castT).toBeCloseTo(ENEMIES.banditmage.windup * CAST.time);
    expect(spellOf('banditmage')).toBe('Fireball'); expect(spellOf('archer')).toBeUndefined(); expect(spellOf('whelp')).toBeUndefined();
  });
  it('a hit only pushes a spell back; Pummel breaks it off and locks the caster out', () => {
    const s = sure(casting(-1.4)), t0 = s.enemies[0].t;
    const hit = run(s, secs(0.5), { strike: true });
    expect(hit.events.some(e => e.type === 'hit' && e.id === 1)).toBe(true);
    expect(hit.s.enemies[0].state).toBe('windup');
    expect(hit.s.enemies[0].t).toBeGreaterThan(t0 - 0.5); // (pushed back)
    expect(hit.events.some(e => e.type === 'interrupted')).toBe(false);
    hit.s.player.gcd = 0; hit.s.player.action = { kind: 'none' };
    const r = run(hit.s, 1, { ability: 'pummel' });
    expect(r.events).toContainEqual({ type: 'interrupted', id: 1, by: 'pummel' });
    expect(r.s.enemies[0].state).toBe('chase'); expect(r.s.enemies[0].lockT).toBeCloseTo(ABILITIES.pummel.lock, 1);
    expect(r.s.player.rage).toBe(hit.s.player.rage - ABILITIES.pummel.rage);
    // Locked out: it comes in and fights in melee, no spell, till the lock's up.
    const after = run(r.s, secs(ABILITIES.pummel.lock - 0.5));
    expect(after.events.some(e => e.type === 'shot' && !e.mine)).toBe(false);
    expect(after.events.some(e => e.type === 'enemySwing')).toBe(true); // (a blow instead)
  });
  it('the interrupt only while the target casts, and in reach', () => {
    const s = at(ABILITIES.pummel.level, ['banditmage', 0, -1.4]); s.player.rage = 100; s.player.target = 1;
    expect(run(s, 1, { ability: 'pummel' }).events.some(e => e.type === 'noRage')).toBe(true);
    expect(run(casting(-6), 1, { ability: 'pummel' }).events.some(e => e.type === 'interrupted')).toBe(false); // (out of reach)
  });
  it('a twin class\'s: the Rogue\'s Kick, the Hunter\'s Scatter Shot at range', () => {
    const r = casting(-1.4); r.cls = 'rogue';
    expect(run(r, 1, { ability: 'kick' }).events).toContainEqual({ type: 'interrupted', id: 1, by: 'kick' });
    const h = casting(-8); h.cls = 'archer';
    h.kit = kitOf({ ranged: { id: 9, kind: 'ranged', name: 'bow', level: 12, weapon: 'bow', damage: ratingFor(12), suffixes: [], stats: {} } }, 'archer'); setStyle(h, 'shield');
    expect(run(h, 1, { ability: 'scatter' }).events).toContainEqual({ type: 'interrupted', id: 1, by: 'scatter' });
  });
  it('a stun breaks a spell off too (no lock)', () => {
    const s = casting(-8);
    const r = run(s, secs(1), { ability: 'charge' });
    expect(r.events.some(e => e.type === 'interrupted' && e.id === 1 && !e.by)).toBe(true);
    expect(r.s.enemies[0].lockT ?? 0).toBe(0);
  });
  it('every class has one interrupt, popping up last, learned at an even level', () => {
    for (const [cls, ids] of Object.entries(CLASS_ABILITIES)) {
      const last = ids[ids.length - 1];
      expect(['pummel', 'scatter'], cls).toContain(TWIN[last] ?? last);
      expect(ABILITIES[last].level % 2, cls).toBe(0);
    }
  });
});
