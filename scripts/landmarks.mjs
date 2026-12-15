// Ships the landmarks' scenery and the Wizard's Sanctum (built by scripts/blender/lm_*.py and sanctum.py into a folder) to public/models/props/, compressed as
// the rest of the scenery is (meshopt):
//   for f in scripts/blender/lm_*.py; do python "$f" /tmp/lm; done && node scripts/landmarks.mjs /tmp/lm
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, weld } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { readdirSync, statSync } from 'node:fs';

const dir = process.argv[2];
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
for (const f of readdirSync(dir).filter(f => /^(lm_|t_sanctum)/.test(f) && f.endsWith('.glb')).sort()) {
  const doc = await io.read(`${dir}/${f}`);
  await doc.transform(prune(), dedup(), weld(), meshopt({ encoder: MeshoptEncoder }));
  const out = `public/models/props/${f}`;
  await io.write(out, doc);
  console.log(f.padEnd(26), `${(statSync(out).size / 1024).toFixed(0)} KB`);
}
