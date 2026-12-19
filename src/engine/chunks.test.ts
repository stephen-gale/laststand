import { describe, expect, it } from 'vitest';
import { SIDE_OUT } from './town';
import { BY_WATER, CELL, ZONES, cellProps, nearRoad, shoreOf, standable, zone, zoneSeed, type ZoneKind } from './world';

// Every zone laid out from hand-built chunks (chunks.ts): you can walk from where you land to the boss's lair and to
// every camp, however the chunks fell.
describe('hand-built chunks', () => {
  it('every chunked zone\'s lair and camps can be walked to from the settlement', () => {
    for (const kind of ['forest', 'cave', 'swamp', 'snow', 'jungle', 'desert', 'peaks', 'haunted', 'plains', 'moonwood', 'cove', 'canyons', 'barrens', 'felwood'] as ZoneKind[]) for (let seed = 1; seed <= 4; seed++) {
      const z = zone(zoneSeed(seed * 53, kind)), key = (x: number, zz: number) => `${Math.floor(x / CELL)},${Math.floor(zz / CELL)}`;
      const ok = (cx: number, cz: number) => standable(z, { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL });
      const start = key(z.start.x, z.start.z), seen = new Set([start]), todo = [start];
      while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = `${x + dx},${y + dz}`; if (!seen.has(k) && ok(x + dx, y + dz)) { seen.add(k); todo.push(k); } } }
      const lair = z.lairs[kind]!;
      expect(seen.has(key(lair.x, lair.z)), `${kind} ${seed} lair`).toBe(true);
      for (const c of z.camps) expect(seen.has(key(c.x, c.z)), `${kind} ${seed} camp ${c.id}`).toBe(true);
    }
  }, 60000);

  // (Steve, 2026-12-17: murlocs only by a body of water.) Every murloc stands within a few cells of water, and the zones
  // that have them (the swamp, the Goldmeadows) always have some.
  it('murlocs only spawn by the water', () => {
    for (const kind of ZONES) for (let seed = 1; seed <= 4; seed++) {
      const z = zone(zoneSeed(seed * 67, kind)), cave = z.dungeons[0];
      const fish = z.camps.filter(c => !c.boss && c.enemies.some(e => BY_WATER.includes(e)));
      if (kind === 'swamp' || kind === 'plains') expect(fish.length, `${kind} ${seed} has murlocs`).toBeGreaterThan(0);
      if (!fish.length) continue;
      const shore = shoreOf(cave);
      for (const c of fish) expect(shore.has(`${Math.floor(c.x / CELL)},${Math.floor(c.z / CELL)}`), `${kind} ${seed} camp ${c.id}`).toBe(true);
    }
  }, 60000);

  // (Steve, 2026-12-19: "The path ... leads straight into nothing.") Every settlement gate's dirt path out runs on into
  // the zone's roads, not into the woods.
  it('every settlement gate\'s path runs on into a road', () => {
    for (const kind of ZONES) {
      const z = zone(zoneSeed(1, kind)), road = z.dungeons[0].road!;
      for (const g of z.town!.gates) {
        const o = SIDE_OUT[g.side], near = [0, 1, 2].some(t => {
          const cx = Math.floor((g.at.x + o.x * (7 + t * CELL)) / CELL), cz = Math.floor((g.at.z + o.z * (7 + t * CELL)) / CELL);
          return [-1, 0, 1].some(dx => [-1, 0, 1].some(dz => road.has(`${cx + dx},${cz + dz}`)));
        });
        expect(near, `${kind} ${g.side} gate`).toBe(true);
      }
    }
  }, 60000);

  // (Steve, 2026-12-19: "Roads should only stop at landmark. Never abruptly".) Every end of every road (a road cell whose
  // ring of cells three out meets the road only once) is at a landmark, the lair, a pass or a settlement gate.
  it('roads end only at a landmark, the lair, a pass or a gate', () => {
    for (const kind of ZONES) {
      const z = zone(zoneSeed(1, kind)), road = z.dungeons[0].road!, R = 3;
      const stops = [...(z.marks ?? []), z.lairs[kind]!, ...(z.exits ?? []).flatMap(e => [e.land, e.at]), ...z.town!.gates.map(g => g.at)];
      for (const k of road) {
        const [x, y] = k.split(',').map(Number), ring: boolean[] = [];
        for (let i = -R; i < R; i++) ring.push(road.has(`${x + i},${y - R}`));
        for (let i = -R; i < R; i++) ring.push(road.has(`${x + R},${y + i}`));
        for (let i = R; i > -R; i--) ring.push(road.has(`${x + i},${y + R}`));
        for (let i = R; i > -R; i--) ring.push(road.has(`${x - R},${y + i}`));
        if (ring.filter((on, i) => on && !ring[(i + ring.length - 1) % ring.length]).length !== 1) continue;
        const p = { x: (x + 0.5) * CELL, z: (y + 0.5) * CELL };
        expect(Math.min(...stops.map(s => Math.hypot(s.x - p.x, s.z - p.z))), `${kind} road ends at ${k}`).toBeLessThan(14);
      }
    }
  }, 60000);

  // (Steve, 2026-12-17: no mobs on the paths.) Every wanderer's spot is clear of the roads, so it rises off them.
  it('no mob stands on a road', () => {
    for (const kind of ZONES) for (let seed = 1; seed <= 3; seed++) {
      const z = zone(zoneSeed(seed * 61, kind)), road = z.dungeons[0]?.road;
      if (!road?.size) continue;
      for (const c of z.camps) if (!c.boss) expect(nearRoad(road, c), `${kind} ${seed} camp ${c.id}`).toBe(false);
    }
  }, 60000);

  // (Steve, 2026-12-16: no invisible walls.) Every solid cell beside open ground shows it's in the way: a tree, rock,
  // bush, cliff or the like, not bare ground or only grass and pebbles. (The sea, chasms and shacks draw their own.)
  it('every solid cell you can walk up to has something standing in it', () => {
    const SMALL = /^(f_grass|f_rock_2|sv_pebble|dl_pebble|sv_tuft|dl_tuft|mw_grass|sw_grass|ds_grass|hw_skull|hw_bone)/;
    for (const kind of ZONES) for (let seed = 1; seed <= 2; seed++) {
      const ws = zoneSeed(seed * 71, kind), dg = zone(ws).dungeons[0], bare: string[] = [];
      for (const k of dg.open) {
        const [cx, cz] = k.split(',').map(Number);
        for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const n = `${cx + dx},${cz + dz}`;
          if (dg.open.has(n) || dg.lava.has(n) || dg.built.has(n) || dg.chasm?.has(n) || dg.woods?.has(n)) continue; // (a wooded zone's woods: walked through, their trees grown and thinned as WoW's, TREE_GROW)
          if (cx + dx < dg.box.cx0 || cx + dx > dg.box.cx1 || cz + dz < dg.box.cz0 || cz + dz > dg.box.cz1) continue; // (past a pass's mouth: you're in the next zone before you get there)
          if (!cellProps(ws, cx + dx, cz + dz).some(p => !SMALL.test(p.kind))) bare.push(n);
        }
      }
      expect(bare.slice(0, 5), `${kind} ${seed}: ${bare.length} bare`).toEqual([]);
    }
  }, 60000);
});
