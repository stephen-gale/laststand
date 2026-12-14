// The red canyons' cliffs (public/models/props/sv_cliff_*.glb): the Pirate Kit's sea cliffs (pk_cliff_*, already built
// by build-models.mjs) simplified much further, as the canyons stand dozens of them in view at once. The game draws
// them red (ALIAS in src/ui/world.ts).   node scripts/canyon-cliffs.mjs
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, prune, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const tris = d => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((n, p) => n + (p.getIndices()?.getCount() ?? 0) / 3, 0);
for (const k of [2, 3, 4]) {
  const doc = await io.read(`public/models/props/pk_cliff_${k}.glb`), before = tris(doc);
  await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0.2, error: 0.03 }), prune(), meshopt({ encoder: MeshoptEncoder }));
  await io.write(`public/models/props/sv_cliff_${k}.glb`, doc);
  console.log(`sv_cliff_${k}`, before, '->', tris(doc));
}
