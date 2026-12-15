import { describe, expect, it } from 'vitest';
import { RACES, RACE_BLURB, RACE_NAMES, raceOf } from './races';

describe('races', () => {
  it('reads a stored race, and anything else (or none) as Human', () => {
    expect(raceOf({ race: 'dwarf' })).toBe('dwarf');
    expect(raceOf({})).toBe('human');
    expect(raceOf({ race: 'orc' })).toBe('human');
  });
  it('names and describes every race', () => {
    for (const r of RACES) { expect(RACE_NAMES[r]).toBeTruthy(); expect(RACE_BLURB[r]).toBeTruthy(); }
  });
});
