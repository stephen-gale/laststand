// The things in the world for gather and use quests (Steve, 2026-12-17): crates, herbs, cargo, a command tent,
// each where the engine laid it (State.nodes), glittering gold so it reads as something to click, as a lootable body
// does; tapped (or Loot pressed beside it), it's picked up or used and goes.
import * as THREE from 'three';
import { heightAt } from './terrain';
import { propGroup } from './world';
import { QUESTS } from '../engine/talents';
import type { State } from '../engine/types';

/** How big each thing is drawn (its largest side, in metres), and how it's turned. */
const SIZE: Record<string, number> = {
  mk_crate: 1.0, rb_copper: 1.5, // (the stolen ore drawn bigger: at 0.9 m it was lost among the camp's rocks, Steve 2026-12-18)
  sw_flower_1: 0.7, sw_flower_2: 0.7, sw_flower_3: 0.75, sw_flower_4: 0.75, sw_mush_1: 0.7, sw_mush_3: 0.7,
  sw_vine: 0.9, pk_barrel: 1.0, tent: 2.6, hw_dirt_grave: 1.9, mk_cauldron: 1.1, rb_stone_l: 1.5, flag: 2.2, mk_chain: 0.9,
};

interface One { root: THREE.Group; glow: THREE.Sprite; glints: THREE.Sprite[]; quest: string; done: boolean }

const planted = (quest: string) => QUESTS.find(o => o.id === quest)?.fx === 'plant';

export class QuestThings {
  readonly group = new THREE.Group();
  private list = new Map<number, One>();
  private seed = -1;

  constructor(scene: THREE.Scene, private glowTex: THREE.Texture) { scene.add(this.group); }

  /** The things out in the world just now, as the engine has them (new ones made, gone ones taken away). */
  sync(s: State, time: number) {
    // (A planted thing (a waymarker, a snare) is drawn once it's planted, standing, with no glitter; before, only the
    // glittering spot it goes in. Anything else is drawn until it's used or picked up.)
    const want = s.nodes?.seed === s.worldSeed ? s.nodes.list.filter(n => (!n.done || planted(n.quest)) && QUESTS.find(o => o.id === n.quest)?.kind !== 'explore') : []; // (a place to scout has nothing drawn: the maps and arrow lead there)
    if (this.seed !== s.worldSeed) { for (const id of [...this.list.keys()]) this.drop(id); this.seed = s.worldSeed; }
    for (const id of [...this.list.keys()]) { const n = want.find(o => o.id === id); if (!n || !!n.done !== this.list.get(id)!.done) this.drop(id); }
    for (const n of want) if (!this.list.has(n.id)) this.make(n.id, n.quest, n.pos.x, n.pos.z, !!n.done);
    // A soft halo pulsing over each, and a few glints rising off it (as a body with loot in it).
    for (const [id, o] of this.list) {
      if (o.done) continue;
      const m = o.glow.material, pulse = Math.sin(time * 3.2 + id);
      m.opacity = 0.5 + pulse * 0.15; o.glow.scale.setScalar(2.3 + pulse * 0.3);
      o.glints.forEach((g, k) => {
        const rise = (time * 0.4 + k * 0.33 + id * 0.17) % 1;
        g.position.y = 0.2 + rise * 1.6; g.scale.setScalar(0.22 * (1 - rise * 0.5) * (0.5 + Math.max(0, Math.sin(time * 4 + k * 2.1))));
        g.material.opacity = Math.min(1, (1 - rise) * 1.6);
      });
    }
  }

  private make(id: number, quest: string, x: number, z: number, done = false) {
    const q = QUESTS.find(o => o.id === quest), kind = q?.thing ?? 'mk_crate';
    const root = new THREE.Group();
    root.position.set(x, heightAt(x, z), z); root.rotation.y = ((x * 12.9898 + z * 78.233) % 6.28);
    if (done || planted(quest)) {
      if (!done) { root.add(spot()); return this.glitter(id, root, quest, done); } // (the bare spot, to plant it in)
      this.group.add(root); this.list.set(id, { root, glow: new THREE.Sprite(), glints: [], quest, done });
      return this.model(id, root, kind);
    }
    this.glitter(id, root, quest, done);
    if (kind === 'poster') { root.add(poster()); return; }
    this.model(id, root, kind);
  }

  private glitter(id: number, root: THREE.Group, quest: string, done: boolean) {
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffd040, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
    glow.position.y = 0.5; glow.renderOrder = 5; root.add(glow);
    const glints: THREE.Sprite[] = [];
    for (let k = 0; k < 3; k++) {
      const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: k ? 0xffd040 : 0xfffbe0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
      g.position.set(Math.cos(k * 2.1) * 0.35, 0, Math.sin(k * 2.1) * 0.35); g.renderOrder = 6; root.add(g); glints.push(g);
    }
    this.group.add(root);
    this.list.set(id, { root, glow, glints, quest, done });
  }

  private model(id: number, root: THREE.Group, kind: string) {
    void propGroup(kind).then(g => {
      if (this.list.get(id)?.root !== root) return; // (gone meanwhile)
      const box = new THREE.Box3().setFromObject(g), size = box.getSize(new THREE.Vector3());
      const k = (SIZE[kind] ?? 1) / Math.max(0.01, size.x, size.y, size.z);
      g.scale.setScalar(k); g.position.y = -box.min.y * k;
      root.add(g);
    }).catch(() => { if (this.list.get(id)?.root === root) root.add(poster()); });
  }

  private drop(id: number) {
    const o = this.list.get(id);
    if (!o) return;
    this.group.remove(o.root);
    this.list.delete(id);
  }

  /** The thing drawn nearest a point on the screen (within 56 px of it), for tapping one. */
  nodeAt(x: number, y: number, camera: THREE.Camera, w: number, h: number): number | null {
    let best: number | null = null, bd = 56;
    for (const [id, o] of this.list) {
      for (const up of [0.3, 0.9]) {
        const p = o.root.position.clone(); p.y += up; p.project(camera);
        if (p.z > 1) continue;
        const d = Math.hypot((p.x + 1) / 2 * w - x, (1 - p.y) / 2 * h - y);
        if (d < bd) { bd = d; best = id; }
      }
    }
    return best;
  }

  /** Where a thing stands (for its going's effect), if it's drawn. */
  at(id: number) { return this.list.get(id)?.root.position.clone() ?? null; }
}

/** Where a waymarker or snare goes: a patch of turned earth with a peg in it (our own). */
function spot(): THREE.Group {
  const g = new THREE.Group();
  const earth = new THREE.Mesh(new THREE.CircleGeometry(0.55, 14), new THREE.MeshStandardMaterial({ color: 0x5a4028, roughness: 1 }));
  earth.rotation.x = -Math.PI / 2; earth.position.y = 0.03; g.add(earth);
  const peg = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.5, 6), new THREE.MeshStandardMaterial({ color: 0x8a6a40, roughness: 0.9 }));
  peg.position.y = 0.25; g.add(peg);
  return g;
}

/** A proclamation nailed to a post: a post and a sheet of parchment with lines of writing and a red seal (our own). */
function poster(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x6a4a2a, roughness: 0.9 });
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.9, 0.16), wood);
  post.position.y = 0.95; post.castShadow = true; g.add(post);
  const c = document.createElement('canvas'); c.width = 128; c.height = 160;
  const x = c.getContext('2d')!;
  x.fillStyle = '#e8d8a8'; x.fillRect(0, 0, 128, 160);
  x.fillStyle = '#c8b080'; for (let k = 0; k < 6; k++) x.fillRect(Math.random() * 128, Math.random() * 160, 18, 2);
  x.fillStyle = '#3a2a1a'; x.font = 'bold 22px serif'; x.textAlign = 'center'; x.fillText('HEAR YE', 64, 30);
  for (let k = 0; k < 7; k++) x.fillRect(16, 46 + k * 12, 96 - (k % 3) * 14, 3);
  x.fillStyle = '#a02020'; x.beginPath(); x.arc(92, 140, 10, 0, 6.28); x.fill();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.78), new THREE.MeshStandardMaterial({ map: tex, roughness: 1, side: THREE.DoubleSide }));
  sheet.position.set(0, 1.35, 0.09); g.add(sheet);
  return g;
}
