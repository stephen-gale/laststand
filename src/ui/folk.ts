// The townsfolk, only for show: guards by the gate, people at their doors and by the square, a few walking the streets;
// humans, dwarves, gnomes and Nightwood Elves (the Alliance's). Those standing about turn to look at you as you pass
// (no cheering or waving: Steve, 2026-12-16).
import * as THREE from 'three';
import { blobMesh } from './gfx';
import type { Town } from '../engine/town';
import type { Zone } from '../engine/world';
import { SIGHT } from './world';
import type { Vec } from '../engine/types';
import { FOLK_HEIGHT, loadFolk, loop, makeFigure, type Figure, type FolkKey } from './models';
import { heightAt } from './terrain';

/** Someone out in the zone, by a landmark, with quests (a delivery's someone: State.givers' `out`/`dest`, story.ts). */
export interface Contact { giver: number; at: Vec; look: string; mark: GiverMark }

/** How they move: walking pace, a pause at each end of a walk, how near you come before they look round. */
const FOLK = { walk: 1.2, pause: 2.5, look: 6 };
/** The flight master's gryphon: how tall it stands (a little under the wild plains' Wildcrest Gryphons) and how high
 *  above the ground its feet are (in the hay's bed). */
const ROOST_GRYPHON = { height: 2.3, sink: 0.12 };
/** The idles townsfolk may stand in besides their own (the races' figures have them: scripts/ual.mjs). */
const IDLES = ['UAL_Idle', 'UAL_Idle_Talk'];
/** Skin tones (linear colour), pale to dark. */
const SKIN: [number, number, number][] = [[0.88, 0.6, 0.42], [0.8, 0.5, 0.32], [0.7, 0.42, 0.25], [0.52, 0.28, 0.15], [0.34, 0.17, 0.08], [0.2, 0.09, 0.04]];

interface One { giver?: number; flight?: boolean; fig: Figure; at: Vec; face: number; walk?: Vec[]; leg: number; dir: 1 | -1; wait: number; yaw: number; stride: string; idle: string }

/** What floats over a quest giver, as in WoW: a gold ! (a quest to take), a gold ? (one to hand in), a grey ? (yours,
 *  not done yet), or nothing. */
export type GiverMark = '!' | '?' | 'grey?' | null;
const MARK = { y: 2.6, size: 1.05, bob: 0.1 };
/** The green of a flight master with a flight path to teach you (light, mid, dark). */
export const FLIGHT_NEW = ['#b8ff8a', '#3fdc3a', '#1d8a1a'] as const;
const markTex = new Map<string, THREE.Texture>();
function markTexture(m: Exclude<GiverMark, null> | 'wing' | 'newwing') {
  let t = markTex.get(m);
  if (t) return t;
  const c = document.createElement('canvas'); c.width = 64; c.height = 96;
  const g = c.getContext('2d')!;
  if (m === 'wing' || m === 'newwing') {
    // The flight master's mark: a gold wing, its leading edge sweeping up to the tip and its feathers scalloped
    // underneath (lifted by a soft shadow, as the ! and ?); green while he has a flight path to teach you (as WoW's).
    g.beginPath(); g.moveTo(8, 50); g.quadraticCurveTo(22, 10, 60, 12);
    g.quadraticCurveTo(58, 26, 50, 28); g.quadraticCurveTo(52, 40, 40, 42); g.quadraticCurveTo(40, 54, 28, 56); g.quadraticCurveTo(24, 68, 12, 66); g.closePath();
    const grad = g.createLinearGradient(0, 12, 0, 70), [hi, mid, lo] = m === 'newwing' ? FLIGHT_NEW : ['#fff27a', '#ffd200', '#c88a00'];
    grad.addColorStop(0, hi); grad.addColorStop(0.55, mid); grad.addColorStop(1, lo);
    g.save(); g.shadowColor = '#000000d0'; g.shadowBlur = 7; g.shadowOffsetY = 2; g.fillStyle = grad; g.fill(); g.restore(); // (a soft shadow, no dark outline: Steve 2026-12-18)
    g.strokeStyle = '#6a4a0a80'; g.lineJoin = 'round'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(18, 44); g.lineTo(50, 28); g.moveTo(18, 50); g.lineTo(40, 42); g.moveTo(16, 56); g.lineTo(28, 56); g.stroke(); // (the feathers' lines)
    t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    markTex.set(m, t);
    return t;
  }
  g.font = '900 88px "Arial Black", Impact, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    const grad = g.createLinearGradient(0, 12, 0, 90);
  if (m === 'grey?') { grad.addColorStop(0, '#d8d8d8'); grad.addColorStop(1, '#8a8a8a'); } else { grad.addColorStop(0, '#fff27a'); grad.addColorStop(0.55, '#ffd200'); grad.addColorStop(1, '#c88a00'); }
  g.shadowColor = '#000000d8'; g.shadowBlur = 8; g.shadowOffsetY = 2; g.fillStyle = grad; g.fillText(m[m.length - 1], 32, 52); g.fillText(m[m.length - 1], 32, 52);
  t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  markTex.set(m, t);
  return t;
}

export class Folk {
  readonly group = new THREE.Group();
  private list: One[] = [];
  private town: { x: number; z: number; folk: Town['folk'] } | null = null;
  private reach = 0; // (half the town's width: they show from anywhere in it)
  /** The givers' marks, one sprite each (made with the town; shown as their quests stand). */
  private marks: THREE.Sprite[] = [];
  private want: GiverMark[] = [];
  /** The flight master's wing, and whether it's green (a flight path to learn). */
  private wing: THREE.Sprite | null = null;
  private flightNew = false;
  /** The flight master's gryphon on its roost (if the town has one). */
  private mount: Figure | null = null;

  /** Those out in the zone (drawn wherever you are, not only near the settlement). */
  readonly away = new THREE.Group();
  private out: { giver: number; key: string; fig: Figure | null; mark: THREE.Sprite; at: Vec; yaw: number }[] = [];

  constructor(scene: THREE.Scene) { scene.add(this.group); scene.add(this.away); }

  /** Who's out in the zone just now, and what they have over their heads. */
  setContacts(list: Contact[]) {
    for (const o of [...this.out]) {
      const c = list.find(c => c.giver === o.giver && `${c.look}@${c.at.x.toFixed(1)},${c.at.z.toFixed(1)}` === o.key);
      if (c) { const m = c.mark; o.mark.visible = !!m; if (m && o.mark.material.map !== markTexture(m)) { o.mark.material.map = markTexture(m); o.mark.material.needsUpdate = true; } continue; }
      if (o.fig) this.away.remove(o.fig.root);
      this.away.remove(o.mark); this.out.splice(this.out.indexOf(o), 1);
    }
    for (const c of list) {
      const key = `${c.look}@${c.at.x.toFixed(1)},${c.at.z.toFixed(1)}`;
      if (this.out.some(o => o.key === key && o.giver === c.giver)) continue;
      const y = heightAt(c.at.x, c.at.z);
      const mark = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: false }));
      mark.scale.set(MARK.size, MARK.size * 1.5, 1); mark.renderOrder = 5; mark.position.set(c.at.x, y + MARK.y, c.at.z);
      mark.visible = !!c.mark; if (c.mark) mark.material.map = markTexture(c.mark);
      this.away.add(mark);
      const o = { giver: c.giver, key, fig: null as Figure | null, mark, at: { ...c.at }, yaw: 0 };
      this.out.push(o);
      void loadFolk(import.meta.env.BASE_URL, [c.look as FolkKey]).then(() => {
        if (!this.out.includes(o)) return;
        const race = FOLK_HEIGHT[c.look.split('_')[2] ?? ''];
        const fig = makeFigure(c.look as FolkKey, race ?? 1.75);
        for (const m of fig.materials) if (m.name === 'Skin') m.color.setRGB(...SKIN[(c.giver * 3 + 1) % SKIN.length]);
        fig.root.position.set(c.at.x, y, c.at.z); fig.root.add(blobMesh(0.4));
        loop(fig, 'Idle', 0);
        o.fig = fig; this.away.add(fig.root);
      });
    }
  }

  /** Someone out in the zone drawn nearest a point on the screen (their giver's index), for tapping them. */
  contactAt(x: number, y: number, camera: THREE.Camera, w: number, h: number): number | null {
    let best: number | null = null, bd = 48;
    for (const o of this.out) for (const up of [0.9, MARK.y]) {
      const p = new THREE.Vector3(o.at.x, heightAt(o.at.x, o.at.z) + up, o.at.z).project(camera);
      if (p.z > 1) continue;
      const d = Math.hypot((p.x + 1) / 2 * w - x, (1 - p.y) / 2 * h - y);
      if (d < bd) { bd = d; best = o.giver; }
    }
    return best;
  }

  /** A new run's town: its folk come in once their models have loaded. */
  private ready: Promise<void> = Promise.resolve();
  /** Resolves once the current town's folk are standing in it. */
  get loaded() { return this.ready; }

  reset(z: Zone) {
    const town: { x: number; z: number; folk: Town['folk'] } = z.town ?? { x: z.flight.at.x, z: z.flight.at.z, folk: [{ kind: 'folk_man_human', at: z.flight.at, face: z.flight.face, flight: true }] };
    this.town = town; this.reach = z.town ? Math.hypot(z.town.wide, z.town.deep) / 2 : 0;
    for (const o of this.list) this.group.remove(o.fig.root);
    for (const m of this.marks) this.group.remove(m);
    for (const w of this.group.children.filter(o => o.name === 'flight')) this.group.remove(w); // (the flight master's wing)
    if (this.mount) { this.group.remove(this.mount.root); this.mount = null; }
    this.list = []; this.marks = []; this.wing = null;
    // The flight master's gryphon, perched in its bed of hay beside him (Steve, 2026-12-17; the hay is the town's own
    // piece, lm_hay_roost): the Wildcrest Gryphon's model, idling, its feet sunk a little in the hay. Not one of the folk:
    // it doesn't turn to look at you or walk.
    const roost = z.flight.roost;
    if (roost) {
      const fig = makeFigure('gryphon', ROOST_GRYPHON.height);
      fig.root.position.set(roost.at.x, ROOST_GRYPHON.sink, roost.at.z); fig.root.rotation.y = roost.face;
      loop(fig, 'Idle', 0); fig.mixer.update(Math.random() * 2);
      this.group.add(fig.root); this.mount = fig;
    }
    this.ready = loadFolk(import.meta.env.BASE_URL, [...town.folk.map(f => f.kind as FolkKey), 'folk_guard_human', 'folk_man_human']).then(() => {
      if (this.town !== town) return; // (another run started meanwhile)
      for (const f of town.folk) {
        const h = ((f.at.x * 7.3 + f.at.z * 3.1) % 1 + 1) % 1, race = FOLK_HEIGHT[f.kind.split('_')[2] ?? ''];
        const fig = makeFigure(f.kind as FolkKey, f.kind === 'folk_guard_human' ? 1.9 : race ? race * (0.96 + h * 0.08) : 1.6 + h * 0.2);
        // (The models' skin is left near black, to be set: a range of skin tones.)
        const tone = SKIN[Math.floor(h * 997) % SKIN.length];
        for (const m of fig.materials) if (m.name === 'Skin') m.color.setRGB(tone[0], tone[1], tone[2]);
        fig.root.position.set(f.at.x, 0, f.at.z); fig.root.rotation.y = f.face;
        fig.root.add(blobMesh(0.4)); // (a soft shadow under them: gfx.ts)
        this.group.add(fig.root);
        const stride = 'Walking_A';
        // (The races' townsfolk stand about in KayKit's idle, or the Universal Animation Library's, or talk: scripts/ual.mjs.)
        const idles = ['Idle', ...IDLES.filter(c => fig.actions[c])], idle = idles[Math.floor(h * 31) % idles.length];
        loop(fig, f.walk ? stride : idle, 0);
        fig.mixer.update(Math.random() * 2); // (not all in step)
        this.list.push({ fig, at: { ...f.at }, face: f.face, walk: f.walk, leg: 0, dir: 1, wait: 0, yaw: f.face, stride, idle, giver: f.giver, flight: f.flight });
        if (f.flight) {
          const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: markTexture('wing'), transparent: true, depthWrite: false, depthTest: false }));
          sp.scale.set(MARK.size * 1.3, MARK.size * 1.95, 1); sp.renderOrder = 5; sp.position.set(f.at.x, MARK.y, f.at.z); sp.name = 'flight';
          this.group.add(sp); this.wing = sp;
        }
        if (f.giver !== undefined) {
          const sp = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: false }));
          sp.scale.set(MARK.size, MARK.size * 1.5, 1); sp.renderOrder = 5; sp.position.set(f.at.x, MARK.y, f.at.z);
          this.marks[f.giver] = sp; this.group.add(sp);
        }
      }
      this.setMarks(this.want); this.setFlightNew(this.flightNew);
    });
  }

  /** The flight master's wing: green while he has a flight path to teach you, gold once you know it. */
  setFlightNew(fresh: boolean) {
    this.flightNew = fresh;
    const map = markTexture(fresh ? 'newwing' : 'wing');
    if (this.wing && this.wing.material.map !== map) { this.wing.material.map = map; this.wing.material.needsUpdate = true; }
  }

  /** What each giver has over their head. */
  setMarks(marks: GiverMark[]) {
    this.want = marks;
    this.marks.forEach((sp, k) => {
      const m = marks[k] ?? null;
      sp.visible = !!m;
      if (m && sp.material.map !== markTexture(m)) { sp.material.map = markTexture(m); sp.material.needsUpdate = true; }
    });
  }

  /** The giver drawn nearest a point on the screen (within 48 px of their body), for tapping one to speak to them; or
   *  'flight', the flight master. */
  giverAt(x: number, y: number, camera: THREE.Camera, w: number, h: number): number | 'flight' | null {
    let best: number | 'flight' | null = null, bd = 48;
    for (const o of this.list) {
      if (o.giver === undefined && !o.flight) continue;
      for (const up of [0.9, MARK.y]) {
        const p = new THREE.Vector3(o.at.x, up, o.at.z).project(camera);
        if (p.z > 1) continue;
        const d = Math.hypot((p.x + 1) / 2 * w - x, (1 - p.y) / 2 * h - y);
        if (d < bd) { bd = d; best = o.flight ? 'flight' : o.giver!; }
      }
    }
    return best;
  }

  update(dt: number, me: Vec, now: number) {
    // (Only near the town: out of sight, they wait.)
    // (Those out in the zone: they turn to you as you come near, their marks bobbing.)
    for (const o of this.out) {
      o.mark.position.y = heightAt(o.at.x, o.at.z) + MARK.y + Math.sin(now * 2.2 + o.giver) * MARK.bob;
      if (!o.fig) continue;
      const dx = me.x - o.at.x, dz = me.z - o.at.z, d = Math.hypot(dx, dz);
      if (d > 70) continue;
      if (d < FOLK.look * 1.5) { let diff = Math.atan2(dx, dz) - o.yaw; diff = Math.atan2(Math.sin(diff), Math.cos(diff)); o.yaw += diff * Math.min(1, dt * 6); }
      o.fig.root.rotation.y = o.yaw; o.fig.mixer.update(dt);
    }
    this.group.visible = !!this.town && Math.hypot(me.x - this.town.x, me.z - this.town.z) < 60 * SIGHT.k + this.reach;
    if (!this.group.visible) return;
    this.marks.forEach((sp, k) => { if (sp) sp.position.y = MARK.y + Math.sin(now * 2.2 + k) * MARK.bob; });
    for (const o of this.list) {
      const dx = me.x - o.at.x, dz = me.z - o.at.z, d = Math.hypot(dx, dz);
      let want = o.face;
      if (o.walk && o.wait <= 0) {
        // Walking: on to the next point; a pause there, then on (and back again at the end).
        const to = o.walk[o.leg + o.dir] ?? o.walk[o.leg];
        const tx = to.x - o.at.x, tz = to.z - o.at.z, td = Math.hypot(tx, tz);
        if (td < 0.1) {
          o.leg += o.dir;
          if (o.leg + o.dir < 0 || o.leg + o.dir >= o.walk.length) { o.dir = o.dir === 1 ? -1 : 1; o.wait = FOLK.pause; loop(o.fig, o.idle); }
        } else {
          const step = Math.min(td, FOLK.walk * dt);
          o.at.x += tx / td * step; o.at.z += tz / td * step;
          want = o.face = Math.atan2(tx, tz);
          loop(o.fig, o.stride);
        }
      } else {
        o.wait -= dt;
        if (o.walk && o.wait <= 0) loop(o.fig, o.stride);
        // Standing: look at you as you pass.
        if (d < FOLK.look) want = Math.atan2(dx, dz);
      }
      // Turn smoothly toward where they want to face.
      let diff = want - o.yaw; diff = Math.atan2(Math.sin(diff), Math.cos(diff));
      o.yaw += diff * Math.min(1, dt * 6);
      o.fig.root.position.set(o.at.x, 0, o.at.z); o.fig.root.rotation.y = o.yaw;
      o.fig.mixer.update(dt);
    }
    this.mount?.mixer.update(dt);
  }
}
