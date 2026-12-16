# The abominations, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig,
# the metaballs, the bake and the paint helpers), so they play the Adventurers' own clips.
#
# Classic's abominations (Stratholme's Patchwork Horrors and Bile Spewers, the Plaguelands' Plague Monstrosities,
# Naxxramas's Patchwork Golems, Sludge Belchers and Patchwerk): a hulking, hunched mound of stitched dead flesh, a
# great round belly split open down the front (ribs across the gap, guts spilling out of it, an iron band riveted over
# it), a small head sunk low in front of a hump of shoulders, an underbite of crooked yellow teeth with a thick tongue
# lolling out, short thick legs, huge forearms, chains round the wrists and across the chest, a cleaver in one hand,
# a meat hook in the other and a third, smaller arm out of the back holding another cleaver up over its head; the
# skin a patchwork of mismatched pale hides joined by dark stitched seams. (Reference brief:
# mobs/abomination/reference-brief.md on the models branch.)
#
# Two forms from one build, each its own GLB and atlas:
#   abomination - the Gutstitch Butcher (melee): pale lavender-grey hides, red guts, cleaver, hook and third arm.
#   abomspewer  - the Gutstitch Spewer (ranged, spits bile): sallow yellow-green hides, the gut wound full of glowing
#                 bile, pustules over the back, bile drooling from a gaping mouth, bare fists, no third arm.
#
#   python scripts/blender/abomination.py <KayKit Adventurers dir> <out dir>
# writes <out>/abomination.glb, abomspewer.glb, abomination.blend and both textures.
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, BODY, EYE, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT = args[0], os.path.abspath(args[1])

# Part ids (elemkit's BODY = 1, EYE = 5; the rest ours, all under 16)
HEADP, GUT, RIB, METAL, TOOTH, NAIL, TONGUE, WOOD, BILE, CHAIN, MOUTH = 2, 3, 4, 6, 8, 9, 10, 11, 12, 13, 15

rig = K.load(KK, OUT, 'Abomination_Rig')
R = random.Random(11)

# ---- The hunch: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
def bend(name, deg):
    rig.pose.bones[name].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(deg))
rig.data.pose_position = 'POSE'
rig.pose.bones['spine'].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(10)); bpy.context.view_layer.update()
SGN = 1 if (rig.matrix_world @ rig.pose.bones['spine'].tail).y < 0 else -1
bend('spine', 8 * SGN); bend('chest', 16 * SGN); bend('head', -26 * SGN)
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
TRUNK = ['hips', 'spine', 'chest']
T0 = {'upperarm.l': 0.3, 'upperarm.r': 0.3}
B = K.blob
CH = bh('chest'); CT = bt('chest'); SP = bh('spine'); HP = bh('hips'); HD = bh('head'); HT = bt('head')
print('BONES chest', tuple(CH), tuple(CT), 'head', tuple(HD), tuple(HT))

# ---- The body: one smooth mass, a great round belly hanging forward, a hump of shoulders, thick arms ----
mb, mbo = K.family('abom_body', 0.022)
BELLY = SP.lerp(CH, 0.15) + V((0, -0.13, -0.02))
B(mb, BELLY, 0.45, 1.1, 1.0, 1.0)                                          # the belly, a great round gut
B(mb, HP + V((0, -0.02, 0.06)), 0.36, 1.3, 1.0, 0.9)                        # the hips, broad under it
B(mb, CH.lerp(CT, 0.5) + V((0, 0.02, 0)), 0.36, 1.45, 0.95, 1.0)            # the chest
B(mb, CH.lerp(CT, 0.95) + V((0, 0.1, 0.02)), 0.27, 1.6, 1.0, 0.8)           # the hump behind the head
B(mb, CH.lerp(CT, 0.45) + V((0, -0.2, -0.02)), 0.22, 1.75, 0.65, 0.85)          # the slabs of chest, forward
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    B(mb, BELLY + V((0.36 * s, 0.05, -0.08)), 0.22, 1.0, 1.1, 1.0)          # fat rolling off the belly's sides
    B(mb, SP.lerp(CH, 0.6) + V((0.3 * s, 0.12, 0)), 0.2, 1.0, 1.0, 1.1)     # the flanks
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    B(mb, ua + V((0.02 * s, 0.03, 0.08)), 0.27, 1.0, 1.0, 1.0)              # the shoulder, a great round ball
    B(mb, CH.lerp(CT, 0.95) + V((0.24 * s, 0.08, 0.04)), 0.19, 1.2, 1.0, 0.85)
    K.tube(mb, ua.lerp(ue, 0.3), ue, 0.18, 0.15, 5)                         # the upper arm
    K.tube(mb, la, le, 0.15, 0.19, 6)                                       # the forearm, thick toward the wrist
    B(mb, la.lerp(le, 0.65), 0.2, 1.15, 1.05, 1.0)
    fc = ha.lerp(he, 0.5)
    B(mb, fc, 0.14, 1.2, 1.05, 1.0, stiff=3.0)                              # the fist
    for k, dy in enumerate((-0.09, 0.0, 0.09)):
        root = he + V((-0.03 * s, dy, 0.02))
        K.tube(mb, root, root + V((0.06 * s, dy * 0.15, -0.07)), 0.06, 0.055, 3)
    B(mb, ha.lerp(he, 0.3) + V((0.02 * s, -0.13, -0.03)), 0.06, 1.1, 1.0, 1.0)   # the thumb
# The gash: a long oval hollow down the front of the belly.
BF = BELLY + V((0, -0.45, 0.0))
WOUND = BF + V((0, 0.03, 0.03))
B(mb, WOUND + V((0, -0.05, 0)), 0.2, 0.95, 0.8, 1.5, neg=True)
body = K.to_mesh(mbo, 'abom_body', voxel=0.02, ratio=0.085)
K.soft_weights(body, TORSO, t0=T0)
print('BODY tris', K.tris(body))
tree = K.surface([body])


def front(x, z, y0=-2.0):
    loc, n = K.hit(tree, V((x, y0, z)), V((0, 1, 0)))
    return loc, n

# ---- The legs: short and thick, each its own mass, broad feet ----
legs = []
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    fa = bh(f'foot.{side}')
    lm, lmo = K.family(f'abom_leg.{side}', 0.02)
    B(lm, ula + V((0.04 * s, 0, 0.0)), 0.2, 1.0, 1.0, 1.0)
    K.tube(lm, ula, ule, 0.2, 0.16, 5)
    B(lm, ule + V((0, -0.03, 0)), 0.15, 1.05, 1.0, 1.0)
    K.tube(lm, lla, lle, 0.15, 0.14, 4)
    B(lm, lle + V((0, 0, -0.02)), 0.13, 1.1, 1.1, 0.8)
    B(lm, V((fa.x, fa.y - 0.06, 0.07)), 0.13, 1.2, 1.5, 0.6)
    for dx in (-0.07, 0.0, 0.07):
        B(lm, V((fa.x + dx, fa.y - 0.2, 0.05)), 0.055, 1.0, 1.25, 0.85)
    leg = K.to_mesh(lmo, f'abom_leg.{side}', voxel=0.018, ratio=0.09)
    K.soft_weights(leg, ['hips', f'upperleg.{side}', f'lowerleg.{side}', f'foot.{side}', f'toes.{side}'],
                   t0={f'upperleg.{side}': 0.15})
    legs.append(leg)


# ---- Builders ----
def sweep(part, pts, radii, pid, bone, sides=8, g0=0.0, g1=1.0, flat=1.0, cap=True):
    """A tube through points (round, or flattened), its gradient running along it."""
    n = len(pts); verts = []; faces = []; gs = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u, w = K.frame(d)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(p + (u * math.cos(a) + w * math.sin(a) * flat) * radii[i]); gs.append(g0 + (g1 - g0) * i / (n - 1))
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    if cap:
        c0 = len(verts); verts.append(pts[0]); gs.append(g0)
        c1 = len(verts); verts.append(pts[-1]); gs.append(g1)
        for k in range(sides):
            faces.append(((k + 1) % sides, k, c0))
            a = (n - 1) * sides
            faces.append((a + k, a + (k + 1) % sides, c1))
    part.add(verts, faces, pid, gs, bone)


def slab(part, c, u, v, lu, lv, t, pid, bone, edge_thin=0.35, nv=3, shape=None):
    """A flat blade: length lu along u, width lv along v (v = 0 the spine, v = 1 the edge, thinner), thickness t.
    gradient = across the width (the edge lights up). shape(fu) scales the width along the length (0..1)."""
    u = u.normalized(); v = (v - u * v.dot(u)).normalized(); n = u.cross(v)
    nu = 6; verts = []; gs = []
    for i in range(nu + 1):
        fu = i / nu; wv = lv * (shape(fu) if shape else 1.0)
        for j in range(nv + 1):
            fv = j / nv; th = t * (1 - (1 - edge_thin) * fv ** 2)
            for sd in (1, -1):
                verts.append(c + u * (lu * fu) + v * (wv * fv) + n * (th * 0.5 * sd)); gs.append(fv)
    def ix(i, j, sd): return (i * (nv + 1) + j) * 2 + (0 if sd > 0 else 1)
    faces = []
    for i in range(nu):
        for j in range(nv):
            faces.append((ix(i, j, 1), ix(i + 1, j, 1), ix(i + 1, j + 1, 1), ix(i, j + 1, 1)))
            faces.append((ix(i, j + 1, -1), ix(i + 1, j + 1, -1), ix(i + 1, j, -1), ix(i, j, -1)))
    for i in range(nu):   # the spine and the edge
        faces.append((ix(i, 0, -1), ix(i + 1, 0, -1), ix(i + 1, 0, 1), ix(i, 0, 1)))
        faces.append((ix(i, nv, 1), ix(i + 1, nv, 1), ix(i + 1, nv, -1), ix(i, nv, -1)))
    for j in range(nv):   # the two ends
        faces.append((ix(0, j, 1), ix(0, j + 1, 1), ix(0, j + 1, -1), ix(0, j, -1)))
        faces.append((ix(nu, j, -1), ix(nu, j + 1, -1), ix(nu, j + 1, 1), ix(nu, j, 1)))
    part.add(verts, faces, pid, gs, bone)


def link_chain(part, pts, bone_of, size=1.0):
    """Chain links along a polyline: elongated flattened beads, each turned 90 degrees from the last."""
    L = 0.055 * size; acc = []
    for a, b in zip(pts, pts[1:]):
        d = b - a; n = max(1, int(d.length / L))
        for i in range(n): acc.append((a + d * (i / n), d.normalized()))
    for k, (p, d) in enumerate(acc):
        u, w = K.frame(d)
        ax = u if k % 2 else w
        rot = Matrix((d, ax, d.cross(ax))).transposed().to_quaternion()
        K.ellipsoid(part, p, (0.036 * size, 0.024 * size, 0.012 * size), CHAIN, bone_of(p), rot=rot, seg=6, rings=4, g=0.5)


def nearest_bone(p, names):
    return min(names, key=lambda nm: K.dist_seg(p, bh(nm), bt(nm)))


# ---- The wound's dressing: ribs across the gap, an iron band riveted over it, guts spilling out ----
gutbits = Part('abom_wound')            # (ribs and band, both forms)
for k, dz in enumerate((0.24, 0.13, 0.02, -0.09)):
    z = WOUND.z + dz
    hw = 0.19 * (1 - (dz / 0.38) ** 2) + 0.03
    l, _ = front(-hw - 0.04, z); r_, _ = front(hw + 0.04, z)
    if not (l and r_): continue
    mid = (l + r_) / 2 + V((0, -0.04, 0))
    pts = [l + V((0, 0.02, 0)), l.lerp(mid, 0.5) + V((0, -0.025, 0)), mid, r_.lerp(mid, 0.5) + V((0, -0.025, 0)), r_ + V((0, 0.02, 0))]
    sweep(gutbits, pts, [0.022, 0.026, 0.026, 0.026, 0.022], RIB, None, sides=6)
# The band: an iron strap round the belly's front below the ribs, riveted at each end.
zb = WOUND.z - 0.17
strap = []
for i in range(15):
    x = -0.42 + 0.84 * i / 14
    loc, n = front(x, zb)
    if loc: strap.append(loc + n * 0.02 + V((0, -0.015, 0)))
for a in strap: pass
top = [p + V((0, 0, 0.045)) for p in strap]; bot = [p + V((0, 0, -0.045)) for p in strap]
verts = []; faces = []; gs = []
for i, (a, b) in enumerate(zip(top, bot)):
    inn = V((0, 0.02, 0))
    verts += [a, b, b + inn, a + inn]; gs += [0.9, 0.1, 0.1, 0.9]
for i in range(len(top) - 1):
    o, p = i * 4, (i + 1) * 4
    for k in range(4):
        faces.append((o + k, o + (k + 1) % 4, p + (k + 1) % 4, p + k))
faces.append((3, 2, 1, 0)); e = (len(top) - 1) * 4; faces.append((e, e + 1, e + 2, e + 3))
gutbits.add(verts, faces, METAL, gs, None)
for p in (strap[1], strap[4], strap[-5], strap[-2]):
    K.ellipsoid(gutbits, p + V((0, -0.012, 0)), (0.022, 0.014, 0.022), METAL, None, seg=8, rings=4, g=1.0)
gutbits = gutbits.build()
K.soft_weights(gutbits, TRUNK)


def guts(name, pid):
    """Loops of gut spilling out of the wound's lower lip and hanging down over the band."""
    p = Part(name)
    for k, (x0, l, sw) in enumerate(((-0.07, 0.32, 0.05), (0.02, 0.4, -0.04), (0.09, 0.27, 0.06), (-0.01, 0.22, 0.0))):
        base, n = front(x0, WOUND.z - 0.2)
        if not base: continue
        base = base + V((0, 0.06, 0))
        pts = []
        for i in range(7):
            t = i / 6
            pts.append(base + V((x0 * 0.3 + sw * math.sin(t * 3.5), -0.07 - 0.06 * math.sin(t * math.pi), -l * t)))
        sweep(p, pts, [0.05, 0.055, 0.055, 0.052, 0.05, 0.046, 0.04], pid, None, sides=7)
    # The gut inside the gap: a tangle of loops behind the ribs.
    for x, z in ((-0.06, 0.1), (0.05, 0.05), (-0.02, -0.03), (0.06, 0.16), (-0.08, 0.0)):
        loc, n = front(x, WOUND.z + z)
        if loc: K.ellipsoid(p, loc + V((0, 0.04, 0)), (0.07, 0.04, 0.045), pid, None, seg=8, rings=5, g=0.5,
                            rot=Quaternion(V((0, 1, 0)), R.uniform(-0.8, 0.8)))
    o = p.build(); K.soft_weights(o, TRUNK); return o
guts_b = guts('abom_guts', GUT)
guts_s = guts('abomspewer_bile', BILE)

# ---- The heads: small, sunk low in front of the hump, an underbite of crooked teeth ----
HC = HD + V((0, -0.2, 0.06))
HK = 1.25   # (the head's scale)


def head(name, spewer):
    hm, hmo = K.family(name, 0.016)
    def Bh(m, c, rr, *a, **k): return B(m, c, rr * HK, *a, **k)
    Bh(hm, HC + HK * V((0, 0.03, 0.07)), 0.15, 1.05, 1.0, 0.9)                  # the skull
    Bh(hm, HC + HK * V((0, -0.04, -0.05)), 0.15, 1.3, 0.95, 0.7)                # the jaw, wide
    Bh(hm, HC + HK * V((0, -0.12, -0.085 - (0.03 if spewer else 0))), 0.09, 1.5, 0.65, 0.55)   # the underbite
    Bh(hm, HC + HK * V((0, -0.1, 0.085)), 0.06, 2.3, 0.85, 0.55)                # the heavy brow
    Bh(hm, HC + HK * V((0, -0.145, 0.035)), 0.04, 1.1, 1.0, 0.9)                # a squashed nose
    for s in (1, -1):
        Bh(hm, HC + HK * V((0.11 * s, -0.08, -0.01)), 0.065, 1.0, 1.0, 0.9)      # jowls
        Bh(hm, HC + HK * V((0.15 * s, 0.03, 0.05)), 0.035, 0.6, 1.0, 1.4)        # little ears
        Bh(hm, HC + HK * V((0.058 * s, -0.15, 0.045)), 0.032, 1.2, 1.0, 0.8, neg=True)   # the eye sockets
    Bh(hm, HC + HK * V((0, -0.185, -0.03 - (0.02 if spewer else 0))), 0.05, 2.5, 1.3, 0.9 if spewer else 0.5, neg=True)  # the mouth's gash
    o = K.to_mesh(hmo, name, voxel=0.014, ratio=0.22)
    pa = o.data.attributes['pid'].data
    for i in range(len(o.data.vertices)): pa[i].value = HEADP
    K.rigid(o, 'head')
    p = Part(name + '_bits')
    gape = 0.05 if spewer else 0.025
    K.ellipsoid(p, HC + HK * V((0, -0.14, -0.03 - (0.02 if spewer else 0))), (0.12 * HK, 0.05 * HK, gape * HK), MOUTH, 'head', seg=12, rings=6, g=0.5)
    for s in (1, -1):
        K.ellipsoid(p, HC + HK * V((0.058 * s, -0.135, 0.045)), (0.022 * HK, 0.014 * HK, 0.017 * HK), EYE, 'head', seg=8, rings=5, g=1.0)
    # Crooked teeth up from the underbite, two tusks at its corners.
    lip = HC + HK * V((0, -0.175, -0.055 - (0.045 if spewer else 0)))
    for k, x in enumerate((-0.08, -0.045, -0.01, 0.03, 0.068)):
        d = V((R.uniform(-0.3, 0.3), R.uniform(-0.25, 0.05), 1)).normalized()
        K.tongue(p, lip + HK * V((x, 0, 0)), d, R.uniform(0.045, 0.07) * HK, 0.02 * HK, TOOTH, 'head', sides=5, rings=3, g0=0.2, g1=1.0)
    for s in (1, -1):
        K.tongue(p, lip + HK * V((0.105 * s, 0.025, -0.01)), V((0.25 * s, -0.2, 1)), 0.11 * HK, 0.028 * HK, TOOTH, 'head', sides=6, rings=4,
                 bend=V((0.3 * s, 0.4, 0)), bendk=0.6, g0=0.2, g1=1.0)
    if spewer:  # teeth down from the upper lip too, and bile pouring over the lip down onto the chest
        for x in (-0.06, -0.02, 0.025, 0.065):
            K.tongue(p, HC + HK * V((x, -0.17, 0.005)), V((R.uniform(-0.2, 0.2), -0.2, -1)), 0.05 * HK, 0.017 * HK, TOOTH, 'head', sides=5,
                     rings=3, g0=0.2, g1=1.0)
        o2 = p.build(); K.rigid(o2, 'head')
        drool = Part(name + '_drool')
        for x0, L in ((-0.03, 0.3), (0.04, 0.22)):
            a = HC + HK * V((x0, -0.18, -0.09))
            pts = [a, a + V((0, -0.03, -0.06)), a + V((x0 * 0.2, -0.03, -0.14)), a + V((x0 * 0.3, -0.02, -L))]
            sweep(drool, pts, [0.03, 0.026, 0.02, 0.012], BILE, None, sides=6)
        d = drool.build(); K.soft_weights(d, ['head', 'chest'])
        return [o, o2, d]
    # The butcher's tongue: thick and round, lolling out over the underbite.
    a = HC + HK * V((0.01, -0.17, -0.04))
    sweep(p, [a, a + V((0.0, -0.05, -0.02)), a + V((0.01, -0.08, -0.07)), a + V((0.02, -0.075, -0.12))],
          [0.034, 0.04, 0.038, 0.03], TONGUE, 'head', sides=8)
    o2 = p.build(); K.rigid(o2, 'head')
    return [o, o2]
head_b = head('abom_head', False)
head_s = head('abomspewer_head', True)

# ---- Chains: round each wrist, and slung across the chest from the left shoulder to the right hip ----
chains = Part('abom_chains')
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    c = la.lerp(le, 0.82); ax = (le - la).normalized(); u, w = K.frame(ax)
    ring = [c + (u * math.cos(a) + w * math.sin(a)) * 0.205 for a in np.linspace(0, 2 * math.pi, 15)]
    link_chain(chains, ring, lambda p: f'lowerarm.{side}')
sling = []
for i in range(12):
    t = i / 11
    x = 0.34 - 0.62 * t; z = CT.z - 0.02 - (CT.z - HP.z + 0.1) * t
    loc, n = front(x, z)
    if loc: sling.append(loc + n * 0.025)
link_chain(chains, sling, lambda p: None)
chains = chains.build()
for o_ in (chains,):
    # (the wrist rings already rigid; the sling soft on the trunk)
    vs = [v.index for v in chains.data.vertices if not any(g.weight > 0 for g in v.groups)]
    tmp = {}
    for nm in TRUNK:
        tmp[nm] = chains.vertex_groups.get(nm) or chains.vertex_groups.new(name=nm)
    for vi in vs:
        p = chains.data.vertices[vi].co
        ws = sorted(((1 / (K.dist_seg(p, bh(nm), bt(nm)) ** 4 + 1e-6), nm) for nm in TRUNK), reverse=True)[:2]
        tot = sum(w for w, _ in ws)
        for w, nm in ws: tmp[nm].add([vi], w / tot, 'REPLACE')

# ---- The Butcher's kit: a cleaver in the right fist, a meat hook in the left, a third arm out of the back ----
def slot(side):
    M = rig.matrix_world @ rig.data.bones[f'handslot.{side}'].matrix_local
    o = M.translation.copy(); fwd = M.col[1].xyz.normalized()
    down = V((0, 0, -1)); down = (down - fwd * down.dot(fwd)).normalized()
    return o, fwd, down
kit = Part('abom_kit')
o, fwd, down = slot('r')
print('SLOT r', tuple(o), 'fwd', tuple(fwd))
sweep(kit, [o - fwd * 0.14, o + fwd * 0.2], [0.034, 0.036], WOOD, 'hand.r', sides=7)                    # the haft
out_ = fwd.cross(down) if fwd.cross(down).x < 0 else -fwd.cross(down)   # (the edge outward, away from the body)
slab(kit, o + fwd * 0.14 - out_ * 0.05, fwd, out_, 0.52, 0.34, 0.045, METAL, 'hand.r',
     shape=lambda f: 1.0 + 0.15 * f)                                                                     # the cleaver
o, fwd, down = slot('l')
sweep(kit, [o - fwd * 0.12, o + fwd * 0.12], [0.03, 0.032], WOOD, 'hand.l', sides=7)
S = o + fwd * 0.12
pts = [S, S + fwd * 0.22]
C = S + fwd * 0.22 + down * 0.17
for k in range(1, 9):
    a = math.pi / 2 - k * math.radians(27)
    pts.append(C + fwd * (0.17 * math.cos(a)) - down * (0.17 * math.sin(a)))
pts.append(pts[-1] + (pts[-1] - pts[-2]) * 0.3 - down * 0.04)
rad = [0.032, 0.032] + [0.032 - 0.003 * k for k in range(1, 9)] + [0.0]
sweep(kit, pts, rad, METAL, 'hand.l', sides=7)                                                          # the meat hook
kit = kit.build()

# The third arm: out of the upper back behind the left shoulder, bent up, a cleaver held high.
am, amo = K.family('abom_arm3', 0.018)
root = CH.lerp(CT, 0.75) + V((0.3, 0.25, 0.04))
elbow = root + V((0.14, 0.12, 0.2))
wrist = elbow + V((-0.04, -0.1, 0.24))
B(am, root, 0.1, 1.0, 1.0, 1.0)
K.tube(am, root, elbow, 0.08, 0.07, 5)
B(am, elbow, 0.075, 1.0, 1.0, 1.0)
K.tube(am, elbow, wrist, 0.07, 0.085, 5)
B(am, wrist + V((0, 0, 0.04)), 0.08, 1.0, 1.1, 1.1, stiff=3.0)
arm3 = K.to_mesh(amo, 'abom_arm3', voxel=0.016, ratio=0.1)
K.rigid(arm3, 'chest')
k3 = Part('abom_kit3')
hf = V((0, -1, 0.5)).normalized()
hc = wrist + V((0, 0, 0.05))
sweep(k3, [hc - hf * 0.1, hc + hf * 0.14], [0.025, 0.027], WOOD, 'chest', sides=7)
slab(k3, hc + hf * 0.09, hf, V((0, -0.4, -1)), 0.36, 0.24, 0.04, METAL, 'chest', shape=lambda f: 1.0 + 0.15 * f)
k3 = k3.build()

# ---- The Spewer's pustules: swollen boils of bile over the back and shoulders ----
pus = Part('abomspewer_pustules')
for k in range(11):
    x = R.uniform(-0.45, 0.45); z = R.uniform(SP.z + 0.1, CT.z + 0.05)
    loc, n = K.hit(tree, V((x, 2, z)), V((0, -1, 0)))
    if not loc: continue
    r = R.uniform(0.045, 0.075)
    K.ellipsoid(pus, loc + n * r * 0.1, (r, r, r * 0.8), BILE, None, rot=n.to_track_quat('Z', 'Y'), seg=8, rings=5, g=0.5)
pus = pus.build(); K.soft_weights(pus, TORSO, t0=T0)

COMMON = [body] + legs + [gutbits, chains]
ROLES = {
    'abomination': [guts_b] + head_b + [kit, arm3, k3],
    'abomspewer': [guts_s] + head_s + [pus],
}
parts = COMMON + [o for v in ROLES.values() for o in v]
for role, ps in ROLES.items():
    print("TRIS", role, sum(K.tris(o) for o in COMMON + ps), {o.name: K.tris(o) for o in COMMON + ps})

# ---- Paint -----------------------------------------------------------------------------------------------------------
PAL = {
    # The Butcher: pale lavender-grey hides (Classic's old abomination, the Patchwork Horror), patches of pink and grey-
    # green, dark plum seams, raw red guts, yellow teeth.
    'abomination': dict(skin=rgb(196, 182, 196), hides=[rgb(206, 170, 176), rgb(170, 160, 190), rgb(178, 186, 168), rgb(214, 204, 210)],
                        light=rgb(236, 228, 236), dark=rgb(104, 82, 108), seam=rgb(54, 26, 44), thread=rgb(30, 16, 24),
                        wound=rgb(70, 10, 22), gut=rgb(196, 64, 86), gut_l=rgb(240, 140, 150), gut_d=rgb(110, 20, 40),
                        eye=rgb(250, 214, 90), bile=rgb(120, 230, 60), bile_l=rgb(220, 255, 150)),
    # The Spewer: sallow yellow-green hides (Patchwerk, Turgid, the Sludge Belchers), olive and grey patches, dark
    # green-purple seams, the wound and boils full of glowing bile.
    'abomspewer': dict(skin=rgb(158, 178, 112), hides=[rgb(176, 184, 104), rgb(132, 160, 112), rgb(170, 160, 128), rgb(188, 200, 140)],
                       light=rgb(214, 230, 168), dark=rgb(70, 84, 52), seam=rgb(46, 34, 48), thread=rgb(24, 16, 26),
                       wound=rgb(40, 70, 10), gut=rgb(120, 230, 50), gut_l=rgb(220, 255, 150), gut_d=rgb(40, 110, 20),
                       eye=rgb(180, 255, 90), bile=rgb(120, 230, 50), bile_l=rgb(220, 255, 150)),
}


def voronoi(pos, scale, seed):
    """F2 - F1 of a 3D Voronoi (the seams between hides) and a random value per cell (which hide)."""
    g = np.random.default_rng(seed)
    P = pos * scale; ip = np.floor(P).astype(np.int32)
    f1 = np.full(P.shape[:2], 9.0, np.float32); f2 = np.full(P.shape[:2], 9.0, np.float32)
    tone = np.zeros(P.shape[:2], np.float32); lat = g.random((16, 16, 16, 4)).astype(np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = ip + np.array([dx, dy, dz], np.int32)
                L = lat[c[..., 0] % 16, c[..., 1] % 16, c[..., 2] % 16]
                d = np.sqrt(((c + L[..., :3] - P) ** 2).sum(-1))
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d)); tone = np.where(near, L[..., 3], tone); f1 = np.minimum(f1, d)
    return (f2 - f1) / scale, tone


def paint(Pt, C, spewer):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    up = np.clip(nrm[..., 2:3], -1, 1)
    n1 = fbm(pos, 3.0, 3, 3)[..., None]; n2 = fbm(pos, 9.0, 3, 4)[..., None]
    # The hides: each Voronoi cell a different dead skin, joined by dark seams with stitches across them.
    e, tone = voronoi(pos, 1.7, 5); e = e[..., None]; tone = tone[..., None]
    hides = np.stack(C['hides'])
    hi = np.clip((tone * len(hides)).astype(int), 0, len(hides) - 1)[..., 0]
    skin = mix(C['skin'], hides[hi], 0.6)
    skin = mix(skin, C['light'], np.clip(up, 0, 1) * 0.35 + (n1 - 0.5) * 0.3)
    skin = mix(skin, C['dark'], np.clip(-up, 0, 1) * 0.45 + ss(0.55, 0.85, n2) * 0.18)
    # Bruised blotches and veins.
    skin = mix(skin, C['dark'], ss(0.68, 0.8, fbm(pos, 4.0, 2, 8)[..., None]) * 0.22)
    seam = ss(0.012, 0.004, e)
    # (stitches: short dark ticks crossing the seam, every few centimetres along it)
    holes = np.sin(x * 150.0) * np.sin(y * 150.0) * np.sin(z * 150.0)
    tick = (np.abs(holes) > 0.3) & (e < 0.022) & (e > 0.01)
    skin = mix(skin, C['seam'], seam * 0.85)
    skin = mix(skin, C['light'], (ss(0.03, 0.016, e) * ss(0.008, 0.016, e)) * 0.25)   # (the puckered lip of the seam)
    skin = np.where(tick, mix(skin, C['thread'], 0.85), skin)
    # The gash on the belly: raw and dark inside, a bloody rim.
    wx = (x - WOUND.x) / 0.22; wz = (z - WOUND.z) / 0.36
    wd = np.sqrt(wx ** 2 + wz ** 2)
    inside = ss(1.05, 0.85, wd) * ss(BELLY.y, BELLY.y - 0.1, y)
    rim = ss(1.35, 1.0, wd) * (1 - inside) * ss(BELLY.y, BELLY.y - 0.1, y)
    skin = mix(skin, C['gut_d'], rim * 0.7)
    skin = mix(skin, C['wound'], inside)
    skin = skin * (0.5 + 0.5 * ao)
    headc = mix(C['skin'], C['light'], np.clip(up, 0, 1) * 0.35) * (0.55 + 0.45 * ao)
    headc = mix(headc, C['dark'], np.clip(-up, 0, 1) * 0.5)
    headc = mix(headc, C['seam'], seam * 0.85); headc = np.where(tick, mix(headc, C['thread'], 0.85), headc)
    gut = mix(C['gut_d'], C['gut'], ss(0.2, 0.8, ao)); gut = mix(gut, C['gut_l'], np.clip(up, 0, 1) * 0.5 * ss(0.4, 0.7, n2))
    rib = mix(rgb(150, 130, 100), rgb(236, 224, 190), ss(0.2, 0.8, ao)) * (0.7 + 0.3 * np.clip(up + 0.5, 0, 1))
    metal = mix(rgb(70, 70, 80), rgb(140, 140, 150), np.clip(up, 0, 1) * 0.6 + 0.2)
    metal = mix(metal, rgb(120, 60, 30), ss(0.55, 0.75, n2) * 0.6)        # rust
    metal = mix(metal, rgb(230, 230, 236), ss(0.75, 0.98, g) * 0.8)       # the edge, honed bright
    metal = metal * (0.6 + 0.4 * ao)
    tooth = mix(rgb(150, 120, 50), rgb(236, 214, 130), ss(0.2, 0.9, g))
    nail = rgb(200, 180, 150) * np.ones_like(skin)
    tongue = mix(rgb(110, 40, 70), rgb(200, 90, 130), np.clip(up, 0, 1) * 0.6 + 0.3)
    wood = mix(rgb(70, 44, 26), rgb(130, 90, 56), n2) * (0.7 + 0.3 * ao)
    chain = mix(rgb(60, 60, 68), rgb(170, 170, 180), np.clip(up, 0, 1) * 0.8) * (0.55 + 0.45 * ao)
    chain = mix(chain, rgb(110, 60, 30), ss(0.6, 0.8, n1) * 0.5)
    bile = mix(C['bile'], C['bile_l'], ss(0.3, 0.9, np.clip(up, 0, 1) + (n2 - 0.5)))
    mouth = rgb(30, 8, 16) * np.ones_like(skin)
    col = skin
    Sx = lambda k: (pid == k)[..., None]
    col = np.where(Sx(HEADP), headc, col); col = np.where(Sx(GUT), gut, col); col = np.where(Sx(RIB), rib, col)
    col = np.where(Sx(METAL), metal, col); col = np.where(Sx(TOOTH), tooth, col); col = np.where(Sx(NAIL), nail, col)
    col = np.where(Sx(TONGUE), tongue, col); col = np.where(Sx(WOOD), wood, col); col = np.where(Sx(CHAIN), chain, col)
    col = np.where(Sx(BILE), bile, col); col = np.where(Sx(MOUTH), mouth, col)
    col = np.where(Sx(EYE), C['eye'] * np.ones_like(col), col)
    if spewer:  # bile pooling in the gash's depths
        col = np.where(Sx(BODY) & (inside[..., 0:1] > 0.5), mix(col, C['bile'] * 0.7, 0.8), col)
    return col


# (the Spewer's own parts moved aside while baking, so the ambient occlusion doesn't see the two forms' heads, guts and
# kit inside each other; the position bake is in object space, so it is unchanged)
for o in ROLES['abomspewer']: o.location.x += 6
for o in ROLES['abomination']: o.location.x -= 6
P = K.bake(parts, ao=True)
for o in ROLES['abomspewer']: o.location.x -= 6
for o in ROLES['abomination']: o.location.x += 6
for o in parts:
    if 'mask' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['mask'])
for role in ROLES:
    K.save_tex(paint(P, PAL[role], role == 'abomspewer'), f'{OUT}/{role}_texture.png')

rig.data.pose_position = 'POSE'
for o in parts: K.bind(o)
for role, ps in ROLES.items():
    shown = COMMON + ps
    K.materials(role, shown, f'{OUT}/{role}_texture.png', {'': ([BODY, HEADP, GUT, RIB, METAL, TOOTH, NAIL, TONGUE, WOOD, CHAIN, MOUTH], 0, None),
                                                          '_glow': ([EYE, BILE], 0.6 if role == 'abomspewer' else 0.3, None)})
    if role == 'abomination':
        bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/abomination.blend')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in shown: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{role}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
    print('WROTE', f'{OUT}/{role}.glb', 'triangles', sum(K.tris(o) for o in shown))
