// Adds the Universal Animation Library's clips (scripts/ual.mjs) to models already built into public/models, without
// rebuilding them from their sources (build-models.mjs adds the same ones as it builds):
//   UAL=<universal_animation dir> node scripts/add-ual.mjs [<key>[:<clip>,<clip>...] ...]
// With no keys, every model on KayKit's rig, each the clips ualFor gives it; with a key alone, that model's.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, prune, resample } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { statSync } from 'node:fs';
import { readdirSync } from 'node:fs';
import { addUal, isKayKit, ualFor } from './ual.mjs';

await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const ual = await io.read(`${process.env.UAL ?? 'universal_animation'}/Unreal-Godot/UAL1_Standard.glb`);
const args = process.argv.slice(2);
const all = !args.length;
for (const arg of all ? readdirSync('public/models').filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4)) : args) {
  const [key, list] = arg.split(':');
  const file = `public/models/${key}.glb`, doc = await io.read(file);
  if (!isKayKit(doc)) { if (all) continue; throw new Error(`${key}: not on KayKit's rig`); }
  const own = doc.getRoot().listAnimations().map(a => a.getName()).filter(n => !n.startsWith('UAL_'));
  const clips = list ? list.split(',') : ualFor(key, own);
  if (!clips.length) continue;
  const before = statSync(file).size;
  addUal(doc, ual, clips);
  await doc.transform(resample(), prune());
  await doc.transform(meshopt({ encoder: MeshoptEncoder }));
  await io.write(file, doc);
  console.log(key.padEnd(16), `${(before / 1024).toFixed(0)} -> ${(statSync(file).size / 1024).toFixed(0)} KB`, clips.join(' '));
}
