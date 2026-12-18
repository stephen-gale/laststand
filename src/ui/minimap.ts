// The mini map: a round window in the top-right corner, north always up, the warrior a dot in the middle with an
// arrow the way he faces, showing the paths, the town and the areas round him. The whole world is drawn once per
// world (2 px a metre) and the window just shows the part round him each frame.
import { CELL, CHUNKS, WORLD, openness, type Zone } from '../engine/world';
import { inTown } from '../engine/town';
import type { Vec } from '../engine/types';
import type { Place } from '../engine/explore';
import { GAME_ICONS } from './gameIcons';

/** Something else worth going to: loot lying about (its rarity's colour), a quest giver or a flight master. */
export interface Mark { x: number; z: number; kind: 'loot' | 'giver' | 'flight'; colour: string; glyph?: string }
/** An objective: where to go (a quest giver's shows their ! or ? in place of the sword). */
export type Goal = Vec & { glyph?: string };

const PX = 2; // map pixels a metre
const SPAN = 126; // metres from the middle to the window's edge (zoomed out: most of the world at a glance)
const FOREST = '#24361f', PATH = '#9a8556', TOWN = '#b3a78c', WALL = '#4a4236', RIDGE = '#14130e';
export const AREA: Record<string, { open: string; shut: string }> = {
  forest: { open: '#5e7a3c', shut: '#24361f' },
  cave: { open: '#77746c', shut: '#26241f' },
  crypt: { open: '#6a7a64', shut: '#1c2420' },
  swamp: { open: '#66753d', shut: '#1e2916' },
  desert: { open: '#d4b26c', shut: '#6e5630' },
  snow: { open: '#e6edf1', shut: '#7d8a93' },
  peaks: { open: '#6a5a52', shut: '#1e1412' },
  haunted: { open: '#5c5468', shut: '#1c1824' },
  plains: { open: '#9cb468', shut: '#3e4e2a' },
  jungle: { open: '#4e6e38', shut: '#14240f' },
  cove: { open: '#e0cc94', shut: '#6a7a40' },
  moonwood: { open: '#4e6a66', shut: '#1c2438' },
  plague: { open: '#6a6448', shut: '#24221a' },
  hinterlands: { open: '#7a9a58', shut: '#3a4634' },
  felwood: { open: '#4a5a2c', shut: '#141a10' },
  canyons: { open: '#c08a58', shut: '#6e321c' },
  crater: { open: '#7e8a44', shut: '#2a2014' },
  barrens: { open: '#c8b070', shut: '#6e5a2a' },
};

/** A road's colour on ground of colour `hex`: a pale dusty track on dark ground, a darker trodden one on pale ground. */
const roadOn = (hex: string) => { const n = parseInt(hex.slice(1), 16), l = 0.3 * (n >> 16) + 0.59 * (n >> 8 & 255) + 0.11 * (n & 255); return l > 150 ? '#8a6a40' : '#b89c68'; };

/** The full map's fog: every place of the zone (explore.ts) and those not yet found (`Recent.explored`). */
export interface Fog { all: Place[]; hidden: Place[] }
const FOG = '#5a5650f2'; // (grey, as WoW's unexplored map)

/** How far the window reaches in a zone with bounds (the city): it's small, so closer in. */
const SPAN_SMALL = 50;

export class MiniMap {
  private map = document.createElement('canvas');
  private seed = -1;
  private bounds: { x0: number; z0: number; x1: number; z1: number } = { x0: -WORLD.hw, z0: -WORLD.hh, x1: WORLD.hw, z1: WORLD.hh };
  private span = SPAN;
  private g: CanvasRenderingContext2D;
  constructor(private el: HTMLCanvasElement) { this.g = el.getContext('2d')!; }

  /** Draw the world (once per world). */
  setWorld(seed: number, z: Zone) {
    if (seed === this.seed) return;
    this.seed = seed;
    const W = WORLD.hw * 2, H = WORLD.hh * 2, m = this.map;
    m.width = W * PX; m.height = H * PX;
    const g = m.getContext('2d')!;
    const at = (x: number, zz: number) => [(x + WORLD.hw) * PX, (zz + WORLD.hh) * PX] as const;
    this.bounds = z.bounds ?? { x0: -WORLD.hw, z0: -WORLD.hh, x1: WORLD.hw, z1: WORLD.hh }; this.span = z.bounds ? SPAN_SMALL : SPAN;
    // (A zone with bounds, the city: only its stretch of forest; the rest dark, as off the edge of the map.)
    g.fillStyle = '#0d0c0a'; g.fillRect(0, 0, m.width, m.height);
    { const b = this.bounds, [bx, by] = at(b.x0, b.z0); g.fillStyle = FOREST; g.fillRect(bx, by, (b.x1 - b.x0) * PX, (b.z1 - b.z0) * PX); }
    // The forest's paths and clearings, sampled every 2 m.
    const step = 2;
    g.fillStyle = PATH;
    for (let i = 0; i < CHUNKS.w; i++) for (let j = 0; j < CHUNKS.h; j++) {
      if (z.chunks[i][j] !== 'forest' || z.bounds || z.dungeons.length) continue; // (the city: just its walls in the forest)
      const x0 = -WORLD.hw + i * CHUNKS.size, z0 = -WORLD.hh + j * CHUNKS.size;
      for (let x = x0; x < x0 + CHUNKS.size; x += step) for (let zz = z0; zz < z0 + CHUNKS.size; zz += step) {
        if (openness(z, { x: x + step / 2, z: zz + step / 2 }) <= 0) { const [px, py] = at(x, zz); g.fillRect(px, py, step * PX + 0.5, step * PX + 0.5); }
      }
    }
    // The areas: rock (or their own ground) with their open cells lighter, the swamp's water blue.
    for (const d of z.dungeons) {
      const c = AREA[d.kind];
      const [bx, by] = at(d.box.cx0 * CELL, d.box.cz0 * CELL);
      g.fillStyle = c.shut; g.fillRect(bx, by, (d.box.cx1 - d.box.cx0 + 1) * CELL * PX, (d.box.cz1 - d.box.cz0 + 1) * CELL * PX);
      for (const k of d.open) {
        const [cx, cz] = k.split(',').map(Number);
        const [px, py] = at(cx * CELL, cz * CELL);
        g.fillStyle = d.water.has(k) ? (d.kind === 'cove' ? '#8ccfc8' : d.kind === 'crater' ? '#141010' : '#3f6878') : c.open; g.fillRect(px, py, CELL * PX + 0.5, CELL * PX + 0.5);
      }
      // The roads (Steve 2026-12-18: "Shows paths on zone map"): earth-brown, lighter than dark ground, darker than pale.
      if (d.road) { g.fillStyle = roadOn(c.open); for (const k of d.road) { if (d.water.has(k)) continue; const [cx, cz] = k.split(',').map(Number), [px, py] = at(cx * CELL, cz * CELL); g.fillRect(px, py, CELL * PX + 0.5, CELL * PX + 0.5); } }
      // (The cove's sea.)
      if (d.kind === 'cove') for (const k of d.lava) { const [cx, cz] = k.split(',').map(Number), [px, py] = at(cx * CELL, cz * CELL); g.fillStyle = '#2a7a94'; g.fillRect(px, py, CELL * PX + 0.5, CELL * PX + 0.5); }
    }
    // Ridges of rock between forest chunks.
    g.strokeStyle = RIDGE; g.lineWidth = 3; g.lineCap = 'round';
    for (const r of z.ridges) {
      // (Along its wandering line; a gap in the middle when it has one.)
      const len = Math.hypot(r.b.x - r.a.x, r.b.z - r.a.z), f = (p: { x: number; z: number }) => ((p.x - r.a.x) * (r.b.x - r.a.x) + (p.z - r.a.z) * (r.b.z - r.a.z)) / (len * len);
      g.beginPath();
      let pen = false;
      for (let k = 0; k <= 40; k++) {
        const t = k / 40 * (r.pts.length - 1), i = Math.min(r.pts.length - 2, Math.floor(t)), u = t - i;
        const p = { x: r.pts[i].x + (r.pts[i + 1].x - r.pts[i].x) * u, z: r.pts[i].z + (r.pts[i + 1].z - r.pts[i].z) * u };
        const [px, py] = at(p.x, p.z), off = r.gap && f(p) > 0.4 && f(p) < 0.6;
        if (off) { pen = false; continue; }
        if (pen) g.lineTo(px, py); else { g.moveTo(px, py); pen = true; }
      }
      g.stroke();
    }
    // The town, walled.
    const t = z.town;
    if (t) for (let x = t.x - t.wide / 2 - 2; x < t.x + t.wide / 2 + 2; x += 1) for (let zz = t.z - t.deep / 2 - 2; zz < t.z + t.deep / 2 + 2; zz += 1) if (inTown(t, { x, z: zz })) { const [px, py] = at(x, zz); g.fillStyle = TOWN; g.fillRect(px, py, PX + 0.5, PX + 0.5); }
    g.strokeStyle = WALL; g.lineWidth = 2;
    if (t) for (let x = t.x - t.wide / 2 - 2; x < t.x + t.wide / 2 + 2; x += 1) for (let zz = t.z - t.deep / 2 - 2; zz < t.z + t.deep / 2 + 2; zz += 1) {
      if (inTown(t, { x, z: zz }) && !inTown(t, { x, z: zz }, -1)) { const [px, py] = at(x, zz); g.fillStyle = WALL; g.fillRect(px, py, PX, PX); }
    }
  }

  /** The window round him, him in the middle. `up`: the way (as the engine's angles: 0 = south, π = north) that's up
   *  the window: north for a fixed map, or the camera's way so it turns as he does. The arrow is his facing. */
  draw(p: Vec, facing: number, up = Math.PI, goals: Goal[] = [], marks: Mark[] = []) {
    const el = this.el, g = this.g, dpr = Math.min(devicePixelRatio, 2), size = el.clientWidth;
    if (!size) return;
    if (el.width !== Math.round(size * dpr)) { el.width = el.height = Math.round(size * dpr); }
    const S = el.width, r = S / 2, k = S / (this.span * 2 * PX);
    const turn = -Math.PI / 2 - Math.atan2(Math.cos(up), Math.sin(up)); // (rotates the way `up` onto the window's up)
    g.clearRect(0, 0, S, S);
    g.save();
    g.beginPath(); g.arc(r, r, r, 0, Math.PI * 2); g.clip();
    g.fillStyle = '#0d0c0a'; g.fillRect(0, 0, S, S);
    g.translate(r, r); g.rotate(turn); g.scale(k, k);
    const reach = this.span * 1.45 * PX; // (a little past the corners, as it turns)
    g.drawImage(this.map, (p.x + WORLD.hw) * PX - reach, (p.z + WORLD.hh) * PX - reach, reach * 2, reach * 2, -reach, -reach, reach * 2, reach * 2);
    g.restore();
    // The quest's objectives: the gold sword (as by the quest's mobs' health bars), the three nearest only (the full map
    // has them all); if none is in the window, the nearest sits right on its edge with a pointer beyond it, the way to go.
    const c = Math.cos(turn), sn = Math.sin(turn), rim = r - 9 * S / 100;
    // Loot to pick up, givers and the like, where they're in the window.
    for (const m of marks) {
      const dx = m.x - p.x, dz = m.z - p.z, x = (dx * c - dz * sn) * PX * k, y = (dx * sn + dz * c) * PX * k;
      if (Math.hypot(x, y) < rim) mark(g, r + x, r + y, 10 * S / 100, m);
    }
    const near = goals.map(o => ({ o, d: Math.hypot(o.x - p.x, o.z - p.z) })).sort((a, b) => a.d - b.d).slice(0, 3);
    const inside = near.filter(n => n.d * PX * k < rim);
    for (const { o } of inside.length ? inside : near.slice(0, 1)) {
      const dx = o.x - p.x, dz = o.z - p.z;
      let x = (dx * c - dz * sn) * PX * k, y = (dx * sn + dz * c) * PX * k;
      const d = Math.hypot(x, y);
      const far = d > rim;
      if (far) { const e = r - 15 * S / 100; x *= e / d; y *= e / d; }
      if (o.glyph) glyphMark(g, r + x, r + y, 19 * S / 100, o.glyph); else questMark(g, r + x, r + y, 14 * S / 100);
      if (far) {
        // Out of the window: at its edge, with a gold pointer out to the rim, so it reads as far off that way, not near.
        const ux = x / Math.hypot(x, y), uy = y / Math.hypot(x, y), w = 5 * S / 100;
        const tx = r + ux * (r - 3 * S / 100), ty = r + uy * (r - 3 * S / 100), bx = tx - ux * 7 * S / 100, by = ty - uy * 7 * S / 100;
        g.beginPath(); g.moveTo(tx, ty); g.lineTo(bx - uy * w, by + ux * w); g.lineTo(bx + uy * w, by - ux * w); g.closePath();
        soft(g, 4 * S / 100); g.fillStyle = '#ffd24a'; g.fill(); g.shadowColor = 'transparent';
      }
    }
    arrow(g, r, r, S / 100, facing, turn);
    // N on the rim, wherever north is.
    const n = Math.PI * 3 / 2 + turn, nx = r + Math.cos(n) * r * 0.8, ny = r + Math.sin(n) * r * 0.8;
    g.font = `700 ${11 * S / 100}px system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.save(); soft(g, 4 * S / 100); g.fillStyle = '#f2d48a'; g.fillText('N', nx, ny); g.restore();
  }

  /** The whole zone, north up, fitted to a canvas (the zone map), him the arrow (`p` null: a zone he isn't in). */
  drawAll(el: HTMLCanvasElement, p: Vec | null, facing: number, goals: Goal[] = [], marks: Mark[] = [], fog?: Fog) {
    const dpr = Math.min(devicePixelRatio, 2), w = Math.round(el.clientWidth * dpr), h = Math.round(el.clientHeight * dpr);
    if (el.width !== w || el.height !== h) { el.width = w; el.height = h; }
    // (Just the zone's bounds: all the grid, or the city's stretch.)
    const g = el.getContext('2d')!, m = this.map, b = this.bounds, sx = (b.x0 + WORLD.hw) * PX, sy = (b.z0 + WORLD.hh) * PX, sw = (b.x1 - b.x0) * PX, sh = (b.z1 - b.z0) * PX;
    const k = Math.min(w / sw, h / sh), ox = (w - sw * k) / 2, oy = (h - sh * k) / 2;
    const X = (x: number) => ox + ((x + WORLD.hw) * PX - sx) * k, Y = (zz: number) => oy + ((zz + WORLD.hh) * PX - sy) * k;
    g.clearRect(0, 0, w, h);
    g.imageSmoothingEnabled = false;
    g.drawImage(m, sx, sy, sw, sh, ox, oy, sw * k, sh * k);
    // The places not yet found: under a soft grey fog, as WoW's unexplored map (the marks still show on it).
    if (fog?.hidden.length) {
      const f = document.createElement('canvas'); f.width = w; f.height = h;
      const fg = f.getContext('2d')!, mpx = PX * k; // (screen pixels a metre)
      fg.fillStyle = FOG; fg.fillRect(ox, oy, sw * k, sh * k);
      // (Each known place cut out, reaching on out to the map's edge where it lies on the grid's: the rock round the zone with it.)
      const gx0 = Math.min(...fog.all.map(q => q.x0)), gz0 = Math.min(...fog.all.map(q => q.z0)), gx1 = Math.max(...fog.all.map(q => q.x1)), gz1 = Math.max(...fog.all.map(q => q.z1));
      fg.globalCompositeOperation = 'destination-out'; fg.fillStyle = '#000';
      for (const q of fog.all) {
        if (fog.hidden.includes(q)) continue;
        const x0 = q.x0 <= gx0 ? b.x0 : q.x0, z0 = q.z0 <= gz0 ? b.z0 : q.z0, x1 = q.x1 >= gx1 ? b.x1 : q.x1, z1 = q.z1 >= gz1 ? b.z1 : q.z1;
        fg.fillRect(X(x0) - 2 * mpx, Y(z0) - 2 * mpx, (x1 - x0 + 4) * mpx, (z1 - z0 + 4) * mpx);
      }
      g.save(); g.beginPath(); g.rect(ox, oy, sw * k, sh * k); g.clip();
      g.filter = `blur(${Math.max(2, 10 * mpx)}px)`; g.drawImage(f, 0, 0); g.filter = 'none';
      g.restore();
    }
    g.strokeStyle = '#b08a4a'; g.lineWidth = 2 * dpr; g.strokeRect(ox, oy, sw * k, sh * k);
    for (const m of marks) mark(g, X(m.x), Y(m.z), 13 * dpr, m);
    for (const o of goals) if (o.glyph) glyphMark(g, X(o.x), Y(o.z), 26 * dpr, o.glyph); else questMark(g, X(o.x), Y(o.z), 18 * dpr);
    if (p) arrow(g, X(p.x), Y(p.z), 1.6 * dpr, facing, 0); // (none on another zone's map)
  }
}

/** A soft dark shadow under what's drawn next, lifting it off the map (Steve 2026-12-18: no black outlines). */
export function soft(g: CanvasRenderingContext2D, blur: number) { g.shadowColor = '#000000d8'; g.shadowBlur = blur; g.shadowOffsetX = 0; g.shadowOffsetY = blur * 0.25; }

/** Him on a map: a white arrow (u: its scale) pointing his way, on a map turned by `turn`. */
function arrow(g: CanvasRenderingContext2D, x: number, y: number, u: number, facing: number, turn: number) {
  g.save(); g.translate(x, y); g.rotate(Math.atan2(Math.sin(facing), -Math.cos(facing)) + turn);
  g.beginPath(); g.moveTo(0, -9 * u); g.lineTo(6 * u, 6 * u); g.lineTo(0, 3 * u); g.lineTo(-6 * u, 6 * u); g.closePath();
  soft(g, 3 * u); g.fillStyle = '#ffffff'; g.fill();
  g.restore();
}

/** The quest's mark: the gold sword the quest's mobs have by their health bars, `size` across, centred on x, y. */
const SWORD = new Path2D(GAME_ICONS.strike);
function questMark(g: CanvasRenderingContext2D, x: number, y: number, size: number) {
  g.save(); g.translate(x - size / 2, y - size / 2); g.scale(size / 512, size / 512);
  soft(g, size * 0.3); g.fillStyle = '#ffd24a'; g.fill(SWORD); g.fill(SWORD);
  g.restore();
}

/** A quest giver's ! or ? (gold; grey for a quest of theirs not yet done). */
function glyphMark(g: CanvasRenderingContext2D, x: number, y: number, size: number, glyph: string, colour = '#ffd200') {
  g.save(); g.font = `900 ${size}px "Arial Black", Impact, system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  soft(g, size * 0.25); g.fillStyle = colour; g.fillText(glyph, x, y); g.fillText(glyph, x, y);
  g.restore();
}

/** Loot: a cut gem in its rarity's colour (as the gem in its beam). */
export function mark(g: CanvasRenderingContext2D, x: number, y: number, size: number, m: Mark) {
  if (m.kind === 'giver') { glyphMark(g, x, y, size * 1.9, m.glyph ?? '!', m.colour); return; }
  if (m.kind === 'flight') {
    // The flight master: a gold wing, its feathers fanning down and back.
    g.save(); g.translate(x - size * 0.45, y - size * 0.4); g.lineJoin = 'round';
    const fs = [[1.35, 0.7], [0.95, 0.85], [0.55, 0.95], [0.15, 1]] as const;
    const feather = (a: number, l: number) => { g.save(); g.rotate(a); g.beginPath(); g.ellipse(l * size / 2, 0, l * size / 2, size * 0.16, 0, 0, Math.PI * 2); g.restore(); };
    soft(g, size * 0.3); g.fillStyle = m.colour;
    for (const [a, l] of fs) { feather(a, l); g.fill(); }
    g.shadowColor = 'transparent'; g.strokeStyle = '#00000040'; g.lineWidth = Math.max(1, size * 0.05); // (the feathers parted by a faint line)
    for (const [a, l] of fs) { feather(a, l); g.fill(); g.stroke(); }
    g.restore(); return;
  }
  const h = size / 2;
  g.save(); g.translate(x, y); g.lineJoin = 'round';
  g.shadowColor = m.colour; g.shadowBlur = size * 0.6;
  g.beginPath();
  { g.moveTo(0, -h); g.lineTo(h * 0.75, 0); g.lineTo(0, h); g.lineTo(-h * 0.75, 0); g.closePath(); }
  g.fillStyle = m.colour; g.fill();
  g.shadowBlur = 0; g.lineWidth = Math.max(1, size * 0.08); g.strokeStyle = '#ffffff55'; g.stroke(); // (a light facet edge, not a black outline)
  g.fillStyle = '#ffffffcc'; g.beginPath(); g.arc(-h * 0.2, -h * 0.25, h * 0.22, 0, Math.PI * 2); g.fill();
  g.restore();
}
