// The world map (Steve 2026-12-17, as WoW's): every zone a tile on its place in the world (WORLD_GRID in plans.ts), the
// passes between them as roads across the gaps, its name and level; grey till you've set foot in it, a gold ! on the
// zone the quests are in, a gold wing where you know the flight master, and how much of it you've explored. You, an
// arrow in the zone you're in. Tap a zone: its own map (main.ts).
import { SIDE_STEP, WORLD_GRID, ZONE_PLANS } from '../engine/plans';
import { ZONE_LEVEL } from '../engine/tuning';
import { BIOME_LABEL } from '../engine/names';
import { WORLD, type ZoneKind } from '../engine/world';
import type { Vec } from '../engine/types';
import { AREA, mark } from './minimap';

export interface WorldView {
  here: ZoneKind; pos: Vec; facing: number; quests: ZoneKind | null; crumb: ZoneKind | null;
  known: (k: ZoneKind) => boolean; // (its flight master found)
  explored: (k: ZoneKind) => number; // (0..1 of its places found)
}

const COLS = 5, ROWS = 4; // (a zone plan's slots: a pass's slot says where on the tile's edge its road leaves)
let last: { k: ZoneKind; x: number; y: number; w: number; h: number }[] = [];

/** Where each zone's tile sits on a canvas of w × h. */
function layout(w: number, h: number) {
  const cells = Object.entries(WORLD_GRID) as [ZoneKind, [number, number]][];
  const x0 = Math.min(...cells.map(c => c[1][0])), x1 = Math.max(...cells.map(c => c[1][0]));
  const y0 = Math.min(...cells.map(c => c[1][1])), y1 = Math.max(...cells.map(c => c[1][1]));
  const n = x1 - x0 + 1, m = y1 - y0 + 1, gap = 0.16;
  const s = Math.min(w / (n + gap), h / (m + gap) / 0.8); // (tiles wider than tall, as a zone's box)
  const tw = s * (1 - gap), th = s * 0.8 - s * gap, ox = (w - n * s) / 2 + s * gap / 2, oy = (h - m * s * 0.8) / 2 + s * gap / 2;
  return cells.map(([k, [gx, gy]]) => ({ k, x: ox + (gx - x0) * s, y: oy + (gy - y0) * s * 0.8, w: tw, h: th }));
}

export function drawWorldMap(el: HTMLCanvasElement, v: WorldView) {
  const dpr = Math.min(devicePixelRatio, 2), w = Math.round(el.clientWidth * dpr), h = Math.round(el.clientHeight * dpr);
  if (el.width !== w || el.height !== h) { el.width = w; el.height = h; }
  const g = el.getContext('2d')!, tiles = layout(w, h), at = new Map(tiles.map(t => [t.k, t]));
  last = tiles.map(t => ({ ...t, x: t.x / dpr, y: t.y / dpr, w: t.w / dpr, h: t.h / dpr }));
  g.clearRect(0, 0, w, h);
  // The roads between zones: from the pass's place on one tile's edge across the gap to its neighbour.
  g.lineCap = 'round';
  const edge = (t: typeof tiles[number], side: string, slot: number) => {
    const c = (slot % COLS + 0.5) / COLS, r = (Math.floor(slot / COLS) + 0.5) / ROWS;
    return side === 'n' ? [t.x + c * t.w, t.y] : side === 's' ? [t.x + c * t.w, t.y + t.h] : side === 'e' ? [t.x + t.w, t.y + r * t.h] : [t.x, t.y + r * t.h];
  };
  for (const { k } of tiles) for (const e of ZONE_PLANS[k as keyof typeof ZONE_PLANS]?.exits ?? []) {
    const a = at.get(k)!, b = at.get(e.to); if (!b || 'nw'.includes(e.side)) continue; // (each road once: from its west or north end)
    const [x, y] = edge(a, e.side, e.slot), [dx, dy] = SIDE_STEP[e.side];
    const gap = e.side === 'e' ? b.x - a.x - a.w : e.side === 'w' ? a.x - b.x - b.w : e.side === 's' ? b.y - a.y - a.h : a.y - b.y - b.h;
    const [bx, by] = [x + dx * gap, y + dy * gap];
    g.strokeStyle = '#000000b0'; g.lineWidth = 7 * dpr; g.beginPath(); g.moveTo(x, y); g.lineTo(bx, by); g.stroke();
    g.strokeStyle = '#c9a868'; g.lineWidth = 3.5 * dpr; g.stroke();
  }
  for (const t of tiles) {
    const k = t.k, been = k === 'town' || k === v.here || v.known(k) || v.explored(k) > 0, col = AREA[k] ?? { open: '#b3a78c', shut: '#4a4236' };
    // (A tile: its ground, darker round the rim; grey and dim till you've been.)
    const grad = g.createRadialGradient(t.x + t.w / 2, t.y + t.h / 2, t.h * 0.15, t.x + t.w / 2, t.y + t.h / 2, t.w * 0.7);
    grad.addColorStop(0, been ? col.open : '#4a4740'); grad.addColorStop(1, been ? col.shut : '#24221e');
    g.fillStyle = grad; round(g, t.x, t.y, t.w, t.h, 6 * dpr); g.fill();
    g.lineWidth = (k === v.here ? 3 : 1.5) * dpr; g.strokeStyle = k === v.here ? '#ffd24a' : '#b08a4a'; g.stroke();
    // Its name and level, in the tile's top half.
    const name = k === 'town' ? 'Kingsreach' : BIOME_LABEL[k], lvl = ZONE_LEVEL[k as keyof typeof ZONE_LEVEL];
    const fs = Math.max(9 * dpr, Math.min(t.w / 7.5, 13 * dpr));
    g.font = `700 ${fs}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    const lines = wrap(g, name.replace(/^The /, ''), t.w * 0.92);
    lines.forEach((ln, i) => text(g, ln, t.x + t.w / 2, t.y + t.h * 0.28 + (i - (lines.length - 1) / 2) * fs * 1.05, been ? '#fff1c8' : '#a89f8a', fs));
    if (lvl !== undefined) { g.font = `600 ${fs * 0.85}px Georgia, serif`; text(g, `Level ${lvl}`, t.x + t.w / 2, t.y + t.h * 0.62, been ? '#f2d48a' : '#8c846f', fs); }
    // How much is explored: a thin bar along the foot (gold when all of it).
    const f = k === 'town' ? 0 : v.explored(k);
    if (f > 0) { const bw = t.w * 0.7, bx = t.x + (t.w - bw) / 2, by = t.y + t.h * 0.82; g.fillStyle = '#000000a0'; g.fillRect(bx, by, bw, 3 * dpr); g.fillStyle = f >= 1 ? '#ffd24a' : '#d8c8a0'; g.fillRect(bx, by, bw * f, 3 * dpr); }
    if (k !== 'town' && v.known(k)) mark(g, t.x + 9 * dpr, t.y + t.h - 9 * dpr, 11 * dpr, { x: 0, z: 0, kind: 'flight', colour: '#ffd200' });
    if (k === v.quests || k === v.crumb) mark(g, t.x + t.w - 8 * dpr, t.y + t.h - 10 * dpr, 10 * dpr, { x: 0, z: 0, kind: 'giver', colour: '#ffd200', glyph: '!' });
    if (k === v.here) {
      const px = k === 'town' ? 0.5 : (v.pos.x + WORLD.hw) / (WORLD.hw * 2), pz = k === 'town' ? 0.5 : (v.pos.z + WORLD.hh) / (WORLD.hh * 2);
      const u = 1.3 * dpr, x = t.x + Math.min(0.95, Math.max(0.05, px)) * t.w, y = t.y + Math.min(0.95, Math.max(0.05, pz)) * t.h;
      g.save(); g.translate(x, y); g.rotate(Math.atan2(Math.sin(v.facing), -Math.cos(v.facing)));
      g.beginPath(); g.moveTo(0, -9 * u); g.lineTo(6 * u, 6 * u); g.lineTo(0, 3 * u); g.lineTo(-6 * u, 6 * u); g.closePath();
      g.fillStyle = '#ffffff'; g.strokeStyle = '#000000cc'; g.lineWidth = 1.6 * u; g.lineJoin = 'round'; g.stroke(); g.fill(); g.restore();
    }
  }
}

/** The zone whose tile is at x, y (CSS pixels on the canvas) on the world map last drawn. */
export const worldMapAt = (_el: HTMLCanvasElement, x: number, y: number): ZoneKind | null =>
  last.find(t => x >= t.x - 4 && x <= t.x + t.w + 4 && y >= t.y - 4 && y <= t.y + t.h + 4)?.k ?? null;

function round(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
function text(g: CanvasRenderingContext2D, s: string, x: number, y: number, fill: string, fs: number) {
  g.lineWidth = fs * 0.28; g.strokeStyle = '#000000d8'; g.strokeText(s, x, y); g.fillStyle = fill; g.fillText(s, x, y);
}
function wrap(g: CanvasRenderingContext2D, s: string, w: number): string[] {
  const out: string[] = []; let cur = '';
  for (const word of s.split(' ')) { const t = cur ? `${cur} ${word}` : word; if (cur && g.measureText(t).width > w) { out.push(cur); cur = word; } else cur = t; }
  return [...out, cur];
}
