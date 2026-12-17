import { describe, expect, it } from 'vitest';
import { ACHIEVEMENTS, BOSS_TYPES, CATEGORIES, FAMILIES, FOES, newlyEarned, progressOf, tally, type Progress } from './achievements';
import { emptyStats, track, getStats, checkAchievements } from './stats';
import { ENEMY_NAMES, type EnemyType } from '../engine/tuning';
import { ZONES } from '../engine/world';
import type { GameEvent, State } from '../engine/types';

const at = (over: Partial<Progress['stats']> = {}, level = 1): Progress => ({ stats: { ...emptyStats(), ...over }, level, worn: {} });

describe('achievements', () => {
  it('have unique ids, a known category and a goal', () => {
    expect(new Set(ACHIEVEMENTS.map(a => a.id)).size).toBe(ACHIEVEMENTS.length);
    for (const a of ACHIEVEMENTS) { expect(CATEGORIES.map(c => c.id)).toContain(a.cat); expect(a.goal).toBeGreaterThan(0); }
    for (const c of CATEGORIES) expect(ACHIEVEMENTS.some(a => a.cat === c.id), c.id).toBe(true);
  });
  it('put every enemy that is not a boss in exactly one family', () => {
    const all = Object.keys(ENEMY_NAMES) as EnemyType[];
    for (const t of all) expect(FAMILIES.filter(f => f.types.includes(t)).length + (BOSS_TYPES.includes(t) ? 1 : 0), t).toBe(1);
    expect(FOES.length + BOSS_TYPES.length).toBe(all.length);
  });
  it('a fresh character has none', () => expect(newlyEarned(at())).toEqual([]));
  it('read progress from what the stats already counted (and cap it at the goal)', () => {
    const p = at({ enemiesDefeated: 150, kills: { wolf: 60, fox: 50, chieftain: 1 }, bossesSlain: 1 }, 24);
    const ids = newlyEarned(p).map(a => a.id);
    expect(ids).toEqual(expect.arrayContaining(['kills100', 'family-beasts', 'boss-chieftain', 'level10', 'level20']));
    expect(ids).not.toContain('kills1000');
    expect(ids).not.toContain('level30');
    const k = ACHIEVEMENTS.find(a => a.id === 'kills1000')!;
    expect(progressOf(k, p)).toBe(150);
    expect(progressOf(ACHIEVEMENTS.find(a => a.id === 'kills100')!, p)).toBe(100);
  });
  it('count the zones flown to and the quests handed in for each', () => {
    const half = Object.fromEntries(ZONES.slice(0, 5).map(z => [z, 1]));
    const p = at({ zones: half, questZones: half, quests: 5 });
    expect(ACHIEVEMENTS.some(a => a.id === 'zones-all' || a.id.startsWith('zone-'))).toBe(false); // (flying to each zone went, for quests in each)
    expect(progressOf(ACHIEVEMENTS.find(a => a.id === 'quests-zones')!, p)).toBe(5);
    expect(progressOf(ACHIEVEMENTS.find(a => a.id === `zonequests-${ZONES[0]}`)!, p)).toBe(1);
    expect(newlyEarned(p).map(a => a.id)).toEqual(expect.arrayContaining(['quests1']));
  });
  it('count rare armour worn in every slot', () => {
    const blue = { id: 1, kind: 'head', name: 'x', level: 5, rarity: 'blue', suffixes: [], stats: {} } as const;
    const p: Progress = { ...at(), worn: { head: blue, shoulders: blue, chest: blue, hands: blue, legs: blue, feet: { ...blue, rarity: 'green' } } } as unknown as Progress;
    expect(progressOf(ACHIEVEMENTS.find(a => a.id === 'blue-set')!, p)).toBe(5);
  });
  it('tally what is earned per category', () => {
    const t = tally({ level10: 1, level20: 1, quests1: 1 }, 'character');
    expect(t.earned).toBe(2);
    expect(t.total).toBe(ACHIEVEMENTS.filter(a => a.cat === 'character').length);
    expect(tally({ level10: 1, quests1: 1 }).earned).toBe(2);
  });
  it('are earned from the game events, once each', () => {
    const s = { enemies: [], givers: [{ quest: 'bones', have: 0, status: 'done', where: 'cave' }] } as unknown as State;
    const ev: GameEvent[] = [{ type: 'flew', to: 'cave', name: 'Deepdelve' }, { type: 'discover', name: 'The Mine Head', xp: 5, pos: { x: 0, z: 0 } }, { type: 'questDone', id: 'bones', xp: 10, giver: 0 }, { type: 'pickup', id: 1, item: { id: 1, kind: 'head', name: 'x', level: 1, rarity: 'blue', suffixes: [], stats: {} } }];
    track(ev, s);
    const st = getStats();
    expect([st.zones.cave, st.quests, st.questZones.cave, st.blues, st.discovered]).toEqual([1, 1, 1, 1, 1]);
    const got = checkAchievements(1, {}).map(a => a.id);
    expect(got).toEqual(expect.arrayContaining(['quests1', 'blues1']));
    expect(st.earned.quests1).toBeGreaterThan(0);
    expect(checkAchievements(1, {})).toEqual([]);
  });
});
