import { describe, expect, it } from 'vitest';
import type { Item } from '../engine/loot';
import { against, compare, equip, learnLook, looksFor, parseProfile, shownWorn, worth, type Profile } from './profile';
import { handsOf, styleLevel } from '../engine/loot';
import { STYLE_LEVEL } from '../engine/tuning';
import { zone, zoneSeed } from '../engine/world';

const ring = (level: number, stats: Item['stats']): Item => ({ id: level, kind: 'chest', name: 'Test', level, suffixes: [], stats, material: 'plate', armour: 10 });

describe('gear comparison', () => {
  it("weighs attributes by class: a Knight's Strength, an Archer's Agility", () => {
    const str = ring(10, { str: 6 }), agi = ring(10, { agi: 6 });
    expect(worth('knight', str)).toBeGreaterThan(worth('knight', agi));
    expect(worth('archer', agi)).toBeGreaterThan(worth('archer', ring(10, { str: 6 })));
    // (A Knight wearing Agility sees the same level's Strength as better, and a higher level's Agility as worse than it.)
    const p = { cls: 'knight', level: 12, worn: { chest: agi }, bag: [] } as never;
    expect(compare(p, str)).toBe('up');
    const q = { cls: 'knight', level: 12, worn: { chest: str }, bag: [] } as never;
    expect(compare(q, ring(12, { agi: 7 }))).toBe('down');
  });
  it('goes by the armour you see, not the item level: a level up with the same armour and a point less Spirit is worse', () => {
    const worn = ring(7, { str: 2, spi: 3 }), next = ring(8, { str: 2, spi: 2 });
    expect(compare({ cls: 'knight', level: 8, worn: { chest: worn }, bag: [] } as never, next)).toBe('down');
    expect(compare({ cls: 'knight', level: 8, worn: { chest: worn }, bag: [] } as never, { ...next, armour: 12 })).toBe('up');
  });
});

describe('transmog', () => {
  it('collects your own armour looks for good, and shows a picked one over what is worn (only one collected)', () => {
    const p = { cls: 'knight', level: 40, worn: { chest: ring(36, {}) }, bag: [] } as unknown as Profile;
    expect(learnLook(p, ring(36, {}))).toBe(true); expect(learnLook(p, ring(33, {}))).toBe(false); // (the same class's look)
    expect(learnLook(p, { ...ring(3, {}), material: 'cloth' } as Item)).toBe(false); // (not his kind of armour)
    learnLook(p, ring(2, {}));
    expect(looksFor(p, 'chest')).toEqual([0, 3]);
    p.mog = { chest: 0 };
    expect(shownWorn(p).chest!.level).toBe(1); expect(p.worn.chest!.level).toBe(36); // (only how it's shown)
    p.mog = { chest: 5 }; expect(shownWorn(p).chest!.level).toBe(36); // (a look not collected: its own)
  });
  it('every city has a blacksmith (the wardrobe)', () => {
    for (let s = 1; s <= 40; s++) expect(zone(zoneSeed(s * 7919, 'town')).town!.pieces.some(q => q.kind.startsWith('t_blacksmith_'))).toBe(true);
  });
});

describe('starting names', () => {
  it("gives each class his and hers, fitting the class's figure, none too recognisable", async () => {
    const { NAMES, NAME_MAX, randomName, sexOf } = await import('./profile');
    const { figureOf } = await import('./models');
    const { CLASSES } = await import('../engine/loot');
    const all = new Set<string>();
    for (const c of CLASSES) {
      expect(sexOf(c)).toBe(figureOf(c).startsWith('knight') ? 'he' : 'she'); // (the Knight's figure a man, the Rogue's and Mage's women)
      for (const sex of ['he', 'she'] as const) {
        const l = NAMES[c][sex];
        expect(l.length).toBeGreaterThanOrEqual(15);
        for (const n of l) { expect(n.length).toBeLessThanOrEqual(NAME_MAX); expect(all.has(n), n).toBe(false); all.add(n); }
      }
      for (let i = 0; i < 50; i++) expect(NAMES[c][sexOf(c)]).toContain(randomName(c));
    }
    for (const famous of ['Zelda', 'Uther', 'Galahad', 'Lancelot', 'Merlin', 'Arthur', 'Elune', 'Aerith', 'Thrall', 'Jaina', 'Grommash']) expect(all.has(famous), famous).toBe(false);
  });
});

describe('off hand', () => {
  const sword: Item = { id: 0, kind: 'one', weapon: 'sword', name: 'Blade', level: 5, quality: 'common', stats: {}, damage: 5 } as unknown as Item;
  it('only classes that dual wield wear a one-hander in the off hand', () => {
    expect(handsOf('knight', 'one', 99)).toEqual(['main', 'off']);
    expect(handsOf('rogue', 'one', 99)).toEqual(['main', 'off']);
    expect(handsOf('paladin', 'one', 99)).toEqual(['main']);
    expect(handsOf('druid', 'one', 99)).toEqual(['main']);
    // No off hand to choose until Dual Wield's learnt (Steve, 2026-12-18).
    expect(handsOf('knight', 'one', STYLE_LEVEL.dual - 1)).toEqual(['main']);
    expect(handsOf('knight', 'one', STYLE_LEVEL.dual)).toEqual(['main', 'off']);
    expect(handsOf('rogue', 'one', styleLevel('rogue', 'dual') - 1)).toEqual(['main']);
  });
  it('compares a one-hander only with the main hand until Dual Wield is learnt', () => {
    const held = { ...sword, id: 1, name: 'Held' } as Item, p = { cls: 'knight', level: STYLE_LEVEL.dual - 1, worn: { main: held } } as unknown as Profile;
    expect(against(p, sword)).toBe(held); // (not the empty off hand)
    p.level = STYLE_LEVEL.dual;
    expect(against(p, sword)).toBeUndefined();
  });
  it("a Paladin's off-hand weapon from an old save goes back into the bag, and equip won't put one there", () => {
    const p = parseProfile(JSON.stringify({ cls: 'paladin', level: 20, worn: { off: { ...sword, id: 7 } }, bag: [{ ...sword, id: 8 }], nextItem: 9 }));
    expect(p.worn.off).toBeUndefined();
    expect(p.bag.map(i => i.id)).toContain(7);
    equip(p, 8, 'off');
    expect(p.worn.off).toBeUndefined();
    expect(p.worn.main?.id).toBe(8);
  });
  it('a character from when the cap was 30 is moved onto the 60 scale once, its gear too (30 is 60)', () => {
    const p = parseProfile(JSON.stringify({ cls: 'knight', level: 10, xp: 500, worn: { main: { ...sword, id: 7, level: 10 } }, bag: [{ ...sword, id: 8, level: 30 }], nextItem: 9 }));
    expect(p.level).toBe(20); expect(p.xp).toBe(0); expect(p.worn.main?.level).toBe(20); expect(p.bag[0].level).toBe(60); expect(p.cap60).toBe(true);
    expect(parseProfile(JSON.stringify(p)).level).toBe(20); // (only once)
    expect(parseProfile(JSON.stringify({ cls: 'mage' })).level).toBe(1); // (a new one)
  });
});
