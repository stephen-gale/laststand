import { describe, expect, it } from 'vitest';
import { CHUNK_GRID } from './chunks';
import { OPPOSITE, SIDE_STEP, WORLD_GRID, ZONE_PLANS } from './plans';
import { newGame, step, zoneQuests } from './sim';
import { killQuest } from './talents';
import type { Input } from './types';
import { CELL, easierThan, WOODED, ZONES, campTypes, cellProps, collide, standable, zone, zoneAreas, zoneKind, BY_WATER, zoneSeed, type DungeonKind, type ZoneKind } from './world';
import { CAMP, FLIGHT, PASS, SPREAD } from './tuning';
import { contactAt, destFor } from './errands';
import { SIDE_OUT } from './town';
import type { GameEvent } from './types';

// Hand-designed zone plans (plans.ts; Steve, 2026-12-17): every wild zone one fixed map of pockets, quiet ground and
// passes to its neighbours, laid out the same on every visit.
const idle: Input = { move: { x: 0, z: 0 }, strike: false, ability: null };

describe('zone plans', () => {
  it('lets you walk through the woods of every wooded zone, never out past its rim (Steve, 2026-12-18)', () => {
    for (const kind of WOODED) {
      const seed = zoneSeed(3, kind), dg = zone(seed).dungeons[0], woods = [...dg.woods!];
      expect(woods.length, kind).toBeGreaterThan(100);
      const b = dg.box, inner = woods.filter(k => { const [cx, cz] = k.split(',').map(Number); return Math.min(cx - b.cx0, b.cx1 - cx, cz - b.cz0, b.cz1 - cz) > 7; }); // (not near the edge, where the mountains hold you off)
      for (const k of inner.slice(0, 200)) {
        const [cx, cz] = k.split(',').map(Number), p = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
        collide(seed, p, 0.5);
        expect([p.x, p.z], kind).toEqual([(cx + 0.5) * CELL, (cz + 0.5) * CELL]);
      }
      // (The rim round the zone stays solid: its outermost cells are never woods.)
      for (const k of woods) { const [cx, cz] = k.split(',').map(Number); expect(cx > b.cx0 && cx < b.cx1 && cz > b.cz0 && cz < b.cz1).toBe(true); }
      // (Walking: north through the deepest stretch of wood, he goes the whole way.)
      const w = dg.woods!, deep = woods.map(k => k.split(',').map(Number)).find(([x, z]) => [0, 1, 2, 3, 4].every(n => [-1, 0, 1].every(i => w.has(`${x + i},${z - n}`))));
      expect(deep, kind).toBeDefined();
      let st = newGame(3, seed, { level: 3, xp: 0 });
      st.player.pos = { x: (deep![0] + 0.5) * CELL, z: (deep![1] + 0.5) * CELL }; st.enemies = [];
      const z0 = st.player.pos.z;
      for (let t = 0; t < 60; t++) { st = step(st, { move: { x: 0, z: -1 }, strike: false }).state; st.enemies = []; }
      expect(z0 - st.player.pos.z, kind).toBeGreaterThan(4);
    }
    expect(zone(zoneSeed(3, 'canyons')).dungeons[0].woods).toBeUndefined();
  });

  const W = CHUNK_GRID.w;
  it('every wild zone has a plan: 20 slots, one settlement, the lair, every landmark', () => {
    for (const k of ZONES) {
      const plan = ZONE_PLANS[k as DungeonKind];
      expect(plan, k).toBeDefined();
      expect(plan!.slots).toHaveLength(20);
      const settle = plan!.slots.findIndex(sl => sl.id === 'settle');
      // (Never on a sea side's shore row: the cove's landing stands back from the beach. Elsewhere where the WoW zone's town is.)
      const onSea = (plan!.sea ?? []).some(sd => sd === 'n' ? settle < W : sd === 's' ? Math.floor(settle / W) === CHUNK_GRID.h - 1 : sd === 'w' ? settle % W === 0 : settle % W === W - 1);
      expect(onSea, `${k} settlement off the shore`).toBe(false);
      if (k === 'cove') expect(plan!.sea, 'the cove has a sea').toBeDefined();
      expect(plan!.slots.filter(sl => sl.id === 'lair'), `${k} lair`).toHaveLength(1);
      expect(plan!.slots.filter(sl => sl.id === 'settle'), `${k} settle`).toHaveLength(1);
    }
  });

  it('lays a zone out the same whatever the seed', () => {
    for (const k of ['plains', 'cove', 'canyons'] as ZoneKind[]) {
      const a = zone(zoneSeed(3, k)), b = zone(zoneSeed(901, k));
      expect([...a.dungeons[0].open].sort(), k).toEqual([...b.dungeons[0].open].sort());
      expect(a.camps.map(c => [c.x, c.z, c.enemies[0]]), k).toEqual(b.camps.map(c => [c.x, c.z, c.enemies[0]]));
    }
  });

  it("lays the cove's sea along its plan's sea sides, and only there", () => {
    const c = zone(zoneSeed(5, 'cove')).dungeons[0], b = c.box, wet = (cells: string[]) => cells.filter(k => c.lava.has(k)).length / cells.length;
    const row = (cz: number) => Array.from({ length: b.cx1 - b.cx0 + 1 }, (_, n) => `${b.cx0 + n},${cz}`), col = (cx: number) => Array.from({ length: b.cz1 - b.cz0 + 1 }, (_, n) => `${cx},${b.cz0 + n}`);
    expect(c.sea).toEqual(['s', 'w']);
    expect(wet(row(b.cz1))).toBeGreaterThan(0.9);
    expect(wet(col(b.cx0))).toBeGreaterThan(0.9);
    expect(wet(row(b.cz0))).toBeLessThan(0.2);
    expect(wet(col(b.cx1))).toBeLessThan(0.2);
  });

  it('passes pair up between neighbours, on opposite sides, and can be walked to from the settlement', () => {
    for (const k of ZONES) {
      const plan = ZONE_PLANS[k as DungeonKind]!;
      for (const e of plan.exits) {
        const back = e.to === 'town' ? zone(zoneSeed(5, 'town')).exits?.find(o => o.to === k) : ZONE_PLANS[e.to as DungeonKind]?.exits.find(o => o.to === k);
        expect(back, `${k} -> ${e.to} has a way back`).toBeDefined();
        expect(back!.side, `${k} -> ${e.to}`).toBe(OPPOSITE[e.side]);
        const slotRow = Math.floor(e.slot / W), slotCol = e.slot % W;
        expect(e.side === 'n' ? slotRow === 0 : e.side === 's' ? slotRow === CHUNK_GRID.h - 1 : e.side === 'w' ? slotCol === 0 : slotCol === W - 1, `${k} exit ${e.side} on its edge`).toBe(true);
      }
      const z = zone(zoneSeed(5, k)), key = (x: number, zz: number) => `${Math.floor(x / CELL)},${Math.floor(zz / CELL)}`;
      expect(z.exits?.length ?? 0, k).toBe(plan.exits.length);
      const start = key(z.start.x, z.start.z), seen = new Set([start]), todo = [start];
      const ok = (cx: number, cz: number) => standable(z, { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL });
      while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = `${x + dx},${y + dz}`; if (!seen.has(n) && ok(x + dx, y + dz)) { seen.add(n); todo.push(n); } } }
      for (const e of z.exits ?? []) {
        expect(seen.has(key(e.land.x, e.land.z)), `${k} -> ${e.to} landing reached`).toBe(true);
        expect(seen.has(key(e.at.x, e.at.z)), `${k} -> ${e.to} mouth reached`).toBe(true);
        expect(z.dungeons[0].road?.has(key(e.land.x, e.land.z)), `${k} -> ${e.to} on the road`).toBe(true);
      }
    }
  }, 60000);

  it('keeps the road in from an easier zone to the settlement to the zone\'s easiest mobs (Steve, 2026-12-18: "level 16 spiders on the path to the town"; roads out can be hard)', () => {
    for (const k of ZONES) {
      const z = zone(zoneSeed(5, k)), road = z.dungeons[0].road!, key = (x: number, zz: number) => `${Math.floor(x / CELL)},${Math.floor(zz / CELL)}`;
      // (Along the road from the landing, the way that heads for the flight master, as he'd walk it.)
      const goal = key(z.start.x, z.start.z), [gx, gz] = goal.split(',').map(Number);
      for (const e of (z.exits ?? []).filter(e => easierThan(e.to, k))) {
        const from = key(e.land.x, e.land.z), back = new Map<string, string | null>([[from, null]]), todo = [from];
        let end: string | undefined;
        for (let q = 0; q < todo.length && !end; q++) {
          const [x, y] = todo[q].split(',').map(Number);
          if (Math.hypot(x - gx, y - gz) <= 16) { end = todo[q]; break; } // (at the settlement: each gate's road its own, joined by the streets)
          for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) { const n = `${x + dx},${y + dz}`; if (road.has(n) && !back.has(n)) { back.set(n, todo[q]); todo.push(n); } }
        }
        expect(end, `${k} -> ${e.to} road to the settlement`).toBeDefined();
        const path: { x: number; z: number }[] = [];
        for (let c: string | null | undefined = end; c; c = back.get(c)) { const [x, y] = c.split(',').map(Number); path.push({ x: (x + 0.5) * CELL, z: (y + 0.5) * CELL }); }
        const by = z.camps.filter(c => !c.boss && path.some(p => Math.hypot(p.x - c.x, p.z - c.z) < CAMP.aggro + 8));
        expect(by.filter(c => c.tier > 0).map(c => `${c.enemies[0]}@${c.tier}`), `${k} -> ${e.to}`).toEqual([]);
      }
    }
  }, 60000);

  it('keeps each kind to its pockets, finds every kind of the zone a home, and gets harder further from the settlement', () => {
    for (const k of ZONES) {
      const z = zone(zoneSeed(5, k)), plan = ZONE_PLANS[k as DungeonKind]!, ch = z.dungeons[0].chunks!;
      const have = new Set(z.camps.flatMap(c => c.enemies)), missing = campTypes(k as DungeonKind).filter(t => !have.has(t));
      expect(missing, `${k} kinds without a home`).toEqual([]);
      // (Pockets further from the settlement are tougher than those beside it.)
      const home = plan.slots.findIndex(sl => sl.id === 'settle'), far = (n: number) => Math.max(Math.abs(n % W - home % W), Math.abs(Math.floor(n / W) - Math.floor(home / W)));
      const tierOf = (near: boolean) => { const ts = plan.slots.filter((sl, n) => sl.mob && (far(n) <= 1) === near).map(sl => sl.tier ?? 0); return ts.reduce((a, b) => a + b, 0) / Math.max(1, ts.length); };
      expect(tierOf(false), k).toBeGreaterThan(tierOf(true));
      // (A quiet slot with nobody in it has no camps; a lone one only a few.)
      const slotOf = (x: number, zz: number) => { const i = Math.floor((x / CELL - ch.origin.cx) / 22), j = Math.floor((zz / CELL - ch.origin.cz) / 22); return j * W + i; };
      for (const c of z.camps.filter(c => !c.boss)) { const sl = plan.slots[c.area ?? slotOf(c.x, c.z)]; expect(!!(sl.mob || sl.lone), `${k} camp in quiet ${sl.id}`).toBe(true); }
    }
  }, 60000);

  it('has enough of a quest\'s mobs in one area to do it there: its kills on average with a quarter to spare', () => {
    // (Steve, 2026-12-18: "ensure there's enough mobs for a quest in 1 area"; the wolf pelts wanted more than the wood held.)
    const short: string[] = [];
    for (const k of ZONES) {
      const s = newGame(5, zoneSeed(5, 'town')), seed = zoneSeed(s.townSeed, k), areas = zoneAreas(seed);
      for (const q of zoneQuests(s, k, seed)) {
        if (!killQuest(q)) continue;
        const most = Math.max(...areas.map(a => a.filter(e => q.from.includes(e)).length));
        expect(most, `${k} ${q.id}`).toBeGreaterThanOrEqual(q.need / q.chance);
        if (most < Math.ceil(q.need / q.chance * SPREAD.quest) && !q.from.every(e => BY_WATER.includes(e))) short.push(`${k} ${q.id} ${most}`);
      }
    }
    expect(short, 'areas with no room for the spare (the murlocs are let off: the water\'s edge only has so much room)').toEqual([]);
  }, 60000);

  it('walks you out through a pass into the zone next door, on without a break just inside the way back', () => {
    const s = newGame(5, zoneSeed(5, 'plains'), { level: 3, xp: 0 }), z = zone(s.worldSeed), out = z.exits!.find(e => e.to === 'swamp')!;
    s.player.pos = { x: out.at.x + Math.sign(out.at.x) * 0.2, z: out.at.z }; s.enemies = []; // (over the mouth's line)
    let st = s;
    for (let t = 0; t < 12 && zoneKind(st.worldSeed) === 'plains'; t++) st = step(st, idle).state;
    expect(zoneKind(st.worldSeed)).toBe('swamp');
    const there = zone(st.worldSeed).exits!.find(e => e.to === 'plains')!;
    expect(Math.hypot(st.player.pos.x - there.at.x, st.player.pos.z - there.at.z)).toBeLessThan(PASS.half + 1);
    for (let t = 0; t < 30; t++) st = step(st, idle).state; // (standing there doesn't send him straight back)
    expect(zoneKind(st.worldSeed)).toBe('swamp');
  });

  it('walks you out of the city by its north gate onto the Goldmeadows, and back in', () => {
    let st = newGame(5, zoneSeed(5, 'town'), { level: 1, xp: 0 });
    const out = zone(st.worldSeed).exits!.find(e => e.to === 'plains')!;
    expect(zoneKind(st.worldSeed)).toBe('town');
    st.player.pos = { ...out.land };
    for (let t = 0; t < 60 * 12 && zoneKind(st.worldSeed) === 'town'; t++) st = step(st, { ...idle, move: { x: 0, z: -1 } }).state;
    expect(zoneKind(st.worldSeed)).toBe('plains');
    const back = zone(st.worldSeed).exits!.find(e => e.to === 'town')!;
    expect(Math.hypot(st.player.pos.x - back.at.x, st.player.pos.z - back.at.z)).toBeLessThan(PASS.half + 1);
    st.enemies = []; st.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
    const d = Math.hypot(back.at.x - back.land.x, back.at.z - back.land.z), move = { x: (back.at.x - back.land.x) / d, z: (back.at.z - back.land.z) / d };
    for (let t = 0; t < 60 * 12 && zoneKind(st.worldSeed) === 'plains'; t++) st = step(st, { ...idle, move }).state;
    expect(zoneKind(st.worldSeed)).toBe('town');
    expect(Math.hypot(st.player.pos.x - out.at.x, st.player.pos.z - out.at.z)).toBeLessThan(PASS.half + 1);
  });

  it('every zone and the city on the world map, each pass joining neighbours on it the way it faces', () => {
    for (const k of [...ZONES, 'town' as const]) expect(WORLD_GRID[k], k).toBeDefined();
    const at = Object.values(WORLD_GRID).map(c => c!.join(','));
    expect(new Set(at).size).toBe(at.length); // (no two in one place)
    for (const k of ZONES) for (const e of ZONE_PLANS[k]!.exits) {
      const [x, y] = WORLD_GRID[k]!, [dx, dy] = SIDE_STEP[e.side];
      expect(WORLD_GRID[e.to], `${k} ${e.side} -> ${e.to}`).toEqual([x + dx, y + dy]);
    }
  });

  it('every pass can be walked out of from its landing, nothing in the way', () => {
    for (const k of ZONES) {
      const z = zone(zoneSeed(5, k));
      for (const e of z.exits ?? []) {
        let st = newGame(5, zoneSeed(5, k), { level: 30, xp: 0 }); st.enemies = []; st.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
        st.player.pos = { ...e.land };
        const d = Math.hypot(e.at.x - e.land.x, e.at.z - e.land.z), move = { x: (e.at.x - e.land.x) / d, z: (e.at.z - e.land.z) / d };
        for (let t = 0; t < 60 * 12 && zoneKind(st.worldSeed) === k; t++) st = step(st, { ...idle, move }).state;
        expect(zoneKind(st.worldSeed), `${k} -> ${e.to} (stuck at ${Math.round(st.player.pos.x)},${Math.round(st.player.pos.z)})`).toBe(e.to);
      }
    }
  }, 120000);

  it('walks on through a pass the way he was going, as far across it as he was', () => {
    const s = newGame(5, zoneSeed(5, 'plains'), { level: 3, xp: 0 }), out = zone(s.worldSeed).exits!.find(e => e.to === 'haunted')!; // (the north pass)
    s.enemies = []; s.camps.forEach(c => { c.status = 'cleared'; c.timer = 1e9; });
    s.player.pos = { x: out.at.x + 2, z: out.at.z + 6 };
    let st = s;
    for (let t = 0; t < 120 && zoneKind(st.worldSeed) === 'plains'; t++) st = step(st, { ...idle, move: { x: 0, z: -1 } }).state;
    expect(zoneKind(st.worldSeed)).toBe('haunted');
    const back = zone(st.worldSeed).exits!.find(e => e.to === 'plains')!;
    expect(st.player.pos.x - back.at.x).toBeCloseTo(2, 0); // (as far across)
    expect(back.at.z - st.player.pos.z).toBeGreaterThanOrEqual(0); expect(back.at.z - st.player.pos.z).toBeLessThan(1); // (just inside its mouth, as far over as he was)
    expect(Math.cos(st.player.facing)).toBeLessThan(-0.9); // (still facing north)
  });

  it('flies you on the flight master\'s gryphon over the zone, into the next in the clouds, and down by its master', () => {
    let st = newGame(5, zoneSeed(5, 'plains'), { level: 20, xp: 0 });
    st.enemies = []; (st.recent.paths ??= []).push('swamp' as never);
    st.player.pos = { ...zone(st.worldSeed).flight.at };
    const seen: GameEvent[] = [];
    let r = step(st, { ...idle, fly: 'swamp' }); st = r.state; seen.push(...r.events);
    expect(st.player.flight?.leg).toBe(0);
    let ticks = 0;
    while (st.player.flight && ticks++ < 60 * 120) { r = step(st, { ...idle, move: { x: 1, z: 0 } }); st = r.state; seen.push(...r.events); }
    expect(zoneKind(st.worldSeed)).toBe('swamp');
    const land = zone(st.worldSeed).flight.land;
    expect(Math.hypot(st.player.pos.x - land.x, st.player.pos.z - land.z)).toBeLessThan(0.5);
    expect(seen.map(e => e.type).filter(t => ['takeoff', 'flew', 'landed'].includes(t))).toEqual(['takeoff', 'flew', 'landed']);
    const flew = seen.find(e => e.type === 'flew'); expect(flew && flew.type === 'flew' && flew.shift).toBeTruthy();
    expect(ticks / 60).toBeGreaterThan(5); expect(ticks / 60).toBeLessThan(40); // (real time: a short flight, not a loading screen)
    expect(FLIGHT.speed).toBeGreaterThan(0);
  });

  it("holds you out of the mountains round a zone's edge, its own and the next zone's drawn past a pass", () => {
    // (Steve, 2026-12-18: "You shouldn't be able to run through the rocks at the edge of the map".)
    const inside: string[] = [];
    for (const k of ZONES) {
      const seed = zoneSeed(5, k), z = zone(seed), dg = z.dungeons[0], b = dg.box;
      const hills: { x: number; z: number; r: number }[] = [];
      const add = (zs: number, ox: number, oz: number, keep: (x: number, z: number) => boolean) => {
        for (let cx = b.cx0 - 4; cx <= b.cx1 + 4; cx++) for (let cz = b.cz0 - 4; cz <= b.cz1 + 4; cz++) {
          if (cx >= b.cx0 + 12 && cx <= b.cx1 - 12 && cz >= b.cz0 + 12 && cz <= b.cz1 - 12) continue;
          for (const p of cellProps(zs, cx - ox / CELL, cz - oz / CELL)) if (p.kind.endsWith('mountain') && p.r === 5 && keep(p.x, p.z)) hills.push({ x: p.x + ox, z: p.z + oz, r: p.scale * 0.9 });
        }
      };
      add(seed, 0, 0, () => true);
      for (const e of z.exits ?? []) {
        if (e.side !== 'e' && e.side !== 's') continue;
        const ns = zoneSeed(5, e.to), back = zone(ns).exits?.find(x => x.to === k), n = back && SIDE_OUT[back.side];
        if (back && n) add(ns, e.at.x - back.at.x, e.at.z - back.at.z, (x, zz) => { const d = (x - back.at.x) * n.x + (zz - back.at.z) * n.z; return d > 0 && d < 16; });
      }
      zone(seed);
      // (From clear open ground near each edge, walk straight out at it for 45 m.)
      for (const c of dg.open) {
        const [cx, cz] = c.split(',').map(Number);
        if ((cx + cz) % 3) continue;
        const side = cx - b.cx0 < 8 ? 'w' : b.cx1 - cx < 8 ? 'e' : cz - b.cz0 < 8 ? 'n' : b.cz1 - cz < 8 ? 's' : null;
        if (!side) continue;
        const v = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL }, out = SIDE_OUT[side];
        if (hills.some(m => Math.hypot(m.x - v.x, m.z - v.z) < m.r + 0.5)) continue; // (ground buried under them: nobody gets there)
        for (let t = 0; t < 150; t++) { v.x += out.x * 0.3; v.z += out.z * 0.3; collide(seed, v, 0.5); }
        const h = hills.find(m => Math.hypot(m.x - v.x, m.z - v.z) < m.r);
        if (h) inside.push(`${k} from ${c} to ${v.x.toFixed(1)},${v.z.toFixed(1)}`);
      }
    }
    expect(inside.slice(0, 8)).toEqual([]);
  }, 120000);
});

describe('someone out at a landmark', () => {
  it('stands out of reach of the camps wherever a delivery sends you (Steve, 2026-12-18: not among the murlocs)', () => {
    for (const kind of Object.keys(ZONE_PLANS) as ZoneKind[]) {
      const seed = zoneSeed(1, kind), z = zone(seed);
      for (let k = 0; k < 10; k++) {
        const m = destFor(seed, z.flight.at, (k + 0.5) / 10);
        if (!m) continue;
        const p = contactAt(seed, m), near = Math.min(...z.camps.map(c => Math.hypot(c.x - p.x, c.z - p.z)));
        expect(near, `${kind} ${m}`).toBeGreaterThan(CAMP.aggro + 3.6);
      }
    }
  });
});
