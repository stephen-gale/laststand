// A model's clips as a contact sheet: a row of evenly spaced frames per clip, side-on, for checking animation (the
// retargeted Universal Animation Library clips above all: scripts/ual.mjs). Opened as clips.html?key=<model>&clips=<a,b>
// &frames=<n>[&turn=<radians>] on the dev server; scripts/clips.py screenshots it. Not part of the game's build.
import * as THREE from 'three';
import { loadModels, makeFigure, type ModelKey } from './ui/models';

declare global { interface Window { __ready?: boolean; __error?: string } }
const q = new URLSearchParams(location.search);
const key = (q.get('key') ?? 'knight') as ModelKey;
const frames = Number(q.get('frames') ?? 6), turn = Number(q.get('turn') ?? 0.9);

async function main() {
  await loadModels(import.meta.env.BASE_URL, undefined, [key]);
  const f = makeFigure(key);
  // (show=<a,b>: of what hangs on the hand slots, only these: the knight carries every weapon he can wield, hidden by gear in the game)
  const show = q.get('show')?.split(',');
  if (show) f.body.traverse(o => { if (/handslot/.test(o.parent?.name ?? '')) o.visible = show.includes(o.name); });
  const clips = (q.get('clips') || Object.keys(f.actions).join(',')).split(',').filter(c => f.actions[c]);
  const cell = 150, W = cell * frames, H = cell * clips.length;
  const canvas = document.getElementById('c') as HTMLCanvasElement;
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(devicePixelRatio); r.setSize(W, H); r.outputColorSpace = THREE.SRGBColorSpace;
  r.setClearColor(0x3a3f48); r.setScissorTest(true);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x445544, 2.2));
  const sun = new THREE.DirectionalLight(0xffffff, 2); sun.position.set(-3, 6, 5); scene.add(sun);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(1.4, 32), new THREE.MeshLambertMaterial({ color: 0x59604f }));
  floor.rotation.x = -Math.PI / 2; scene.add(floor, f.root);
  f.root.rotation.y = turn;
  const box = new THREE.Box3().setFromObject(f.body, true), tall = box.getSize(new THREE.Vector3()).y;
  const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  cam.position.set(0, tall * 0.62, tall * 2.6); cam.lookAt(0, tall * 0.42, 0);
  clips.forEach((name, row) => {
    const a = f.actions[name], len = a.getClip().duration;
    f.mixer.stopAllAction(); a.reset().play();
    for (let k = 0; k < frames; k++) {
      a.time = (len - 0.001) * k / (frames - 1); f.mixer.update(0);
      const x = k * cell, y = H - (row + 1) * cell;
      r.setViewport(x, y, cell, cell); r.setScissor(x, y, cell, cell); r.render(scene, cam);
    }
    const l = document.createElement('div'); l.className = 'l'; l.style.top = `${row * cell + 4}px`; l.textContent = `${name} (${len.toFixed(2)} s)`;
    document.body.appendChild(l);
  });
  window.__ready = true;
}
main().catch(e => { window.__error = String(e?.stack ?? e); console.error(e); });
