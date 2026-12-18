// docs/mechanics.md must keep up with the game: every talent and enemy listed, with the real numbers.
import { describe, expect, it } from 'vitest';
import { ARCHER_TALENTS, MAGE_TALENTS, PALADIN_TALENTS, PRIEST_TALENTS, ROGUE_TALENTS, WARLOCK_TALENTS, DRUID_TALENTS, SHAMAN_TALENTS, TALENTS, XP } from './talents';
import { BRACKETS, CLOTH_BRACKETS, MAIL_BRACKETS, MAGE_SUFFIXES, STAT_NAMES, SUFFIXES } from './loot';
import { ABILITIES, DEFENCE, WEAPON_TYPES, ZONE_LEVEL, zoneLevels } from './tuning';
import { ENEMIES, ENEMY_NAMES, type EnemyType } from './tuning';

import guide from '../../docs/mechanics.md?raw';

const row = (name: string) => guide.split('\n').find((l: string) => l.startsWith(`| ${name} |`))?.split('|').slice(1, -1).map((c: string) => c.trim());

describe('docs/mechanics.md', () => {
  it('lists every talent with its effect per rank and maximum', () => {
    for (const t of [...TALENTS, ...ARCHER_TALENTS, ...MAGE_TALENTS, ...ROGUE_TALENTS, ...PRIEST_TALENTS, ...PALADIN_TALENTS, ...WARLOCK_TALENTS, ...DRUID_TALENTS, ...SHAMAN_TALENTS]) {
      const r = row(t.name);
      expect(r, t.name).toBeDefined();
      expect(r!.slice(1, 4)).toEqual([String(t.tier + 1), t.text, String(t.max)]);
    }
  });

  it('lists every suffix', () => {
    for (const s of [...SUFFIXES, ...MAGE_SUFFIXES]) expect(row(s.name), s.name).toBeDefined();
  });

  it('lists every suffix with its stats, every class of gear, each weapon type\'s speed, each style\'s parry and each ability\'s level and rage', () => {
    for (const s of [...SUFFIXES, ...MAGE_SUFFIXES]) expect(row(s.name)?.[1], s.name).toBe(s.stats.map(k => STAT_NAMES[k]).join(', '));
    for (const br of [BRACKETS, CLOTH_BRACKETS, MAIL_BRACKETS]) br.forEach((b, i) => expect(row(b)?.[1], b).toBe(`${i * 10 + 1}–${i * 10 + 10}`));
    for (const [w, d] of Object.entries(WEAPON_TYPES)) expect(row(w[0].toUpperCase() + w.slice(1))?.[1], w).toBe(`×${d.speed}`);
    expect(row('Weapon and shield')?.[1]).toBe(`${DEFENCE.parry.shield * 100}%`);
    expect(row('Two-handed')?.[1]).toBe(`${DEFENCE.parry.two * 100}%`);
    expect(row('Dual wield')?.[1]).toBe(`${DEFENCE.parry.dual * 100}%`);
    for (const a of Object.values(ABILITIES)) expect(row(a.name)?.slice(1, 3), a.name).toEqual([String(a.level), a.rage < 0 ? `+${-a.rage}` : String(a.rage)]);
  });

  it('lists every enemy with its health, hit, wind-up and XP', () => {
    for (const type of Object.keys(ENEMIES) as EnemyType[]) {
      const r = row(ENEMY_NAMES[type]), d = ENEMIES[type];
      expect(r, ENEMY_NAMES[type]).toBeDefined();
      expect(r!.slice(1, 5)).toEqual([String(d.hp), String(d.damage), `${d.windup} s`, String(XP[type])]);
    }
  });
});

describe('zone levels (the Guide)', () => {
  it('runs every zone from its opening level, overlapping the next, to 60 at most', () => {
    for (const k of Object.keys(ZONE_LEVEL) as (keyof typeof ZONE_LEVEL)[]) {
      const r = zoneLevels(k);
      expect(r.from).toBe(ZONE_LEVEL[k]);
      expect(r.to).toBeGreaterThan(r.from);
      expect(r.to).toBeLessThanOrEqual(60);
    }
  });
});
