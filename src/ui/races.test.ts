import { describe, expect, it } from 'vitest';
import { OPEN_CLASSES } from '../engine/loot';
import { ALLIANCE, FACTIONS, RACES, RACES_FOR, factionOf, racesFor, RACE_BLURB, RACE_NAMES, raceOf } from './races';

describe('races', () => {
  it('reads a stored race, and anything else (or none) as Human', () => {
    expect(raceOf({ race: 'dwarf' })).toBe('dwarf');
    expect(raceOf({})).toBe('human');
    expect(raceOf({ race: 'kobold' })).toBe('human');
  });
  it('names and describes every race', () => {
    for (const r of RACES) { expect(RACE_NAMES[r]).toBeTruthy(); expect(RACE_BLURB[r]).toBeTruthy(); }
  });
  it('puts every race on one side', () => {
    expect([...FACTIONS.alliance.races, ...FACTIONS.horde.races].sort()).toEqual([...RACES].sort());
    expect(factionOf('deathless')).toBe('horde');
    expect(factionOf('gnome')).toBe('alliance');
  });
  it('gives every class a race to be, as vanilla WoW allows', () => {
    for (const c of OPEN_CLASSES) { expect(RACES_FOR[c].length).toBeGreaterThan(0); for (const r of RACES_FOR[c]) expect(RACES).toContain(r); }
    expect(RACES_FOR.archer).not.toContain('human');
    expect(RACES_FOR.mage).not.toContain('dwarf');
    expect(RACES_FOR.archer).toContain('orc');
    expect(RACES_FOR.mage).not.toContain('orc');
    expect(RACES_FOR.mage).toContain('troll');
    expect(RACES_FOR.archer).not.toContain('gnome');
    expect(RACES_FOR.druid).toContain('tauren');
    expect(RACES_FOR.rogue).not.toContain('tauren');
  });
  it('offers only Alliance races while the Horde is out (and no Shaman, a Horde-only class)', () => {
    for (const c of OPEN_CLASSES) for (const r of racesFor(c)) expect(ALLIANCE).toContain(r);
    expect(racesFor('shaman')).toEqual([]);
    expect(racesFor('druid')).toEqual(['nightelf']);
  });
});
