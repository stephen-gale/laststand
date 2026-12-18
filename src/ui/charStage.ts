// The character select's stage, as WoW's: the chosen character standing on a round stone dais in the middle of the
// home screen, lit like a portrait, with a ring of light in their class's colour round their feet, and behind them a
// backdrop of their race's homeland (RACE_SCENE: its scenery, sky, light, drifting snow, fireflies or motes, and the
// ambience heard). Picking another character in the list swaps the figure on the dais (a short fade), and the backdrop
// if their race's differs. Swipe to spin them.
// The game isn't drawing while the home screen is up, so a renderer of its own costs little; thrown away when it goes.
import * as THREE from 'three';
import { dress } from './gearLook';
import { loop, makeFigure, request, type Figure, type ModelKey } from './models';
import { propGroup } from './world';
import type { Ground } from './audio';
import type { ClassId, GearSlot, Item, Style } from '../engine/loot';
import type { RaceId } from './races';

/** A race's backdrop: the sky (CSS, behind the canvas: top and horizon), the fog and ground it fades into, the light,
 *  what drifts in the air, whether braziers burn either side, its ambience (unused since 2026-12-17: the home screens only crackle with a fire), and its scenery: [prop, x, z, height
 *  (m), turn]. The camera looks from +z; the dais is at the origin, about 2.4 m wide on screen, so scenery stands off to
 *  the sides and behind, fading into the fog. */
export interface RaceScene {
  sky: [string, string]; fog: number; ground: number; light: number; key: number;
  air: 'motes' | 'snow' | 'flies' | 'ash' | 'leaves'; braziers: boolean; amb: Ground;
  props: [string, number, number, number, number?][];
}
export const RACE_SCENE: Record<RaceId, RaceScene> = {
  // Northshire: an abbey's stone pillars and old oaks in the evening, braziers lit.
  human: { sky: ['#3a3048', '#7a5a4a'], fog: 0x4a3c40, ground: 0x3c4a2c, light: 0xffd8a8, key: 2.6, air: 'motes', braziers: true, amb: 'forest',
    props: [['un_oak_2', -3.4, -5, 5.5, 1], ['un_oak_4', 3.6, -6, 6, 2], ['t_church_blue', 0.6, -15, 9, 0.3], ['un_oak_1', -5, -12, 7], ['t_flag_blue', 2.2, -3.4, 2.6, 0.4], ['f_bush_1_a', -2.2, -2.6, 0.8]] },
  // Dun Morogh: snowy pines and rocks, snow falling, a cold blue dusk, braziers against it.
  dwarf: { sky: ['#1c2a40', '#6a7c96'], fog: 0x5a6a80, ground: 0xc8d2de, light: 0xd8e4ff, key: 2.2, air: 'snow', braziers: true, amb: 'snow',
    props: [['sn_pine_1', -2.8, -3.8, 4.6], ['sn_pine_3', 3, -4.6, 5.2, 1], ['sn_rock_2', -2, -2, 0.9, 0.5], ['sn_pine_2', -5, -9, 6], ['sn_pine_4', 4.4, -11, 7, 2], ['lm_dwarf_gate', 0, -14, 6.5], ['sn_rock_1', 2.2, -2.4, 0.7, 2]] },
  // Teldrassil: violet trees at night, a moonwell's glow, fireflies.
  nightelf: { sky: ['#0e0a24', '#3a2a5a'], fog: 0x2a2048, ground: 0x24304a, light: 0xc0b0ff, key: 2.0, air: 'flies', braziers: false, amb: 'moonwood',
    props: [['mw_oak_1', -3, -4, 5.8], ['mw_oak_3', 3.2, -5, 6.4, 1.5], ['lm_moonarch', 0, -9, 4.6], ['mw_willow', -4.6, -10, 7], ['mw_oak_2', 2.8, -13, 7.5], ['lm_moonwell', 2.2, -2.8, 0.9]] },
  // Dun Morogh's gnomish side: a drill and a great cog in the snow by Gnomeregan's gate, a teal dusk, sparks drifting.
  gnome: { sky: ['#10242c', '#4a7a80'], fog: 0x4a6a70, ground: 0xb8c8cc, light: 0xc8fff4, key: 2.2, air: 'snow', braziers: false, amb: 'snow',
    props: [['lm_gnome_drill', -3.4, -7, 4.6, 0.9], ['lm_cog', 3, -4.6, 2.6, -0.4], ['lm_minecart', -2.1, -2.2, 0.8, 1], ['sn_pine_2', -5.2, -11, 6], ['sn_pine_5', 4.8, -10, 6.5], ['lm_dwarf_gate', 0.5, -15, 6]] },
  // Tirisfal: dead pines and graves in a green murk, lanterns, ash on the air.
  deathless: { sky: ['#141c14', '#3c4a34'], fog: 0x2c3a2a, ground: 0x2a3024, light: 0xc8e8b0, key: 2.0, air: 'ash', braziers: false, amb: 'haunted',
    props: [['hw_pine_o', -3, -4, 5], ['hw_pine_y', 3.2, -5, 5.6, 1], ['hw_gravestone', -1.9, -2, 0.9, 0.3], ['hw_grave_a', 2, -2.4, 0.9, -0.2], ['hw_post_lantern', 1.6, -3.2, 2.2], ['lm_mausoleum', -0.6, -12, 5], ['hw_dead_l', 4.6, -9, 5]] },
  // Durotar: red cliffs and hide tents in a hot dusk, braziers.
  orc: { sky: ['#40201a', '#c0704a'], fog: 0x8a4a34, ground: 0x8a4a30, light: 0xffc890, key: 2.6, air: 'motes', braziers: true, amb: 'canyons',
    props: [['sv_cliff_3', -5, -7, 6], ['sv_cliff_2', 5.2, -8, 7, 2], ['lm_hidetent', 2.6, -3.8, 2.6, -0.6], ['lm_firepit', -2.2, -2.6, 0.7], ['sv_cliff_4', 0, -13, 9]] },
  // The Echo Isles: palms, a tiki and the sea's green dusk.
  troll: { sky: ['#123038', '#4a8c8a'], fog: 0x2e6a6a, ground: 0xb8a070, light: 0xffe0b8, key: 2.4, air: 'flies', braziers: true, amb: 'cove',
    props: [['pk_palm_1', -3, -4, 5.4], ['pk_palm_2', 3.2, -4.6, 5.8, 1], ['lm_tiki', -2, -2.2, 1.8, 0.4], ['lm_troll_altar', 0, -11, 4], ['pk_palm_3', 4.8, -10, 6.5]] },
  // Mulgore: a great totem on the plains at golden hour, hide tents, leaves on the wind.
  tauren: { sky: ['#3a4a6a', '#e0b070'], fog: 0x9a8a6a, ground: 0x6a7a3a, light: 0xffe0a8, key: 2.6, air: 'leaves', braziers: true, amb: 'plains',
    props: [['lm_great_totem', -2.8, -4.5, 5.5], ['lm_hidetent', 3, -4.4, 2.8, 0.8], ['lm_totem', 1.8, -2.4, 2, -0.3], ['hill', -2, -13, 4], ['un_oak_5', 5, -10, 6]] },
};

/** How the stage is framed and moves (m, radians, seconds). */
const STAGE = { frame: [-1.0, 2.6], dais: 0.8, pet: [-0.62, -0.75] as const, petTall: 1.45, turn: 0.42, perPx: 0.014, slow: 0.04, fade: 0.28, motes: 70 };

export class CharStage {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(24, 1, 0.1, 60);
  private fig: Figure | null = null;
  private old: Figure | null = null;
  private fadeT = 0;
  private ring: THREE.Mesh;
  private glow: THREE.PointLight;
  private hemi: THREE.HemisphereLight;
  private key: THREE.DirectionalLight;
  private floor: THREE.Mesh;
  private braziers = new THREE.Group();
  private sets = new Map<RaceId, THREE.Group>();
  private race: RaceId | null = null;
  private air: RaceScene['air'] = 'motes';
  private motes: THREE.Points;
  private torches: { flame: THREE.Mesh; light: THREE.PointLight; phase: number }[] = [];
  private raf = 0;
  private last = performance.now();
  private spin = 0;
  private dragging = false;
  private turn = STAGE.turn;
  private gone = false;
  /** Each figure's pet at their side (the Hunter's beast, the Warlock's demon), standing in their root so it turns and fades with them. */
  private pets = new Map<Figure, Figure>();

  constructor(private canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.fit();
    // A key from the front (the homeland's light), a cool rim from behind, a soft fill, and the class's light from the ring.
    this.hemi = new THREE.HemisphereLight(0xb8c4dc, 0x1c140c, 1.0); this.scene.add(this.hemi);
    this.key = new THREE.DirectionalLight(0xffdcb0, 2.6); this.key.position.set(1.6, 3.2, 4); this.scene.add(this.key);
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
    // The ground of the homeland, fading into its fog.
    this.scene.fog = new THREE.Fog(0x15121a, 9, 24);
    this.floor = new THREE.Mesh(new THREE.CircleGeometry(30, 48), new THREE.MeshStandardMaterial({ color: 0x2e2a2c, roughness: 1 }));
    this.floor.rotation.x = -Math.PI / 2; this.floor.position.y = -0.36; this.scene.add(this.floor);
    // Braziers either side behind, for the homelands that have them.
    const iron = new THREE.MeshStandardMaterial({ color: 0x2a2018, roughness: 0.6, metalness: 0.5 });
    for (const side of [-1, 1]) {
      const x = side * 1.2, z = -2.2;
      const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.12, 1.5, 6), iron); stand.position.set(x, 0.39, z);
      const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.1, 0.18, 8), iron); bowl.position.set(x, 1.2, z);
      const flame = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.42, 8), new THREE.MeshBasicMaterial({ color: 0xff8a20, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
      const core = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.24, 8), new THREE.MeshBasicMaterial({ color: 0xffe0a0, fog: false })); core.position.y = -0.06; flame.add(core);
      flame.position.set(x, 1.48, z);
      const light = new THREE.PointLight(0xff9a40, 4, 5, 1.4); light.position.set(x, 1.7, z + 0.3);
      this.torches.push({ flame, light, phase: side * 1.7 });
      this.braziers.add(stand, bowl, flame, light);
    }
    this.scene.add(this.braziers);
    // What drifts in the air: motes rising, snow falling, fireflies wandering, ash or leaves blowing.
    const pos = new Float32Array(STAGE.motes * 3);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.motes = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.035, color: 0xffffff, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false }));
    for (let i = 0; i < STAGE.motes; i++) this.placeMote(i, true);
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

  /** A mote put back where it starts (or, at first, anywhere along its way). */
  private placeMote(i: number, anywhere = false) {
    const a = (this.motes.geometry.attributes.position as THREE.BufferAttribute).array as Float32Array;
    const wide = this.air === 'motes' ? 0 : 1;
    const ang = Math.random() * Math.PI * 2, r = wide ? 0.6 + Math.random() * 3.4 : STAGE.dais * (0.4 + Math.random() * 0.9);
    a[i * 3] = Math.cos(ang) * r; a[i * 3 + 2] = Math.sin(ang) * r * (wide ? 0.8 : 1) - (wide ? 1 : 0);
    a[i * 3 + 1] = anywhere ? Math.random() * 3.4 - 0.3 : this.air === 'snow' || this.air === 'ash' || this.air === 'leaves' ? 3.4 : this.air === 'flies' ? Math.random() * 2.4 : 0;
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

  /** The backdrop of a race's homeland (its scenery loaded the first time it's wanted). */
  setRace(race: RaceId) {
    if (race === this.race) return;
    this.race = race;
    const sc = RACE_SCENE[race];
    (this.scene.fog as THREE.Fog).color.setHex(sc.fog);
    (this.floor.material as THREE.MeshStandardMaterial).color.setHex(sc.ground);
    this.key.color.setHex(sc.light); this.key.intensity = sc.key;
    this.hemi.color.setHex(sc.light).lerp(new THREE.Color(0xb8c4dc), 0.5); this.hemi.groundColor.setHex(sc.ground).multiplyScalar(0.4);
    this.braziers.visible = sc.braziers;
    for (const t of this.torches) t.light.visible = sc.braziers;
    this.air = sc.air;
    const mat = this.motes.material as THREE.PointsMaterial;
    mat.size = sc.air === 'snow' ? 0.05 : sc.air === 'leaves' ? 0.07 : sc.air === 'flies' ? 0.06 : 0.035;
    mat.blending = sc.air === 'snow' || sc.air === 'leaves' || sc.air === 'ash' ? THREE.NormalBlending : THREE.AdditiveBlending;
    mat.needsUpdate = true;
    for (let i = 0; i < STAGE.motes; i++) this.placeMote(i, true);
    this.tintAir();
    for (const [r, g] of this.sets) g.visible = r === race;
    if (this.sets.has(race)) return;
    const set = new THREE.Group(); this.sets.set(race, set); this.scene.add(set);
    for (const [kind, x, z, tall, turn = 0] of sc.props) void propGroup(kind).then(g => {
      if (this.gone) return;
      // Stood on the ground at its height, whatever size the model was made.
      const box = new THREE.Box3().setFromObject(g), h = box.max.y - box.min.y || 1, k = tall / h;
      g.scale.setScalar(k); g.position.set(x, -0.36 - box.min.y * k, z); g.rotation.y = turn;
      set.add(g);
    }).catch(() => { /* (a missing piece: the backdrop does without it) */ });
  }

  /** The air's colour: the class's light in motes and fireflies, white snow, grey ash, autumn leaves. */
  private class = new THREE.Color(0xffffff);
  private tintAir() {
    const c = (this.motes.material as THREE.PointsMaterial).color;
    if (this.air === 'snow') c.setHex(0xf4f8ff); else if (this.air === 'ash') c.setHex(0x9aa490); else if (this.air === 'leaves') c.setHex(0xc89040);
    else if (this.air === 'flies') c.setHex(0xd8ff9a); else c.copy(this.class).lerp(new THREE.Color(0xffffff), 0.45);
  }

  /** Put a character on the dais (the last one fades out as they fade in), with their class's colour on the ring, and
   *  their pet, if they have one out, beside them (once its model is in). */
  show(key: ModelKey, worn: Partial<Record<GearSlot, Item>>, style: Style, colour: string, race: RaceId, cls?: ClassId, pet?: { model: ModelKey; height: number; idle: string }) {
    if (this.old) { this.scene.remove(this.old.root); this.pets.delete(this.old); this.old = null; }
    this.old = this.fig;
    const f = makeFigure(key);
    dress(f, worn, style, cls);
    f.root.rotation.y = this.turn;
    loop(f, f.actions.Idle_Combat ? 'Idle_Combat' : 'Idle', 0);
    this.scene.add(f.root);
    this.fig = f; this.fadeT = this.old ? 0 : STAGE.fade;
    this.setOpacity(f, this.old ? 0 : 1);
    if (pet) void request([pet.model]).then(() => {
      if (this.gone || this.fig !== f) return;
      const p = makeFigure(pet.model, Math.min(pet.height, STAGE.petTall)); // (the biggest demons brought down to stand beside them, not over them)
      p.root.position.set(STAGE.pet[0], 0, STAGE.pet[1]);
      loop(p, p.actions[pet.idle] ? pet.idle : Object.keys(p.actions)[0], 0);
      f.root.add(p.root); this.pets.set(f, p);
      this.setOpacity(f, this.fadeT / STAGE.fade);
    }).catch(() => { /* (its model missing: they stand alone) */ });
    this.class.set(colour);
    (this.ring.material as THREE.MeshBasicMaterial).color.copy(this.class);
    this.glow.color.copy(this.class);
    this.setRace(race);
    this.tintAir();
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
      if (this.old) { this.setOpacity(this.old, 1 - k); if (k >= 1) { this.scene.remove(this.old.root); this.pets.delete(this.old); this.old = null; } }
    }
    for (const f of [this.fig, this.old]) if (f) { f.root.rotation.y = this.turn; f.mixer.update(dt); this.pets.get(f)?.mixer.update(dt); }
    // The air: motes climb, snow, ash and leaves fall and drift, fireflies wander; any gone past the frame start again.
    const p = this.motes.geometry.attributes.position as THREE.BufferAttribute, a = p.array as Float32Array;
    for (let i = 0; i < STAGE.motes; i++) {
      const sway = Math.sin(now / 900 + i) * dt;
      if (this.air === 'motes') { a[i * 3 + 1] += dt * (0.18 + (i % 5) * 0.05); a[i * 3] += sway * 0.04; }
      else if (this.air === 'flies') { a[i * 3] += Math.sin(now / 1300 + i * 2.1) * dt * 0.25; a[i * 3 + 1] += Math.sin(now / 1700 + i) * dt * 0.15; a[i * 3 + 2] += Math.cos(now / 1500 + i) * dt * 0.2; }
      else { a[i * 3 + 1] -= dt * (this.air === 'snow' ? 0.35 + (i % 4) * 0.08 : 0.25 + (i % 3) * 0.06); a[i * 3] += sway * (this.air === 'leaves' ? 0.5 : 0.15) + (this.air === 'leaves' ? dt * 0.3 : 0); }
      if (a[i * 3 + 1] > 3.4 || a[i * 3 + 1] < -0.4 || Math.abs(a[i * 3]) > 5) this.placeMote(i);
    }
    p.needsUpdate = true;
    // Fireflies blink; the braziers flicker; the ring breathes, slowly.
    if (this.air === 'flies') (this.motes.material as THREE.PointsMaterial).opacity = 0.55 + Math.sin(now / 400) * 0.3;
    else (this.motes.material as THREE.PointsMaterial).opacity = 0.75;
    for (const t of this.torches) { const k = 0.85 + Math.sin(now / 90 + t.phase) * 0.08 + Math.sin(now / 37 + t.phase * 3) * 0.06; t.light.intensity = 4 * k; t.flame.scale.set(k, k * (1 + Math.sin(now / 60 + t.phase) * 0.12), k); }
    (this.ring.material as THREE.MeshBasicMaterial).opacity = 0.6 + Math.sin(now / 700) * 0.15;
    this.renderer.render(this.scene, this.camera);
    this.raf = requestAnimationFrame(this.tick);
  };

  dispose() {
    this.gone = true;
    cancelAnimationFrame(this.raf);
    removeEventListener('resize', this.fit);
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
