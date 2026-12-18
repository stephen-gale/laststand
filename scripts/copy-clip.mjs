// Copies a clip from one KayKit-rig model's GLB into others on the same rig, in place (bones matched by name), for
// clips a model wasn't built with: the Hearthstone's cast (Spellcast_Long) from the Mage into the Warrior and the
// Rogue, each race's from its own Mage (scripts/build-models.mjs now takes it for them too, on their next build).
//   node scripts/copy-clip.mjs <clip> <from.glb> <to.glb> [to.glb ...]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, resample } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

const [clip, from, ...tos] = process.argv.slice(2);
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const src = await io.read(from);
const anim = src.getRoot().listAnimations().find(a => a.getName() === clip);
if (!anim) throw new Error(`${from}: no clip ${clip}`);
for (const to of tos) {
  const doc = await io.read(to), root = doc.getRoot();
  for (const a of root.listAnimations()) if (a.getName() === clip) { a.listChannels().forEach(c => c.dispose()); a.listSamplers().forEach(s => s.dispose()); a.dispose(); }
  const byName = new Map(root.listNodes().map(n => [n.getName(), n])), buffer = root.listBuffers()[0];
  const out = doc.createAnimation(clip);
  let n = 0;
  for (const ch of anim.listChannels()) {
    const node = byName.get(ch.getTargetNode()?.getName() ?? ''), s = ch.getSampler();
    if (!node || !s) continue;
    const acc = a => doc.createAccessor().setType(a.getType()).setArray(a.getArray().slice()).setNormalized(a.getNormalized()).setBuffer(buffer); // (normalized: quantized keys)
    const smp = doc.createAnimationSampler().setInput(acc(s.getInput())).setOutput(acc(s.getOutput())).setInterpolation(s.getInterpolation());
    out.addSampler(smp).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(ch.getTargetPath()).setSampler(smp));
    n++;
  }
  await doc.transform(resample(), meshopt({ encoder: MeshoptEncoder })); // (as build-models.mjs leaves them)
  await io.write(to, doc);
  console.log(`${to}: ${clip} (${n} channels)`);
}
