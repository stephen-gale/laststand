// Treasure chests (Steve, 2026-12-18): the chest standing at one of the zone's spots (chests.ts, State.chests), the
// KayKit dungeon chest glittering gold as a lootable body does; opened (Loot by it, or tapped), its lid swings back, a
// burst of the item's colour, and it shrinks away.
import * as THREE from 'three';
import { heightAt } from './terrain';
import { propGroup } from './world';
import { chestSpots } from '../engine/chests';
import { zoneKind } from '../engine/world';
import type { State } from '../engine/types';

/** How big the chest is drawn (its widest, m), how long its lid takes to swing open and how long it stays before it's gone. */
const SIZE = 1.15, OPEN = 0.5, STAY = 2.6, FADE = 0.8;

interface One { key: string; root: THREE.Group; glow: THREE.Sprite; glints: THREE.Sprite[]; lid: THREE.Object3D | null; opened: number | null; y: number }

export class Chests {
  readonly group = new THREE.Group();
  private one: One | null = null;
  private going: One[] = [];

  constructor(scene: THREE.Scene, private glowTex: THREE.Texture) { scene.add(this.group); }

  /** The chest standing in the zone you're in just now, as the engine has it. */
  sync(s: State, time: number, dt: number) {
    const k = zoneKind(s.worldSeed), c = s.chests?.[k], spot = c && c.at >= 0 ? chestSpots(s.worldSeed)[c.at] : undefined;
    const key = spot ? `${s.worldSeed}:${c!.at}` : '';
    if (this.one && this.one.key !== key) { this.group.remove(this.one.root); this.one = null; }
    if (spot && !this.one) this.one = this.make(key, spot.x, spot.z);
    if (this.one) {
      const o = this.one, pulse = Math.sin(time * 3.2);
      o.glow.material.opacity = 0.5 + pulse * 0.15; o.glow.scale.setScalar(2.6 + pulse * 0.3);
      o.glints.forEach((g, n) => {
        const rise = (time * 0.4 + n * 0.25) % 1;
        g.position.y = 0.3 + rise * 1.8; g.scale.setScalar(0.24 * (1 - rise * 0.5) * (0.5 + Math.max(0, Math.sin(time * 4 + n * 2.1))));
        g.material.opacity = Math.min(1, (1 - rise) * 1.6);
      });
    }
    // Opened ones: the lid back, then a fade.
    this.going = this.going.filter(o => {
      o.opened! += dt;
      const t = o.opened!;
      if (o.lid) o.lid.rotation.x = -1.9 * Math.min(1, t / OPEN) ** 0.6;
      o.glow.material.opacity = Math.max(0, 0.9 - t * 0.6);
      for (const g of o.glints) g.visible = false;
      if (t > STAY) { const f = Math.min(1, (t - STAY) / FADE); o.root.scale.setScalar(1 - f * 0.9); o.root.position.y = o.y - f * 0.4; } // (it shrinks into the ground)
      if (t < STAY + FADE) return true;
      this.group.remove(o.root);
      return false;
    });
  }

  /** The chest just opened: off it goes to open and fade (the next, wherever it comes, is made fresh). Returns where it stood. */
  opened(colour: number): THREE.Vector3 | null {
    const o = this.one;
    if (!o) return null;
    this.one = null; o.opened = 0; o.glow.material.color.setHex(colour);
    this.going.push(o);
    return o.root.position.clone();
  }

  private make(key: string, x: number, z: number): One {
    const root = new THREE.Group();
    root.position.set(x, heightAt(x, z), z); root.rotation.y = (x * 12.9898 + z * 78.233) % 6.28;
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffd040, transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false }));
    glow.position.y = 0.55; glow.renderOrder = 5; root.add(glow);
    const glints: THREE.Sprite[] = [];
    for (let n = 0; n < 4; n++) {
      const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: n ? 0xffd040 : 0xfffbe0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
      g.position.set(Math.cos(n * 1.6) * 0.45, 0, Math.sin(n * 1.6) * 0.45); g.renderOrder = 6; root.add(g); glints.push(g);
    }
    this.group.add(root);
    const o: One = { key, root, glow, glints, lid: null, opened: null, y: root.position.y };
    void propGroup('chest').then(g => {
      const box = new THREE.Box3().setFromObject(g), size = box.getSize(new THREE.Vector3());
      const k = SIZE / Math.max(0.01, size.x, size.z);
      g.scale.setScalar(k); g.position.y = -box.min.y * k;
      root.add(g); root.updateMatrixWorld(true);
      // The lid on a hinge along its back edge (the model's lid turns about its own middle).
      // (Its parts come unnamed: the lid is the one standing highest.)
      const lid = (g.children.filter(m => m instanceof THREE.Mesh) as THREE.Mesh[]).sort((a, b) => b.position.y - a.position.y)[0];
      if (lid && g.children.length > 1) {
        lid.updateMatrix();
        lid.geometry.computeBoundingBox();
        const lb = lid.geometry.boundingBox!.clone().applyMatrix4(lid.matrix), pivot = new THREE.Group(); // (in its parent's frame)
        pivot.position.set((lb.min.x + lb.max.x) / 2, lb.min.y, lb.min.z);
        g.add(pivot); pivot.updateMatrixWorld(true);
        pivot.attach(lid); o.lid = pivot;
      }
    }).catch(() => { /* (no model: the glitter alone) */ });
    return o;
  }

  /** Whether the chest is drawn near a point on the screen (within 60 px), for tapping it. */
  at(x: number, y: number, camera: THREE.Camera, w: number, h: number): boolean {
    if (!this.one) return false;
    for (const up of [0.3, 0.8]) {
      const p = this.one.root.position.clone(); p.y += up; p.project(camera);
      if (p.z <= 1 && Math.hypot((p.x + 1) / 2 * w - x, (1 - p.y) / 2 * h - y) < 60) return true;
    }
    return false;
  }
}
