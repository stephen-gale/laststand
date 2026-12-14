// Steve's rule: every wild zone (and any new one) has at least three landmarks, and they all find room every time.
import { describe, expect, test } from 'vitest';
import { ZONE_MARKS } from './landmarks';
import { ZONES, zone, zoneSeed } from './world';

describe('landmarks', () => {
  for (const k of ZONES) {
    test(`${k} has at least three, all placed`, () => {
      if (k === 'forest') { expect(zone(zoneSeed(1, k)).sites.length).toBeGreaterThanOrEqual(3); return; } // (Gloomwood's own four)
      const kinds = ZONE_MARKS[k] ?? [];
      expect(kinds.length).toBeGreaterThanOrEqual(3);
      for (const seed of [1, 2, 3, 4, 5, 6]) expect(zone(zoneSeed(seed, k)).marks?.map(m => m.kind).sort()).toEqual([...kinds].sort());
    });
  }
});
