# The infernal, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig, the
# boulders, the bake and the export), so it plays the Adventurers' own clips.
#
# Classic's infernals (Desolace's Lesser Infernals, Felwood's Infernal Sentries and Immolatus, the warlock's summoned
# Infernal): a demon of stone fallen from the sky as a meteor, a body of separate rounded boulders held together by fel
# fire. Huge round boulders for shoulders standing higher than the head; a small skull of a head sunk in a notch at the
# top of the chest, green fire for a crown and glowing eyes; a barrel chest split by a Y of fel light; long arms
# ending in boulder fists that glow where they would strike; short legs of two stones each. Every stone glows
# yellow-green where it faces the joint, so the fire between the stones holds the body together. Grey stone with a
# faint green cast, thin amber cracks. (Reference brief: mobs/infernal/reference-brief.md on the models branch.)
#
# Original: our own stones, layout, crack and paint; no Blizzard mesh or texture.
#
#   python scripts/blender/infernal.py <KayKit Adventurers dir> <out dir>
# writes <out>/infernal.glb, infernal.blend, infernal_texture.png and the spare coats infernal-variant-a/-b textures.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, ROCK, EYE, CORE, FLAME, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT = args[0], args[1]
FEL = 13   # (part id: the glowing face of a stone)

rig = K.load(KK, OUT, 'Infernal_Rig')

# ---- The hunch: spine and chest forward, head tipped back up, made the rest pose (every clip plays hunched).
def bend(name, deg):
    rig.pose.bones[name].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(deg))
rig.data.pose_position = 'POSE'
rig.pose.bones['spine'].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(10)); bpy.context.view_layer.update()
SGN = 1 if (rig.matrix_world @ rig.pose.bones['spine'].tail).y < 0 else -1
bend('spine', 10 * SGN); bend('chest', 12 * SGN); bend('head', -22 * SGN)
# Longer legs than the Barbarian's (an infernal stands on two stones a leg): each leg chain scaled up from the hip,
# the hips raised until the feet are back on the ground.
for side in ('l', 'r'): rig.pose.bones[f'upperleg.{side}'].scale = (1.45, 1.45, 1.45)
bpy.context.view_layer.update()
lift = 0.026 - (rig.matrix_world @ rig.pose.bones['foot.l'].tail).z
rig.pose.bones['hips'].location = (0, lift, 0)   # (the hips bone points up: its local Y is world Z)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()


def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local


for n in ('hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperleg.l', 'lowerleg.l', 'foot.l'):
    print('BONE', n, tuple(round(x, 3) for x in bh(n)), tuple(round(x, 3) for x in bt(n)))

HP, SP, CH, CT, HD, HT = bh('hips'), bh('spine'), bh('chest'), bt('chest'), bh('head'), bt('head')
DOWN, UP = V((0, 0, -1)), V((0, 0, 1))

rocks = []


def rock(name, c, r, bone, seed, fel=(), felk=0.5, chip=0.4, lump=0.16, rot=None, subdiv=1, ratio=0.5):
    """A boulder riding one bone; its faces that look along any of `fel` (world directions) glow, brightest at the
    middle of the cap."""
    o = K.boulder(name, c, r, bone, rot=rot, lump=lump, seed=seed, chip=chip, subdiv=subdiv, ratio=ratio)
    pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    rmax = max(r)
    for v in o.data.vertices:
        d = v.co - c
        best = max((d.normalized().dot(f.normalized()) for f in fel), default=-1)
        # (only the part of the stone that stands out toward the joint: a cap, not a stripe round a long stone)
        if best > felk:
            pa[v.index].value = FEL; ga[v.index].value = min(1.0, (best - felk) / (1 - felk))
        else:
            pa[v.index].value = ROCK; ga[v.index].value = max(0.0, (best - felk + 0.35) / 0.35) if best > felk - 0.35 else 0.0
    rocks.append(o)
    return o


# ---- The trunk ---------------------------------------------------------------------------------------------------
chest_c = CH.lerp(CT, 0.3) + V((0, -0.02, -0.02))
rock('chest', chest_c, (0.4, 0.31, 0.3), 'chest', 1, fel=[DOWN], felk=0.72, chip=0.38)
rock('belly', SP.lerp(CH, 0.45) + V((0, -0.02, -0.02)), (0.28, 0.22, 0.16), 'spine', 2, fel=[DOWN, UP], felk=0.78)
rock('pelvis', HP + V((0, 0.0, -0.02)), (0.3, 0.22, 0.17), 'hips', 3, fel=[V((1, 0, -0.6)), V((-1, 0, -0.6)), UP], felk=0.72)
# The head: a small skull sunk in the notch at the top of the chest, under the shoulders.
head_c = HD + V((0, -0.17, 0.13))
rock('head', head_c, (0.14, 0.13, 0.15), 'head', 4, chip=0.25, lump=0.08, fel=[UP], felk=0.8)
rock('brow', head_c + V((0, -0.07, 0.07)), (0.15, 0.07, 0.05), 'head', 5, chip=0.35, lump=0.1)
rock('jaw', head_c + V((0, -0.06, -0.1)), (0.1, 0.08, 0.05), 'head', 6, chip=0.4, lump=0.1, fel=[DOWN], felk=0.7)

for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    ax = (le - la).normalized()
    # The shoulder: the biggest stone, set high and out so its top stands above the head.
    rock(f'shoulder.{side}', ua + V((0.06 * s, 0.03, 0.2)), (0.31, 0.29, 0.27), f'upperarm.{side}', 10 + (s > 0),
         fel=[V((-0.3 * s, 0, -1))], felk=0.75, chip=0.38)
    rock(f'upper.{side}', ua.lerp(ue, 0.62), (0.15, 0.14, 0.14), f'upperarm.{side}', 12 + (s > 0),
         fel=[ax, -ax], felk=0.7)
    # The forearm: long and heavy; glowing at the elbow and the wrist.
    rock(f'forearm.{side}', la.lerp(le, 0.5), (0.26, 0.2, 0.2), f'lowerarm.{side}', 14 + (s > 0),
         fel=[ax, -ax], felk=0.8, chip=0.35)
    # The fist: a great boulder, its striking end ablaze.
    rock(f'fist.{side}', he.lerp(ha, 0.2) + ax * 0.06, (0.22, 0.21, 0.21), f'hand.{side}', 16 + (s > 0),
         fel=[ax], felk=0.55, chip=0.3)
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    fa, fe = bh(f'foot.{side}'), bt(f'foot.{side}')
    lax = (ule - ula).normalized()
    rock(f'thigh.{side}', ula.lerp(ule, 0.5) + V((0.02 * s, 0, 0)), (0.18, 0.18, 0.2), f'upperleg.{side}', 20 + (s > 0),
         fel=[lax, -lax], felk=0.78)
    # The shin: the leg's big stone, glowing where it meets the ground.
    rock(f'shin.{side}', lla.lerp(lle, 0.45) + V((0.02 * s, -0.01, 0)), (0.22, 0.22, 0.25), f'lowerleg.{side}', 22 + (s > 0),
         fel=[DOWN, UP], felk=0.7, chip=0.38)
    rock(f'foot.{side}', V((fa.x, fa.y - 0.06, 0.08)), (0.17, 0.22, 0.09), f'foot.{side}', 24 + (s > 0),
         fel=[UP], felk=0.75, chip=0.4)

tree = K.surface(rocks)
bits = Part('infernal_fire')
# Fel fire between the stones: a glowing knot at every joint, half hidden by the stones round it.
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    K.ellipsoid(bits, la, (0.1, 0.1, 0.1), CORE, f'lowerarm.{side}', seg=10, rings=6, g=1.0)
    K.ellipsoid(bits, le, (0.11, 0.11, 0.11), CORE, f'hand.{side}', seg=10, rings=6, g=1.0)
    K.ellipsoid(bits, bh(f'upperarm.{side}'), (0.11, 0.11, 0.11), CORE, f'upperarm.{side}', seg=10, rings=6, g=1.0)
    K.ellipsoid(bits, bh(f'lowerleg.{side}'), (0.1, 0.1, 0.1), CORE, f'lowerleg.{side}', seg=10, rings=6, g=1.0)
    K.ellipsoid(bits, bh(f'upperleg.{side}'), (0.1, 0.1, 0.1), CORE, f'upperleg.{side}', seg=10, rings=6, g=1.0)
K.ellipsoid(bits, SP.lerp(CH, 0.9), (0.2, 0.15, 0.08), CORE, 'spine', seg=12, rings=6, g=1.0)
K.ellipsoid(bits, HD + V((0, -0.03, 0)), (0.12, 0.1, 0.08), CORE, 'head', seg=10, rings=6, g=1.0)

# The Y of fel light down the chest: beads of fire sunk in a crack in the stone.
def crack(points, w):
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        n = max(2, int((b - a).length / 0.035))
        for k in range(n):
            p = a.lerp(b, k / n)
            loc, nrm = K.hit(tree, V((p.x, -2, p.z)), V((0, 1, 0)))
            if loc is None: continue
            ww = w * (1 - 0.35 * (i + k / n) / (len(points) - 1))
            q = nrm.to_track_quat('Z', 'Y')
            K.ellipsoid(bits, loc - nrm * 0.006, (ww, ww * 0.9, 0.02), FEL, 'chest', rot=q, seg=8, rings=4, g=0.55, lump=0.25, seed=i * 7 + k)
cz = chest_c.z
crack([V((0, 0, cz - 0.24)), V((0, 0, cz - 0.04)), V((0.03, 0, cz + 0.08)), V((0.2, 0, cz + 0.2))], 0.065)
crack([V((0.03, 0, cz + 0.08)), V((-0.08, 0, cz + 0.16)), V((-0.21, 0, cz + 0.2))], 0.05)

# Eyes: two glowing slits under the brow; a grin of fire between skull and jaw.
for s in (1, -1):
    loc, n = K.hit(tree, V((0.055 * s, -2, head_c.z + 0.025)), V((0, 1, 0)))
    K.ellipsoid(bits, loc + n * 0.004, (0.04, 0.016, 0.02), EYE, 'head', rot=n.to_track_quat('Z', 'Y') @ Quaternion(V((0, 0, 1)), 0.4 * s), seg=10, rings=6, g=1.0)
loc, n = K.hit(tree, V((0, -2, head_c.z - 0.07)), V((0, 1, 0)))
K.ellipsoid(bits, loc + n * 0.002, (0.085, 0.02, 0.02), EYE, 'head', rot=n.to_track_quat('Z', 'Y'), seg=10, rings=6, g=1.0)

# A crown of fel fire off the skull, leaning back.
def lick(t): return math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.8 * (1 - t) ** 0.35
top = head_c + V((0, 0.02, 0.1))
K.tongue(bits, top, V((0, 0.3, 1)), 0.55, 0.13, FLAME, 'head', bend=V((0, 1, 0.2)), bendk=0.8, sides=10, rings=9, flat=0.65, profile=lick, twist=1.2)
for f in (1, -1):
    K.tongue(bits, top + V((0.06 * f, 0.03, -0.02)), V((0.45 * f, 0.35, 1)), 0.36, 0.08, FLAME, 'head', bend=V((-f, 1, 0.3)), bendk=0.9, sides=8, rings=7, flat=0.6, profile=lick)
# Little flames licking up off the shoulders' inner edges, where the fire shows between shoulder and head.
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    root = bh(f'upperarm.{side}') + V((-0.14 * s, -0.02, 0.06))
    K.tongue(bits, root, V((-0.25 * s, 0.1, 1)), 0.2, 0.05, FLAME, 'chest', bend=V((0, 1, 0)), bendk=0.6, sides=8, rings=7, flat=0.6, profile=lick)
bits = bits.build()

parts = rocks + [bits]
print('TRIS', sum(K.tris(o) for o in parts))

# ---- Paint -------------------------------------------------------------------------------------------------------
COATS = {
    # The common coat (Lesser Infernal, Infernal Servant, Kroshius): grey stone with a faint green cast.
    'grey': dict(rock=rgb(104, 112, 104), light=rgb(170, 178, 160), dark=rgb(42, 46, 44), vein=rgb(236, 150, 40)),
    # Felwood's Infernal Sentry: cooler blue-grey stone.
    'slate': dict(rock=rgb(92, 108, 120), light=rgb(160, 182, 196), dark=rgb(34, 40, 50), vein=rgb(230, 160, 60)),
    # The Infernal Warbringer: purple-black stone.
    'violet': dict(rock=rgb(86, 76, 108), light=rgb(150, 134, 182), dark=rgb(34, 28, 46), vein=rgb(240, 140, 50)),
}
FEL_DEEP, FEL_MID, FEL_HOT = rgb(40, 120, 18), rgb(150, 236, 40), rgb(240, 255, 150)


def paint(Pt, C):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    n1 = fbm(pos, 3.0, 4, 3)[..., None]; n2 = fbm(pos, 9.0, 3, 4)[..., None]
    rock = mix(C['rock'], C['light'], np.clip(nrm[..., 2:3], 0, 1) * 0.6 + (n2 - 0.5) * 0.45)
    rock = mix(rock, C['dark'], np.clip(-nrm[..., 2:3], 0, 1) * 0.45)
    patch = fbm(pos, 6.0, 2, 8)[..., None]
    rock = mix(rock, C['dark'], ss(0.55, 0.75, patch) * 0.3); rock = mix(rock, C['light'], ss(0.35, 0.2, patch) * 0.2)
    rock = rock * (0.42 + 0.58 * ao)
    # Thin cracks: dark grooves with an amber core.
    rv = 1 - np.abs(fbm(pos, 3.5, 3, 5) * 2 - 1)[..., None]
    rock = mix(rock, C['dark'] * 0.6, ss(0.94, 0.97, rv) * 0.85)
    rock = mix(rock, C['vein'], ss(0.978, 0.992, rv))
    # The stone takes the fire's green toward its glowing cap.
    rock = mix(rock, mix(rock, FEL_MID, 0.55) * 1.15, ss(0.0, 1.0, g) ** 1.5)
    fel = mix(FEL_DEEP, FEL_MID, ss(0.0, 0.45, g)); fel = mix(fel, FEL_HOT, ss(0.55, 1.0, g))
    fel = mix(fel, FEL_HOT, ss(0.6, 0.8, n2) * 0.25)
    flame = mix(FEL_HOT, FEL_MID, ss(0.0, 0.55, g)); flame = mix(flame, FEL_DEEP, ss(0.7, 1.0, g))
    core = mix(FEL_MID, FEL_HOT, 0.45 + 0.4 * n1)
    col = np.zeros(pos.shape, np.float32)
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(ROCK), rock, col); col = np.where(S(FEL), fel, col); col = np.where(S(CORE), core, col)
    col = np.where(S(EYE), FEL_HOT * np.ones_like(col), col); col = np.where(S(FLAME), flame, col)
    return col


P = K.bake(parts, ao=True)
K.save_tex(paint(P, COATS['grey']), f'{OUT}/infernal_texture.png')
K.save_tex(paint(P, COATS['slate']), f'{OUT}/infernal-variant-a_texture.png')
K.save_tex(paint(P, COATS['violet']), f'{OUT}/infernal-variant-b_texture.png')
K.materials('infernal', parts, f'{OUT}/infernal_texture.png', {'': ([ROCK], 0, None), '_glow': ([FEL, CORE, EYE, FLAME], 0.8, None)})
K.strip_attrs(parts)
obj = K.join(parts, 'Infernal')
K.export([obj], 'infernal')
