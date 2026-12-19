import { describe, expect, it } from 'vitest';
import { ARC_IDS, ARCHER_ARC, ARCHER_POPUPS, CLUSTER, FAN, POPUPS, REACH, SLOTS, SLOT_SIZE, STRIKE, STYLE_BTN, fan, PAD, padArc, isTablet } from './layout';
import { ABILITY_IDS, ARCHER_IDS } from '../engine/tuning';

describe('tablet joystick', () => {
  it('its buttons sit round it in an arc, clear of it and of each other, on screen', () => {
    const arc = Object.values(padArc()), r = REACH(54);
    for (const b of arc) {
      expect(Math.hypot(b.x - PAD.x, b.y - PAD.y) - PAD.size / 2 - r).toBeGreaterThanOrEqual(8);
      expect(Math.min(b.x, b.y)).toBeGreaterThan(r);
    }
    for (let i = 1; i < arc.length; i++) expect(Math.hypot(arc[i].x - arc[i - 1].x, arc[i].y - arc[i - 1].y)).toBeGreaterThanOrEqual(2 * r + 8);
    expect(PAD.x - PAD.size / 2).toBeGreaterThan(20);
  });
  it('only on a tablet-sized screen', () => {
    expect(isTablet(393, 744)).toBe(false); expect(isTablet(744, 393)).toBe(false);
    expect(isTablet(800, 1280)).toBe(true); expect(isTablet(1280, 800)).toBe(true);
  });
});

describe('button layout', () => {
  it('however many abilities you have, they fan out evenly round 135°, inside the cluster, clear of each other', () => {
    for (const ids of [ARC_IDS, ARCHER_ARC]) for (let n = 1; n <= ids.length; n++) {
      const pos = Object.values(fan(ids.slice(0, n)));
      const angles = pos.map(p => (Math.atan2(p.y - STRIKE.y, p.x - STRIKE.x) * 180 / Math.PI + 360) % 360);
      expect((Math.max(...angles) + Math.min(...angles)) / 2).toBeCloseTo(135, 0);
      for (const p of pos) { expect(p.x - SLOT_SIZE / 2).toBeGreaterThanOrEqual(0); expect(p.y + SLOT_SIZE / 2).toBeLessThanOrEqual(CLUSTER.h); }
      for (const p of pos) expect(Math.hypot(p.x - STRIKE.x, p.y - STRIKE.y)).toBeLessThanOrEqual(REACH(STRIKE.size) + REACH(SLOT_SIZE) + FAN.gap + 1); // (hugging Charge)
      for (let i = 1; i < pos.length; i++) expect(Math.hypot(pos[i].x - pos[i - 1].x, pos[i].y - pos[i - 1].y)).toBeGreaterThan(REACH(SLOT_SIZE) * 2 + 6); // (rims a clear gap apart)
    }
  });

  it('every ability has a slot in the cluster, or pops up under the warrior', () => {
    expect(Object.keys(SLOTS).sort()).toEqual([...ARC_IDS].sort());
    expect([...ARC_IDS, ...POPUPS, 'charge'].sort()).toEqual([...ABILITY_IDS].sort()); // (Charge: the big button)
    expect([...ARCHER_ARC, ...ARCHER_POPUPS, 'concussive'].sort()).toEqual([...ARCHER_IDS].sort()); // (the Archer's: Concussive Shot)
  });

  it('every button fits in the cluster and clears Strike and every other by 8 px, all at least 44 px', () => {
    const all = [...Object.values(SLOTS).map(p => ({ ...p, r: SLOT_SIZE / 2 })), { ...STYLE_BTN, r: STYLE_BTN.size / 2 }];
    all.forEach((p, i) => {
      expect(p.x - p.r).toBeGreaterThanOrEqual(0);
      expect(p.x + p.r).toBeLessThanOrEqual(CLUSTER.w);
      expect(p.y - p.r).toBeGreaterThanOrEqual(0);
      expect(p.y + p.r).toBeLessThanOrEqual(CLUSTER.h);
      expect(p.r * 2).toBeGreaterThanOrEqual(44);
      expect(Math.hypot(p.x - STRIKE.x, p.y - STRIKE.y)).toBeGreaterThanOrEqual(REACH(STRIKE.size) + REACH(p.r * 2));
      for (const q of all.slice(i + 1)) expect(Math.hypot(p.x - q.x, p.y - q.y)).toBeGreaterThanOrEqual(p.r + q.r + 8);
    });
  });
});
