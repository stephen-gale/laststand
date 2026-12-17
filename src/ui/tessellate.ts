// Rounder outlines for the models seen up close (Steve, 2026-12-17: "less low blocky"): every triangle split in four,
// each edge's new middle point pushed out onto the curve its corners' normals describe (Phong tessellation). Corners stay
// where they are, so nothing swims, and a straight edge between two flat faces (a box's corner, a blade's edge) stays
// straight: only what was meant to be curved (a shoulder, a cheek, a pauldron's rim) rounds out. Skinned meshes keep
// working: a new point is weighted to the bones of both its corners.
//
// The push is worked out per edge from every face that shares it, at each end from all their corners' normals there, so
// two faces either side of a hard edge (or a UV seam) move the edge's middle to the same place and nothing cracks open.
import * as THREE from 'three';

/** How far towards the curve a new point goes (0 flat, 1 all the way: 0.75 is the usual, a touch short of puffy). */
const ALPHA = 0.75;

const key = (x: number, y: number, z: number) => `${Math.round(x * 1e4)},${Math.round(y * 1e4)},${Math.round(z * 1e4)}`;

/** A copy of `geo` with every triangle split in four and the new points rounded out (see above). Geometry with morph
 *  targets, or not made of triangles, comes back as it was. */
export function tessellate(geo: THREE.BufferGeometry): THREE.BufferGeometry {
  const pos = geo.getAttribute('position'), nrm = geo.getAttribute('normal');
  if (!pos || !nrm || Object.keys(geo.morphAttributes).length) return geo;
  const n = pos.count, idx = geo.index;
  const tris = idx ? idx.count / 3 : n / 3, at = (k: number) => (idx ? idx.getX(k) : k);
  // Corners at one place share a place number.
  const place = new Int32Array(n), places = new Map<string, number>();
  for (let i = 0; i < n; i++) {
    const k = key(pos.getX(i), pos.getY(i), pos.getZ(i));
    let p = places.get(k);
    if (p === undefined) places.set(k, p = places.size);
    place[i] = p;
  }
  // Each edge (by its two places) gathers, at each end, the normals of every corner of every face along it.
  const edgeN = new Map<string, number[]>(), ek = (a: number, b: number) => (a < b ? `${a}|${b}` : `${b}|${a}`);
  for (let t = 0; t < tris; t++) for (let e = 0; e < 3; e++) {
    const i = at(t * 3 + e), j = at(t * 3 + (e + 1) % 3), pi = place[i], pj = place[j];
    if (pi === pj) continue;
    const k = ek(pi, pj);
    let s = edgeN.get(k);
    if (!s) edgeN.set(k, s = [0, 0, 0, 0, 0, 0]); // (the lower place's normals, then the higher's)
    const [lo, hi] = pi < pj ? [i, j] : [j, i];
    s[0] += nrm.getX(lo); s[1] += nrm.getY(lo); s[2] += nrm.getZ(lo);
    s[3] += nrm.getX(hi); s[4] += nrm.getY(hi); s[5] += nrm.getZ(hi);
  }
  // The new points, one per edge of the indexed mesh (by its two vertices: faces that share vertices share the point).
  const attrs = Object.entries(geo.attributes) as [string, THREE.BufferAttribute][];
  const extra: Record<string, number[]> = Object.fromEntries(attrs.map(([name]) => [name, []]));
  const mids = new Map<string, number>();
  const a = new THREE.Vector3(), b = new THREE.Vector3(), m = new THREE.Vector3(), na = new THREE.Vector3(), nb = new THREE.Vector3();
  const pa = new THREE.Vector3(), pb = new THREE.Vector3();
  const mid = (i: number, j: number): number => {
    const k = i < j ? `${i}|${j}` : `${j}|${i}`;
    let v = mids.get(k);
    if (v !== undefined) return v;
    v = n + mids.size; mids.set(k, v);
    a.fromBufferAttribute(pos, i); b.fromBufferAttribute(pos, j); m.addVectors(a, b).multiplyScalar(0.5);
    const s = edgeN.get(ek(place[i], place[j]));
    if (s) {
      const [ni, nj] = place[i] < place[j] ? [0, 3] : [3, 0];
      na.set(s[ni], s[ni + 1], s[ni + 2]).normalize(); nb.set(s[nj], s[nj + 1], s[nj + 2]).normalize();
      const da = pa.copy(m).sub(a).dot(na), db = pb.copy(m).sub(b).dot(nb);
      pa.copy(m).addScaledVector(na, -da); pb.copy(m).addScaledVector(nb, -db); // (the middle laid onto each end's tangent plane)
      m.lerp(pa.add(pb).multiplyScalar(0.5), ALPHA);
    }
    for (const [name, attr] of attrs) {
      const out = extra[name], size = attr.itemSize;
      if (name === 'position') { out.push(m.x, m.y, m.z); continue; }
      if (name === 'skinIndex') continue; // (with the weights, below)
      if (name === 'skinWeight') {
        const si = geo.getAttribute('skinIndex'), w = new Map<number, number>();
        for (const x of [i, j]) for (let c = 0; c < 4; c++) {
          const bone = si.getComponent(x, c), wt = attr.getComponent(x, c) * 0.5;
          if (wt > 0) w.set(bone, (w.get(bone) ?? 0) + wt);
        }
        const top = [...w].sort((p, q) => q[1] - p[1]).slice(0, 4), sum = top.reduce((s, [, x]) => s + x, 0) || 1;
        while (top.length < 4) top.push([0, 0]);
        extra.skinIndex.push(...top.map(([bone]) => bone)); out.push(...top.map(([, x]) => x / sum));
        continue;
      }
      const v: number[] = [];
      for (let c = 0; c < size; c++) v.push((attr.getComponent(i, c) + attr.getComponent(j, c)) * 0.5);
      if (name === 'normal') { const l = Math.hypot(v[0], v[1], v[2]) || 1; v[0] /= l; v[1] /= l; v[2] /= l; }
      out.push(...v);
    }
    return v;
  };
  const index: number[] = [];
  for (let t = 0; t < tris; t++) {
    const i = at(t * 3), j = at(t * 3 + 1), k = at(t * 3 + 2);
    const ij = mid(i, j), jk = mid(j, k), ki = mid(k, i);
    index.push(i, ij, ki, ij, j, jk, ki, jk, k, ij, jk, ki);
  }
  const total = n + mids.size, out = new THREE.BufferGeometry();
  for (const [name, attr] of attrs) {
    const size = attr.itemSize, arr = name === 'skinIndex' ? new Uint16Array(total * size) : new Float32Array(total * size);
    for (let i = 0; i < n; i++) for (let c = 0; c < size; c++) arr[i * size + c] = attr.getComponent(i, c);
    arr.set(extra[name], n * size);
    out.setAttribute(name, new THREE.BufferAttribute(arr, size));
  }
  out.setIndex(total > 65535 ? new THREE.Uint32BufferAttribute(index, 1) : new THREE.Uint16BufferAttribute(index, 1));
  for (const g of geo.groups) out.addGroup(g.start * 4, g.count * 4, g.materialIndex);
  out.boundingBox = geo.boundingBox?.clone() ?? null; out.boundingSphere = geo.boundingSphere?.clone() ?? null;
  out.userData = { ...geo.userData };
  return out;
}

const done = new WeakMap<THREE.BufferGeometry, THREE.BufferGeometry>();

/** Every mesh under `scene` given its geometry tessellated, worked out once per geometry and shared from then on (so a
 *  loaded model's scene, done in place, passes it on to every copy made of it after). */
export function tessellateScene(scene: THREE.Object3D) {
  scene.traverse(o => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    let g = done.get(m.geometry);
    if (!g) { g = tessellate(m.geometry); done.set(m.geometry, g); done.set(g, g); }
    m.geometry = g;
  });
}
