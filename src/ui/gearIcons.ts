// Auto-run's boots and Use's gloves, as he wears them, painted like the ability icons: a glove for plate, leather and
// cloth and one boot for them all, painted in Blender (scripts/blender/gear_icons.py: grey, with a mask of their trim), tinted here in
// the colours of the pair he has on. Those colours are read off the real figure dressed as he is (race, set, transmog),
// only that piece shown, close up, by one small renderer of their own: its main colour from the piece's lower part,
// the trim's from its top (a boot's cuff, a glove's). Redrawn each time his gear changes (and while textures load).
import * as THREE from 'three';
import { asset } from './asset';
import { dress } from './gearLook';
import { makeFigure, loop, type ModelKey } from './models';
import { ARMOUR_OF, armourType, type ClassId, type GearSlot, type Item, type Style } from '../engine/loot';

/** Which piece an icon shows: the boots (on his right foot) or the gloves (his right hand). */
export type GearIconKind = 'feet' | 'hands';
/** The painted pieces there are: mail is drawn as plate. */
type Make = 'plate' | 'leather' | 'cloth';
/** What each is framed on to read its colours: the bones (the middle of them), how much of his height the view takes
 *  in, and which way the camera looks from (his front is +z, his right −x). */
const FRAME: Record<GearIconKind, { bones: string[]; span: number; from: [number, number, number]; lift: number }> = {
  feet: { bones: ['footr', 'toesr'], span: 0.24, from: [-1, 0.35, 0.15], lift: 0.05 },
  hands: { bones: ['handr'], span: 0.24, from: [-1, 0.45, 0.6], lift: 0.01 },
};
/** Every other part of him is hidden, so only the piece shows. */
const HIDDEN = new THREE.MeshBasicMaterial({ visible: false });
const S = 128; // px (the painted images' size; the buttons are 52–60 px, so ×2 for a sharp phone screen)
/** The grey the pieces are painted in: a pixel this bright takes the tint's colour exactly (brighter, lighter). */
const GREY = 196;
/** With nothing worn there (no gloves: his arms have no hands of their own), plain brown leather. */
const PLAIN = [128, 86, 54];

const imgs = new Map<string, HTMLImageElement>();
/** One of the painted images (public/gear-icons/), loading; `then` is called once it's in. */
function img(name: string, then: () => void): HTMLImageElement {
  let i = imgs.get(name);
  if (!i) { i = new Image(); i.src = asset(`gear-icons/${name}.webp`); imgs.set(name, i); }
  if (!i.complete) i.addEventListener('load', then, { once: true });
  return i;
}

export class GearIcons {
  private gl = document.createElement('canvas');
  private renderer: THREE.WebGLRenderer | null = null;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(22, 1, 0.02, 20);
  private fig: ReturnType<typeof makeFigure> | null = null;
  // (placed round the camera for each icon: the key from above it and to the left, the rim from behind the piece)
  private key = new THREE.DirectionalLight(0xffd8a8, 3.2);
  private rim = new THREE.DirectionalLight(0x8ab0ff, 2.4);
  private clip = new THREE.Plane();
  private tries = 0; // frames left to redraw while his textures load
  /** Which painted piece each shows (by what he wears there, or his class's armour). */
  private make: Record<GearIconKind, Make> = { feet: 'plate', hands: 'plate' };

  constructor(private out: Record<GearIconKind, HTMLCanvasElement>) {
    this.gl.width = this.gl.height = S;
    try { this.renderer = new THREE.WebGLRenderer({ canvas: this.gl, antialias: true, alpha: true, preserveDrawingBuffer: true }); } catch { return; }
    this.renderer.outputColorSpace = THREE.SRGBColorSpace; this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 1.55;
    this.renderer.clippingPlanes = [this.clip];
    // The ability icons' light: warm from the top, cool from under and behind.
    this.scene.add(new THREE.HemisphereLight(0xd8e0f0, 0x281c10, 1.2));
    this.scene.add(this.key, this.key.target, this.rim, this.rim.target);
    for (const c of Object.values(out)) c.width = c.height = S;
  }

  /** Dress him (again) as he is, and draw both icons. */
  dressAs(worn: Partial<Record<GearSlot, Item>>, style: Style, key: ModelKey, cls?: ClassId) {
    if (!this.renderer) return;
    if (this.fig) this.scene.remove(this.fig.root);
    const f = makeFigure(key); dress(f, worn, style, cls);
    // Nothing in his hands (a sword or shield would hide the glove) and no quiver.
    for (const n of ['handslotl', 'handslotr']) f.root.getObjectByName(n)?.traverse(o => { if (o.name !== n) o.visible = false; });
    loop(f, f.actions.Idle ? 'Idle' : 'Idle_Combat', 0); f.mixer.update(0.4);
    this.scene.add(f.root); f.root.updateMatrixWorld(true);
    this.fig = f; this.tries = 90;
    for (const k of ['feet', 'hands'] as const) {
      const it = worn[k], t = (it && armourType(it)) ?? (cls ? ARMOUR_OF[cls] : 'plate');
      this.make[k] = t === 'mail' ? 'plate' : t;
    }
    this.draw();
  }

  /** Called every frame: redraws now and then until his textures have come in. */
  tick() {
    if (this.tries <= 0) return;
    this.tries--;
    if (this.tries % 15 === 0 || (this.tries > 0 && this.ready())) { this.draw(); if (this.ready()) this.tries = 0; }
  }

  private ready() {
    let ok = true;
    this.fig?.body.traverse(o => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; const img = m?.map?.image as HTMLImageElement | undefined; if (m?.map && !(img && (img.width || (img as unknown as { complete?: boolean }).complete))) ok = false; });
    return ok;
  }

  /** Show only `kind`'s piece: his body's parts in that slot's material, and the set pieces worn there. */
  private only(kind: GearIconKind) {
    const f = this.fig!, slot = f.body.userData.dressing?.mats?.[kind] as THREE.Material | undefined;
    f.root.traverse(o => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.frustumCulled = false; // (a skinned arm's bounds are its rest pose's, arms out: close up, it would be culled)
      m.userData.ownMat ??= m.material;
      const own = m.userData.ownMat as THREE.Material | THREE.Material[];
      let inSet = false;
      for (let p: THREE.Object3D | null = o; p; p = p.parent) if (/_(feet|hands)$/.test(p.name)) { inSet = p.name.endsWith(`_${kind}`); break; }
      if (inSet) m.material = own;
      else if (Array.isArray(own)) m.material = own.map(x => (x === slot ? x : HIDDEN));
      else m.material = own === slot ? own : HIDDEN;
    });
  }

  /** Which painting: one chunky boot whatever he wears (Steve, 2026-12-18), a glove for each kind of armour. */
  private picture(kind: GearIconKind) { return kind === 'feet' ? 'feet_boot' : `${kind}_${this.make[kind]}`; }

  /** The painted piece over its painted ground, its grey tinted: the main colour, the trim's where the mask is red,
   *  its own (a sole, a strap) where it's blue. */
  private compose(kind: GearIconKind, { main, trim }: { main: number[]; trim: number[] }) {
    const redo = () => this.compose(kind, { main, trim });
    const bg = img(`bg_${kind}`, redo), pc = img(this.picture(kind), redo), mk = img(`${this.picture(kind)}_mask`, redo);
    if (![bg, pc, mk].every(i => i.complete && i.naturalWidth)) return;
    const read = (i: HTMLImageElement) => { const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(i, 0, 0, S, S); return g.getImageData(0, 0, S, S); };
    const out = read(bg), p = read(pc).data, m = read(mk).data, o = out.data;
    for (let k = 0; k < o.length; k += 4) {
      const a = p[k + 3] / 255; if (!a) continue;
      const wr = m[k] / 255, wb = m[k + 2] / 255, wm = Math.max(0, 1 - wr - wb);
      for (let c = 0; c < 3; c++) {
        const g = p[k + c], t = g * (wm * main[c] + wr * trim[c]) / GREY + g * wb;
        o[k + c] = o[k + c] * (1 - a) + Math.min(255, t) * a;
      }
    }
    const cv = this.out[kind]; cv.width = cv.height = S; cv.getContext('2d')!.putImageData(out, 0, 0);
  }

  private draw() {
    const f = this.fig, r = this.renderer;
    if (!f || !r) return;
    const h = new THREE.Box3().setFromObject(f.root, true).getSize(new THREE.Vector3()).y || 1.8;
    const q = f.root.getWorldQuaternion(new THREE.Quaternion());
    for (const kind of Object.keys(FRAME) as GearIconKind[]) {
      const fr = FRAME[kind], bones = fr.bones.map(n => f.root.getObjectByName(n)).filter((b): b is THREE.Object3D => !!b);
      if (!bones.length) continue;
      const at = new THREE.Vector3();
      for (const b of bones) at.add(b.getWorldPosition(new THREE.Vector3()));
      at.divideScalar(bones.length); at.y += fr.lift * h;
      this.only(kind);
      // (his left half cut away, so the far boot or glove doesn't peek out behind)
      const right = new THREE.Vector3(-1, 0, 0).applyQuaternion(q), mid = f.root.getWorldPosition(new THREE.Vector3());
      this.clip.setFromNormalAndCoplanarPoint(right, mid);
      // (his facing, so "in front" turns with the model)
      const dir = new THREE.Vector3(...fr.from).normalize().applyQuaternion(q);
      const dist = (fr.span * h / 2) / Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2));
      this.camera.position.copy(at).addScaledVector(dir, dist); this.camera.lookAt(at);
      const side = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0)).normalize();
      this.key.position.copy(at).addScaledVector(dir, 2).addScaledVector(side, 1.2).add(new THREE.Vector3(0, 2.5, 0)); this.key.target.position.copy(at);
      this.rim.position.copy(at).addScaledVector(dir, -2).addScaledVector(side, -1).add(new THREE.Vector3(0, 0.6, 0)); this.rim.target.position.copy(at);
      this.key.target.updateMatrixWorld(); this.rim.target.updateMatrixWorld();
      r.render(this.scene, this.camera);
      this.compose(kind, colours(this.gl));
    }
  }
}

/** The piece's colours, read off its render: the main one from its lower part on screen, the trim's from the top (a
 *  boot's cuff; a glove, hanging, its cuff). Dark ones lifted a little, so the shape still reads on the dark ground. */
function colours(src: HTMLCanvasElement): { main: number[]; trim: number[] } {
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(src, 0, 0);
  const d = g.getImageData(0, 0, S, S).data, rows: number[] = [];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (d[(y * S + x) * 4 + 3] > 200) { rows.push(y); break; }
  const top = rows.length ? rows[0] : 0, bottom = rows.length ? rows[rows.length - 1] : S, cut = top + (bottom - top) * 0.3;
  const sum = [[0, 0, 0, 0], [0, 0, 0, 0]];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = (y * S + x) * 4; if (d[k + 3] < 200) continue;
    const t = sum[y < cut ? 1 : 0]; t[0] += d[k]; t[1] += d[k + 1]; t[2] += d[k + 2]; t[3]++;
  }
  const lift = (c: number[]) => { const l = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11; return l < 80 ? c.map(v => v + (80 - l) * 0.8) : c; };
  const avg = (t: number[], or: number[]) => (t[3] > 20 ? [t[0] / t[3], t[1] / t[3], t[2] / t[3]] : or);
  const main = avg(sum[0], PLAIN);
  return { main: lift(main), trim: lift(avg(sum[1], main)) };
}
