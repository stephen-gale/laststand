import { describe, expect, it } from 'vitest';
import { ARMOUR_OF, CLASSES, EPIC_SETS, armourType, epicItem, rollItem, starterGear, usable, type ItemKind } from './loot';

// Steve (2026-12-15): nothing a class can't use ever drops for it (no plate for the Mage): every loot pool, every class.
describe('loot pools hold only usable items', () => {
  for (const cls of CLASSES) it(cls, () => {
    let seed = 7 + CLASSES.indexOf(cls);
    for (const lvl of [1, 5, 9, 10, 16, 22, 30]) for (const rarity of ['green', 'blue'] as const) for (let k = 0; k < 150; k++) {
      let it; [it, seed] = rollItem(seed, Math.max(1, lvl - 2), k, rarity, lvl, cls, {}, lvl < 6 && k % 2 === 0);
      expect(usable(cls, it, lvl), `${cls} L${lvl}: ${it.name}`).toBe(true);
      if (armourType(it)) expect(armourType(it)).toBe(ARMOUR_OF[cls]);
    }
    for (const kind of Object.keys(EPIC_SETS[cls].pieces) as ItemKind[]) expect(usable(cls, epicItem(cls, kind, 1)), `${cls} epic ${kind}`).toBe(true);
    for (const it of Object.values(starterGear(cls))) expect(usable(cls, it!, 1), `${cls} starter ${it!.name}`).toBe(true);
  });
});
