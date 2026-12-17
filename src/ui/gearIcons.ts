// Icons drawn from what he wears, painted like the ability icons: his own boots for Auto-run and his own gloves for Use,
// close up on the real figure dressed as he is (race, set, transmog), over a dark backdrop glowing in the button's
// colour, then softened with a Kuwahara filter into brush strokes as the ability icons are. Drawn once each time his
// gear changes (and again while its textures load), by one small renderer of their own.
import * as THREE from 'three';
import { dress } from './gearLook';
import { makeFigure, loop, type ModelKey } from './models';
import type { ClassId, GearSlot, Item, Style } from '../engine/loot';

/** Which piece an icon shows: the boots (on his right foot) or the gloves (his right hand). */
export type GearIconKind = 'feet' | 'hands';
/** Each kind's backdrop glow: [hot middle, dark edge] (as an ability icon's ground). */
const GLOW: Record<GearIconKind, [string, string]> = { feet: ['#b8823a', '#140c06'], hands: ['#7aa84a', '#0a1406'] };
/** What each is framed on: the bones (the middle of them), how much of his height the view takes in, and which way
 *  the camera looks from (his front is +z, his right −x): the right boot from its outside, as a boot icon is drawn;
 *  the right glove from the front, a little to his right. Only that side shows (the other is out of frame). */
const FRAME: Record<GearIconKind, { bones: string[]; span: number; from: [number, number, number]; lift: number }> = {
  feet: { bones: ['footr', 'toesr'], span: 0.24, from: [-1, 0.35, 0.15], lift: 0.05 },
  hands: { bones: ['handr'], span: 0.24, from: [-1, 0.45, 0.6], lift: 0.01 },
};
/** Every other part of him is hidden, so only the piece shows (as an item icon). */
const HIDDEN = new THREE.MeshBasicMaterial({ visible: false });
const S = 112; // px drawn (the buttons are 50–60 px, so ×2 for a sharp phone screen)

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
  /** Whether he wears a piece to draw: gloves are only ever set pieces (his arms have no hands of their own), so with
   *  none on, Use keeps its drawn hand (main.ts). Boots always have something: his bare feet's. */
  has: Record<GearIconKind, boolean> = { feet: true, hands: false };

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
    let gloves = false;
    f.root.traverse(o => { if (/_hands$/.test(o.name) && o.visible) gloves = true; });
    this.has.hands = gloves;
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
      // (the model's hands are mittens, so gloves are drawn as a glove, in the colours of the worn pair's render)
      if (kind === 'hands') paintGlove(this.out[kind], gloveColours(this.gl), GLOW[kind]);
      else paint(this.out[kind], this.gl, GLOW[kind]);
    }
  }
}

/** The render over a glowing backdrop, a dark rim of shadow round the piece, then brushed (Kuwahara, radius 2). */
function paint(out: HTMLCanvasElement, src: HTMLCanvasElement, [hot, dark]: [string, string]) {
  const g = out.getContext('2d', { willReadFrequently: true })!;
  const bg = g.createRadialGradient(S * 0.5, S * 0.42, 2, S * 0.5, S * 0.5, S * 0.62);
  bg.addColorStop(0, hot); bg.addColorStop(1, dark);
  g.globalCompositeOperation = 'source-over'; g.filter = 'none';
  g.fillStyle = bg; g.fillRect(0, 0, S, S);
  g.filter = 'drop-shadow(0 0 3px #000c)'; g.drawImage(src, 0, 0); g.filter = 'none';
  const img = g.getImageData(0, 0, S, S);
  g.putImageData(kuwahara(img, 2), 0, 0);
}

/** The worn gloves' colours, read off their render: the hand's (its lower part on screen) and the cuff's (the top). */
function gloveColours(src: HTMLCanvasElement): { hand: number[]; cuff: number[] } {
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
  const avg = (t: number[], or: number[]) => (t[3] ? [t[0] / t[3], t[1] / t[3], t[2] / t[3]] : or);
  const hand = avg(sum[0], [120, 80, 50]);
  return { hand, cuff: avg(sum[1], hand) };
}

const rgb = (c: number[], k = 1) => `rgb(${c.map(v => Math.max(0, Math.min(255, Math.round(v * k)))).join(',')})`;

/** A glove, painted: fingers up and to the left (as every ability icon faces), the cuff below right, lit from the top
 *  left; the hand in the worn pair's colour, the cuff in its trim's, a dark outline, then brushed like the rest. */
function paintGlove(out: HTMLCanvasElement, { hand, cuff }: { hand: number[]; cuff: number[] }, [hot, dark]: [string, string]) {
  const g = out.getContext('2d', { willReadFrequently: true })!;
  g.setTransform(1, 0, 0, 1, 0, 0); g.filter = 'none';
  const bg = g.createRadialGradient(S * 0.5, S * 0.42, 2, S * 0.5, S * 0.5, S * 0.62);
  bg.addColorStop(0, hot); bg.addColorStop(1, dark); g.fillStyle = bg; g.fillRect(0, 0, S, S);
  // (lift dark pairs so the shape still reads on the dark ground)
  const lum = (c: number[]) => c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
  const lift = (c: number[]) => { const l = lum(c); return l < 70 ? c.map(v => v + (70 - l)) : c; };
  hand = lift(hand); cuff = lift(cuff);
  const u = S / 100; // (drawn in a 100 box)
  g.translate(S / 2, S / 2); g.rotate(-0.42); g.translate(-S / 2, -S / 2 + 4 * u);
  const shade = (c: number[]) => { const gr = g.createLinearGradient(25 * u, 10 * u, 75 * u, 90 * u); gr.addColorStop(0, rgb(c, 1.45)); gr.addColorStop(0.45, rgb(c, 1)); gr.addColorStop(1, rgb(c, 0.5)); return gr; };
  const ink = '#140c06';
  const cap = (x: number, y: number, w: number, h: number, a = 0) => { g.save(); g.translate(x * u, y * u); g.rotate(a); g.beginPath(); g.roundRect(-w / 2 * u, -h / 2 * u, w * u, h * u, (w / 2) * u); g.restore(); };
  g.lineJoin = 'round'; g.lineWidth = 2.6 * u; g.strokeStyle = ink;
  // Fingers (behind the back of the hand): index to little, a little fanned.
  const fingers: [number, number, number, number][] = [[37, 27, 31, -0.12], [48, 22, 35, -0.02], [59, 24, 33, 0.08], [69, 31, 26, 0.2]];
  for (const [x, y, h, a] of fingers) { cap(x, y, 10.5, h, a); g.fillStyle = shade(hand); g.fill(); g.stroke(); }
  // Knuckle seams on each finger.
  g.lineWidth = 1.4 * u; g.strokeStyle = rgb(hand, 0.45);
  for (const [x, y, , a] of fingers) { g.save(); g.translate(x * u, y * u); g.rotate(a); g.beginPath(); g.moveTo(-4 * u, 2 * u); g.lineTo(4 * u, 2 * u); g.stroke(); g.restore(); }
  // The back of the hand.
  g.lineWidth = 2.6 * u; g.strokeStyle = ink;
  g.beginPath(); g.moveTo(31 * u, 36 * u); g.quadraticCurveTo(52 * u, 30 * u, 75 * u, 38 * u); g.lineTo(73 * u, 64 * u); g.quadraticCurveTo(54 * u, 70 * u, 34 * u, 64 * u); g.closePath();
  g.fillStyle = shade(hand); g.fill(); g.stroke();
  // The thumb, out to the left.
  cap(25, 52, 11, 28, -0.85); g.fillStyle = shade(hand); g.fill(); g.stroke();
  // The cuff, flaring below.
  g.beginPath(); g.moveTo(32 * u, 63 * u); g.quadraticCurveTo(54 * u, 69 * u, 74 * u, 63 * u); g.lineTo(81 * u, 88 * u); g.quadraticCurveTo(54 * u, 96 * u, 26 * u, 88 * u); g.closePath();
  g.fillStyle = shade(cuff); g.fill(); g.stroke();
  // A seam across the cuff and a light catching the hand's back.
  g.lineWidth = 1.6 * u; g.strokeStyle = rgb(cuff, 0.45);
  g.beginPath(); g.moveTo(30 * u, 76 * u); g.quadraticCurveTo(54 * u, 83 * u, 77 * u, 76 * u); g.stroke();
  g.strokeStyle = 'rgba(255,240,210,.45)'; g.lineWidth = 2 * u; g.lineCap = 'round';
  g.beginPath(); g.moveTo(38 * u, 40 * u); g.quadraticCurveTo(50 * u, 36 * u, 60 * u, 38 * u); g.stroke();
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.putImageData(kuwahara(g.getImageData(0, 0, S, S), 2), 0, 0);
}

/** A Kuwahara filter: each pixel takes the mean of whichever of its four corner windows varies least, so flat areas
 *  become strokes and edges stay sharp (the ability icons' painted finish). */
function kuwahara(img: ImageData, rad: number): ImageData {
  const { width: w, height: h, data: d } = img, out = new ImageData(w, h);
  const o = out.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let best = Infinity, br = 0, bgc = 0, bb = 0;
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      let n = 0, r = 0, g = 0, b = 0, l2 = 0, l1 = 0;
      for (let j = 0; j <= rad; j++) for (let i = 0; i <= rad; i++) {
        const xx = Math.min(w - 1, Math.max(0, x + sx * i)), yy = Math.min(h - 1, Math.max(0, y + sy * j)), k = (yy * w + xx) * 4;
        const R = d[k], G = d[k + 1], B = d[k + 2], L = R * 0.3 + G * 0.59 + B * 0.11;
        r += R; g += G; b += B; l1 += L; l2 += L * L; n++;
      }
      const v = l2 / n - (l1 / n) ** 2;
      if (v < best) { best = v; br = r / n; bgc = g / n; bb = b / n; }
    }
    const k = (y * w + x) * 4; o[k] = br; o[k + 1] = bgc; o[k + 2] = bb; o[k + 3] = 255;
  }
  return out;
}
