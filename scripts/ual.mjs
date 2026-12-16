// Quaternius's Universal Animation Library (CC0; on this repo's `models` branch as universal_animation/: point UAL at
// it) retargeted onto KayKit's rig, the one every humanoid mob and hero is built on (hips, spine, chest, head,
// upperarm.l ... toes.r). Both rigs stand in a T-pose facing +Z at rest, so each mapped bone is turned in model space
// by the turn its library bone makes from that rest, on top of the model's own rest (a hunched kobold stays hunched);
// the hips also move by the pelvis's movement, scaled by hip height. Bones the library has no match for (the hand
// slots, the IK controls, and a mob's bones of its own: a naga's tail, a dreadlord's wings, a centaur's horse legs)
// take their keys from a clip the model already has (`donor`), stretched to the new clip's length.
//
//   import { addUal } from './ual.mjs';  await addUal(doc, ualDoc, ['UAL_Death', ...]);
import * as THREE from 'three';

/** The clips we take, by our name: the library's clip, and the model's own clip whose keys the unmatched bones borrow. */
export const UAL_CLIPS = {
  UAL_Idle: { src: 'Idle_Loop', donor: ['Idle', 'Idle_Combat', '2H_Melee_Idle'] },
  UAL_Idle_Sword: { src: 'Sword_Idle', donor: ['Idle', 'Idle_Combat', '2H_Melee_Idle'] },
  UAL_Idle_Talk: { src: 'Idle_Talking_Loop', donor: ['Idle'] },
  UAL_Walk: { src: 'Walk_Loop', donor: ['Walking_A', 'Running_A'] },
  UAL_Hit_Chest: { src: 'Hit_Chest', donor: ['Hit_A'] },
  UAL_Hit_Head: { src: 'Hit_Head', donor: ['Hit_A'] },
  UAL_Death: { src: 'Death01', donor: ['Death_A', 'Death_C_Skeletons'] },
  UAL_Sword_Attack: { src: 'Sword_Attack', donor: ['1H_Melee_Attack_Chop', '1H_Melee_Attack_Slice_Diagonal', '2H_Melee_Attack_Chop', 'Dualwield_Melee_Attack_Slice', 'Dualwield_Melee_Attack_Chop', 'Dualwield_Melee_Attack_Stab', '1H_Melee_Attack_Stab'] },
  UAL_Punch_Cross: { src: 'Punch_Cross', donor: ['Unarmed_Melee_Attack_Punch_A', 'Dualwield_Melee_Attack_Slice', '1H_Melee_Attack_Chop', 'Hit_A'] },
  UAL_Punch_Jab: { src: 'Punch_Jab', donor: ['Unarmed_Melee_Attack_Punch_A', 'Dualwield_Melee_Attack_Slice', '1H_Melee_Attack_Chop', 'Hit_A'] },
  UAL_Spell: { src: 'Spell_Simple_Shoot', donor: ['Spellcast_Shoot', 'Throw', 'Hit_A'] },
  UAL_Sit: { src: 'Sitting_Idle_Loop', donor: ['Idle'] },
  UAL_Kneel: { src: 'Fixing_Kneeling', donor: ['Idle'] },
};

// KayKit bone <- library bone. (The library's second spine bone and neck fold into the ones above them: model-space
// turns carry through.)
const MAP = {
  hips: 'pelvis', spine: 'spine_02', chest: 'spine_03', head: 'Head',
  'upperarm.l': 'upperarm_l', 'lowerarm.l': 'lowerarm_l', 'wrist.l': 'hand_l',
  'upperarm.r': 'upperarm_r', 'lowerarm.r': 'lowerarm_r', 'wrist.r': 'hand_r',
  'upperleg.l': 'thigh_l', 'lowerleg.l': 'calf_l', 'foot.l': 'foot_l', 'toes.l': 'ball_l',
  'upperleg.r': 'thigh_r', 'lowerleg.r': 'calf_r', 'foot.r': 'foot_r', 'toes.r': 'ball_r',
};
const FPS = 30;
// KayKit's own bones that the library has no match for: kept at rest (the donor's keys would twist a hand mid-swing).
const KAYKIT = new Set(['root', 'hand.l', 'handslot.l', 'hand.r', 'handslot.r', 'kneeIK.l', 'control-toe-roll.l', 'control-heel-roll.l',
  'control-foot-roll.l', 'heelIK.l', 'IK-foot.l', 'IK-toe.l', 'kneeIK.r', 'control-toe-roll.r', 'control-heel-roll.r', 'control-foot-roll.r',
  'heelIK.r', 'IK-foot.r', 'IK-toe.r', 'elbowIK.l', 'handIK.l', 'elbowIK.r', 'handIK.r']);

/** Does this model stand on KayKit's rig? */
export const isKayKit = doc => doc.getRoot().listSkins().some(s => {
  const n = new Set(s.listJoints().map(j => j.getName()));
  return ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperleg.r'].every(x => n.has(x));
});

const v3 = a => new THREE.Vector3(...a), q4 = a => new THREE.Quaternion(...a);
const chain = n => { const out = []; for (let p = n; p; p = p.getParentNode()) out.unshift(p); return out; };

/** A sampler's value at time t (linear; quaternions slerped). */
function sample(s, t) {
  const inp = s.getInput(), out = s.getOutput(), n = inp.getCount(), w = out.getElementSize();
  const get = i => out.getElement(i, new Array(w).fill(0));
  if (t <= inp.getElement(0, [])[0]) return get(0);
  if (t >= inp.getElement(n - 1, [])[0]) return get(n - 1);
  let lo = 0, hi = n - 1;
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (inp.getElement(mid, [])[0] <= t) lo = mid; else hi = mid; }
  const t0 = inp.getElement(lo, [])[0], t1 = inp.getElement(hi, [])[0], k = s.getInterpolation() === 'STEP' ? 0 : (t - t0) / (t1 - t0 || 1);
  const a = get(lo), b = get(hi);
  if (w === 4) return q4(a).slerp(q4(b), k).toArray();
  return a.map((x, i) => x + (b[i] - x) * k);
}

const duration = anim => Math.max(...anim.listSamplers().map(s => s.getInput().getMax([])[0]));

/** Each node's local TRS at time t of `anim` (nodes it doesn't key keep their rest). */
function posed(anim, t) {
  const m = new Map();
  if (anim) for (const c of anim.listChannels()) {
    const n = c.getTargetNode(); if (!n) continue;
    if (!m.has(n)) m.set(n, {});
    m.get(n)[c.getTargetPath()] = sample(c.getSampler(), t);
  }
  return m;
}
function worldOf(n, pose, cache) {
  if (cache.has(n)) return cache.get(n);
  const p = pose.get(n) ?? {};
  const local = new THREE.Matrix4().compose(v3(p.translation ?? n.getTranslation()), q4(p.rotation ?? n.getRotation()), v3(p.scale ?? n.getScale()));
  const parent = n.getParentNode(), w = parent ? worldOf(parent, pose, cache).clone().multiply(local) : local;
  cache.set(n, w);
  return w;
}
const rotOf = m => { const q = new THREE.Quaternion(); m.decompose(new THREE.Vector3(), q, new THREE.Vector3()); return q; };

/** Add the named library clips to a KayKit-rigged model's document (replacing any of ours already there). */
export function addUal(doc, ual, names) {
  const root = doc.getRoot(), uroot = ual.getRoot();
  const joints = [...new Set(root.listSkins().flatMap(s => s.listJoints()))];
  const byName = new Map(joints.map(j => [j.getName(), j]));
  const ubyName = new Map(uroot.listNodes().map(n => [n.getName(), n]));
  // Bones from the root down, so a parent's turn is known before its child's.
  const order = [...joints].sort((a, b) => chain(a).length - chain(b).length);
  const restCache = new Map(), urestCache = new Map(), none = new Map();
  const restW = new Map(joints.map(j => [j, rotOf(worldOf(j, none, restCache))]));
  const hips = byName.get('hips'), pelvis = ubyName.get('pelvis');
  const hipsRestPos = new THREE.Vector3().setFromMatrixPosition(worldOf(hips, none, restCache));
  const pelvisRestPos = new THREE.Vector3().setFromMatrixPosition(worldOf(pelvis, none, urestCache));
  const urestW = new Map([...Object.values(MAP)].map(n => [n, rotOf(worldOf(ubyName.get(n), none, urestCache))]));
  // Hip heights above each rig's feet set the scale of the hips' movement.
  const footY = (w, n) => new THREE.Vector3().setFromMatrixPosition(w(n)).y;
  const scale = (hipsRestPos.y - footY(n => worldOf(n, none, restCache), byName.get('foot.l')))
    / (pelvisRestPos.y - footY(n => worldOf(n, none, urestCache), ubyName.get('foot_l')));
  const buffer = root.listBuffers()[0];
  const added = [];
  for (const name of names) {
    const spec = UAL_CLIPS[name];
    const src = uroot.listAnimations().find(a => a.getName() === spec.src);
    if (!src) throw new Error(`UAL: no clip ${spec.src}`);
    for (const a of root.listAnimations()) if (a.getName() === name) { a.listChannels().forEach(c => c.dispose()); a.listSamplers().forEach(s => s.dispose()); a.dispose(); }
    const donor = spec.donor.map(d => root.listAnimations().find(a => a.getName().replace(/^.*\|/, '') === d)).find(Boolean);
    const len = duration(src), frames = Math.max(2, Math.round(len * FPS) + 1);
    const times = Array.from({ length: frames }, (_, i) => Math.min(len, i / FPS));
    const rot = new Map(joints.map(j => [j, []])), hipsPos = [];
    const dlen = donor ? duration(donor) : 0;
    for (const t of times) {
      const up = posed(src, t), uc = new Map();
      const dp = donor ? posed(donor, (t / len) * dlen) : none;
      const worldQ = new Map();
      for (const j of order) {
        const parent = j.getParentNode(), parentQ = parent && worldQ.has(parent) ? worldQ.get(parent) : parent ? rotOf(worldOf(parent, none, restCache)) : new THREE.Quaternion();
        let local;
        const un = MAP[j.getName()];
        if (un) {
          const delta = rotOf(worldOf(ubyName.get(un), up, uc)).multiply(urestW.get(un).clone().invert());
          const want = delta.multiply(restW.get(j));
          local = parentQ.clone().invert().multiply(want);
        } else {
          local = q4((KAYKIT.has(j.getName()) ? null : dp.get(j)?.rotation) ?? j.getRotation()); // (a bone of the model's own: the donor's keys, or its rest)
        }
        worldQ.set(j, parentQ.clone().multiply(local));
        rot.get(j).push(local.normalize());
      }
      // The hips' place: their rest plus the pelvis's movement (model space, scaled), put in their parent's space.
      const pelvisNow = new THREE.Vector3().setFromMatrixPosition(worldOf(pelvis, up, uc));
      const want = hipsRestPos.clone().add(pelvisNow.sub(pelvisRestPos).multiplyScalar(scale));
      const parentW = worldOf(hips.getParentNode(), none, restCache);
      hipsPos.push(want.applyMatrix4(parentW.clone().invert()).toArray());
    }
    const anim = doc.createAnimation(name);
    const input = doc.createAccessor().setType('SCALAR').setArray(new Float32Array(times)).setBuffer(buffer);
    const channel = (node, path, values, type) => {
      const out = doc.createAccessor().setType(type).setArray(new Float32Array(values.flat())).setBuffer(buffer);
      const s = doc.createAnimationSampler().setInput(input).setOutput(out).setInterpolation('LINEAR');
      anim.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(path).setSampler(s));
    };
    for (const j of joints) {
      const own = !MAP[j.getName()];
      if (KAYKIT.has(j.getName())) continue;
      const keyed = donor?.listChannels().some(c => c.getTargetNode() === j && c.getTargetPath() === 'rotation');
      if (own && !keyed) continue; // (left at rest: nothing to say)
      channel(j, 'rotation', rot.get(j).map(q => q.toArray()), 'VEC4');
    }
    channel(hips, 'translation', hipsPos, 'VEC3');
    // The model's own bones that the donor moves (a tail's sway, a horse's legs): their translations too.
    if (donor) for (const c of donor.listChannels()) {
      const j = c.getTargetNode();
      if (!j || MAP[j.getName()] || KAYKIT.has(j.getName()) || c.getTargetPath() !== 'translation' || !joints.includes(j)) continue;
      channel(j, 'translation', times.map(t => sample(c.getSampler(), (t / len) * dlen)), 'VEC3');
    }
    added.push(name);
  }
  return added;
}

/** Bodies on KayKit's rig that the library's human movements don't suit: horse, fawn and serpent bodies, things that
 *  float on a tail or a gown, a machine. */
const NOT_HUMAN = /^(centaur|centaurcaster|centaurbrute|dryad|dryadthorn|naga|nagacaster|banshee|apparition|voidwalker|shredder|gorilla|silverback)$/;
/** Too bulky for the sword cut's twist and spin. */
const BULKY = /^(abomination|ogre|harvestgolem|harvestwatcher)$/;
/** Which of the library's clips a model gets, by what it already does: everyone a second idle, death and two hit
 *  reactions; a fighter with a one-handed or paired weapon the sword cut, a brawler the punches; townsfolk the idle and a
 *  talk. (Its spell is a held pose with a small kick, weaker than KayKit's cast: left out.) */
export function ualFor(key, clips) {
  if (NOT_HUMAN.test(key)) return [];
  if (/^folk_/.test(key)) return ['UAL_Idle', 'UAL_Idle_Talk'];
  if (!clips.includes('Hit_A')) return [];
  const out = ['UAL_Idle', 'UAL_Hit_Chest', 'UAL_Hit_Head', 'UAL_Death'];
  if (!BULKY.test(key) && clips.some(c => /^(1H_Melee|Dualwield_Melee)/.test(c))) out.push('UAL_Sword_Attack');
  if (clips.includes('Unarmed_Melee_Attack_Punch_A')) out.push('UAL_Punch_Cross', 'UAL_Punch_Jab');
  return out;
}
