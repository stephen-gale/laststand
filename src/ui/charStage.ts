// The character select's stage, as WoW's: the chosen character standing on a round stone dais in the middle of the
// home screen, lit like a portrait, with a ring of light in their class's colour round their feet and motes drifting
// up past them. Picking another character in the list swaps the figure on the dais (a short fade). Swipe to spin them.
// The game isn't drawing while the home screen is up, so a renderer of its own costs little; thrown away when it goes.
import * as THREE from 'three';
import { dress } from './gearLook';
import { loop, makeFigure, type Figure, type ModelKey } from './models';
import type { GearSlot, Item, Style } from '../engine/loot';

/** How the stage is framed and moves (m, radians, seconds). */
const STAGE = { frame: [-1.0, 2.6], dais: 0.8, turn: 0.42, perPx: 0.014, slow: 0.04, fade: 0.28, motes: 46 };

export class CharStage {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(24, 1, 0.1, 60);
  private fig: Figure | null = null;
  private old: Figure | null = null;
  private fadeT = 0;
  private ring: THREE.Mesh;
  private glow: THREE.PointLight;
  private motes: THREE.Points;
  private torches: { flame: THREE.Mesh; light: THREE.PointLight; phase: number }[] = [];
  private raf = 0;
  private last = performance.now();
  private spin = 0;
  private dragging = false;
  private turn = STAGE.turn;

  constructor(private canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.fit();
    // A warm key from the front, a cool rim from behind, a soft fill, and the class's light from the ring below.
    this.scene.add(new THREE.HemisphereLight(0xb8c4dc, 0x1c140c, 1.0));
    const key = new THREE.DirectionalLight(0xffdcb0, 2.6); key.position.set(1.6, 3.2, 4); this.scene.add(key);
    const rim = new THREE.DirectionalLight(0x9ab8ff, 2.2); rim.position.set(-2.5, 2.8, -3.5); this.scene.add(rim);
    this.glow = new THREE.PointLight(0xffffff, 3, 3.2, 1.6); this.glow.position.set(0, 0.35, 0.4); this.scene.add(this.glow);
    // The dais: a low drum of worn stone with a bevelled lip, and the class's ring of light set into its top.
    const stone = new THREE.MeshStandardMaterial({ color: 0x5a5450, roughness: 0.92, flatShading: true });
    const drum = new THREE.Mesh(new THREE.CylinderGeometry(STAGE.dais, STAGE.dais + 0.12, 0.26, 28), stone); drum.position.y = -0.13;
    const lip = new THREE.Mesh(new THREE.CylinderGeometry(STAGE.dais + 0.18, STAGE.dais + 0.24, 0.12, 28), new THREE.MeshStandardMaterial({ color: 0x3c3834, roughness: 0.95, flatShading: true }));
    lip.position.y = -0.3;
    this.ring = new THREE.Mesh(new THREE.RingGeometry(STAGE.dais * 0.72, STAGE.dais * 0.8, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.ring.rotation.x = -Math.PI / 2; this.ring.position.y = 0.006;
    this.scene.add(drum, lip, this.ring);
    // The hall round it, fading into the dark: flagstones underfoot, and a pillar either side behind with a torch on it.
    this.scene.fog = new THREE.Fog(0x15121a, 7, 13);
    const floor = new THREE.Mesh(new THREE.CircleGeometry(9, 40), new THREE.MeshStandardMaterial({ color: 0x2e2a2c, roughness: 1 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -0.36; this.scene.add(floor);
    const pillarMat = new THREE.MeshStandardMaterial({ color: 0x4a4440, roughness: 0.95, flatShading: true });
    for (const side of [-1, 1]) {
      const x = side * 1.55, z = -2.2;
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.3, 4.6, 8), pillarMat); shaft.position.set(x, 1.94, z);
      const foot = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.36, 0.78), pillarMat); foot.position.set(x, -0.18, z);
      const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.09, 0.16, 8), new THREE.MeshStandardMaterial({ color: 0x2a2018, roughness: 0.6, metalness: 0.5 })); bowl.position.set(x - side * 0.36, 2.25, z + 0.2);
      const flame = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.34, 8), new THREE.MeshBasicMaterial({ color: 0xff8a20, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
      const core = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.2, 8), new THREE.MeshBasicMaterial({ color: 0xffe0a0, fog: false })); core.position.y = -0.05; flame.add(core);
      flame.position.set(x - side * 0.36, 2.48, z + 0.2);
      const light = new THREE.PointLight(0xff9a40, 4, 5, 1.4); light.position.set(x - side * 0.5, 2.5, z + 0.5);
      this.torches.push({ flame, light, phase: side * 1.7 });
      this.scene.add(shaft, foot, bowl, flame, light);
    }
    // Motes rising slowly round the dais, fading as they climb.
    const pos = new Float32Array(STAGE.motes * 3);
    for (let i = 0; i < STAGE.motes; i++) this.placeMote(pos, i, Math.random() * 3);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.motes = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.035, color: 0xffffff, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.scene.add(this.motes);
    // Swipe left or right to spin them round; they carry on a little after you let go, slowing to a stop.
    canvas.style.touchAction = 'none';
    let lastX = 0;
    canvas.addEventListener('pointerdown', e => { this.dragging = true; lastX = e.clientX; this.spin = 0; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', e => {
      if (!this.dragging) return;
      const dx = e.clientX - lastX; lastX = e.clientX;
      this.turn += dx * STAGE.perPx; this.spin = dx * STAGE.perPx * 60;
    });
    const up = () => { this.dragging = false; };
    canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
    addEventListener('resize', this.fit);
    this.tick();
  }

  private placeMote(pos: Float32Array, i: number, y = 0) {
    const a = Math.random() * Math.PI * 2, r = STAGE.dais * (0.4 + Math.random() * 0.9);
    pos[i * 3] = Math.cos(a) * r; pos[i * 3 + 1] = y; pos[i * 3 + 2] = Math.sin(a) * r;
  }

  private fit = () => {
    const w = this.canvas.clientWidth || 300, h = this.canvas.clientHeight || 400;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    // The frame holds the tallest heroes (and the dais under them, with room below it for the name), seen from a little
    // above, so the smaller races stand smaller; on a narrow screen it steps back to keep the dais in.
    const tan = Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2)), [lo, hi] = STAGE.frame;
    const dist = Math.max((hi - lo) / 2 / tan, (STAGE.dais + 0.25) / tan / this.camera.aspect), mid = (hi + lo) / 2;
    this.camera.position.set(0, mid + 0.6, dist);
    this.camera.lookAt(0, mid, 0);
  };

  /** Put a character on the dais (the last one fades out as they fade in), with their class's colour on the ring. */
  show(key: ModelKey, worn: Partial<Record<GearSlot, Item>>, style: Style, colour: string) {
    if (this.old) { this.scene.remove(this.old.root); this.old = null; }
    this.old = this.fig;
    const f = makeFigure(key);
    dress(f, worn, style);
    f.root.rotation.y = this.turn;
    loop(f, f.actions.Idle_Combat ? 'Idle_Combat' : 'Idle', 0);
    this.scene.add(f.root);
    this.fig = f; this.fadeT = this.old ? 0 : STAGE.fade;
    this.setOpacity(f, this.old ? 0 : 1);
    const c = new THREE.Color(colour);
    (this.ring.material as THREE.MeshBasicMaterial).color.copy(c);
    (this.motes.material as THREE.PointsMaterial).color.copy(c).lerp(new THREE.Color(0xffffff), 0.45);
    this.glow.color.copy(c);
  }

  private setOpacity(f: Figure, a: number) {
    f.root.traverse(o => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      for (const mat of Array.isArray(m.material) ? m.material : [m.material]) {
        mat.userData.baseOpacity ??= mat.opacity; mat.userData.baseTransparent ??= mat.transparent;
        mat.transparent = a < 1 || mat.userData.baseTransparent; mat.opacity = mat.userData.baseOpacity * a;
      }
    });
  }

  private tick = () => {
    const now = performance.now(), dt = Math.min(0.05, (now - this.last) / 1000); this.last = now;
    if (!this.dragging && Math.abs(this.spin) > 0.01) { this.turn += this.spin * dt; this.spin *= Math.pow(STAGE.slow, dt); }
    if (this.fadeT < STAGE.fade) {
      this.fadeT = Math.min(STAGE.fade, this.fadeT + dt);
      const k = this.fadeT / STAGE.fade;
      if (this.fig) this.setOpacity(this.fig, k);
      if (this.old) { this.setOpacity(this.old, 1 - k); if (k >= 1) { this.scene.remove(this.old.root); this.old = null; } }
    }
    for (const f of [this.fig, this.old]) if (f) { f.root.rotation.y = this.turn; f.mixer.update(dt); }
    // The motes climb and drift; one that's risen past the frame starts again at the dais.
    const p = this.motes.geometry.attributes.position as THREE.BufferAttribute, a = p.array as Float32Array;
    for (let i = 0; i < STAGE.motes; i++) {
      a[i * 3 + 1] += dt * (0.18 + (i % 5) * 0.05);
      a[i * 3] += Math.sin(now / 900 + i) * dt * 0.04;
      if (a[i * 3 + 1] > 3) this.placeMote(a, i);
    }
    p.needsUpdate = true;
    // The torches flicker.
    for (const t of this.torches) { const k = 0.85 + Math.sin(now / 90 + t.phase) * 0.08 + Math.sin(now / 37 + t.phase * 3) * 0.06; t.light.intensity = 4 * k; t.flame.scale.set(k, k * (1 + Math.sin(now / 60 + t.phase) * 0.12), k); }
    // The ring breathes, slowly.
    (this.ring.material as THREE.MeshBasicMaterial).opacity = 0.6 + Math.sin(now / 700) * 0.15;
    this.renderer.render(this.scene, this.camera);
    this.raf = requestAnimationFrame(this.tick);
  };

  dispose() {
    cancelAnimationFrame(this.raf);
    removeEventListener('resize', this.fit);
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
