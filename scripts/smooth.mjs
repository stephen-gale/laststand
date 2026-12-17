// Smooths the faceting out of low-poly models (Steve, 2026-12-17: "less low blocky"): wherever a corner is split only
// because its faces were shaded flat, the split normals are merged into one, angle-weighted from the faces round it, so
// curved surfaces (limbs, snouts, trunks, leaves, rocks) shade round. Corners whose faces meet at more than the crease
// angle keep their hard edge (a box's corner, a roof's ridge, a blade's edge), and normals that were already shared (an
// artist's smoothing) are left exactly as they were. Triangles and vertices stay as they are: it only changes normals.
// Models shipped without normals (the simplified nature trees) get them, creased the same way.
//
// Used by build-models.mjs on every model it builds; on its own it smooths GLBs already in public/models in place:
//   node scripts/smooth.mjs [files or dirs ...]   (default: public/models and public/models/props)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { unweld, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { readdirSync, statSync } from 'node:fs';
import { join, basename } from 'node:path';

/** The crease angle for a model, in degrees: organic scenery (trees, bushes, grass, cacti, rocks) rounds right off;
 * everything else keeps edges sharper than this. */
export function creaseFor(key) {
  if (/^(un_|sn_|sw_|ds_|f_tree|f_bush|f_grass|f_rock|trees_|tree_|rock_|hill|mountain|pk_palm)/.test(key)) return 70;
  return 45;
}

const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** One primitive's normals smoothed across flat-shading splits (see above). Returns how many corners changed. */
function smoothPrim(prim, cos) {
  const pos = prim.getAttribute('POSITION'), nrm = prim.getAttribute('NORMAL');
  if (!pos || !nrm || prim.getMode() !== 4) return 0;
  const n = pos.getCount(), idx = prim.getIndices();
  const P = [], N = [], acc = Array.from({ length: n }, () => [0, 0, 0]);
  for (let i = 0; i < n; i++) { P.push(pos.getElement(i, [])); N.push(norm(nrm.getElement(i, []))); }
  // Each vertex's own faces, weighted by the angle they make at it.
  const tri = idx ? idx.getCount() / 3 : n / 3, at = k => idx ? idx.getScalar(k) : k;
  for (let t = 0; t < tri; t++) {
    const v = [at(t * 3), at(t * 3 + 1), at(t * 3 + 2)], f = cross(sub(P[v[1]], P[v[0]]), sub(P[v[2]], P[v[0]]));
    if (!Math.hypot(...f)) continue;
    const fn = norm(f);
    for (let c = 0; c < 3; c++) {
      const a = norm(sub(P[v[(c + 1) % 3]], P[v[c]])), b = norm(sub(P[v[(c + 2) % 3]], P[v[c]]));
      const w = Math.acos(Math.max(-1, Math.min(1, dot(a, b))));
      const s = acc[v[c]]; s[0] += fn[0] * w; s[1] += fn[1] * w; s[2] += fn[2] * w;
    }
  }
  // Corners at the same place, clustered by their current normals within the crease angle.
  const groups = new Map();
  for (let i = 0; i < n; i++) {
    const k = P[i].map(x => Math.round(x * 1e4)).join(',');
    let g = groups.get(k); if (!g) groups.set(k, g = []); g.push(i);
  }
  let changed = 0;
  for (const g of groups.values()) {
    if (g.length < 2) continue;
    const left = [...g];
    while (left.length) {
      const seed = left.shift(), cl = [seed];
      for (let j = left.length - 1; j >= 0; j--) if (dot(N[left[j]], N[seed]) >= cos) cl.push(left.splice(j, 1)[0]);
      // (Only where the cluster was actually split: corners already sharing one normal keep the artist's.)
      if (cl.length < 2 || cl.every(i => dot(N[i], N[seed]) > 0.9999)) continue;
      const s = [0, 0, 0];
      for (const i of cl) { s[0] += acc[i][0]; s[1] += acc[i][1]; s[2] += acc[i][2]; }
      const m = norm(s);
      for (const i of cl) { nrm.setElement(i, m); changed++; }
    }
  }
  return changed;
}

/** A glTF-Transform transform: every triangle primitive's normals smoothed within `angle` degrees. Primitives without
 * normals get flat ones first (unwelded), smoothed, and welded back. Morph-target primitives are left alone. */
export function smoothNormals(angle = 45) {
  const cos = Math.cos(angle * Math.PI / 180);
  return async doc => {
    const prims = doc.getRoot().listMeshes().flatMap(m => m.listPrimitives()).filter(p => p.getMode() === 4 && !p.listTargets().length);
    const bare = prims.filter(p => !p.getAttribute('NORMAL'));
    if (bare.length) {
      await doc.transform(unweld());
      for (const p of bare) {
        // (Bytes, as the meshopt pass would quantize them: the smoothed values are written through setElement.)
        const pos = p.getAttribute('POSITION'), c = pos.getCount();
        const nrm = doc.createAccessor().setType('VEC3').setArray(new Int8Array(c * 3)).setNormalized(true).setBuffer(pos.getBuffer());
        for (let t = 0; t < c; t += 3) {
          const a = pos.getElement(t, []), b = pos.getElement(t + 1, []), d = pos.getElement(t + 2, []);
          const f = norm(cross(sub(b, a), sub(d, a)));
          for (let k = 0; k < 3; k++) nrm.setElement(t + k, f);
        }
        p.setAttribute('NORMAL', nrm);
      }
    }
    let changed = 0;
    for (const p of prims) changed += smoothPrim(p, cos);
    if (bare.length) await doc.transform(weld());
    doc.getLogger().debug(`smooth: ${changed} corners`);
  };
}

// On its own: smooth GLBs in place.
if (process.argv[1] && basename(process.argv[1]) === 'smooth.mjs') {
  await MeshoptDecoder.ready; await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
  const args = process.argv.slice(2), targets = args.length ? args : ['public/models', 'public/models/props'];
  const files = targets.flatMap(t => statSync(t).isDirectory() ? readdirSync(t).filter(f => f.endsWith('.glb')).map(f => join(t, f)) : [t]);
  for (const f of files) {
    const key = basename(f, '.glb'), before = statSync(f).size;
    const doc = await io.read(f);
    await doc.transform(smoothNormals(creaseFor(key)));
    await io.write(f, doc);
    console.log(key.padEnd(24), `${(before / 1024).toFixed(0)} → ${(statSync(f).size / 1024).toFixed(0)} KB`);
  }
}
