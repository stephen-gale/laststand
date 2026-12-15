# Builds the red canyons' chimaeras (models/chimaera source GLB) in Blender, headless: the old world's two-headed
# winged beasts of Stonetalon, Feralas and Winterspring, always on the wing. Neither pack has the body plan (KayKit has
# no beasts at all; Quaternius has no two-headed or winged quadruped), so this is new geometry on a rig of its own,
# with its own clips, using the dragon kit's loft, wing, weighting, baking and keying helpers (dragonkit.py), as the
# vulture does.
#
# What makes it read as a chimaera at phone distance, from the old world's (reference brief: models branch
# mobs/chimaera/reference-brief.md):
#   - two long, narrow, pale goat-skull heads side by side on short necks, jaws open on rows of teeth, glowing eyes,
#     each with a long ridged horn swept back and up off the skull, and small swept ears;
#   - a big shaggy black mane over the shoulders and up both necks, in thick clumps;
#   - a lean lion's body, orange scaled hide on the back, cream fur on the chest, belly and legs, big pale paws with
#     dark hooked talons, dangling under it as it hovers;
#   - broad wings held wide, a thick leading arm, the membrane gold paling to the middle and veined in cells, the
#     trailing edge dark and ragged;
#   - a long thin whip of a tail, dark maroon and banded, with a blade at its tip.
#
#   python scripts/blender/chimaera.py <out dir>
#
# Writes <out>/chimaera.glb (Idle, Fly, Bite, Hit, Death), <out>/chimaera.blend, <out>/chimaera_texture.png, and the
# other palettes painted on the same layout: <out>/chimaera-variant-a_texture.png (Feralas green) and
# <out>/chimaera-variant-b_texture.png (Winterspring's Chillwind: blue mane, white fur, icy wings).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from dragonkit import (Part, loft, cone, wing, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser,
                       merge, export, resample, keyed, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians

# Regions (the 'reg' UV's u, as region / 16)
# (the membrane, wing arm and horn numbered as the dragon kit's, whose wing() paints them so)
R_HIDE, R_FUR, R_HEAD, R_JAW, R_MEMBRANE, R_SPAR, R_HORN, R_TOOTH, R_SPIKE, R_MOUTH = range(10)
R_MANE, R_CLAW = 11, 12

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
# Built as it hovers: the body high, the legs hanging, the talons just off the ground.
J = dict(
    hips=(0, 0.6, 1.55), mid=(0, 0.05, 1.62), chest=(0, -0.5, 1.72), front=(0, -0.8, 1.8),
    # the left neck (mirrored for the right): out of the chest's front corner, up and forward
    neck=[(0.12, -0.6, 1.8), (0.22, -0.88, 2.0), (0.28, -1.1, 2.1)],
    head_dir=(0.05, -1, -0.2), head_len=0.52,
    jaw=((0.285, -1.2, 2.0), (0.305, -1.56, 1.76)),   # (gaping, as the old world's always are)
    tail=[(0, 0.6, 1.55), (0, 1.05, 1.42), (0, 1.5, 1.18), (0, 1.9, 0.9), (0, 2.25, 0.62), (0, 2.55, 0.42), (0, 2.8, 0.3)],
    # the legs hang under it, drawn up a little as it hovers
    back_leg=[(0.26, 0.55, 1.45), (0.34, 0.2, 1.12), (0.34, 0.47, 0.8), (0.34, 0.37, 0.58), (0.34, 0.22, 0.52)],
    front_leg=[(0.27, -0.5, 1.5), (0.33, -0.44, 1.17), (0.33, -0.7, 0.93), (0.33, -0.78, 0.76), (0.33, -0.93, 0.68)],
    # the left wing: shoulder, elbow, wrist; the fingers' tips; where its trailing edge meets the body
    wing=[(0.26, -0.32, 2.0), (1.05, -0.2, 2.42), (1.95, -0.22, 2.6)],
    fingers=[(3.15, 0.02, 2.55), (2.95, 0.8, 2.12), (2.35, 1.2, 1.86), (1.5, 1.18, 1.76)],
    wing_attach=(0.3, 0.75, 1.68),
)
# The heads drawn bigger than life (HS), so the two skulls and their horns read from the game's camera: built life
# size about the head's base, then scaled; the jaw's joint scaled with them.
HS = 1.3
JAW_LIFE = J['jaw']
J['jaw'] = tuple(tuple(V(J['neck'][-1]) + (V(p) - V(J['neck'][-1])) * HS) for p in JAW_LIFE)

def make_rig():
    arm = bpy.data.armatures.new('Chimaera_Rig'); rig = bpy.data.objects.new('Chimaera_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', J['hips'], J['mid'], 'root'); bone('chest', J['mid'], J['chest'], 'hips')
    tl = J['tail']; prev = 'hips'
    for i in range(len(tl) - 1):
        bone(f'tail_{i}', tl[i], tl[i + 1], prev); prev = f'tail_{i}'
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        nk = J['neck']
        bone(f'neck0.{s}', m(nk[0]), m(nk[1]), 'chest'); bone(f'neck1.{s}', m(nk[1]), m(nk[2]), f'neck0.{s}')
        he = V(nk[2]) + V(J['head_dir']).normalized() * J['head_len']
        bone(f'head.{s}', m(nk[2]), m(tuple(he)), f'neck1.{s}')
        bone(f'jaw.{s}', m(J['jaw'][0]), m(J['jaw'][1]), f'head.{s}')
        L = J['back_leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'foot.{s}', m(L[2]), m(L[3]), f'shin.{s}'); bone(f'toe.{s}', m(L[3]), m(L[4]), f'foot.{s}')
        F = J['front_leg']
        bone(f'upperarm.{s}', m(F[0]), m(F[1]), 'chest'); bone(f'forearm.{s}', m(F[1]), m(F[2]), f'upperarm.{s}')
        bone(f'hand.{s}', m(F[2]), m(F[3]), f'forearm.{s}'); bone(f'fingers.{s}', m(F[3]), m(F[4]), f'hand.{s}')
        W = J['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        for i, tip in enumerate(J['fingers']):
            bone(f'finger{i}.{s}', m(W[2]), m(tip), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the head (the left one; mirrored for the right)
HB = V(J['neck'][-1]); HD = V(J['head_dir']).normalized(); HL = J['head_len']
UP = HD.cross(V(1, 0, 0)).normalized()
if UP.z < 0: UP = -UP
SIDE = UP.cross(HD).normalized()
if SIDE.x < 0: SIDE = -SIDE
# A deep, high-browed skull tapering to a snout that hooks down at the tip, as the old world's chimaeras' do
HEAD_R = [(-0.16, (0.1, 0.12)), (-0.04, (0.135, 0.16)), (0.12, (0.135, 0.152)), (0.3, (0.105, 0.11)), (0.5, (0.074, 0.084)),
          (0.75, (0.06, 0.068)), (0.92, (0.05, 0.058)), (1.0, (0.038, 0.045)), (1.03, (0.018, 0.02))]
HEAD_LIFT = [(-0.2, 0.0), (0.1, 0.045), (0.5, 0.02), (0.85, -0.012), (1.05, -0.065)]
JAW_R = [(0.0, (0.085, 0.05)), (0.3, (0.075, 0.042)), (0.7, (0.058, 0.034)), (0.93, (0.045, 0.028)), (1.0, (0.025, 0.016))]
NSQ, FLAT = 2.6, 0.3
EYE_AT = 0.2   # fraction along the head

def sq(th, fl=FLAT, top=0.0):
    c, s_ = math.cos(th), math.sin(th)
    k = (abs(c) ** NSQ + abs(s_) ** NSQ) ** (-1 / NSQ)
    if c < 0: k *= 1 - fl * abs(c) ** 2
    else: k *= 1 - top * c ** 2
    return k
def hpt(f): return HB + HD * (HL * f) + UP * keyed(HEAD_LIFT, f)
def surf(f, th, X=1, keys=None, centre=None, fl=FLAT, top=0.0):
    rx, rz = keyed(keys or HEAD_R, f)
    c = centre if centre is not None else hpt(f)
    k = sq(th, fl, top)
    return c + UP * (math.cos(th) * rz * k) + SIDE * (X * math.sin(th) * rx * k)

def big(p): return HB + (V(p) - HB) * HS
def eye_centre(X):
    rx, rz = keyed(HEAD_R, EYE_AT)
    return big(hpt(EYE_AT) + SIDE * (X * rx * 0.86) + UP * (rz * 0.38))

def head_parts():
    head = Part('Head', smooth=True, subdiv=True)
    loft(head, [hpt(f) for f, _ in HEAD_R], [r for _, r in HEAD_R], R_HEAD, ['head.L', 'neck1.L'], sides=14, up=tuple(UP),
         bulge=lambda i, th: sq(th))
    j0, j1 = V(JAW_LIFE[0]), V(JAW_LIFE[1])
    def jpt(g): return j0 + (j1 - j0) * g
    loft(head, [jpt(f) for f, _ in JAW_R], [r for _, r in JAW_R], R_JAW, ['jaw.L'], sides=10, up=tuple(UP),
         bulge=lambda i, th: sq(th, 0.1, 0.45))
    # brows: a heavy ridge over each eye, so the face scowls
    rx, rz = keyed(HEAD_R, EYE_AT)
    for X in (1, -1):
        e = HB + (eye_centre(X) - HB) / HS
        pts = [e + HD * 0.09 + UP * 0.01 - SIDE * X * 0.03, e + HD * 0.03 + UP * 0.035,
               e - HD * 0.03 + UP * 0.045 + SIDE * X * 0.008, e - HD * 0.09 + UP * 0.03 - SIDE * X * 0.02]
        loft(head, pts, [0, (0.022, 0.018), (0.025, 0.02), 0], R_HEAD, ['head.L'], sides=8, up=tuple(UP), s0=0.0, s1=0.2)
    # nostrils: two knobs at the snout's end
    for X in (1, -1):
        c = surf(0.94, math.pi * 0.22, X)
        loft(head, [c - HD * 0.025, c, c + HD * 0.02], [0, (0.022, 0.018), 0], R_HEAD, ['head.L'], sides=8, up=tuple(UP),
             s0=0.0, s1=0.2)
    for i, c in enumerate(head.cand):
        head.fixed[i] = {'jaw.L': 1.0} if c == ['jaw.L'] else ({'head.L': 1.0} if c == ['head.L'] else None)
    sharp = Part('HeadSharp', smooth=True)
    # teeth: a row down each side of the upper jaw, a fang at the front; the lower jaw's set between them
    jl2 = (j1 - j0).length_squared
    for f, w in ((0.42, 0.028), (0.52, 0.03), (0.62, 0.032), (0.72, 0.034), (0.82, 0.036), (0.93, 0.055)):
        for X in (1, -1):
            root = surf(f, math.pi * 0.66, X)
            cone(sharp, root + UP * w * 0.25, root - UP * w + HD * w * 0.15, w * 0.32, ['head.L'], region=R_TOOTH, sides=4, n=3)
            g = max(0.05, min(0.97, ((hpt(f) - j0).dot(j1 - j0)) / jl2 - 0.05))
            root = surf(g, math.pi * 0.3, X, keys=JAW_R, centre=jpt(g), fl=0.1, top=0.45)
            cone(sharp, root - UP * w * 0.2, root + UP * w * 0.75 + HD * w * 0.1, w * 0.28, ['jaw.L'], region=R_TOOTH, sides=4, n=3)
    # the horns: one each side, off the top of the skull behind the eyes, long and ridged, swept back and up and
    # curling out at the tips (the chimaera's signature)
    for X in (1, -1):
        root = hpt(0.0) + SIDE * (X * 0.07) + UP * 0.12
        tip = root - HD * 0.5 + UP * 0.38 + SIDE * (X * 0.12)
        cone(sharp, root, tip, 0.048, ['head.L'], region=R_HORN, sides=7, n=8, bend=UP * 0.22 + HD * 0.12 + SIDE * X * -0.03)
        # the ears: big, pointed and flat, standing out sideways under the horns
        er = hpt(-0.04) + SIDE * (X * 0.12) + UP * 0.05
        cone(sharp, er, er - HD * 0.12 + SIDE * X * 0.3 + UP * 0.07, 0.065, ['head.L'], region=R_HEAD, sides=6, n=5, flat=0.35,
             up=tuple(UP))
        # the whiskers: a long thin feeler from each side of the snout, trailing down from the mouth
        w0 = surf(0.9, math.pi * 0.5, X)
        pts = [w0, w0 + HD * 0.08 - UP * 0.04 + SIDE * X * 0.07, w0 + HD * 0.12 - UP * 0.16 + SIDE * X * 0.15,
               w0 + HD * 0.1 - UP * 0.3 + SIDE * X * 0.22]
        loft(sharp, pts, [(0.012, 0.012), (0.009, 0.009), (0.007, 0.007), 0], R_TOOTH, ['head.L'], sides=5, cap1=False)
    # the cheek fringe: a few spiky locks of the mane flaring back from under the jaw's hinge
    for X in (1, -1):
        for k, (dz, L) in enumerate(((0.0, 0.16), (-0.05, 0.22), (-0.1, 0.2), (-0.15, 0.16))):
            r0 = hpt(0.05) + SIDE * (X * 0.11) + UP * (dz - 0.04)
            cone(sharp, r0, r0 - HD * L + SIDE * X * L * 0.5 + UP * (dz * 0.8), 0.035, ['head.L'], region=R_MANE, sides=5, n=4)
    for i, c in enumerate(sharp.cand):
        sharp.fixed[i] = {c[0]: 1.0}
    for part in (head, sharp):
        part.verts = [big(v) for v in part.verts]
    return [(head, True, 0), (sharp, True, 0)]

# ---------------------------------------------------------------- the body
def body_parts():
    parts = []
    tailb = [f'tail_{i}' for i in range(len(J['tail']) - 1)]
    trunk = Part('Trunk', smooth=True, subdiv=True)
    spine = list(reversed(J['tail'])) + [J['mid'], J['chest'], J['front']]
    path, fr = resample(spine, 34)
    TR = [(0, (0.022, 0.022)), (0.1, (0.035, 0.035)), (0.3, (0.05, 0.052)), (0.5, (0.075, 0.08)), (0.6, (0.12, 0.13)),
          (0.645, (0.24, 0.26)), (0.7, (0.36, 0.38)), (0.77, (0.34, 0.36)), (0.84, (0.31, 0.36)), (0.91, (0.39, 0.45)),
          (0.965, (0.35, 0.4)), (1.0, (0.18, 0.2))]
    loft(trunk, path, [keyed(TR, f) for f in fr], R_HIDE, ['hips', 'chest'] + tailb, sides=14)
    parts.append((trunk, False, 0))
    # the tail: spines down its top, and a blade at its tip
    sharp = Part('TailSharp', smooth=True)
    for k in range(9):
        f = 0.16 + 0.05 * k
        i = min(range(len(fr)), key=lambda q: abs(fr[q] - f))
        c = path[i]; rr = keyed(TR, f)
        d = (path[i + 1] - path[i - 1]).normalized()
        nup = (V(0, 0, 1) - d * d.z).normalized()
        root = c + nup * rr[1] * 0.7
        cone(sharp, root, root + nup * (0.07 + 0.006 * k) + d * -0.05, 0.03, tailb, region=R_SPIKE, sides=4, n=3, flat=0.4,
             up=tuple(d))
    t5, t6 = V(J['tail'][-2]), V(J['tail'][-1]); td = (t6 - t5).normalized()
    loft(sharp, [t6 - td * 0.06, t6 + td * 0.06, t6 + td * 0.2, t6 + td * 0.34, t6 + td * 0.42],
         [(0.035, 0.03), (0.11, 0.028), (0.1, 0.024), (0.055, 0.016), 0], R_SPIKE, [tailb[-1]], sides=8, up=(1, 0, 0), cap1=False)
    for i, c in enumerate(sharp.cand):
        if c == [tailb[-1]]: sharp.fixed[i] = {tailb[-1]: 1.0}
    parts.append((sharp, False, 0))
    # the necks (the left; mirrored): shaggy, the mane growing up them to the skull
    neck = Part('Neck', smooth=True, subdiv=True)
    nk = [V(p) for p in J['neck']]
    npath = [V(0.05, -0.45, 1.74), nk[0], (nk[0] + nk[1]) / 2, nk[1], (nk[1] + nk[2]) / 2, nk[2], nk[2] + HD * 0.08]
    loft(neck, npath, [(0.2, 0.22), (0.19, 0.21), (0.165, 0.18), (0.15, 0.16), (0.14, 0.15), (0.13, 0.14), (0.12, 0.13)],
         R_MANE, ['chest', 'neck0.L', 'neck1.L', 'head.L'], sides=12, bulge=lambda i, th: 1 + 0.07 * math.sin(th * 7 + i))
    parts.append((neck, True, 0))
    # the mane: a great shaggy hump over the shoulders, both necks' roots buried in it, and thick clumps of hair
    # standing out of it and up the necks, all raked back
    mane = Part('Mane', smooth=True, subdiv=True)
    mp = [V(0, 0.05, 1.82), V(0, -0.25, 1.9), V(0, -0.55, 1.96), V(0, -0.78, 1.95), V(0, -0.9, 1.88)]
    loft(mane, mp, [(0.2, 0.12), (0.36, 0.3), (0.46, 0.38), (0.42, 0.34), (0.22, 0.2)], R_MANE,
         ['hips', 'chest', 'neck0.L', 'neck0.R'], sides=16, bulge=lambda i, th: 1 + 0.09 * math.sin(th * 9 + i * 1.7))
    parts.append((mane, False, 0))
    tufts = Part('ManeTufts', smooth=True)
    back = V(0, 1, 0)
    for ring, (y, n, rr, L) in enumerate(((-0.82, 9, (0.38, 0.3), 0.3), (-0.55, 11, (0.44, 0.36), 0.36),
                                          (-0.25, 9, (0.34, 0.28), 0.32), (0.05, 5, (0.18, 0.12), 0.26))):
        for k in range(n):
            th = math.pi * (-0.75 + 1.5 * (k + 0.5 * (ring % 2)) / n)   # (over the top, down the sides; none underneath)
            o = V(math.sin(th), 0, math.cos(th))
            root = V(0, y, 1.9 - 0.05 * abs(y + 0.5)) + V(o.x * rr[0], 0, o.z * rr[1]) * 0.85
            tip = root + o * L * 0.45 + back * L + V(0, 0, -0.04)
            cone(tufts, root, tip, 0.085, ['chest', 'hips', 'neck0.L', 'neck0.R'], region=R_MANE, sides=6, n=4,
                 bend=o * 0.04)
    parts.append((tufts, False, 0))
    ntufts = Part('NeckTufts', smooth=True)
    for k in range(7):
        f = 0.15 + 0.12 * k
        c = nk[0] + (nk[2] - nk[0]) * f
        for th in (-0.8, 0.0, 0.8):
            o = V(math.sin(th) * 0.9 + 0.1, 0, math.cos(th)).normalized()
            root = c + o * 0.13
            cone(ntufts, root, root + o * 0.12 + back * 0.18, 0.05, ['neck0.L', 'neck1.L'], region=R_MANE, sides=5, n=3)
    parts.append((ntufts, True, 0))
    # the legs: big furry thighs and forelegs, broad paws, long dark hooked talons
    limbs = Part('Limbs', smooth=True, subdiv=True)
    claws = Part('Claws', smooth=True)
    BL, FL = J['back_leg'], J['front_leg']
    bl = [V(p) for p in BL]; fl = [V(p) for p in FL]
    loft(limbs, [bl[0] + V(-0.04, 0.02, 0.06)] + bl, [(0.19, 0.21), (0.24, 0.28), (0.16, 0.17), (0.1, 0.1), (0.12, 0.085),
         (0.1, 0.06)], R_FUR, ['hips', 'thigh.L', 'shin.L', 'foot.L', 'toe.L'], sides=10, up=(0, -1, 0))
    loft(limbs, [fl[0] + V(-0.04, 0, 0.08)] + fl, [(0.14, 0.16), (0.18, 0.21), (0.13, 0.13), (0.1, 0.1), (0.11, 0.08),
         (0.09, 0.055)], R_FUR, ['chest', 'upperarm.L', 'forearm.L', 'hand.L', 'fingers.L'], sides=10, up=(0, -1, 0))
    for leg, bone_, cl in ((bl, 'toe.L', 0.11), (fl, 'fingers.L', 0.1)):
        toe, ball = leg[-1], leg[-2]
        fwd = toe - ball; fwd.z = 0; fwd.normalize()
        for k in (-1, 0, 1):
            sd = V(fwd.y, -fwd.x, 0) * k * cl * 0.75
            root = toe + sd - fwd * cl * 0.3 + V(0, 0, cl * 0.1)
            cone(claws, root, root + fwd * cl * 1.1 + sd * 0.25 - V(0, 0, cl * 0.85), cl * 0.3, [bone_], region=R_CLAW,
                 sides=6, n=5, bend=fwd * cl * 0.35)
    claws.fixed = [{c[0]: 1.0} for c in claws.cand]
    parts += [(limbs, True, 0), (claws, True, 0)]
    # the wings
    P = dict(wing=J['wing'], fingers=J['fingers'], wing_attach=J['wing_attach'])
    mem = Part('Membrane'); spar = Part('Spars', smooth=True)
    wing(mem, spar, P, None, grid=(7, 5), sag=0.12, spar_r=(0.085, 0.04))
    parts += [(mem, True, 0.035), (spar, True, 0)]
    return parts

# ---------------------------------------------------------------- painting
PALETTES = {
    # Stonetalon's (the Fledgling Chimaera and the Matriarch): a black mane with a blue sheen, orange scaled hide,
    # cream fur, gold-orange wings with a maroon ragged edge, a dark maroon tail, pale tan heads, ivory horns.
    'chimaera': dict(mane=rgb(44, 46, 62), mane_d=rgb(12, 12, 20), mane_l=rgb(110, 118, 150),
                     hide=rgb(214, 104, 38), hide_d=rgb(120, 46, 20), hide_l=rgb(246, 160, 70),
                     fur=rgb(238, 220, 176), fur_d=rgb(170, 140, 100),
                     head=rgb(196, 164, 112), head_d=rgb(102, 70, 44), head_l=rgb(232, 206, 150),
                     mem=rgb(240, 160, 56), mem_l=rgb(255, 214, 120), mem_d=rgb(176, 84, 30), vein=rgb(150, 66, 26),
                     edge=rgb(92, 26, 22), spar=rgb(170, 80, 34), spar_d=rgb(90, 36, 20),
                     tail=rgb(112, 40, 40), tail_d=rgb(50, 16, 20),
                     horn=rgb(232, 214, 170), horn_d=rgb(96, 70, 48), tooth=rgb(250, 244, 222),
                     claw=rgb(40, 30, 28), claw_l=rgb(170, 150, 130), spike=rgb(70, 24, 26), mouth=rgb(118, 44, 52)),
    # Variant a, Feralas green (Prince Lakma's, the Kaldorei chimaerae): a teal mane, mint fur, green wings.
    'variant-a': dict(mane=rgb(30, 96, 96), mane_d=rgb(10, 36, 40), mane_l=rgb(90, 180, 170),
                      hide=rgb(70, 150, 90), hide_d=rgb(26, 70, 44), hide_l=rgb(140, 210, 140),
                      fur=rgb(200, 240, 210), fur_d=rgb(110, 160, 130),
                      head=rgb(170, 196, 180), head_d=rgb(70, 100, 90), head_l=rgb(220, 240, 226),
                      mem=rgb(110, 220, 150), mem_l=rgb(190, 255, 200), mem_d=rgb(40, 140, 90), vein=rgb(30, 110, 70),
                      edge=rgb(16, 60, 50), spar=rgb(50, 120, 90), spar_d=rgb(20, 60, 44),
                      tail=rgb(30, 80, 70), tail_d=rgb(10, 36, 32),
                      horn=rgb(226, 220, 180), horn_d=rgb(80, 74, 50), tooth=rgb(250, 248, 230),
                      claw=rgb(30, 36, 34), claw_l=rgb(150, 160, 150), spike=rgb(20, 50, 44), mouth=rgb(90, 20, 30)),
    # Variant b, Winterspring's Chillwind: a blue-black mane, white fur, pale icy wings with a dark teal edge.
    'variant-b': dict(mane=rgb(36, 62, 120), mane_d=rgb(10, 18, 44), mane_l=rgb(100, 140, 210),
                      hide=rgb(210, 214, 240), hide_d=rgb(120, 130, 180), hide_l=rgb(250, 250, 255),
                      fur=rgb(244, 240, 250), fur_d=rgb(170, 170, 200),
                      head=rgb(200, 206, 220), head_d=rgb(90, 100, 130), head_l=rgb(240, 244, 252),
                      mem=rgb(210, 220, 246), mem_l=rgb(246, 244, 255), mem_d=rgb(130, 150, 210), vein=rgb(100, 120, 180),
                      edge=rgb(24, 70, 90), spar=rgb(150, 170, 220), spar_d=rgb(60, 80, 140),
                      tail=rgb(30, 56, 110), tail_d=rgb(10, 20, 50),
                      horn=rgb(236, 230, 214), horn_d=rgb(90, 90, 110), tooth=rgb(252, 252, 246),
                      claw=rgb(30, 34, 50), claw_l=rgb(160, 170, 200), spike=rgb(24, 40, 90), mouth=rgb(70, 20, 50)),
}

def voronoi(xy, seeds):
    """Distances to the nearest and second nearest seed (for the membrane's cells)."""
    d1 = np.full(len(xy), 9.0, dtype=np.float32); d2 = np.full(len(xy), 9.0, dtype=np.float32)
    for s in seeds:
        d = np.sqrt(((xy - s) ** 2).sum(1))
        d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2

def paint(maps, PAL, face):
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t = par[..., 0], par[..., 1]
    nz = nor[..., 2]; aov = ao[..., 0]
    P3 = pos[..., :3]
    rng = np.random.default_rng(7)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) in (1, 2) else k
        return a * (1 - k) + b * k
    col = np.broadcast_to(PAL['hide'], (H, W, 3)).copy()
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2          # 0 on top, 1 underneath
    streak = 0.5 + 0.5 * np.sin(t * TAU * 23 + np.sin(s * 31) * 1.6)   # fur: strokes running along
    # -- the hide: the tail dark maroon and banded; the body orange-scaled on the back and flanks, cream fur beneath
    TAIL_END = 0.63
    scal_r = s * 70; row = np.floor(scal_r); fv = scal_r - row
    cu = t * 16 + 0.5 * (row % 2); fu = cu - np.floor(cu)
    sd = np.sqrt(((fu - 0.5) * 1.4) ** 2 + (fv * 0.9) ** 2)
    scale_sh = 0.82 + 0.2 * ss(0.1, 0.7, fv) - 0.16 * ss(0.5, 0.72, sd)
    hide = mx(PAL['hide'], PAL['hide_l'], ss(0.2, 0.6, round_) * 0.5)
    hide = mx(hide, PAL['hide_d'], (1 - ss(0.0, 0.3, round_)) * 0.55)
    hide = hide * scale_sh[..., None]
    fur = mx(PAL['fur'], PAL['fur_d'], (1 - streak) * 0.25)
    belly = ss(0.7, 0.84, round_ + 0.05 * np.sin(s * 90))
    hide = mx(hide, fur, belly)
    band = (s * 55) % 1.0
    tail = mx(PAL['tail'], PAL['tail_d'], ss(0.7, 0.95, band) * 0.7 + (1 - ss(0.0, 0.4, round_)) * 0.3)
    tail = mx(tail, PAL['hide_d'], ss(0.6, 1.0, round_) * 0.35)
    hide = mx(hide, tail, 1 - ss(TAIL_END - 0.03, TAIL_END + 0.02, s))
    col = np.where((reg == R_HIDE)[..., None], hide, col)
    # -- the mane: near black, a blue sheen in long strokes, the clumps' tips lit
    mane = mx(PAL['mane_d'], PAL['mane'], streak * 0.8 + 0.2)
    mane = mx(mane, PAL['mane_l'], ss(0.55, 1.0, streak) * ss(0.3, 1.0, s) * 0.45)
    col = np.where((reg == R_MANE)[..., None], mane, col)
    # -- the legs' fur: cream, darker toward the paws' undersides
    lf = mx(PAL['fur'], PAL['fur_d'], (1 - streak) * 0.3 + ss(0.75, 1.0, s) * 0.3)
    top = mx(PAL['hide'], PAL['hide_d'], (1 - ss(0.0, 0.35, round_)) * 0.4) * (0.88 + 0.12 * streak)[..., None]
    lf = mx(top, lf, ss(0.18, 0.42, s + 0.04 * np.sin(t * TAU * 5)))   # (the thighs and shoulders the hide's orange)
    col = np.where((reg == R_FUR)[..., None], lf, col)
    # -- the heads: pale bone-tan skin, darker over the crown and the back of the skull, a paler snout; a dark lip line,
    #    the mouth's inside dark, deep sockets round the eyes, the nostrils' holes
    hd = mx(PAL['head'], PAL['head_l'], ss(0.4, 1.0, s) * 0.5 * ss(0.3, 0.7, round_))
    hd = mx(hd, PAL['head_d'], (1 - ss(0.0, 0.35, round_)) * (1 - ss(0.2, 0.6, s)) * 0.6)
    hd = mx(hd, PAL['head_d'], (1 - ss(0.05, 0.4, round_)) * 0.5)   # (a darker stripe down the snout's top)
    ridge = ss(0.8, 0.95, (s * 9) % 1.0) * (1 - ss(0.0, 0.2, round_)) * ss(0.3, 0.5, s)
    hd = mx(hd, PAL['head_d'], ridge * 0.35)
    is_up = (reg == R_HEAD)
    hd = mx(hd, PAL['mouth'], (ss(0.8, 0.9, round_) * ss(0.25, 0.4, s)).astype(np.float32) * is_up)
    lip = (1 - ss(0.0, 0.04, np.abs(round_ - 0.68))) * ss(0.3, 0.42, s) * is_up
    hd = mx(hd, PAL['mouth'] * 0.8, lip * 0.8)
    hd = mx(hd, PAL['mouth'], (1 - ss(0.2, 0.32, round_)) * (reg == R_JAW))
    for e in face['eyes']:
        dd = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
        hd = mx(hd, PAL['head_d'] * 0.45, (1 - ss(face['eye_r'] * 0.8, face['eye_r'] * 1.6, dd)) * 0.9)
    for e in face['nose']:
        dd = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
        hd = mx(hd, PAL['mouth'] * 0.5, (1 - ss(0.012, 0.024, dd)))
    col = np.where(((reg == R_HEAD) | (reg == R_JAW))[..., None], hd, col)
    # -- the membranes: gold, paling to the middle, veined in cells like cracked plates, darker by the arm, the
    #    trailing edge dark and ragged with a few holes
    m = (reg == R_MEMBRANE)
    if m.any():
        xy = np.stack([np.abs(P3[..., 0][m]), P3[..., 1][m]], 1).astype(np.float32)
        sr = np.random.default_rng(11)
        gx, gy = np.meshgrid(np.arange(0.1, 3.4, 0.24), np.arange(-0.6, 1.5, 0.24))
        seeds = np.stack([gx.ravel(), gy.ravel()], 1) + sr.uniform(-0.09, 0.09, (gx.size, 2))
        d1, d2 = voronoi(xy, seeds.astype(np.float32))
        sv = s[m]; tv = t[m]
        base = mx(PAL['mem_d'], PAL['mem'], ss(0.0, 0.35, sv))
        mid = np.exp(-((sv - 0.55) / 0.25) ** 2)
        base = mx(base, PAL['mem_l'], mid * 0.55)
        vein = 1 - ss(0.008, 0.03, d2 - d1)
        base = mx(base, PAL['vein'], vein * 0.6)
        base = base * (0.92 + 0.08 * ss(0.0, 0.12, d1))[..., None]
        wob = 0.08 * np.sin(xy[:, 0] * 17 + xy[:, 1] * 5) + 0.05 * np.sin(xy[:, 1] * 29 - xy[:, 0] * 3)
        edge_k = ss(0.8, 0.86, sv + wob)
        hole = np.zeros_like(sv)
        for c in sr.uniform((0.6, -0.4), (3.0, 1.3), (28, 2)):
            dd = np.sqrt(((xy - c) ** 2).sum(1))
            hole = np.maximum(hole, 1 - ss(0.035, 0.06, dd))
        edge_k = np.maximum(edge_k, hole * ss(0.55, 0.75, sv))
        base = mx(base, PAL['edge'], edge_k * 0.92)
        col[m] = base
    # -- the wing's arm: the hide's dark, lit on top
    sp = mx(PAL['spar_d'], PAL['spar'], ss(0.5, 0.0, round_) * 0.8)
    col = np.where((reg == R_SPAR)[..., None], sp, col)
    # -- horns: dark at the root, pale to the tip, ringed with ridges
    hr = mx(PAL['horn_d'], PAL['horn'], ss(0.0, 0.7, s))
    hr = hr * (1 - 0.28 * ss(0.6, 0.9, (s * 11) % 1.0) * (s < 0.85))[..., None]
    col = np.where((reg == R_HORN)[..., None], hr, col)
    col = np.where((reg == R_TOOTH)[..., None], mx(PAL['tooth'] * 0.8, PAL['tooth'], ss(0.0, 0.6, s)), col)
    col = np.where((reg == R_CLAW)[..., None], mx(PAL['claw'], PAL['claw_l'], ss(0.5, 1.0, s) * 0.55), col)
    col = np.where((reg == R_SPIKE)[..., None], mx(PAL['spike'], PAL['tail'], ss(0.2, 0.9, s) * 0.5), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded; occlusion in the creases
    light = 0.8 + 0.28 * np.clip(nz, -1, 1)
    light = np.where(reg == R_MEMBRANE, 0.92 + 0.1 * np.abs(nz), light)
    occ = 0.45 + 0.55 * np.clip(aov, 0, 1) ** 1.1
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    """Saved at the game's 512 px (painted at 1024 first so the edges are clean); not cut to a few flat colours, which
    blotched the fur's and skin's soft gradients."""
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# ---------------------------------------------------------------- clips
DROP = 1.12   # how far it falls when it dies (its belly to the ground)

def key_clip(rig, name, frames, fn, poser):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for f in range(frames + 1):
        pose = fn(f / frames)
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            rots, off = pose.get(pb.name, ([], None))
            pb.rotation_quaternion = poser.q(pb.name, rots) if rots else (1, 0, 0, 0)
            pb.location = poser.loc(pb.name, off) if off is not None else V(0, 0, 0)
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if pb.name == 'root': pb.keyframe_insert('location', frame=f)
    return act

def clips(rig):
    poser = Poser(rig)
    nT = len(J['tail']) - 1; nF = len(J['fingers'])
    def wings(up, mid=0.0, fold=0.0, sweep=0.0):
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid)), (Z_, X * rad(25) * fold)], None)
            for i in range(nF):
                d[f'finger{i}.{s}'] = ([(Z_, X * rad(18 + 8 * i) * fold), (Y_, -X * rad(mid * 0.4))], None)
        return d
    def flap(ph, base, amp):
        """One beat at phase ph: the arm leading, the hand lagging; the wing folding a little on the upstroke."""
        rising = max(0.0, math.cos(ph))
        return wings(base + amp * math.sin(ph), amp * 0.45 * math.sin(ph - 0.9), 0.35 * rising, 8 * rising)
    def necks(pl, pr, yl=0.0, yr=0.0, jl=8.0, jr=8.0, hl=0.0, hr=0.0):
        d = {}
        for s, p, y, j, h in (('L', pl, yl, jl, hl), ('R', pr, yr, jr, hr)):
            d[f'neck0.{s}'] = ([(X_, rad(p) * 0.5), (Z_, rad(y) * 0.5)], None)
            d[f'neck1.{s}'] = ([(X_, rad(p) * 0.5), (Z_, rad(y) * 0.5)], None)
            d[f'head.{s}'] = ([(X_, rad(h))], None)
            d[f'jaw.{s}'] = ([(X_, rad(j))], None)
        return d
    def legs(back, front, curl=0.0, splay=0.0):
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'thigh.{s}'] = ([(Y_, -X * rad(splay)), (X_, rad(back))], None)
            d[f'shin.{s}'] = ([(X_, rad(-back * 0.4 - 0.25 * max(0.0, back - 60)))], None)
            d[f'toe.{s}'] = ([(X_, rad(curl))], None)
            d[f'upperarm.{s}'] = ([(Y_, -X * rad(splay)), (X_, rad(front))], None)
            d[f'forearm.{s}'] = ([(X_, rad(-front * 0.5))], None)
            d[f'fingers.{s}'] = ([(X_, rad(curl))], None)
        return d
    def tail(amp, ph, lift=0.0):
        return {f'tail_{i}': ([(Z_, rad(amp) * (0.35 + 0.15 * i) * math.sin(ph - i * 0.8)), (X_, rad(lift) * (1 - i / nT))], None)
                for i in range(nT)}
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    # Idle: hovering on two slow, deep beats a loop, rising on each downstroke, the legs swinging under it, the tail
    # whipping, the two heads looking about each its own way, the jaws working
    def idle(t):
        ph = TAU * 2 * t; q = TAU * t
        return merge(flap(ph, 8, 34), body(2 * math.sin(ph + 0.6), 0, 0.09 * math.sin(ph - 1.2)),
                     legs(5 * math.sin(ph - 2.0), -4 * math.sin(ph - 1.6), 10), tail(10, q * 2, 4 * math.sin(ph)),
                     necks(4 * math.sin(q + 1), 5 * math.sin(q + 2.5), 12 * math.sin(q), -10 * math.sin(q + 1.3),
                           12 + 9 * math.sin(q), 12 + 9 * math.sin(q + 2.2), -4 * math.sin(q), -4 * math.sin(q + 2)))
    key_clip(rig, 'Idle', 56, idle, poser)
    # Fly: leaning into it, quicker beats, the legs trailing behind
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 4, 40), body(12 + 2 * math.sin(ph), 0, 0.07 * math.sin(ph - 1.2)), legs(28, 30, 20),
                     tail(6, ph, 10), necks(-6, -6, 4, -4, 10, 14, -6, -6))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Bite: rearing up and back with the wings thrown high, both heads drawn back with their jaws gaping (to 45%), then
    # a lunge on a downstroke, the left head striking a beat before the right, the jaws snapping shut at 55%
    def bite(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.45) / 0.1))
        sl = sm((t - 0.43) / 0.1) * (1 - sm((t - 0.68) / 0.32))
        sr = sm((t - 0.47) / 0.1) * (1 - sm((t - 0.7) / 0.3))
        strike = max(sl, sr)
        jl = 10 + 38 * sm(t / 0.4) * (1 - sm((t - 0.49) / 0.05)) + 6 * sl
        jr = 10 + 38 * sm(t / 0.42) * (1 - sm((t - 0.53) / 0.05)) + 6 * sr
        return merge(wings(8 + 46 * wind - 34 * strike, 14 * wind - 20 * strike, 0.2 * wind, -6 * wind),
                     body(-14 * wind + 12 * strike, 0.22 * wind - 0.4 * strike, 0.16 * wind - 0.08 * strike),
                     legs(-10 * wind - 12 * strike, -30 * wind - 25 * strike, 20 * wind),
                     tail(14, TAU * t, 10 * wind),
                     necks(-30 * wind + 34 * sl, -30 * wind + 34 * sr, 6 * wind - 6 * sl, -6 * wind + 6 * sr, jl, jr,
                           -14 * wind + 10 * sl, -14 * wind + 10 * sr))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Hit: knocked back in the air, the wings flung up, both heads thrown back
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(8 + 28 * e, 12 * e, 0.1 * e), body(-16 * e, 0.25 * e, 0.06 * e, 6 * e), legs(14 * e, 18 * e, 15),
                     tail(14 * e, 1.0), necks(-24 * e, -18 * e, 14 * e, -20 * e, 8 + 26 * e, 8 + 30 * e, -10 * e, -12 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the beat fails and it drops out of the air onto its belly, rolling a little; the legs splay, the wings fall
    # open across the ground and the heads flop to it
    def death(t):
        k = sm(t / 0.5); k2 = sm((t - 0.3) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(8 + 26 * fl - 20 * k2, -4 * k2, 0.4 * k2, 4 * k2),
                     body(6 * k2, 0.05 * k2, -DROP * k, 7 * k2),
                     legs(125 * k, -80 * k, 20 * k2, 30 * k), tail(10 * (1 - k2), 1.5, 10 * k),
                     necks(18 * k2, 14 * k2, 28 * k2, -12 * k2, 8 + 20 * k2, 8 + 28 * k2, 4 * k2, 0))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
obs = []
for part, both, solid in body_parts() + head_parts():
    obs.append(build_part(part, rig, segs, tmp, False, solid))
    if both: obs.append(build_part(part, rig, segs, tmp, True, solid))
body = join(obs, 'Chimaera_Body')
RES = 1024
maps = bake_maps(body, RES)
EYES = [eye_centre(X) for X in (1, -1)]
eyes4 = EYES + [V(-e.x, e.y, e.z) for e in EYES]
noses = [big(surf(0.94, math.pi * 0.22, X) + HD * 0.012) for X in (1, -1)]
face = dict(eyes=[tuple(e) for e in eyes4], eye_r=0.03 * HS, nose=[tuple(n) for n in noses] + [(-n.x, n.y, n.z) for n in noses])
TEX = None
for key in ('chimaera', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key], face)
    img = save_png(col, f'{OUT}/{key if key == "chimaera" else "chimaera-" + key}_texture.png')
    if key == 'chimaera': TEX = img
TEX.pack()
mat = bpy.data.materials.new('chimaera'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
# the eyes: small, glowing gold, set under the brows of both heads
obs = []
for i, e in enumerate(eyes4):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=1)
    o = bpy.context.active_object
    o.scale = (0.026 * HS, 0.038 * HS, 0.022 * HS); o.location = e
    o.rotation_euler = (0, 0, (-1 if (i % 2 == 0) == (e.x > 0) else 1) * 0.3)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    g = o.vertex_groups.new(name='head.L' if e.x > 0 else 'head.R'); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    for p in o.data.polygons: p.use_smooth = True
    obs.append(o)
eye = join(obs, 'Chimaera_Eyes')
eye.data.materials.clear(); eye.data.materials.append(glow_material('chimaera', (1.0, 0.78, 0.2), 0.6))
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print('CHIMAERA triangles', tris, 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/chimaera.blend')
export(rig, [body, eye], f'{OUT}/chimaera.glb')
