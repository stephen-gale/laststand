# The treants, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig, the part
# builders, the bake and the export), so they play the Adventurers' own clips.
#
# Classic's treants (Dire Maul's Warpwood Treants, Stompers and Tanglers, Feralas's Wandering Forest Walkers,
# Felwood's Irontree Stompers and Wanderers, Ashenvale's Crazed and Withered Ancients) are one model in many coats: a
# walking tree whose trunk flares at the foot into clawed roots, narrow at the waist and broad again at the hunched
# shoulders; a long skull-like face set low between them, big round sockets with glowing eyes, a long gaping jaw of
# wooden teeth running down onto the chest; three or four thick branches rising from the crown and the back with
# clumps of leaves on them; long arms, leafy at the wrist, ending in three long flat claws; bark in shingled ridges,
# a cord with an amulet round the neck. (Reference brief: mobs/treant/reference-brief.md on the models branch.)
#
# Smooth: the trunk and arms are metaballs round the bones (each leg its own mass), voxel remeshed, smoothed and
# decimated, skinned by distance; the face a sculpted sheet (displaced) rigid on the head; branches tapered tubes,
# leaves metaball clumps; the bark's ridges painted.
#
#   python scripts/blender/treant.py <KayKit Adventurers dir> <out dir> stomper|tangler
# stomper: the Oldbough Stomper (olive-gold bark, yellow-green leaves, pale cyan eyes) -> <out>/treant.glb
# tangler: the Oldbough Tangler (dark brown bark, violet leaves, amber eyes, glowing vines round the forearms: it
#          casts) -> <out>/treantcaster.glb
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Quaternion, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, BODY, EYE, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT, KIND = args[0], args[1], (args[2] if len(args) > 2 else 'stomper')
CASTER = KIND == 'tangler'
LEAFY = CASTER   # (Steve, 2026-12-15: one form in leaf, one bare: the tangler leafy, the stomper bare-branched)
NAME = 'treantcaster' if CASTER else 'treant'

FACE, BRANCH, LEAF, CLAW, ROOT, AMULET, CORD, VINE, TOOTH, MOUTH = 2, 3, 4, 6, 7, 8, 9, 10, 11, 12

K.ARM_K = 1.45   # (longer arms than the elementals': a treant's hang to its knees)
rig = K.load(KK, OUT, 'Treant_Rig')


# ---- The hunch: back bent forward, the head tipped back up (the face forward between the shoulders) ----------------
def bend(name, deg):
    rig.pose.bones[name].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(deg))
rig.data.pose_position = 'POSE'
rig.pose.bones['spine'].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(10)); bpy.context.view_layer.update()
SGN = 1 if (rig.matrix_world @ rig.pose.bones['spine'].tail).y < 0 else -1
rig.pose.bones['spine'].rotation_quaternion = (1, 0, 0, 0)
bend('spine', 6 * SGN); bend('chest', 12 * SGN); bend('head', -14 * SGN)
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


TORSO = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'hand.r']
T0 = {'upperarm.l': 0.25, 'upperarm.r': 0.25}
B = K.blob
CH = bh('chest'); CT = bt('chest'); SP = bh('spine'); HP = bh('hips'); HD = bh('head'); HT = bt('head')
R = random.Random(11)

# ---- Trunk and arms: one smooth mass ------------------------------------------------------------------------------
mb, mbo = K.family('treant_body', 0.02)
B(mb, HP + V((0, 0.01, 0.0)), 0.23, 1.15, 0.9, 1.0)                         # the hips: the trunk thick here
K.tube(mb, HP + V((0, 0.0, 0.05)), SP.lerp(CH, 0.6), 0.2, 0.15, 5, sx=1.05)   # the waist, narrower
B(mb, CH.lerp(CT, 0.45) + V((0, 0.02, 0)), 0.22, 1.4, 0.85, 1.05)           # the chest, broad
B(mb, CH.lerp(CT, 0.9) + V((0, 0.08, 0.03)), 0.18, 1.6, 0.95, 0.8)           # the hunched back between the shoulders
B(mb, HD.lerp(HT, 0.4) + V((0, 0.03, 0)), 0.14, 1.0, 1.0, 1.2)               # the head's mass behind the face
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    B(mb, ua + V((0.0, 0.03, 0.06)), 0.14, 1.1, 1.0, 1.0)                    # the shoulder, a high knot
    B(mb, CH.lerp(CT, 0.85) + V((0.2 * s, 0.06, 0.04)), 0.15, 1.2, 1.0, 0.9)
    K.tube(mb, ua.lerp(ue, 0.3), ue, 0.08, 0.07, 5)                         # upper arm, lean
    K.tube(mb, la, le.lerp(ha, 0.6), 0.07, 0.11, 6)                         # forearm, thickening to the wrist
    B(mb, ha.lerp(he, 0.25), 0.1, 1.15, 1.0, 0.85)                           # the hand's root
body = K.to_mesh(mbo, 'treant_body', voxel=0.018, ratio=0.075)
K.soft_weights(body, TORSO, t0=T0)
print('BODY tris', K.tris(body))

# ---- Legs: each a trunk root flaring to the ground, the clawed roots spread round its foot ----------------------
legs = []
roots = Part('treant_roots')
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    fa = bh(f'foot.{side}')
    lm, lmo = K.family(f'treant_leg.{side}', 0.018)
    B(lm, ula + V((0.02 * s, 0, 0.02)), 0.15, 1.0, 1.0, 1.0)
    K.tube(lm, ula, ule, 0.14, 0.14, 4)
    K.tube(lm, lla, V((lle.x + 0.03 * s, lle.y, 0.1)), 0.15, 0.24, 5)       # the shin flaring out to the ground
    B(lm, V((fa.x + 0.04 * s, fa.y - 0.02, 0.06)), 0.25, 1.3, 1.35, 0.35)   # the foot: a broad root base
    leg = K.to_mesh(lmo, f'treant_leg.{side}', voxel=0.018, ratio=0.075)
    K.soft_weights(leg, ['hips', f'upperleg.{side}', f'lowerleg.{side}', f'foot.{side}'], t0={f'upperleg.{side}': 0.15})
    legs.append(leg)
    # The root claws: five, fanned from front-inside round to the back-outside, each curling down to a point.
    for k, ang in enumerate((-60, -25, 10, 50, 120)):
        a = math.radians(ang)
        d = V((math.sin(a) * s, -math.cos(a), 0)).normalized()
        base = V((fa.x + 0.04 * s, fa.y - 0.02, 0.09)) + d * 0.2
        ln = 0.3 if k < 4 else 0.22
        bone = f'toes.{side}' if k < 2 else f'foot.{side}'
        K.tongue(roots, base, d + V((0, 0, -0.25)), ln, 0.085, ROOT, bone, bend=V((0, 0, -1)), bendk=0.8, sides=6, rings=5,
                 flat=0.55, g0=0.0, g1=1.0)
print('LEG tris', [K.tris(l) for l in legs])

# ---- The face: a long skull of wood, sockets deep, a long jaw of teeth down onto the chest ------------------------
tree0 = K.surface([body])
FTOP = HT.z + 0.05
FBOT = SP.lerp(CH, 0.75).z
FH = FTOP - FBOT
M0, M1 = 0.17, 0.26           # (the mouth's span of t: a small dark slot low in the beard)


def face_w(t):
    if t < 0.1: return 0.09 + 0.06 * ss(0.0, 0.1, t)                        # the chin
    if t < 0.55: return 0.15 + 0.01 * ss(0.1, 0.55, t)                      # the jaw, long
    if t < 0.78: return 0.16 + 0.05 * math.sin((t - 0.55) / 0.23 * math.pi * 0.5)    # the cheekbones, wide at the sockets
    return 0.21 - 0.07 * ss(0.78, 1.0, t)                                   # brow to crown


def face_off(u, t):
    d = 0.045 * (1 - u * u) ** 0.6                                           # rounded across
    d += 0.032 * math.exp(-((t - 0.8 - 0.03 * (1 - u * u)) / 0.035) ** 2) * (1 - 0.4 * u * u)   # the brow, arched up in the middle (no scowl)
    for e in (-0.5, 0.5):                                                    # the sockets: big, round, deep
        d -= 0.11 * math.exp(-((u - e) / 0.24) ** 2 - ((t - 0.69) / 0.055) ** 2)
    d += 0.035 * math.exp(-(u / 0.16) ** 2) * ss(0.54, 0.6, t) * ss(0.72, 0.66, t)   # the nose: a flat stub
    for e in (-0.12, 0.12):
        d -= 0.012 * math.exp(-((u - e) / 0.06) ** 2 - ((t - 0.56) / 0.015) ** 2)    # nostrils
    # The beard: long rounded ridges of bark hanging from under the nose to the chin (the references' long wooden
    # 'moustache'), calm, not a gaping jaw.
    if t < 0.54:
        ridge = (0.5 + 0.5 * math.cos(u * math.pi * 4.5)) ** 1.5
        d += 0.032 * ridge * ss(0.54, 0.46, t) * ss(0.0, 0.08, t) * (1 - 0.5 * u * u)
    if M0 < t < M1:   # the mouth: a small slot sunk in the beard
        inside = ss(M0, M0 + 0.02, t) * ss(M1, M1 - 0.02, t) * ss(0.62, 0.48, abs(u))
        d -= 0.045 * inside
    if t > 0.84: d += 0.01 * math.sin((u + 1) * math.pi * 2.5) * (1 - u * u)  # forehead ridges
    return d


face = Part('treant_face')
NU, NT = 17, 44
verts = []; gs = []; bones = []; pids = []
for j in range(NT):
    t = j / (NT - 1)
    zt = FBOT + FH * t
    for i in range(NU):
        u = -1 + 2 * i / (NU - 1)
        x = u * face_w(t)
        loc, n = K.hit(tree0, V((x * 0.8, -2, zt)), V((0, 1, 0)))
        yb = loc.y if loc else -0.25
        # The face stands forward of the chest: the jaw well out from it, the skull a little.
        y = yb - 0.04 - face_off(u, t) - 0.05 * (1 - u * u) ** 0.5 - 0.06 * ss(0.0, 0.25, t) * ss(0.95, 0.7, t)
        verts.append(V((x, y, zt))); gs.append(t)
        bones.append('head'); pids.append(FACE)
faces = []
for j in range(NT - 1):
    for i in range(NU - 1):
        a = j * NU + i; faces.append((a, a + 1, a + 1 + NU, a + NU))
back0 = len(verts)
for j in range(NT):
    for i in range(NU):
        p = verts[j * NU + i]; verts.append(p + V((0, 0.14, 0))); gs.append(gs[j * NU + i]); bones.append('head'); pids.append(FACE)
for j in range(NT - 1):
    for i in range(NU - 1):
        a = back0 + j * NU + i; faces.append((a + NU, a + 1 + NU, a + 1, a))
for j in range(NT - 1):
    for i in (0, NU - 1):
        a, b = j * NU + i, (j + 1) * NU + i
        faces.append((a, b, back0 + b, back0 + a) if i == 0 else (b, a, back0 + a, back0 + b))
for i in range(NU - 1):
    for j in (0, NT - 1):
        a, b = j * NU + i, j * NU + i + 1
        faces.append((b, a, back0 + a, back0 + b) if j == 0 else (a, b, back0 + b, back0 + a))
face.add(verts, faces, pids, gs, bones)
face = face.build()
m = face.modifiers.new('S', 'SUBSURF'); m.levels = 1
bpy.context.view_layer.objects.active = face; bpy.ops.object.modifier_apply(modifier=m.name)
m = face.modifiers.new('D', 'DECIMATE'); m.ratio = 0.2; bpy.ops.object.modifier_apply(modifier=m.name)
for p in face.data.polygons: p.use_smooth = True
print('FACE tris', K.tris(face))

# ---- Eyes: glowing, set deep in the sockets ----
bits = Part('treant_bits')
ftree = K.surface([face])
for s in (1, -1):
    zt = FBOT + FH * 0.7
    loc, n = K.hit(ftree, V((0.5 * face_w(0.7) * s, -2, zt)), V((0, 1, 0)))
    K.ellipsoid(bits, loc + V((0, 0.012, 0)), (0.048, 0.022, 0.042), EYE, 'head', seg=10, rings=6, g=1.0)

# ---- Eye positions (for the sockets' paint), and teeth: a few blunt pegs in the small mouth ----
EYES = []
for s_ in (1, -1):
    zt = FBOT + FH * 0.69
    loc, n = K.hit(ftree, V((0.5 * face_w(0.69) * s_, -2, zt)), V((0, 1, 0)))
    EYES.append(loc)
for k in range(4):   # a few short blunt pegs along the slot's top edge
    u = -0.36 + 0.72 * k / 3
    t0 = M1 - 0.01
    zt = FBOT + FH * t0
    loc, n = K.hit(ftree, V((u * face_w(t0), -2, zt)), V((0, 1, 0)))
    if not loc: continue
    K.tongue(bits, loc + V((0, 0.012, 0)), V((0, -0.15, -1)), FH * 0.04, 0.022, TOOTH, 'head', sides=5, rings=3, flat=0.8,
             g0=0.0, g1=1.0, profile=lambda t: 1.0 - 0.2 * t)

# ---- The cord and amulet on the chest ----
tree = K.surface([body])
loc, n = K.hit(tree, V((0, -2, CH.lerp(CT, 0.05).z - 0.05)), V((0, 1, 0)))
amu = loc + V((0, -0.015, 0))
K.ellipsoid(bits, amu, (0.05, 0.022, 0.05), AMULET, 'chest', seg=10, rings=6, g=0.5)
K.lathe(bits, amu + V((0, 0.006, 0)), V((0, -1, 0)), [(-0.012, 0.062), (0.012, 0.062), (0.012, 0.05), (-0.012, 0.05), (-0.012, 0.062)],
        CORD, 'chest', sides=14)
# The cord: from the amulet up round each side of the neck (along the body's surface), over the back.
for s in (1, -1):
    pts = []
    for k in range(9):
        a = k / 8 * math.pi * 0.95
        o = V((math.sin(a) * 0.2 * s, -math.cos(a) * 0.3, CH.lerp(CT, 0.05).z + 0.02 + 0.2 * math.sin(a * 0.9)))
        c = V((0, 0.05, o.z))
        hl, hn = K.hit(tree, c + (o - c) * 3, (c - o))
        pts.append((hl + hn * 0.008) if hl else o)
    pts[0] = amu + V((0.03 * s, 0, 0.04))
    for a, b in zip(pts, pts[1:]):
        K.tongue(bits, a, b - a, (b - a).length, 0.011, CORD, 'chest', sides=5, rings=2, profile=lambda t: 1.0)

# ---- Hands: three long flat claws and a thumb, curled a little; leafy tufts at the wrist ---------------------------
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    root = ha.lerp(he, 0.5)
    for k, dy in enumerate((-0.07, 0.0, 0.07)):
        d = V((1.0 * s, dy * 2.2, -0.35)).normalized()
        K.tongue(bits, root + V((0, dy, 0)), d, 0.42 - 0.04 * abs(k - 1), 0.07, CLAW, f'hand.{side}', bend=V((0, 0, -1)),
                 bendk=0.7, sides=6, rings=6, flat=0.45, g0=0.0, g1=1.0)
    K.tongue(bits, root + V((-0.03 * s, -0.08, 0)), V((0.5 * s, -0.8, -0.3)), 0.2, 0.045, CLAW, f'hand.{side}',
             bend=V((0, 0, -1)), bendk=0.5, sides=6, rings=5, flat=0.5)

# ---- Branches: three thick ones rising from the crown and back, one off each shoulder, twigs off them -------------
br = Part('treant_branches')
tips = []   # (point, bone, size) for leaf clumps


def branch(base, d, ln, w, bone, bendv, bk=0.4, twigs=2, leaf=1.0):
    if not LEAFY: ln, bk = ln * 1.2, bk * 1.8   # (bare: longer, more crooked, and blunt-ended, not spikes)
    K.tongue(br, base, d, ln, w, BRANCH, bone, bend=bendv, bendk=bk, sides=7, rings=6, flat=0.85, g0=0.0, g1=1.0,
             profile=None if LEAFY else (lambda t: 1.0 - 0.6 * t))
    # walk the same path to know where the tip and the forks are
    p = base.copy(); dd = d.normalized(); step = ln / 5; path = []
    for i in range(6):
        path.append((p.copy(), dd.copy())); dd = (dd + bendv.normalized() * bk / 6).normalized(); p = p + dd * step
    tips.append((path[-1][0], bone, leaf))
    for k in range(twigs):
        q, qd = path[2 + k]
        side = V((R.uniform(-1, 1), R.uniform(-1, 1), 0.3)).normalized()
        td = (qd + side * 1.1).normalized()
        K.tongue(br, q, td, ln * 0.45, w * 0.45, BRANCH, bone, bend=V((0, 0, 1)), bendk=0.3, sides=5, rings=4, flat=0.9)
        tips.append((q + td * ln * 0.42, bone, leaf * 0.6))


crown = HD.lerp(HT, 0.95) + V((0, 0.06, -0.02))
branch(crown + V((0.0, 0.0, 0.0)), V((0.05, 0.25, 1)), 0.6, 0.09, 'head', V((0, 0.5, 0.2)), twigs=2, leaf=1.2)
branch(crown + V((0.08, 0.02, -0.03)), V((0.7, 0.1, 1)), 0.52, 0.085, 'head', V((1, 0, -0.1)), twigs=1, leaf=1.0)
branch(crown + V((-0.08, 0.02, -0.03)), V((-0.7, 0.15, 1)), 0.54, 0.085, 'head', V((-1, 0, -0.1)), twigs=1, leaf=1.0)
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    sh = CH.lerp(CT, 0.9) + V((0.17 * s, 0.12, 0.02))
    branch(sh, V((0.35 * s, 0.6, 1)), 0.46, 0.075, 'chest', V((0.6 * s, 0.3, 0)), twigs=1, leaf=0.9)
    # a broken stub on the shoulder knot
    ua = bh(f'upperarm.{side}')
    K.tongue(br, ua + V((0.02 * s, 0.0, 0.17)), V((0.3 * s, -0.2, 1)), 0.13, 0.04, BRANCH, f'upperarm.{side}', sides=5, rings=3)
branches = br.build()

# ---- Leaves: clumps at the branch tips, tufts round the wrists -----------------------------------------------------
leaf_objs = []
groups = {}
blades = Part('treant_fronds')
for p, bone, size in tips: groups.setdefault(bone, []).append((p, size))
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    for k in range(6):
        a = k / 6 * math.pi * 2
        c = la.lerp(le, 0.8) + V((0, math.cos(a) * 0.12, math.sin(a) * 0.12))
        groups.setdefault(f'lowerarm.{side}', []).append((c, 0.55))
for bone, pts in (groups.items() if LEAFY else []):
    lm, lmo = K.family(f'treant_leaves_{bone}', 0.018)
    for p, size in pts:
        for k in range(8 if size > 0.7 else 4):
            o = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.5, 1))) * 0.09 * size
            B(lm, p + o, (0.055 + 0.025 * R.random()) * size, 1.3, 1.3, 0.75)
        # Fronds: thick pointed leaf blades fanned out of the clump, drooping at the tips.
        for k in range(int(4 * size) + 2):
            d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.3, 0.7))).normalized()
            K.tongue(blades, p + d * 0.06 * size, d, R.uniform(0.15, 0.21) * size, 0.075 * size, LEAF, bone,
                     bend=V((0, 0, -1)), bendk=1.0, sides=4, rings=3, flat=0.3, g0=0.3, g1=1.0,
                     profile=lambda t: math.sin(min(1.0, t * 1.15 + 0.12) * math.pi) ** 0.7)
    lo = K.to_mesh(lmo, f'treant_leaves_{bone}', voxel=0.014, ratio=1.0, smooth_it=2)
    # Ragged: the surface pushed out into points and pulled into notches (leaves, not a smooth puff).
    lo.data.update()
    for v in lo.data.vertices:
        c = v.co
        k = noise.noise(c * 28.0) * 0.6 + noise.noise(c * 60.0 + V((3, 1, 2))) * 0.4
        v.co = c + v.normal * (0.03 * max(-0.4, k) + 0.01)
    bpy.context.view_layer.objects.active = lo
    m = lo.modifiers.new('D', 'DECIMATE'); m.ratio = 0.08; bpy.ops.object.modifier_apply(modifier=m.name)
    pa = lo.data.attributes['pid'].data
    for i in range(len(lo.data.vertices)): pa[i].value = LEAF
    K.rigid(lo, bone)
    leaf_objs.append(lo)

# ---- The Tangler: green vines wound round the forearms and up the arms, glowing --------------------------------
if CASTER:
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        ua, le = bh(f'upperarm.{side}'), bt(f'lowerarm.{side}')
        # one swept tube (rings round a helix along the arm), each ring on the bone it lies along
        N, SD, rv = 48, 5, 0.017
        verts, faces, bones_ = [], [], []
        pts = []
        for k in range(N + 1):
            t = k / N
            c = ua.lerp(le, 0.25 + 0.75 * t)
            r = 0.085 + 0.05 * t
            a = t * math.pi * 2 * 3.2
            pts.append((c, c + V((0, math.cos(a) * r, math.sin(a) * r))))
        for k, (c, p) in enumerate(pts):
            d = (pts[min(k + 1, N)][1] - pts[max(k - 1, 0)][1]).normalized()
            u, w = K.frame(d)
            bone = f'upperarm.{side}' if c.x * s < bh(f'lowerarm.{side}').x * s else f'lowerarm.{side}'
            for j in range(SD):
                aa = 2 * math.pi * j / SD
                verts.append(p + (u * math.cos(aa) + w * math.sin(aa)) * rv); bones_.append(bone)
        for k in range(N):
            for j in range(SD):
                a0, a1 = k * SD + j, k * SD + (j + 1) % SD
                faces.append((a0, a1, a1 + SD, a0 + SD))
        bits.add(verts, faces, VINE, [0.5] * len(verts), bones_)
bits = bits.build()
roots = roots.build()
if LEAFY: leaf_objs.append(blades.build())
else:
    # Bare: a spray of crooked twigs at every branch tip, short spurs at the wrists (the references' Warpwood and Irontree
    # stompers: bare, forked branches).
    tw = Part('treant_twigs')
    for p, bone, size in tips:
        for k in range(3 if size > 0.7 else 2):
            d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0.2, 1.2))).normalized()
            ln = R.uniform(0.15, 0.24) * size
            K.tongue(tw, p, d, ln, 0.032 * size + 0.006, BRANCH, bone, bend=V((R.uniform(-1, 1), R.uniform(-1, 1), 0.5)),
                     bendk=0.8, sides=5, rings=4, flat=0.9)
            q = p + d * ln * 0.55; d2 = (d + V((R.uniform(-1, 1), R.uniform(-1, 1), 0)).normalized() * 0.9).normalized()
            K.tongue(tw, q, d2, ln * 0.55, 0.012 * size + 0.004, BRANCH, bone, sides=4, rings=3)
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
        for k in range(3):
            a = (k / 3 + 0.1) * math.pi * 2
            c = la.lerp(le, 0.75) + V((0, math.cos(a) * 0.09, math.sin(a) * 0.09))
            d = V((0.4 * s, math.cos(a), math.sin(a) + 0.3)).normalized()
            K.tongue(tw, c, d, 0.11, 0.025, BRANCH, f'lowerarm.{side}', bend=V((s, 0, 0)), bendk=0.5, sides=5, rings=3)
    leaf_objs.append(tw.build())

parts = [body] + legs + [face, roots, branches, bits] + leaf_objs
print('TRIS', {o.name: K.tris(o) for o in parts}, sum(K.tris(o) for o in parts))

# ---- Paint --------------------------------------------------------------------------------------------------------
COATS = {
    # The Oldbough Stomper: Feralas's and Felwood's treants, olive-gold bark, yellow-green leaves, pale cyan eyes.
    'stomper': dict(bark=rgb(150, 132, 64), light=rgb(222, 206, 120), dark=rgb(76, 62, 26), groove=rgb(46, 36, 14),
                    face=rgb(176, 156, 82), leaf=rgb(160, 160, 36), leaf_l=rgb(246, 206, 64), leaf_d=rgb(58, 74, 14),
                    eye=rgb(170, 255, 240), amulet=rgb(70, 190, 200), cord=rgb(40, 34, 20), vine=rgb(120, 230, 90),
                    mouth=rgb(28, 18, 8), tooth=rgb(214, 196, 130)),
    # The Oldbough Tangler: Dire Maul's Warpwood Tanglers, dark brown bark, violet leaves, amber eyes.
    'tangler': dict(bark=rgb(122, 96, 66), light=rgb(196, 168, 124), dark=rgb(60, 44, 28), groove=rgb(34, 24, 14),
                    face=rgb(146, 118, 82), leaf=rgb(170, 70, 170), leaf_l=rgb(240, 150, 230), leaf_d=rgb(80, 26, 90),
                    eye=rgb(255, 200, 70), amulet=rgb(90, 210, 120), cord=rgb(36, 28, 18), vine=rgb(110, 240, 90),
                    mouth=rgb(26, 14, 8), tooth=rgb(206, 180, 130)),
}


def paint(Pt, C):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    up = np.clip(nrm[..., 2:3], -1, 1)
    n1 = fbm(pos, 3.0, 3, 3)[..., None]
    # Bark: ridges running along the limb (along x on the arms, up the trunk and legs), shingled across.
    arm = (np.abs(x) > 0.36) & (z > 0.85)
    sp = np.where(arm, pos * np.array([0.08, 1, 1], np.float32), pos * np.array([1, 1, 0.08], np.float32))
    streak = fbm(sp, 26.0, 2, 5)[..., None]
    sh = fbm(pos, 10.0, 2, 8)[..., None]
    bark = mix(C['bark'], C['light'], np.clip(up, 0, 1) * 0.35 + (n1 - 0.5) * 0.5)
    bark = mix(bark, C['light'], ss(0.42, 0.3, streak) * 0.55)          # the ridges lit
    bark = mix(bark, C['groove'], ss(0.56, 0.7, streak) * 0.85)          # the grooves between them
    bark = mix(bark, C['dark'], ss(0.55, 0.75, sh) * 0.35)
    bark = mix(bark, C['dark'], np.clip(-up, 0, 1) * 0.4)
    bark = bark * (0.45 + 0.55 * ao)
    # The face: smoother, lighter wood; sockets and mouth dark, the teeth pale.
    facec = mix(C['face'], C['light'], np.clip(up + 0.3, 0, 1) * 0.45 + (n1 - 0.5) * 0.3)
    fst = fbm(pos * np.array([1, 1, 0.2], np.float32), 14.0, 2, 6)[..., None]
    facec = mix(facec, C['dark'], ss(0.58, 0.72, fst) * 0.5)
    inmouth = ss(M0 + 0.0, M0 + 0.02, g) * ss(M1 + 0.0, M1 - 0.02, g) * ss(0.1, 0.075, np.abs(x))
    # the beard's ridges: dark grooves between them, lit crowns, fading out at the sides and under the nose
    uu = np.clip(x / 0.155, -1, 1)
    rid = 0.5 + 0.5 * np.cos(uu * np.pi * 4.5)
    bmask = ss(0.54, 0.44, g) * ss(0.02, 0.1, g) * ss(1.0, 0.7, np.abs(uu))
    facec = mix(facec, C['groove'], ss(0.35, 0.05, rid) * bmask * 0.75)
    facec = mix(facec, C['light'], ss(0.7, 1.0, rid) * bmask * 0.3)
    facec = mix(facec, C['mouth'], inmouth * 0.95)
    for e in EYES:   # the sockets: dark round the eye
        dd = np.sqrt(((pos - np.array(e, np.float32)) ** 2).sum(-1))[..., None]
        facec = mix(facec, C['mouth'], ss(0.085, 0.05, dd) * 0.85)
    facec = mix(facec, C['groove'], (1 - ao) * 0.85)
    facec = facec * (0.5 + 0.5 * ao)
    # Leaves: deep inside the clump, bright on the tops, broken into leaf shapes.
    lf = fbm(pos, 22.0, 2, 4)[..., None]
    leafc = mix(C['leaf_d'], C['leaf'], ss(0.35, 0.9, ao) * ss(0.25, 0.55, lf + 0.1))
    leafc = mix(leafc, C['leaf_l'], np.clip(up, 0, 1) * 0.6 * ss(0.4, 0.7, lf + 0.15))
    leafc = mix(leafc, C['leaf_d'], ss(0.6, 0.75, lf) * 0.5)
    leafc = mix(leafc, C['leaf_l'], ss(0.7, 1.0, g) * 0.35)
    branchc = mix(C['dark'], C['bark'], 0.5 + 0.5 * g * 0) * (0.55 + 0.45 * ao)
    branchc = mix(branchc, C['light'], ss(0.42, 0.3, streak) * 0.35)
    claw = mix(C['bark'], C['light'], ss(0.2, 1.0, g)) * (0.6 + 0.4 * ao)
    root = mix(C['bark'], C['light'], ss(0.3, 1.0, g) * 0.8) * (0.55 + 0.45 * ao)
    col = bark
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(FACE), facec, col); col = np.where(S(LEAF), leafc, col); col = np.where(S(BRANCH), branchc, col)
    col = np.where(S(CLAW), claw, col); col = np.where(S(ROOT), root, col)
    col = np.where(S(EYE), C['eye'] * np.ones_like(col), col)
    col = np.where(S(AMULET), mix(C['amulet'], np.ones_like(col), ss(0.3, 0.9, np.clip(-nrm[..., 1:2], 0, 1)) * 0.4), col)
    col = np.where(S(CORD), C['cord'] * np.ones_like(col), col)
    col = np.where(S(TOOTH), mix(C['tooth'] * 0.7, C['tooth'], ss(0.0, 0.8, g)) * (0.6 + 0.4 * ao), col)
    col = np.where(S(VINE), mix(C['vine'] * 0.6, C['vine'], np.clip(up + 0.5, 0, 1)), col)
    return col


P = K.bake(parts, ao=True)
K.save_tex(paint(P, COATS[KIND]), f'{OUT}/{NAME}_texture.png')
for o in parts: o.data.materials.clear()
glow = [EYE, VINE] if CASTER else [EYE]
K.materials(NAME, parts, f'{OUT}/{NAME}_texture.png', {'': ([BODY, FACE, LEAF, BRANCH, CLAW, ROOT, AMULET, CORD, TOOTH], 0, None), '_glow': (glow, 0.5, None)})
K.strip_attrs(parts)
obj = K.join(parts, 'Oldbough_Tangler' if CASTER else 'Oldbough_Stomper')
K.export([obj], NAME)
