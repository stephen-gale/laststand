// A wild zone's mobs lined up for a showcase image, as an asset marketplace shows a pack: every type its camps can
// hold (campTypes in src/engine/world.ts), at their in-game sizes and in their idle clips, on a quiet backdrop in the
// zone's colours, each named. Opened as showcase.html?zone=<kind> on the dev server; scripts/showcase.py screenshots
// one per zone. Not part of the game's build.
import '@fontsource/cinzel/latin-600.css';
import '@fontsource/cinzel/latin-700.css';
import '@fontsource/alegreya-sans/latin-500.css';
import '@fontsource/alegreya-sans/latin-700.css';
import * as THREE from 'three';
import { campTypes, type WildKind } from './engine/world';
import { BIOME_LABEL } from './engine/names';
import { ENEMY_NAMES, type EnemyType } from './engine/tuning';
import { loadModels } from './ui/models';
import { enemyFigure, idleClip } from './ui/view';

/** Each zone's backdrop: sky at the top, haze at the horizon, the ground under the mobs. Muted, so the mobs stand out. */
const LOOK: Record<WildKind, { top: string; low: string; ground: string; name: string }> = {
  forest: { top: '#2d3b2c', low: '#8ea583', ground: '#55663f', name: 'Gloomwood' },
  plains: { top: '#4f6a82', low: '#c9d3b0', ground: '#7d8a4e', name: 'Wild Plains' },
  cave: { top: '#16161c', low: '#4a4652', ground: '#3b3734', name: 'The Cave' },
  swamp: { top: '#1f2a24', low: '#6e7d5e', ground: '#44482e', name: 'The Swamp' },
  crypt: { top: '#1b1c24', low: '#5c5f6c', ground: '#3e3e44', name: 'The Graveyard' },
  desert: { top: '#6c5a45', low: '#e3cfa0', ground: '#b49565', name: 'The Desert' },
  haunted: { top: '#17161f', low: '#5a5868', ground: '#35333a', name: 'Haunted Woods' },
  jungle: { top: '#1d3226', low: '#7fa07a', ground: '#3f5a2c', name: 'The Jungle' },
  snow: { top: '#46566c', low: '#b9c8d6', ground: '#dfe8ef', name: 'The Snowfields' },
  peaks: { top: '#24161a', low: '#8a5a48', ground: '#4a3530', name: 'Dragon Peaks' },
  cove: { top: '#2a5068', low: '#bcd8d6', ground: '#c7b28a', name: 'Pirate Cove' },
  canyons: { top: '#5a3428', low: '#d9a27a', ground: '#9a5c3e', name: 'Red Canyons' },
  moonwood: { top: '#151632', low: '#4e4f86', ground: '#2f3550', name: 'Moonwood' },
  plague: { top: '#4a4a2c', low: '#9c9a58', ground: '#5a5440', name: 'Plaguelands' },
};

declare global { interface Window { __ready?: boolean; __error?: string } }

const zone = (new URLSearchParams(location.search).get('zone') ?? 'forest') as WildKind;
const look = LOOK[zone];
const canvas = document.getElementById('c') as HTMLCanvasElement;
const stage = document.getElementById('stage')!;
const W = stage.clientWidth, H = stage.clientHeight;

async function main() {
  const types = campTypes(zone);
  document.getElementById('title')!.innerHTML = `${look.name}<small>${look.name.replace(/^The /, '') === BIOME_LABEL[zone] ? '' : `${BIOME_LABEL[zone]} · `}${types.length} mobs</small>`;
  await loadModels(import.meta.env.BASE_URL);
  await document.fonts.ready;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // The backdrop: a soft vertical gradient behind (CSS, so it never bands), the ground a disc fading into it.
  stage.style.background = `radial-gradient(ellipse 110% 90% at 50% 60%, ${look.low} 0%, ${mix(look.low, look.top, 0.55)} 55%, ${look.top} 100%)`;

  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xeef2ff, new THREE.Color(look.ground), 1.5));
  const key = new THREE.DirectionalLight(0xfff0d8, 2.6);
  key.position.set(-8, 14, 12); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 6; key.shadow.bias = -0.0006; key.shadow.normalBias = 0.04;
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xc8d8ff, 1.4);
  rim.position.set(6, 8, -12);
  scene.add(rim);

  // The mobs, each posed in its idle clip a little way in, turned three-quarters to the camera, standing at the origin
  // (each is drawn on its own, into its own tile).
  const figs = order(types).map(t => {
    const f = enemyFigure(t);
    const clip = idleClip(t);
    if (f.actions[clip]) { f.actions[clip].play(); f.mixer.update(0.35); }
    f.root.rotation.y = 0.5;
    f.root.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(f.body, true);
    f.root.visible = false;
    scene.add(f.root);
    return { t, f, box };
  });

  // The ground under each: a soft disc of the zone's ground colour, and the mob's shadow on it.
  const ground = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ map: radial(look.ground), transparent: true, depthWrite: false }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.002;
  const shade = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.38 }));
  shade.rotation.x = -Math.PI / 2; shade.receiveShadow = true;
  scene.add(ground, shade);

  // The grid: as many columns as give the biggest tiles (a little taller than wide), under the title, the last row centred.
  const top = H * 0.17, bottom = H * 0.03, side = W * 0.04, AW = W - side * 2, AH = H - top - bottom, n = figs.length;
  let cols = 1, best = 0;
  for (let c = 1; c <= n; c++) {
    const r = Math.ceil(n / c), size = Math.min(AW / c / 0.9, AH / r);
    if (size > best) { best = size; cols = c; }
  }
  const rows = Math.ceil(n / cols), tw = AW / cols, th = AH / rows;
  const camera = new THREE.PerspectiveCamera(24, tw / th, 0.1, 400), tilt = 0.24;
  renderer.setScissorTest(true);
  renderer.setClearColor(0x000000, 0); // (each tile clears only itself, to clear: the backdrop shows through)
  figs.forEach(({ t, f, box }, k) => {
    const row = Math.floor(k / cols), inRow = row === rows - 1 ? n - row * cols : cols;
    const x = side + (AW - inRow * tw) / 2 + (k - row * cols) * tw, y = top + row * th;
    // This tile's mob alone, its ground and shadow sized to it.
    for (const o of figs) o.f.root.visible = o.f === f;
    const size = box.getSize(new THREE.Vector3()), centre = box.getCenter(new THREE.Vector3()), foot = Math.max(size.x, size.z);
    ground.scale.setScalar(foot * 0.6 + 0.3); ground.position.set(centre.x, -0.002, centre.z);
    shade.scale.setScalar(foot * 4 + 4); shade.position.set(centre.x, 0, centre.z);
    const sc = key.shadow.camera as THREE.OrthographicCamera, rr = Math.max(size.y, foot) * 1.5 + 1;
    Object.assign(sc, { left: -rr, right: rr, top: rr, bottom: -rr, near: 0.5, far: 120 });
    key.position.set(centre.x - 5, 16, centre.z + 8); key.target.position.set(centre.x, 0, centre.z); sc.updateProjectionMatrix();
    // The camera pulled back until the mob and its ground fit, room left at the bottom for its name.
    const pts: THREE.Vector3[] = [];
    for (const xx of [box.min.x, box.max.x]) for (const yy of [Math.min(0, box.min.y), box.max.y]) for (const zz of [box.min.z, box.max.z]) pts.push(new THREE.Vector3(xx, yy, zz));
    for (let a = 0; a < 16; a++) pts.push(new THREE.Vector3(centre.x + Math.cos(a / 8 * Math.PI) * ground.scale.x * 0.85, 0, centre.z + Math.sin(a / 8 * Math.PI) * ground.scale.x * 0.85)); // (its ground, all but the faded rim)
    const aim = new THREE.Vector3(centre.x, size.y * 0.5, centre.z);
    let d = 2;
    const fits = () => {
      camera.position.set(aim.x, aim.y + Math.sin(tilt) * d, aim.z + Math.cos(tilt) * d);
      camera.lookAt(aim); camera.updateMatrixWorld(); camera.updateProjectionMatrix();
      return pts.every(p => { const v = p.clone().project(camera); return Math.abs(v.x) < 0.94 && v.y < 0.92 && v.y > -0.58; });
    };
    while (!fits() && d < 400) d *= 1.03;
    renderer.setViewport(x, H - y - th, tw, th); renderer.setScissor(x, H - y - th, tw, th);
    renderer.render(scene, camera);
    // Its name.
    const tag = document.createElement('div');
    tag.className = 'tag';
    tag.textContent = ENEMY_NAMES[t];
    tag.style.left = `${x + tw / 2}px`; tag.style.top = `${y + th * 0.84}px`;
    stage.appendChild(tag);
  });
  window.__ready = true;
}

/** The zone's types grouped by family (the first word of their names: Shadehorn Ravager beside Shadehorn Hellcaller),
 *  the families in the order the zone's tables first name them. */
function order(types: EnemyType[]) {
  const fam = (t: EnemyType) => ENEMY_NAMES[t].split(' ')[0];
  const first = new Map<string, number>();
  types.forEach((t, k) => { if (!first.has(fam(t))) first.set(fam(t), k); });
  return [...types].sort((a, b) => first.get(fam(a))! - first.get(fam(b))! || types.indexOf(a) - types.indexOf(b));
}

/** A disc's texture: the colour in the middle, fading to clear at the rim. */
function radial(colour: string) {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!, grad = g.createRadialGradient(256, 256, 0, 256, 256, 256);
  grad.addColorStop(0, colour); grad.addColorStop(0.35, colour + 'd0'); grad.addColorStop(0.8, colour + '00');
  g.fillStyle = grad; g.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Two hex colours mixed (0 all a, 1 all b). */
function mix(a: string, b: string, k: number) {
  const ca = new THREE.Color(a), cb = new THREE.Color(b);
  return `#${ca.lerp(cb, k).getHexString()}`;
}

main().catch(e => { window.__error = String(e?.stack ?? e); console.error(e); });
