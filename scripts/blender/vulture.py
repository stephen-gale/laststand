# Builds the desert's carrion birds (models/vulture source GLB) in Blender, headless: a vulture the old world's way,
# always on the wing. Neither pack has a bird to build on (KayKit has none; Quaternius's Birb is a round chibi with
# stubby wings and no neck), so this is new geometry on a rig of its own, with its own clips, using the dragon kit's
# loft, weighting, baking and keying helpers (scripts/blender/dragonkit.py).
#
# What makes it read as a carrion bird at phone distance, from the old world's buzzards and vultures:
#   - huge wings held high in a V, the primaries spread at the tips like fingers, layered rows of thick feathers;
#   - a bald, wrinkled red head on a bare neck rising out of a big cream ruff, a heavy hooked beak, open to screech;
#   - long banded red-orange legs dangling under it, big dark talons;
#   - a dark body (blue-black with a slate sheen) and a short fanned tail; it hovers, bobbing with each wing beat.
#
#   python scripts/blender/vulture.py <out dir>
#
# Writes <out>/vulture.glb (Idle, Fly, Rake, Hit, Death), <out>/vulture.blend, <out>/vulture_texture.png, and the
# other palettes painted on the same layout: <out>/vulture-roc_texture.png (the red roc, swapped in by the game),
# <out>/vulture-variant-a_texture.png (brown, the fleshripper's) and <out>/vulture-variant-b_texture.png (ash grey).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser,
                       merge, export, resample, keyed, mirror_name, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
HS = 1.35     # the head drawn bigger than life, so the bald red head and hooked beak read from the game's camera
HB = Vector((0, -0.35, 1.93))
def big(part, start):
    """Scale what was added to part since index `start` about the head's base, by HS."""
    for i in range(start, len(part.verts)): part.verts[i] = HB + (part.verts[i] - HB) * HS

# Regions (the 'reg' UV's u, as region / 16); the feathers' kind in its v.
R_BODY, R_SKIN, R_FEATHER, R_RUFF, R_LEG, R_TALON, R_BEAK, R_MOUTH = range(8)
K_PRIMARY, K_SECONDARY, K_COVERT, K_TAIL, K_LESSER = 0.1, 0.3, 0.5, 0.7, 0.9

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
J = dict(
    hips=(0, 0.25, 1.12), mid=(0, 0.02, 1.34), chest=(0, -0.13, 1.58),
    neck=[(0, -0.13, 1.58), (0, -0.19, 1.74), (0, -0.26, 1.86), (0, -0.35, 1.93)],
    head=((0, -0.35, 1.93), (0, -0.613, 1.896)),
    jaw=((0, -0.512, 1.858), (0, -0.782, 1.815)),
    tail=[(0, 0.25, 1.12), (0, 0.46, 0.99), (0, 0.66, 0.88)],
    leg=[(0.1, 0.14, 1.12), (0.13, 0.03, 0.9), (0.13, 0.08, 0.54), (0.13, 0.0, 0.13), (0.13, -0.13, 0.03)],
    wing=[(0.15, -0.08, 1.56), (0.62, 0.02, 1.74), (1.08, -0.05, 1.84), (1.78, 0.1, 1.76)],
)

def make_rig():
    arm = bpy.data.armatures.new('Vulture_Rig'); rig = bpy.data.objects.new('Vulture_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', J['hips'], J['mid'], 'root'); bone('chest', J['mid'], J['chest'], 'hips')
    prev = 'chest'
    for i in range(len(J['neck']) - 1):
        bone(f'neck_{i}', J['neck'][i], J['neck'][i + 1], prev); prev = f'neck_{i}'
    bone('head', *J['head'], prev); bone('jaw', *J['jaw'], 'head')
    bone('tail_0', J['tail'][0], J['tail'][1], 'hips'); bone('tail_1', J['tail'][1], J['tail'][2], 'tail_0')
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        L = J['leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'tarsus.{s}', m(L[2]), m(L[3]), f'shin.{s}'); bone(f'toes.{s}', m(L[3]), m(L[4]), f'tarsus.{s}')
        W = J['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        bone(f'wing3.{s}', m(W[2]), m(W[3]), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- feathers
def feather(part, root, d, length, width, thick, n_up, weights, kind, curl=0.12, prof=None, twist_up=None):
    """A thick feather blade from root along d: broad in the plane whose normal is n_up, rounded to a blunt point,
    cambered (curling away from n_up toward the tip by `curl`). Rigid: every vertex weighted as its root."""
    d = V(d).normalized(); n_up = V(n_up); n_up = (n_up - d * n_up.dot(d)).normalized()
    prof = prof or [(0.0, 0.5), (0.2, 0.9), (0.6, 1.0), (0.9, 0.62), (1.0, 0.0)]
    pts, rads = [], []
    for f, w in prof:
        p = V(root) + d * (length * f) - n_up * (curl * length * f * f)
        pts.append(p)
        rads.append((width * 0.5 * w, thick * (0.4 + 0.6 * w)) if w > 0 else 0)
    b = len(part.verts)
    loft(part, pts, rads, R_FEATHER, list(weights), sides=6, up=tuple(n_up), cap1=False, extra=kind)
    for i in range(b, len(part.verts)): part.fixed[i] = dict(weights)

def wing_path(u):
    """A point on the left wing's arm (u from 0 at the shoulder to 3 at the tip) and the bone weights there."""
    W = [V(p) for p in J['wing']]; i = min(2, int(u)); f = u - i
    p = W[i] + (W[i + 1] - W[i]) * f
    bones = ['wing1.L', 'wing2.L', 'wing3.L']
    if i == 0 and f < 0.2: w = {'chest': 0.5 - f * 2.5, 'wing1.L': 0.5 + f * 2.5}
    elif f < 0.15 and i > 0: k = 0.5 + f / 0.3; w = {bones[i - 1]: 1 - k, bones[i]: k}
    elif f > 0.85 and i < 2: k = 0.5 + (1 - f) / 0.3; w = {bones[i]: k, bones[i + 1]: 1 - k}
    else: w = {bones[i]: 1.0}
    return p, {b: x for b, x in w.items() if x > 0.01}

def wing_parts():
    """The left wing (mirrored when built): the arm's thick leading edge, two rows of coverts, the secondaries along
    the arm, the primaries fanned from the hand, the outer five spread apart like fingers."""
    arm = Part('WingArm', smooth=True, subdiv=True)
    fe = Part('WingFeathers', smooth=True)
    W = [V(p) for p in J['wing']]
    up_n = (W[3] - W[0]).normalized().cross(V(0, 1, 0)).normalized()
    if up_n.z < 0: up_n = -up_n
    path = [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2], W[2] + (W[3] - W[2]) * 0.45]
    b0 = len(arm.verts)
    loft(arm, path, [(0.14, 0.1), (0.1, 0.065), (0.085, 0.055), (0.068, 0.045), (0.06, 0.04), (0.03, 0.022)], R_BODY,
         ['chest', 'wing1.L', 'wing2.L', 'wing3.L'], sides=8, up=tuple(up_n))
    back = V(0, 1, 0)
    # secondaries (and tertials by the body): along the arm from shoulder to wrist, pointing back and a little out
    NS = 11
    for i in range(NS):
        u = 0.25 + 1.75 * i / (NS - 1)
        p, w = wing_path(u)
        out = (W[2] - W[0]).normalized()
        d = (back * 1.0 + out * (0.08 + 0.12 * i / NS) - up_n * 0.18).normalized()
        L = 0.62 + 0.2 * math.sin(math.pi * min(1, i / (NS - 1) * 1.1)) + (0.05 if i > NS - 4 else 0)
        feather(fe, p + back * 0.03 + up_n * (0.004 * i - 0.01), d, L, 0.19, 0.024, up_n, w, K_SECONDARY, curl=0.08)
    # primaries: fanned from the wrist and hand, from pointing back to along the hand's line; the outer five narrower
    # and spread with gaps between (the fingered tip every vulture shows)
    NP = 7
    hand = (W[3] - W[2]).normalized()
    for i in range(NP):
        k = i / (NP - 1)
        u = 2.0 + 0.75 * k
        p, w = wing_path(u)
        d = (back * (1 - k) * 1.1 + hand * (0.35 + k * 1.1) - up_n * 0.1).normalized()
        L = 0.6 + 0.32 * k - (0.12 * k * k)
        wd = 0.15 if i < 3 else 0.105
        prof = None if i < 3 else [(0.0, 0.5), (0.25, 1.0), (0.7, 0.9), (0.93, 0.5), (1.0, 0.0)]
        feather(fe, p + up_n * (0.012 - 0.003 * i), d, L, wd, 0.024, up_n, {'wing3.L': 1.0}, K_PRIMARY, curl=0.1, prof=prof)
    # greater coverts: a row over the secondaries' roots; lesser coverts: a shorter row on the arm's top
    for row, (NC, L, wd, lift, kind) in enumerate(((9, 0.34, 0.17, 0.022, K_COVERT), (8, 0.22, 0.15, 0.03, K_LESSER))):
        for i in range(NC):
            u = 0.3 + 2.15 * i / (NC - 1)
            p, w = wing_path(u)
            d = (back + (W[2] - W[0]).normalized() * 0.15 - up_n * 0.12).normalized()
            feather(fe, p + up_n * (lift + 0.003 * i) - back * 0.02, d, L * (1.15 if u > 2 else 1.0), wd, 0.018, up_n,
                    w, kind, curl=0.05)
    # the alula (the thumb's tuft at the wrist)
    p, w = wing_path(2.02)
    feather(fe, p + up_n * 0.05, (hand + back * 0.3).normalized(), 0.24, 0.08, 0.025, up_n, w, K_COVERT, curl=0.04)
    # the arm's own weights: smooth along its length
    return [(arm, True, 0), (fe, True, 0)]

# ---------------------------------------------------------------- the body, head and legs
def body_parts():
    parts = []
    neckb = [f'neck_{i}' for i in range(len(J['neck']) - 1)]
    trunk = Part('Trunk', smooth=True, subdiv=True)
    spine = [(0, 0.62, 0.94), J['tail'][1], J['hips'], J['mid'], J['chest'], J['neck'][1]]
    path, fr = resample(spine, 16)
    R = [(0, (0.05, 0.035)), (0.12, (0.1, 0.07)), (0.3, (0.16, 0.16)), (0.5, (0.21, 0.21)), (0.68, (0.25, 0.24)),
         (0.82, (0.23, 0.22)), (0.93, (0.15, 0.15)), (1.0, (0.1, 0.1))]
    loft(trunk, path, [keyed(R, f) for f in fr], R_BODY, ['tail_0', 'tail_1', 'hips', 'chest', neckb[0]], sides=12)
    parts.append((trunk, False, 0))
    # the bare neck: out of the ruff up to the skull, thin and a little crooked
    neck = Part('Neck', smooth=True, subdiv=True)
    npath, nfr = resample([J['neck'][1], J['neck'][2], J['neck'][3], (0, -0.4, 1.935)], 9)
    loft(neck, npath, [keyed([(0, (0.095, 0.095)), (0.5, (0.072, 0.078)), (1, (0.085, 0.09))], f) for f in nfr], R_SKIN,
         neckb + ['head'], sides=10, cap0=False)
    # the skull: round at the back, a heavy brow, narrowing to the beak
    hb = V(J['head'][0]); he = hb + (V(J['head'][1]) - hb) / HS; hd = (he - hb).normalized()
    h0 = len(neck.verts)
    HR = [(-0.08, (0.0, 0.0)), (0.0, (0.06, 0.065)), (0.25, (0.088, 0.09)), (0.55, (0.08, 0.08)), (0.8, (0.062, 0.062)),
          (1.0, (0.048, 0.052))]
    loft(neck, [hb + hd * (0.2 * f) + V(0, 0, 0.012 * math.sin(math.pi * max(0, f))) for f, _ in HR],
         [r for _, r in HR], R_SKIN, ['head'], sides=12, cap1=True)
    # brows: a ridge over each eye, so the face scowls
    for X in (1, -1):
        e = hb + hd * 0.095 + V(0.06 * X, 0, 0.045)
        loft(neck, [e + hd * 0.05 + V(-0.012 * X, 0, -0.008), e, e - hd * 0.045 + V(0.006 * X, 0, 0.012)],
             [(0.0, 0.0), (0.026, 0.018), (0.0, 0.0)], R_SKIN, ['head'], sides=8, s0=0.0, s1=0.2)
    big(neck, h0)
    for i, v in enumerate(neck.cand):
        if v == ['head']: neck.fixed[i] = {'head': 1.0}
    parts.append((neck, False, 0))
    # the beak: a deep hooked upper bill over a cere, the lower bill on the jaw
    beak = Part('Beak', smooth=True)
    bs = hb + hd * 0.17 + V(0, 0, 0.01)
    up_pts = [bs, bs + V(0, -0.07, -0.002), bs + V(0, -0.135, -0.018), bs + V(0, -0.172, -0.05),
              bs + V(0, -0.175, -0.085), bs + V(0, -0.158, -0.105)]
    loft(beak, up_pts, [(0.05, 0.056), (0.042, 0.05), (0.032, 0.04), (0.022, 0.03), (0.012, 0.016), 0], R_BEAK, ['head'],
         sides=10, up=(0, 0.3, 1), cap1=False)
    loft(beak, [bs + V(0, 0.025, 0.0), bs + V(0, -0.005, 0.004), bs + V(0, -0.03, 0.0)],
         [(0.054, 0.062), (0.058, 0.064), (0.05, 0.058)], R_SKIN, ['head'], sides=10, s0=0.0, s1=0.15)  # (the cere)
    for i in range(len(beak.verts)): beak.fixed[i] = {'head': 1.0}
    nb = len(beak.verts)
    j0, j1 = HB + (V(J['jaw'][0]) - HB) / HS, HB + (V(J['jaw'][1]) - HB) / HS
    jd = (j1 - j0).normalized()
    lo_pts = [j0 + jd * 0.0 + V(0, 0, 0.0), j0 + jd * 0.07, j0 + jd * 0.13, j0 + jd * 0.18 + V(0, 0, 0.008)]
    loft(beak, lo_pts, [(0.04, 0.028), (0.034, 0.024), (0.022, 0.016), 0], R_BEAK, ['jaw'], sides=8, up=(0, 0.2, 1), cap1=False)
    # the mouth's inside: a dark tongue on the jaw, seen when it screeches
    loft(beak, [j0 + jd * 0.02 + V(0, 0, 0.012), j0 + jd * 0.1 + V(0, 0, 0.012), j0 + jd * 0.14 + V(0, 0, 0.01)],
         [(0.026, 0.01), (0.02, 0.008), 0], R_MOUTH, ['jaw'], sides=6, cap1=False)
    for i in range(nb, len(beak.verts)): beak.fixed[i] = {'jaw': 1.0}
    big(beak, 0)
    parts.append((beak, False, 0))
    # the ruff: a lumpy collar of cream down round the neck's root, and tufts standing out of it in two rings
    ruff = Part('Ruff', smooth=True, subdiv=True)
    n0, n1 = V(J['neck'][0]), V(J['neck'][1]); nd = (n1 - n0).normalized()
    c0 = n0 + nd * 0.02
    loft(ruff, [c0 - nd * 0.08, c0 + nd * 0.02, c0 + nd * 0.1, c0 + nd * 0.17],
         [(0.15, 0.15), (0.22, 0.23), (0.19, 0.2), (0.09, 0.095)], R_RUFF, ['chest', 'neck_0'], sides=16,
         up=(0, -1, 0), bulge=lambda i, th: 1 + 0.12 * math.sin(th * 8) * (1 if i in (1, 2) else 0), cap0=False)
    parts.append((ruff, False, 0))
    tufts = Part('RuffTufts', smooth=True)
    a = nd.cross(V(1, 0, 0)).normalized()
    if a.y > 0: a = -a  # (toward the front)
    side = V(1, 0, 0)
    for ring, (h, n, L, r, tilt) in enumerate(((0.03, 13, 0.15, 0.05, 0.55), (0.11, 11, 0.11, 0.04, 0.25))):
        for k in range(n):
            th = TAU * (k + 0.5 * ring) / n
            o = (a * math.cos(th) + side * math.sin(th)).normalized()
            root = c0 + nd * h + o * (0.15 - 0.04 * ring)
            tip = root + o * L - nd * L * tilt
            cone(tufts, root, tip, r, ['chest', 'neck_0'], region=R_RUFF, sides=6, n=4, bend=nd * (0.02))
    parts.append((tufts, False, 0))
    # the tail: a short fan of broad feathers, pointing back and down
    tail = Part('Tail', smooth=True)
    t0, t1 = V(J['tail'][1]), V(J['tail'][2]); td = (t1 - t0).normalized()
    tup = V(1, 0, 0).cross(td).normalized()
    if tup.z < 0: tup = -tup
    for k in range(7):
        ang = (k - 3) / 3
        d = (td + V(1, 0, 0) * ang * 0.45).normalized()
        feather(tail, t0 + td * 0.06 + tup * (0.03 - 0.006 * abs(k - 3)), d, 0.44 - 0.04 * abs(ang), 0.15, 0.025, tup,
                {'tail_1': 1.0}, K_TAIL, curl=-0.05)
    parts.append((tail, False, 0))
    # the legs: feathered thighs ("trousers"), then long bare banded shanks, knobbed at the joints, and the feet
    thighs = Part('Thighs', smooth=True, subdiv=True)
    L = [V(p) for p in J['leg']]
    loft(thighs, [L[0] + V(0, 0.02, 0.05), L[0], (L[0] + L[1]) / 2, L[1], L[1] + (L[2] - L[1]) * 0.22],
         [(0.06, 0.06), (0.085, 0.09), (0.085, 0.085), (0.07, 0.07), (0.052, 0.052)], R_BODY,
         ['hips', 'thigh.L', 'shin.L'], sides=10)
    parts.append((thighs, True, 0))
    legs = Part('Legs', smooth=True, subdiv=True)
    lp = [L[1] + (L[2] - L[1]) * 0.12, (L[1] + L[2]) / 2, L[2], (L[2] + L[3]) / 2, L[3] + V(0, -0.005, 0.02)]
    loft(legs, lp, [(0.05, 0.05), (0.042, 0.042), (0.056, 0.052), (0.04, 0.038), (0.048, 0.044)], R_LEG,
         ['shin.L', 'tarsus.L', 'toes.L'], sides=10)
    parts.append((legs, True, 0))
    feet = Part('Feet', smooth=True)
    claws = Part('Talons', smooth=True)
    ank = L[3]
    for dx, tip, n_ in ((0.0, (0.0, -0.17, -0.1), 3), (0.055, (0.06, -0.14, -0.1), 3), (-0.05, (-0.05, -0.14, -0.1), 3),
                        (0.0, (0.0, 0.1, -0.08), 2)):
        a0 = ank + V(dx * 0.3, 0, -0.01); t = ank + V(*tip)
        mid = (a0 + t) / 2 + V(0, 0, 0.03)
        pts = bez(a0, mid, t, 4)
        loft(feet, pts, [(0.025, 0.024), (0.022, 0.02), (0.019, 0.017), (0.015, 0.014)], R_LEG, ['toes.L'], sides=7)
        dd = (pts[-1] - pts[-2]).normalized()
        cone(claws, t, t + dd * 0.05 + V(0, 0, -0.06), 0.016, ['toes.L'], region=R_TALON, sides=6, n=5,
             bend=V(0, 0, 0) + dd * 0.025)
    for p in (feet, claws):
        for i in range(len(p.verts)): p.fixed[i] = {'toes.L': 1.0}
    parts += [(feet, True, 0), (claws, True, 0)]
    return parts

# ---------------------------------------------------------------- painting
PALETTES = {
    # The core vulture (the old world's buzzards): blue-black wings with a slate sheen, a cream ruff, a red head and
    # orange-red legs, a horn-yellow beak with a dark hook.
    'vulture': dict(fd=rgb(14, 16, 26), f=rgb(40, 46, 66), fl=rgb(118, 132, 160), under=rgb(70, 76, 96),
                    body=rgb(32, 34, 48), body_l=rgb(92, 100, 126), ruff=rgb(232, 222, 200), ruff_d=rgb(150, 136, 120),
                    skin=rgb(206, 58, 38), skin_d=rgb(120, 24, 26), skin_l=rgb(246, 128, 84), leg=rgb(226, 88, 40),
                    leg_d=rgb(130, 34, 20), beak=rgb(238, 196, 96), beak_d=rgb(60, 40, 30), talon=rgb(30, 26, 26),
                    talon_l=rgb(150, 140, 130), mouth=rgb(110, 20, 30), tip=rgb(150, 150, 170)),
    # The red roc (the old world's desert rocs): crimson wings, black tips, a pale gold ruff, a violet-red head.
    'roc': dict(fd=rgb(70, 10, 12), f=rgb(176, 34, 26), fl=rgb(246, 120, 60), under=rgb(150, 60, 40),
                body=rgb(120, 24, 20), body_l=rgb(220, 90, 50), ruff=rgb(250, 214, 140), ruff_d=rgb(180, 110, 60),
                skin=rgb(160, 48, 90), skin_d=rgb(80, 16, 40), skin_l=rgb(220, 110, 140), leg=rgb(120, 60, 120),
                leg_d=rgb(60, 24, 60), beak=rgb(246, 184, 70), beak_d=rgb(60, 30, 20), talon=rgb(26, 20, 20),
                talon_l=rgb(150, 130, 120), mouth=rgb(100, 16, 30), tip=rgb(24, 14, 16)),
    # Variant a, brown (the fleshripper's): tawny wings paling to the edges, a white ruff, violet legs.
    'variant-a': dict(fd=rgb(60, 30, 16), f=rgb(150, 86, 40), fl=rgb(232, 170, 100), under=rgb(150, 110, 80),
                      body=rgb(110, 60, 30), body_l=rgb(210, 140, 80), ruff=rgb(240, 232, 220), ruff_d=rgb(160, 140, 130),
                      skin=rgb(140, 40, 70), skin_d=rgb(70, 16, 34), skin_l=rgb(200, 100, 130), leg=rgb(120, 60, 110),
                      leg_d=rgb(60, 26, 56), beak=rgb(240, 150, 50), beak_d=rgb(40, 24, 20), talon=rgb(24, 20, 20),
                      talon_l=rgb(140, 130, 120), mouth=rgb(100, 16, 30), tip=rgb(240, 200, 150)),
    # Variant b, ash grey (a pale buzzard): grey wings, a lilac ruff, an orange head.
    'variant-b': dict(fd=rgb(40, 40, 46), f=rgb(110, 112, 120), fl=rgb(210, 212, 220), under=rgb(150, 150, 160),
                      body=rgb(80, 80, 90), body_l=rgb(170, 170, 180), ruff=rgb(206, 190, 230), ruff_d=rgb(120, 100, 150),
                      skin=rgb(230, 110, 40), skin_d=rgb(140, 50, 20), skin_l=rgb(255, 170, 100), leg=rgb(220, 120, 50),
                      leg_d=rgb(120, 50, 20), beak=rgb(230, 220, 180), beak_d=rgb(50, 46, 40), talon=rgb(30, 28, 28),
                      talon_l=rgb(160, 150, 140), mouth=rgb(110, 20, 30), tip=rgb(240, 240, 250)),
}

def paint(maps, PAL, face):
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t, kind = par[..., 0], par[..., 1], ext[..., 0]
    nz = nor[..., 2]; aov = ao[..., 0]
    rng = np.random.default_rng(5)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    col = np.broadcast_to(PAL['f'], (H, W, 3)).copy()
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2   # 0 on top, 1 underneath (a blade: 0 the top's shaft, 0.5 the edges)
    # -- the body's plumage: rows of overlapping scalloped feathers, each dark at its root and lit along its tip
    rows, cols_ = 15, 8
    rv = s * rows; row = np.floor(rv); fv = rv - row
    cu = t * cols_ + 0.5 * (row % 2); fu = cu - np.floor(cu)
    edge = np.sqrt(((fu - 0.5) * 2) ** 2 * 0.6 + (1 - fv) ** 2)  # (0 at the feather's tip toward the tail)
    tipk = 1 - ss(0.0, 0.5, fv)                                  # (its free end, lit)
    plume = mx(PAL['body'], PAL['body_l'], tipk * 0.55 * (1 - ss(0.6, 1.0, np.abs(fu - 0.5) * 2)))
    plume = mx(plume, PAL['fd'], ss(0.75, 1.0, fv) * 0.6)
    plume = mx(plume, PAL['fd'], ss(0.35, 0.5, np.abs(fu - 0.5)) * 0.5)
    plume = mx(plume, PAL['under'], ss(0.55, 0.95, round_) * 0.35)
    col = np.where((reg == R_BODY)[..., None], plume, col)
    # -- feather blades: dark at the root, the colour down the vane, a pale shaft, barbs raked toward the tip, a lit
    #    edge; primaries darker and tipped with the palette's tip colour; undersides paler
    edge_d = np.abs(round_ - 0.5) * 2               # 1 at the shaft (top or bottom), 0 at the edge
    top = round_ < 0.5
    base = mx(PAL['fd'], PAL['f'], ss(0.0, 0.45, s))
    base = mx(base, PAL['fl'], ss(0.5, 1.0, s) * (0.3 + 0.15 * (kind > 0.4)))
    barb = 0.5 + 0.5 * np.sin((s * 26 - (1 - edge_d) * 5) * TAU * 0.5)
    base = base * (0.88 + 0.12 * barb)[..., None]
    base = mx(base, PAL['fl'], ss(0.7, 1.0, 1 - edge_d) * 0.7)  # (lit rim)
    shaft = (1 - ss(0.0, 0.1, 1 - edge_d)) * ss(0.05, 0.2, s) * (1 - ss(0.85, 1.0, s))
    base = mx(base, PAL['fl'] * 1.1, shaft * 0.7)
    prim = (kind < 0.2)
    base = mx(base, PAL['tip'], (ss(0.72, 0.98, s) * prim * 0.65).astype(np.float32))
    base = mx(base, PAL['under'], (~top) * 0.45)
    base = mx(base, PAL['fd'], ((kind > 0.8) * 0.15).astype(np.float32))
    col = np.where((reg == R_FEATHER)[..., None], base, col)
    # -- the ruff: cream down, grey at the root, streaked
    ruff = mx(PAL['ruff_d'], PAL['ruff'], ss(0.0, 0.6, s))
    ruff = ruff * (0.9 + 0.1 * np.sin(t * TAU * 9))[..., None]
    col = np.where((reg == R_RUFF)[..., None], ruff, col)
    # -- bare skin: red, wrinkled in rings round the neck, warmer on top; a dark socket round each eye
    sk = mx(PAL['skin'], PAL['skin_l'], ss(0.4, 0.0, round_) * 0.45)
    wr = 0.5 + 0.5 * np.sin(s * TAU * 11 + np.sin(t * TAU * 3) * 1.2)
    sk = mx(sk, PAL['skin_d'], ss(0.65, 1.0, wr) * 0.45)
    P3 = pos[..., :3]
    for e in face['eyes']:
        dd = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
        sk = mx(sk, PAL['skin_d'] * 0.6, (1 - ss(face['eye_r'] * 0.8, face['eye_r'] * 1.5, dd)) * 0.85)
    col = np.where((reg == R_SKIN)[..., None], sk, col)
    # -- legs: banded scutes, a lighter front
    band = (s * 26) % 1.0
    lg = mx(PAL['leg'], PAL['leg_d'], ss(0.7, 0.95, band) * 0.7 + ss(0.4, 1.0, round_) * 0.25)
    col = np.where((reg == R_LEG)[..., None], lg, col)
    # -- talons and beak: dark at the hook
    tl = mx(PAL['talon'], PAL['talon_l'], ss(0.5, 1.0, s) * 0.4 + ss(0.0, 0.15, -round_ + 0.15) * 0.2)
    col = np.where((reg == R_TALON)[..., None], tl, col)
    bk = mx(PAL['beak'], PAL['beak_d'], ss(0.45, 0.75, s))
    bk = mx(bk, PAL['beak'] * 1.12, (1 - ss(0.0, 0.25, round_)) * (1 - ss(0.5, 0.8, s)) * 0.5)
    col = np.where((reg == R_BEAK)[..., None], bk, col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.8 + 0.28 * np.clip(nz, -1, 1)
    occ = 0.45 + 0.55 * np.clip(aov, 0, 1) ** 1.1
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path, res):
    """Saved at the game's 512 px in 128 flat colours, no dithering (painted at 1024 first so the edges are clean): a
    third of the file once the game's webp."""
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS) \
        .quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# ---------------------------------------------------------------- clips
LIFT = 0.42   # how high it hovers (its talons off the ground)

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
    def wings(up, mid=0.0, tip=0.0, sweep=0.0, tsweep=0.0):
        """Both wings: the arm raised `up` degrees, the forearm and hand bent up by mid and tip (down when negative),
        the arm swept back by sweep and the hand by tsweep."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            d[f'wing3.{s}'] = ([(Y_, -X * rad(tip)), (Z_, X * rad(tsweep))], None)
        return d
    def flap(ph, base, amp, fold=1.0):
        """One wing beat at phase ph: the arm leading, the forearm and hand lagging (a whip), the hand swept back and
        bent on the upstroke."""
        a = math.sin(ph)
        up_k = max(0.0, math.cos(ph))  # (rising)
        return wings(base + amp * a, amp * 0.35 * math.sin(ph - 0.7), amp * 0.45 * math.sin(ph - 1.3) - 10 * up_k * fold,
                     -6 * up_k * fold, 22 * up_k * fold)
    def legs(swing, curl=0.0, fwd=0.0):
        d = {}
        for s in ('L', 'R'):
            d[f'thigh.{s}'] = ([(X_, rad(swing - fwd))], None)
            d[f'shin.{s}'] = ([(X_, rad(-swing * 0.4 + fwd * 0.3))], None)
            d[f'tarsus.{s}'] = ([(X_, rad(swing * 0.5 - fwd * 0.6))], None)
            d[f'toes.{s}'] = ([(X_, rad(curl))], None)
        return d
    def neck(pitch, yaw=0.0):
        return {f'neck_{i}': ([(X_, rad(pitch) / 3), (Z_, rad(yaw) / 3)], None) for i in range(3)}
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    def tail(p): return {'tail_0': ([(X_, rad(p))], None), 'tail_1': ([(X_, rad(p * 0.6))], None)}
    # Idle: hovering, two slow beats a loop; the body rising on each downstroke, the legs swinging under it, the head
    # turning to look about
    def idle(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 18, 38), body(6 + 3 * math.sin(ph + 0.6), 0, 0.07 * math.sin(ph - 1.2)),
                     legs(6 * math.sin(ph - 2.0) + 4, 20), neck(-4 + 4 * math.sin(ph + 0.5), 14 * math.sin(TAU * t)),
                     {'head': ([(X_, rad(-4 * math.sin(ph)))], None), 'jaw': ([(X_, rad(6 + 4 * math.sin(TAU * t)))], None)},
                     tail(5 * math.sin(ph - 1.5)))
    key_clip(rig, 'Idle', 48, idle, poser)
    # Fly: leaning into it, two quick deep beats a loop, the legs trailing behind
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 10, 46), body(26 + 3 * math.sin(ph), 0, 0.06 * math.sin(ph - 1.2)),
                     legs(22 + 5 * math.sin(ph - 2.0), 30), neck(-20, 0), {'head': ([(X_, rad(-8))], None),
                     'jaw': ([(X_, rad(8))], None)}, tail(-8))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Rake: rear up with the wings thrown high and the talons drawn up (to 45%), then the swoop: a downstroke driving it
    # forward, the talons raking out ahead and the beak snapping, the blow landing at 55%; back to the hover
    def rake(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.45) / 0.12))
        strike = sm((t - 0.44) / 0.12) * (1 - sm((t - 0.7) / 0.3))
        hover = math.sin(TAU * t) * (1 - wind - strike) * 0.5
        w = wings(18 + 52 * wind - 48 * strike + 20 * hover, 18 * wind - 22 * strike, 14 * wind - 30 * strike,
                  -10 * wind, 20 * wind)
        return merge(w, body(6 - 30 * wind + 22 * strike, 0.18 * wind - 0.5 * strike, 0.28 * wind - 0.12 * strike),
                     legs(4 - 30 * wind - 55 * strike, 30 * wind - 25 * strike, 35 * wind + 20 * strike),
                     neck(-22 * wind + 34 * strike), {'head': ([(X_, rad(-14 * wind + 12 * strike))], None),
                     'jaw': ([(X_, rad(6 + 34 * (wind + strike)))], None)}, tail(18 * wind - 10 * strike))
    key_clip(rig, 'Rake', 24, rake, poser)
    # Hit: knocked back in the air, the wings flung up, the head thrown back
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(18 + 30 * e, 10 * e, 18 * e), body(6 - 22 * e, 0.22 * e, 0.08 * e, 8 * e), legs(4 + 18 * e, 20),
                     neck(-26 * e, 16 * e), {'head': ([(X_, rad(-14 * e))], None), 'jaw': ([(X_, rad(6 + 30 * e))], None)},
                     tail(14 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the beat fails, it drops out of the air and pitches onto its breast, the wings falling open across the
    # ground, the neck flopping aside
    def death(t):
        k = sm(t / 0.55); k2 = sm((t - 0.3) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(18 + 24 * fl - 34 * k2, -12 * k2, -12 * k2 + 10 * fl, 4 * k2, 0),
                     body(6 + 66 * k2, 0.1 * k2, -(LIFT + 0.86) * k - 0.04 * k2, 10 * k2),
                     legs(4 + 40 * k2, 40 * k2), neck(30 * k2, 45 * k2),
                     {'head': ([(X_, rad(10 * k2)), (Y_, rad(30 * k2))], None), 'jaw': ([(X_, rad(26 * k2))], None)},
                     tail(-10 * k2))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
obs = []
for part, both, solid in body_parts() + wing_parts():
    obs.append(build_part(part, rig, segs, tmp, False, solid))
    if both: obs.append(build_part(part, rig, segs, tmp, True, solid))
body = join(obs, 'Vulture_Body')
RES = 1024
maps = bake_maps(body, RES)
hb = V(J['head'][0]); hd = (V(J['head'][1]) - hb).normalized()
EYE = HB + (hd * 0.11 + V(0.07, 0, 0.022)) * HS
face = dict(eyes=[tuple(EYE), (-EYE.x, EYE.y, EYE.z)], eye_r=0.04)
TEX = None
for key in ('vulture', 'roc', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key], face)
    img = save_png(col, f'{OUT}/{key if key == "vulture" else "vulture-" + key}_texture.png', RES)
    if key == 'vulture': TEX = img
TEX.pack()
mat = bpy.data.materials.new('vulture'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
# the eyes: amber, set under the brows, a little glow so they catch the eye from above
obs = []
for X in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7, radius=1)
    e = bpy.context.active_object; e.scale = (0.02, 0.03, 0.022); e.location = (EYE.x * X, EYE.y, EYE.z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    g = e.vertex_groups.new(name='head'); g.add(list(range(len(e.data.vertices))), 1.0, 'REPLACE')
    for p in e.data.polygons: p.use_smooth = True
    obs.append(e)
eye = join(obs, 'Vulture_Eyes')
eye.data.materials.clear(); eye.data.materials.append(glow_material('vulture', (1.0, 0.72, 0.15), 0.5))
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print('VULTURE triangles', tris, 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/vulture.blend')
export(rig, [body, eye], f'{OUT}/vulture.glb')
