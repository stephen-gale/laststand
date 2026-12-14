import { describe, expect, it } from 'vitest';
import { emptyStats, rollUp } from './stats';

describe('account stats', () => {
  it('roll every character up: counts summed, bests kept', () => {
    const a = rollUp(rollUp(emptyStats(), { timePlayed: 60, enemiesDefeated: 5, bestLevel: 7, fastestRun: 300, kills: { wolf: 3 }, zones: { cave: 1 } }), { timePlayed: 30, enemiesDefeated: 2, bestLevel: 4, fastestRun: 200, kills: { wolf: 1, rat: 1 }, zones: { cave: 2, swamp: 1 } });
    expect([a.timePlayed, a.enemiesDefeated, a.bestLevel, a.fastestRun, a.kills, a.zones]).toEqual([90, 7, 7, 200, { wolf: 4, rat: 1 }, { cave: 3, swamp: 1 }]);
  });
});
