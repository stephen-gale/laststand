// The wild zones' landmarks, as Gloomwood has its mill, tower, farmstead and stones: one or two great set pieces in each
// zone (the bones of a dragon on the peaks, a wreck on the cove's sand, a ruined chapel in the haunted woods...), each
// standing behind one of the zone's camps (that camp's mobs guarding it), dressed round with its own clutter. The
// models are built in headless Blender (scripts/blender/lm_*.py) as `lm_*` scenery.
import { rand } from './rng';
import type { EnemyType } from './tuning';
import type { Vec } from './types';
import type { CampDef, Cave, DungeonKind, Prop } from './world';

export type MarkKind = 'dragon' | 'forge' | 'wreck' | 'chapel' | 'plaguecamp' | 'moonwell' | 'centaurcamp' | 'minehead' | 'mausoleum' | 'sunken' | 'gnomewreck' | 'ziggurat';
export interface Mark { kind: MarkKind; x: number; z: number; r: number; rot: number }

/** Each zone's landmarks, in the order they're placed (each once). */
export const ZONE_MARKS: Partial<Record<DungeonKind, MarkKind[]>> = {
  peaks: ['dragon', 'forge'], cove: ['wreck'], haunted: ['chapel', 'plaguecamp'], moonwood: ['moonwell'], plains: ['centaurcamp'],
  cave: ['minehead'], crypt: ['mausoleum'], swamp: ['sunken'], snow: ['gnomewreck'], jungle: ['ziggurat'],
};
/** Each landmark's ground (m: kept clear of the zone's own scenery), how far behind its camp it stands, and the mobs
 *  whose camp it would rather stand behind (any camp will do if none of theirs has room). */
const MARK: Record<MarkKind, { r: number; back: number; mobs: EnemyType[]; wet?: boolean }> = {
  dragon: { r: 13, back: 10, mobs: ['drake', 'drakonid', 'drakonidcaster', 'whelp'] },
  forge: { r: 8, back: 6.5, mobs: ['ironguard', 'firebinder'] },
  wreck: { r: 12, back: 9, mobs: ['drowned', 'gunner', 'corsair'] },
  chapel: { r: 11, back: 8.5, mobs: ['ghost', 'wraith', 'witch'] },
  plaguecamp: { r: 9, back: 5, mobs: ['plaguebrewer', 'gravewarden', 'deathstalker'] },
  moonwell: { r: 9, back: 6.5, mobs: ['nightelfdruid', 'nightelf'] },
  centaurcamp: { r: 10, back: 4, mobs: ['centaur', 'centaurcaster', 'centaurbrute'] },
  minehead: { r: 9, back: 6.5, mobs: ['kobold', 'rockcaller', 'goblin'] },
  mausoleum: { r: 9, back: 7, mobs: ['skelmage', 'brute', 'minion', 'archer'] },
  sunken: { r: 10, back: 7, mobs: ['murloc', 'tideseer', 'mirefin'], wet: true }, // (half sunk: in the shallows will do)
  gnomewreck: { r: 9, back: 6.5, mobs: ['gnome', 'radguard', 'sparkwright'] },
  ziggurat: { r: 12, back: 9, mobs: ['troll', 'trollaxe', 'trollhexer'] },
};

const CELL = 4; // (world.ts's: scenery cells, in metres)

/** Place a zone's landmarks behind some of its camps, and put their pieces in `cells` (by scenery cell); the cells of
 *  their ground go in `clear`, so the zone's own scattered scenery leaves them to the landmark. Uses a random stream of
 *  its own, so the rest of the zone lays out as it did before. */
export function placeMarks(seed: number, kind: DungeonKind, cave: Cave, camps: CampDef[], avoid: Vec[], cells: Map<string, Prop[]>, clear: Set<string>): Mark[] {
  const kinds = ZONE_MARKS[kind];
  if (!kinds) return [];
  let s = (seed ^ 0x2c1b3c6d) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const key = (cx: number, cz: number) => `${cx},${cz}`, marks: Mark[] = [];
  let wet = false;
  const ground = (cx: number, cz: number) => cave.open.has(key(cx, cz)) && (wet || !cave.water.has(key(cx, cz))) && !cave.lava.has(key(cx, cz)) && !cave.built.has(key(cx, cz));
  const roomFor = (p: Vec, rad: number) => {
    for (let cx = Math.floor((p.x - rad) / CELL); cx <= Math.floor((p.x + rad) / CELL); cx++) for (let cz = Math.floor((p.z - rad) / CELL); cz <= Math.floor((p.z + rad) / CELL); cz++) {
      const nx = Math.max(cx * CELL, Math.min((cx + 1) * CELL, p.x)), nz = Math.max(cz * CELL, Math.min((cz + 1) * CELL, p.z));
      if (Math.hypot(nx - p.x, nz - p.z) < rad - 1.5 && !ground(cx, cz)) return false;
    }
    return true;
  };
  for (const mk of kinds) {
    const M = MARK[mk], start = cave.start;
    wet = !!M.wet;
    const order = camps.filter(c => !c.boss).map(c => ({ c, w: (c.enemies.some(e => M.mobs.includes(e)) ? 0 : 1) + r() * 0.9 })).sort((a, b) => a.w - b.w).map(o => o.c);
    for (const c of order) {
      const d = Math.hypot(start.x - c.x, start.z - c.z);
      if (d < 40) continue;
      const dir = { x: (start.x - c.x) / d, z: (start.z - c.z) / d }, at = { x: c.x - dir.x * M.back, z: c.z - dir.z * M.back };
      if (!roomFor(at, M.r) || avoid.some(a => Math.hypot(a.x - at.x, a.z - at.z) < M.r + 4)) continue;
      if (camps.some(o => o !== c && Math.hypot(o.x - at.x, o.z - at.z) < M.r + 5) || marks.some(m => Math.hypot(m.x - at.x, m.z - at.z) < m.r + M.r + 8)) continue;
      // (Its camp's mobs as they were: a camp of the landmark's own people if one had room, any other if not.)
      const m: Mark = { kind: mk, x: at.x, z: at.z, r: M.r, rot: Math.atan2(dir.x, dir.z) };
      marks.push(m);
      for (const p of markProps(m, r)) { const k = key(Math.floor(p.x / CELL), Math.floor(p.z / CELL)); cells.set(k, [...(cells.get(k) ?? []), p]); }
      for (let cx = Math.floor((at.x - M.r) / CELL); cx <= Math.floor((at.x + M.r) / CELL); cx++) for (let cz = Math.floor((at.z - M.r) / CELL); cz <= Math.floor((at.z + M.r) / CELL); cz++) {
        if (Math.hypot((cx + 0.5) * CELL - at.x, (cz + 0.5) * CELL - at.z) < M.r) clear.add(key(cx, cz));
      }
      break;
    }
  }
  return marks;
}

const pick = <T,>(r: number, list: T[]) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
const HW = 0.9, MK = 1.1; // (the Halloween Bits' and the Props MegaKit's sizes, as world.ts draws them)

/** A landmark's pieces, round its middle, its front (rot) toward its camp and the flight point beyond. */
export function markProps(m: Mark, r: () => number): Prop[] {
  const out: Prop[] = [], f = m.rot;
  const at = (a: number, d: number) => ({ x: m.x + Math.sin(f + a) * d, z: m.z + Math.cos(f + a) * d });
  /** A piece `d` m out at angle `a` from the front (0 = toward the camp), turned `rot` (default: facing out). */
  const put = (kind: string, a: number, d: number, scale: number, rad = 0, rot = f + a) => out.push({ kind, ...at(a, d), rot, scale, r: rad });
  /** Somewhere in the model's own frame (x across, z toward its front), for its collision. */
  const local = (rot: number, lx: number, lz: number, rad: number) => out.push({ kind: '_block', x: m.x + lx * Math.cos(rot) + lz * Math.sin(rot), z: m.z - lx * Math.sin(rot) + lz * Math.cos(rot), rot: 0, scale: 1, r: rad });
  const ring = (n: number, d0: number, d1: number, list: [string, number][], rad = 0, gap = 0.7) => {
    for (let k = 0; k < n; k++) {
      const a = gap + r() * (Math.PI * 2 - 2 * gap); // (none in front, where the camp stands)
      const [kind, scale] = pick(r(), list);
      put(kind, a, d0 + r() * (d1 - d0), scale * (0.9 + r() * 0.2), rad, r() * 6.28);
    }
  };
  switch (m.kind) {
    case 'dragon': {
      // (Broadside on to the camp, its skull to one side; you can walk among the ribs but not through the skull or spine.)
      const rot = f + Math.PI / 2;
      out.push({ kind: 'lm_dragon_skeleton', x: m.x, z: m.z, rot, scale: 1, r: 0 });
      for (const [lx, lz, rad] of [[-10.6, -0.7, 1.7], [-6, -0.8, 0.7], [-2.5, -0.3, 0.9], [0.5, 0.2, 0.9], [3.2, 0.5, 1.2]] as const) local(rot, lx, lz, rad);
      ring(4, m.r - 2.5, m.r - 0.5, [['lm_obsidian_a', 0.9], ['lm_basalt', 0.8], ['lm_obsidian_b', 0.9]], 1.2, 1.2);
      break;
    }
    case 'forge': {
      out.push({ kind: 'lm_forge', ...at(0, 0), rot: f, scale: 1, r: 0 });
      local(f, 0, -0.4, 1.9); local(f, -1.2, 2.4, 0.5); local(f, 1.6, 2.0, 0.6);
      put('mk_weaponstand', 1.0, 4.5, MK, 0.4, f);
      put('mk_barrel', -1.2, 4.2, MK, 0.4); put('mk_crate', -1.5, 4.8, MK, 0.4);
      put('lm_basalt', Math.PI * 0.8, 6.5, 0.7, 1.4, r() * 6.28);
      put('lm_obsidian_b', -Math.PI * 0.75, 6.8, 0.7, 1.0, r() * 6.28);
      break;
    }
    case 'wreck': {
      const rot = f + Math.PI / 2 + 0.3;
      out.push({ kind: 'lm_shipwreck', x: m.x, z: m.z, rot, scale: 1, r: 0 });
      for (const lx of [-5.5, -2, 1.5, 5]) local(rot, lx, 0, 2.2);
      ring(6, 7, m.r - 1, [['pk_barrel', 1.3], ['pk_chest', 1.2], ['lm_driftwood', 1], ['lm_crabpot', 1], ['pk_cannonball', 1.3], ['lm_seaweed', 1]]);
      put('lm_rowboat', 0.9, 8.5, 1, 1.1, f + 1.2);
      put('lm_net', -1.0, 8.5, 1, 0.6, f - 0.4);
      break;
    }
    case 'chapel': {
      out.push({ kind: 'lm_chapel', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      for (const [lx, lz, rad] of [[-2.6, 0, 1.0], [2.6, 0, 1.0], [-2.6, -3.5, 1.0], [2.6, -3.5, 1.0], [0, -6.4, 2.0], [-2.6, 3.2, 0.9], [2.6, 3.2, 0.9]] as const) local(f, lx, lz, rad);
      put('lm_lychgate', 0, 8.5, 1, 0, f);
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) put(pick(r(), ['hw_grave_a', 'hw_grave_b', 'hw_gravestone', 'hw_grave_broken']), s * (1.1 + k * 0.35), 6.5 + k * 0.6, HW * 1.2, 0.3, f);
      put('lm_gallows', Math.PI * 0.62, 8.5, 1, 0.8, f + Math.PI / 2);
      put('hw_dead_l', -Math.PI * 0.6, 9, HW * 1.6, 0.4, r() * 6.28);
      put('hw_post_lantern', 0.35, 9.2, HW * 1.2, 0.2, f); put('hw_post_lantern', -0.35, 9.2, HW * 1.2, 0.2, f);
      break;
    }
    case 'plaguecamp': {
      // (Tents in a half ring behind the camp, the vats and the cart between, the brewing fire in the middle.)
      for (const [a, d] of [[Math.PI * 0.55, 6], [Math.PI, 6.5], [-Math.PI * 0.55, 6]] as const) put('lm_dtent', a, d, 1, 1.4, f + a + Math.PI);
      put('lm_plaguevat', 0.6, 2.5, 1, 0.8, r() * 6.28); put('lm_plaguevat', -0.9, 3, 0.85, 0.7, r() * 6.28);
      put('lm_plaguecart', Math.PI * 0.78, 3.5, 1, 1.0, f + 0.6);
      put('mk_cauldron', 0, 0, MK * 1.3, 0.5, r() * 6.28);
      ring(4, 6, 8.5, [['mk_crate', MK], ['mk_barrel', MK], ['hw_post_lantern', HW * 1.2], ['mk_cage', MK]], 0.4, 1.0);
      break;
    }
    case 'moonwell': {
      out.push({ kind: 'lm_moonwell', x: m.x, z: m.z, rot: f, scale: 1, r: 3.2 });
      for (let k = 0; k < 6; k++) { const a = Math.PI / 6 + k * Math.PI / 3; if (Math.cos(a) > 0.9) continue; put(k % 3 === 1 ? 'mw_ruin_wall' : 'mw_column', a, 6.8, k % 3 === 1 ? 0.5 : 1.15, 0.5, f + a); }
      put('lm_moonarch', Math.PI, 5.6, 1, 0, f);
      ring(5, 7, m.r - 0.5, [['mw_mush', 3], ['mw_flower', 3], ['mw_bush', 1.2]], 0, 1.0);
      break;
    }
    case 'centaurcamp': {
      // (Hide tents in a ring round a fire, totems at its mouth, bone fences between the tents.)
      put('lm_firepit', 0, 0, 1, 0.8, r() * 6.28);
      for (let k = 0; k < 5; k++) { const a = Math.PI * 0.45 + k * Math.PI * 0.275; put('lm_hidetent', a, 6.5 + r() * 0.8, 0.95 + r() * 0.15, 1.6, f + a + Math.PI); }
      for (let k = 0; k < 4; k++) { const a = Math.PI * 0.59 + k * Math.PI * 0.275; put('lm_bonefence', a, 8.2, 1, 0, f + a + Math.PI / 2); }
      put('lm_totem', 0.55, 4.5, 1, 0.4, f); put('lm_totem', -0.55, 4.5, 1, 0.4, f);
      break;
    }
    case 'minehead': {
      out.push({ kind: 'lm_minehead', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -1.8, 3.2); local(f, -3.2, -0.5, 1.4); local(f, 3.2, -0.5, 1.4);
      put('lm_minecart', 0.12, 4.2, 1, 0.7, f + 0.05);
      put('rb_iron_l', 0.9, 4.5, 0.9 * 1.4, 0.6); put('rb_gold_l', -0.9, 4.8, 0.9 * 1.4, 0.6); put('rb_logs', -1.4, 5.5, 0.9 * 1.4, 0.6);
      put('mk_lantern', 0.6, 3, MK, 0); put('mk_lantern', -0.6, 3, MK, 0);
      break;
    }
    case 'mausoleum': {
      out.push({ kind: 'lm_mausoleum', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -0.8, 3.0); local(f, -2.2, 1.6, 0.8); local(f, 2.2, 1.6, 0.8);
      for (const s of [-1, 1]) { put('lm_obelisk', s * 0.7, 6, 1, 0.5, f); put('hw_skull_candle', s * 0.35, 4.5, HW, 0, f); }
      ring(5, 6.5, m.r - 0.5, [['hw_grave_a', HW * 1.2], ['hw_grave_b', HW * 1.2], ['hw_gravestone', HW * 1.2], ['hw_grave_broken', HW * 1.2], ['hw_coffin', HW * 0.45]], 0.3, 1.0);
      break;
    }
    case 'sunken': {
      out.push({ kind: 'lm_sunken_ruin', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, -2.8, -1.2, 2.0); local(f, 2.6, -2.2, 1.6); local(f, 4.8, 1.8, 0.7); local(f, -5, 2.2, 0.7);
      put('lm_murloc_hut', Math.PI * 0.6, 8, 1, 1.4, f + 2.4); put('lm_murloc_hut', -Math.PI * 0.62, 8, 0.9, 1.3, f - 2.2);
      ring(4, 6, m.r - 0.5, [['sw_reed_3', 2.6], ['sw_reed_2', 2.6], ['lm_seaweed', 1]], 0, 1.0);
      break;
    }
    case 'gnomewreck': {
      out.push({ kind: 'lm_gnome_wreck', x: m.x, z: m.z, rot: f + 0.4, scale: 1, r: 0 });
      local(f + 0.4, 0, 0, 2.4); local(f + 0.4, -3, -1.5, 1.0); local(f + 0.4, 3.2, 1.2, 0.8);
      ring(5, 5, m.r - 0.5, [['lm_cog', 1], ['lm_cog', 0.7], ['rb_iron', 0.9 * 1.4], ['mk_crate', MK]], 0.4, 0.9);
      break;
    }
    case 'ziggurat': {
      out.push({ kind: 'lm_ziggurat', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -1.2, 3.6); local(f, -3, 1.4, 1.6); local(f, 3, 1.4, 1.6); local(f, -3, -3.2, 1.6); local(f, 3, -3.2, 1.6);
      for (const s of [-1, 1]) { put('lm_tiki', s * 0.42, 8, 1, 0.6, f); put('torch', s * 0.32, 9.5, 1, 0.2, f); }
      ring(4, 8.5, m.r - 0.5, [['sw_palm_3', 2.4], ['sw_bush_4', 1.6], ['hw_post_skull', HW * 1.2]], 0.4, 1.0);
      break;
    }
  }
  return out;
}
