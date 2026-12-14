# Builds the hippogryph (models/hippogryph source GLB) in Blender, headless: the old world's night elf beast, the front
# half a great bird and the back half a stag. Neither pack has the body plan (KayKit has no beasts; Quaternius's Stag has
# the hindquarters but no wings, and a bird's head, neck, wings and taloned forelegs would replace most of it), so this
# is new geometry on the dragon kit's winged-quadruped rig (scripts/blender/dragonkit.py: four legs, a wing on each
# shoulder, its five clips: Idle, Run, Bite, Hit, Death), with the vulture's thick feather blades for the wings.
#
# What makes it read as a hippogryph at phone distance (the wiki's Frayfeather, Thunderhead and named hippogryphs):
#   - a big raptor's head with a deep hooked beak, a crest of long feathers swept back, a pair of branching antlers;
#   - a thick shaggy neck and breast of feathers, the plumage spilling back over the shoulders onto the stag's body;
#   - great wings held high over the back in a V, primaries spread, layered rows of coverts;
#   - forelegs of a bird (feathered thighs, scaly shanks, four big black talons), hind legs of a stag (hocks, hooves);
#   - long tail feathers trailing from the rump; jewel colours: blue plumage, green wings, a teal head, tan hide.
#
#   python scripts/blender/hippogryph.py <out dir>
#
# Writes <out>/hippogryph.glb (Idle, Run, Bite, Hit, Death), <out>/hippogryph.blend, <out>/hippogryph_texture.png and
# the other palettes painted on the same layout: hippogryph-variant-a_texture.png (dark teal with a flame-orange breast,
# the Azshara flocks') and hippogryph-variant-b_texture.png (white with brown wings, the stagwings').
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material,
                       make_rig, bone_segs, dragon_clips, export, resample, keyed, TAU, eyes)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)

# Regions (the 'reg' UV's u, as region / 16); a feather's kind in its v.
R_BODY, R_LEG, R_HEAD, R_BEAK, R_HORN, R_FEATHER, R_TALON, R_HOOF, R_MOUTH, R_SCALE, R_THIGH = range(11)
K_PRIMARY, K_SECONDARY, K_COVERT, K_TAIL, K_PLUME = 0.1, 0.3, 0.5, 0.7, 0.9

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
P = dict(
    hips=(0, 0.55, 1.32), mid=(0, 0.05, 1.38), chest=(0, -0.45, 1.45),
    neck=[(0, -0.45, 1.45), (0, -0.7, 1.8), (0, -0.84, 2.1), (0, -0.9, 2.32)],
    head_dir=(0, -1, -0.12), head_len=0.5,
    jaw=[(0, 0, 0), (0, 0, 1)],  # (set from the head's frame below)
    tail=[(0, 0.8, 1.36), (0, 1.0, 1.36), (0, 1.25, 1.24), (0, 1.5, 1.06)],
    back_leg=[(0.26, 0.55, 1.1), (0.31, 0.34, 0.74), (0.31, 0.72, 0.46), (0.31, 0.68, 0.14), (0.31, 0.6, 0.02)],
    front_leg=[(0.24, -0.4, 1.08), (0.31, -0.25, 0.72), (0.31, -0.4, 0.3), (0.31, -0.44, 0.08), (0.31, -0.66, 0.03)],
    wing=[(0.22, -0.3, 1.74), (0.62, -0.12, 2.12), (1.02, 0.12, 2.5)],
    fingers=[(1.6, 0.5, 3.0), (1.6, 0.92, 2.55), (1.32, 1.12, 2.08), (0.9, 1.05, 1.86)],
    wing_attach=(0.3, 0.6, 1.55),
)
# Everything above the legs let down by DZ (a lower, crouched beast on thick legs, as the wiki's are).
DZ = -0.18
for k in ('hips', 'mid', 'chest', 'wing_attach'): P[k] = (P[k][0], P[k][1], P[k][2] + DZ)
for k in ('neck', 'wing', 'fingers', 'tail'): P[k] = [(x, y, z + DZ) for x, y, z in P[k]]
HS = 1.25  # the head drawn bigger than life, so the hooked beak, crest and antlers read from the game's camera
HB = V(P['neck'][-1]); HD = V(P['head_dir']).normalized()
HSIDE = V(1, 0, 0); HUP = HSIDE.cross(HD).normalized() * -1
if HUP.z < 0: HUP = -HUP
def hp(f, x, z):  # a point in the head's frame: f forward of the head bone's root, x out to the left, z up
    return HB + (HD * f + HSIDE * x + HUP * z) * HS
EYE_C = hp(0.17, 0.135, 0.065)
P['eye'] = (tuple(EYE_C), (0.03 * HS, 0.042 * HS, 0.03 * HS), 0.55)
P['jaw'] = [tuple(hp(0.27, 0, -0.07)), tuple(hp(0.5, 0, -0.12))]

# ---------------------------------------------------------------- feathers
def feather(part, root, d, length, width, thick, n_up, weights, kind, curl=0.12, prof=None, region=R_FEATHER, sides=5):
    """A thick feather blade from root along d: broad in the plane whose normal is n_up, rounded to a blunt point,
    cambered (curling away from n_up toward the tip). Rigid: every vertex weighted as its root."""
    d = V(d).normalized(); n_up = V(n_up); n_up = (n_up - d * n_up.dot(d)).normalized()
    prof = prof or [(0.0, 0.5), (0.2, 0.9), (0.6, 1.0), (0.9, 0.62), (1.0, 0.0)]
    pts, rads = [], []
    for f, w in prof:
        pts.append(V(root) + d * (length * f) - n_up * (curl * length * f * f))
        rads.append((width * 0.5 * w, thick * (0.4 + 0.6 * w)) if w > 0 else 0)
    b = len(part.verts)
    loft(part, pts, rads, region, list(weights), sides=sides, up=tuple(n_up), cap1=False, extra=kind)
    for i in range(b, len(part.verts)): part.fixed[i] = dict(weights)

W = [V(p) for p in P['wing']]; TIPS = [V(p) for p in P['fingers']]; ATT = V(P['wing_attach'])
def arm_at(u):
    """A point on the left wing's arm (u from 0 at the shoulder to 2 at the wrist) and its bone weights."""
    i = min(1, int(u)); f = u - i
    p = W[i] + (W[i + 1] - W[i]) * f
    if i == 0 and f < 0.25: w = {'chest': 0.5 - f * 2, 'wing1.L': 0.5 + f * 2}
    elif i == 0 and f > 0.85: k = 0.5 + (1 - f) / 0.3; w = {'wing1.L': k, 'wing2.L': 1 - k}
    elif i == 1 and f < 0.15: k = 0.5 + f / 0.3; w = {'wing1.L': 1 - k, 'wing2.L': k}
    else: w = {'wing1.L' if i == 0 else 'wing2.L': 1.0}
    return p, {b: x for b, x in w.items() if x > 0.01}

def wing_parts():
    """The left wing (mirrored when built): the arm's thick leading edge, the secondaries along it out to the trailing
    edge, the primaries fanned from the wrist out to the four finger bones' tips, two rows of coverts over them."""
    arm = Part('WingArm', smooth=True, subdiv=True)
    fe = Part('WingFeathers', smooth=True)
    up_n = (TIPS[0] - W[0]).normalized().cross(V(0, 1, 0)).normalized()
    if up_n.z < 0: up_n = -up_n
    path = [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2], W[2] + (TIPS[0] - W[2]) * 0.18]
    loft(arm, path, [(0.15, 0.11), (0.11, 0.075), (0.09, 0.06), (0.075, 0.05), (0.065, 0.045), (0.035, 0.025)], R_BODY,
         ['chest', 'wing1.L', 'wing2.L', 'finger0.L'], sides=8, up=tuple(up_n), s0=0.62, s1=0.7)
    # the trailing edge: from the body's attachment out to the last finger's tip
    def trail(u): return ATT + (TIPS[-1] - ATT) * u
    # secondaries (and tertials by the body): along the arm, each reaching the trailing edge
    NS = 12
    for i in range(NS):
        k = i / (NS - 1); u = 0.15 + 1.82 * k
        p, w = arm_at(u)
        tgt = trail(0.05 + 0.95 * k)
        d = tgt - p; L = d.length * 1.06
        feather(fe, p + up_n * (0.004 * i - 0.012), d, L, 0.2, 0.026, up_n, w, K_SECONDARY, curl=0.06)
    # primaries: from the wrist out to the finger tips (the outer ones longest), each on its nearest finger bone
    NP = 9
    for i in range(NP):
        k = i / (NP - 1)  # 0: the trailing primary (by the last finger), 1: the leading one
        x = (1 - k) * (len(TIPS) - 1)
        a = min(len(TIPS) - 2, int(x)); f = x - a
        tip = TIPS[a] + (TIPS[a + 1] - TIPS[a]) * f
        fb = f'finger{a if f < 0.5 else a + 1}.L'
        root = W[2] + (W[1] - W[2]) * 0.08 * (1 - k) + (TIPS[0] - W[2]) * 0.1 * k
        d = tip - root
        wd = 0.2 if k < 0.6 else 0.15
        prof = None if k < 0.6 else [(0.0, 0.5), (0.25, 1.0), (0.7, 0.9), (0.93, 0.5), (1.0, 0.0)]
        feather(fe, root + up_n * (0.014 - 0.003 * i), d, d.length * 1.02, wd, 0.026, up_n, {fb: 1.0}, K_PRIMARY,
                curl=0.08, prof=prof)
    # greater coverts: a row over the secondaries' and primaries' roots; lesser coverts: a shorter row on the arm
    for NC, frac, wd, lift, kind in ((11, 0.42, 0.18, 0.026, K_COVERT), (9, 0.22, 0.16, 0.042, K_COVERT)):
        for i in range(NC):
            k = i / (NC - 1); u = 0.2 + 1.95 * k
            if u <= 2.0:
                p, w = arm_at(u); tgt = trail(0.05 + 0.95 * min(1.0, k * 1.03))
            else:
                p, w = arm_at(2.0); w = {'wing2.L': 1.0}; tgt = TIPS[1]
            d = tgt - p
            feather(fe, p + up_n * (lift + 0.003 * i), d, d.length * frac, wd, 0.02, up_n, w, kind, curl=0.04)
    # the alula (the thumb's tuft at the wrist)
    feather(fe, W[2] + up_n * 0.05, (TIPS[0] - W[2]).normalized() + V(0, 0.25, 0), 0.3, 0.09, 0.026, up_n,
            {'wing2.L': 1.0}, K_COVERT, curl=0.04)
    return [(arm, True, 0), (fe, True, 0)]

# ---------------------------------------------------------------- the body, head and legs
def body_parts():
    parts = []
    neckb = [f'neck_{i}' for i in range(len(P['neck']) - 1)]
    tailb = [f'tail_{i}' for i in range(len(P['tail']) - 1)]
    # the trunk, from the stag's rump forward through the deep breast and up the thick neck to the back of the skull
    trunk = Part('Trunk', smooth=True, subdiv=True)
    spine = [(0, 1.02, 1.3 + DZ), (0, 0.6, 1.4 + DZ), (0, 0.05, 1.38 + DZ), (0, -0.42, 1.42 + DZ), (0, -0.7, 1.78 + DZ),
             (0, -0.84, 2.08 + DZ), (0, -0.9, 2.3 + DZ), (0, -0.93, 2.38 + DZ)]
    path, fr = resample(spine, 22)
    R = [(0, (0.12, 0.12)), (0.05, (0.24, 0.24)), (0.13, (0.31, 0.32)), (0.3, (0.3, 0.33)), (0.45, (0.31, 0.36)),
         (0.55, (0.34, 0.41)), (0.63, (0.31, 0.37)), (0.72, (0.23, 0.26)), (0.83, (0.19, 0.2)), (0.93, (0.17, 0.17)),
         (1.0, (0.1, 0.1))]
    loft(trunk, path, [keyed(R, f) for f in fr], R_BODY, tailb[:1] + ['hips', 'chest'] + neckb + ['head'], sides=14,
         bulge=lambda i, th: 1 + 0.08 * max(0.0, -math.cos(th)) * (1 if 6 <= i <= 12 else 0))
    parts.append((trunk, False, 0))
    # the head: a round skull, a heavy brow over the eyes, cheeks, narrowing into the beak's root (the cere)
    head = Part('Head', smooth=True, subdiv=True)
    HR = [(-0.14, (0.1, 0.1), -0.02), (-0.04, (0.16, 0.17), 0.0), (0.06, (0.18, 0.18), 0.01), (0.15, (0.165, 0.17), 0.02),
          (0.24, (0.13, 0.14), 0.0), (0.3, (0.095, 0.11), -0.01), (0.33, (0.075, 0.09), -0.015)]
    loft(head, [hp(f, 0, z) for f, _, z in HR], [(r[0] * HS, r[1] * HS) for _, r, _ in HR], R_HEAD, ['head'], sides=14, up=tuple(HUP),
         bulge=lambda i, th: 1 + 0.12 * max(0.0, math.sin(th)) ** 2 * (1 if 2 <= i <= 4 else 0))
    # brows: a ridge over each eye, so it scowls like a raptor
    for X in (1, -1):
        e = hp(0.165, 0.118 * X, 0.105)
        loft(head, [e + HD * 0.1 - HSIDE * 0.04 * X - HUP * 0.015, e, e - HD * 0.1 + HUP * 0.015],
             [(0.0, 0.0), (0.065, 0.04), (0.0, 0.0)], R_HEAD, ['head'], sides=8, s0=0.0, s1=0.25)
    for i in range(len(head.verts)): head.fixed[i] = {'head': 1.0}
    parts.append((head, False, 0))
    # the beak: deep at the root, hooked down at the tip; the lower bill on the jaw bone, a dark tongue inside
    beak = Part('Beak', smooth=True)
    bs = hp(0.27, 0, 0.0)
    up_pts = [hp(0.27, 0, 0), hp(0.37, 0, 0.012), hp(0.46, 0, 0.0), hp(0.525, 0, -0.04), hp(0.55, 0, -0.1),
              hp(0.525, 0, -0.15)]
    loft(beak, up_pts, [(0.085 * HS, 0.1 * HS), (0.07 * HS, 0.09 * HS), (0.052 * HS, 0.072 * HS), (0.036 * HS, 0.05 * HS),
                        (0.02 * HS, 0.028 * HS), 0], R_BEAK, ['head'],
         sides=12, up=tuple(HUP * 0.7 + HD * 0.3), cap1=False)
    for i in range(len(beak.verts)): beak.fixed[i] = {'head': 1.0}
    nb = len(beak.verts)
    j0, j1 = V(P['jaw'][0]), V(P['jaw'][1]); jd = (j1 - j0).normalized()
    lo_pts = [j0 - jd * 0.02, j0 + jd * 0.1, j0 + jd * 0.2, j0 + jd * 0.28 + HUP * 0.01]
    loft(beak, lo_pts, [(0.085, 0.05), (0.07, 0.042), (0.048, 0.03), 0], R_BEAK, ['jaw'], sides=10, up=tuple(HUP),
         cap1=False)
    loft(beak, [j0 + jd * 0.0 + HUP * 0.025, j0 + jd * 0.12 + HUP * 0.025, j0 + jd * 0.2 + HUP * 0.018],
         [(0.055, 0.014), (0.042, 0.012), 0], R_MOUTH, ['jaw'], sides=6, cap1=False)
    for i in range(nb, len(beak.verts)): beak.fixed[i] = {'jaw': 1.0}
    parts.append((beak, False, 0))
    # the crest: long feathers swept back off the crown and down the nape, and a tuft behind each eye like ears
    crest = Part('Crest', smooth=True)
    for k in range(7):
        a = (k - 3) / 3
        root = hp(0.02 - 0.05 * abs(a), 0.075 * a, 0.15 - 0.03 * abs(a))
        d = (-HD * 1.0 + HUP * (0.55 - 0.2 * abs(a)) + HSIDE * a * 0.3)
        feather(crest, root, d, (0.42 - 0.08 * abs(a)) * HS, 0.1, 0.026, HUP, {'head': 1.0}, K_PLUME, curl=-0.12,
                prof=[(0.0, 0.6), (0.3, 1.0), (0.7, 0.7), (1.0, 0.0)], sides=4)
    for X in (1, -1):
        for j, (f, z, L) in enumerate(((0.06, 0.06, 0.3), (0.0, 0.0, 0.26))):
            root = hp(f, 0.14 * X, z)
            d = -HD + HSIDE * 0.45 * X + HUP * 0.35
            feather(crest, root, d, L * HS, 0.09, 0.024, HUP, {'head': 1.0}, K_PLUME, curl=-0.06,
                    prof=[(0.0, 0.6), (0.3, 1.0), (0.7, 0.7), (1.0, 0.0)], sides=4)
    parts.append((crest, False, 0))
    # the antlers: a beam rising up and back off each side of the crown, two tines off its front, a brow tine
    ant = Part('Antlers', smooth=True)
    for X in (1, -1):
        r0 = hp(0.06, 0.08 * X, 0.15)
        beam = bez(r0, r0 + V(0.17 * X, 0.05, 0.28), r0 + V(0.28 * X, 0.28, 0.52), 6)
        loft(ant, beam, [0.048, 0.042, 0.036, 0.028, 0.019, 0], R_HORN, ['head'], sides=7, cap1=False)
        for (k, dv, L) in ((1, V(0.06 * X, -0.12, 0.12), 0.24), (3, V(0.1 * X, -0.06, 0.14), 0.21),
                           (4, V(-0.02 * X, 0.06, 0.12), 0.14)):
            b0 = beam[k]
            cone(ant, b0, b0 + dv.normalized() * L, 0.022, ['head'], region=R_HORN, sides=6, n=4,
                 bend=V(0, 0, 0.02))
        cone(ant, beam[0] + V(0, -0.01, 0.02), beam[0] + V(0.04 * X, -0.16, 0.08), 0.02, ['head'], region=R_HORN,
             sides=6, n=4)
    for i in range(len(ant.verts)): ant.fixed[i] = {'head': 1.0}
    parts.append((ant, False, 0))
    # the ruff: rows of broad feather blades round the neck, lying back and down over the breast and shoulders, the
    # plumage spilling onto the stag's flanks as a ragged cape
    ruff = Part('Ruff', smooth=True)
    np_, nfr = resample(spine[3:7], 10)
    import random
    rr = random.Random(11)
    for i in range(1, 9, 1):
        c = np_[i]; fwd = (np_[min(9, i + 1)] - np_[i - 1]).normalized()
        rad_ = keyed(R, 0.55 + 0.45 * nfr[i])
        n = 9
        for k in range(n):
            th = TAU * (k + 0.5 * (i % 2)) / n
            side = fwd.cross(V(1, 0, 0)).normalized()
            if side.z < 0: side = -side
            o = (side * math.cos(th) + V(1, 0, 0) * math.sin(th)).normalized()
            root = c + o * (rad_[0] * 0.92)
            d = (-fwd * 1.0 + o * 0.42 + V(0, 0, -0.15)).normalized()
            L = (0.3 + 0.08 * rr.random()) * (1.2 if math.cos(th) < -0.3 else 1.0)
            b = [f'neck_{min(2, max(0, int((i - 1) / 3)))}', 'chest'] if i < 6 else ['chest']
            feather(ruff, root, d, L, 0.16, 0.02, o, {b[0]: 1.0}, K_PLUME, curl=0.03, sides=4,
                    prof=[(0.0, 0.6), (0.3, 1.0), (0.7, 0.75), (1.0, 0.0)])
    # the cape: a ragged row round the trunk where the feathers give way to the stag's hide
    for row, (n, y0, L0, lift) in enumerate(((15, -0.08, 0.42, 1.0), (13, 0.12, 0.34, 0.97))):
        for k in range(n):
            th = math.pi * ((k + 0.5 * row) / (n - 1)) * 1.5 - math.pi * 0.75
            o = V(math.sin(th), 0, math.cos(th))
            c = V(0, y0 + 0.05 * abs(math.sin(th)), 1.4 + DZ)
            root = c + V(o.x * 0.33, 0, o.z * 0.37) * lift
            d = (V(0, 1, 0) + o * 0.06 + V(0, 0, -0.08)).normalized()
            feather(ruff, root, d, L0 + 0.08 * rr.random(), 0.26, 0.014, o, {'chest': 0.5, 'hips': 0.5}, K_PLUME,
                    curl=0.06, sides=4, prof=[(0.0, 0.7), (0.3, 1.0), (0.7, 0.75), (1.0, 0.0)])
    # the trousers' hem: a fringe of feathers hanging round each foreleg's knee, over the top of the scaly shank
    hem = Part('Hem', smooth=True)
    Fl = [V(p) for p in P['front_leg']]
    kc = Fl[1] + (Fl[2] - Fl[1]) * 0.3; kd = (Fl[2] - Fl[1]).normalized()
    for k in range(8):
        th = TAU * k / 8
        o = (V(1, 0, 0) * math.cos(th) + kd.cross(V(1, 0, 0)).normalized() * math.sin(th)).normalized()
        feather(hem, kc - kd * 0.06 + o * 0.1, kd + o * 0.35, 0.2, 0.12, 0.018, o, {'forearm.L': 1.0}, K_PLUME,
                curl=0.04, sides=4, prof=[(0.0, 0.6), (0.3, 1.0), (0.7, 0.75), (1.0, 0.0)])
    parts.append((ruff, False, 0)); parts.append((hem, True, 0))
    # the tail: the stag's short tail and, from under it, long trailing feathers fanned a little
    tail = Part('Tail', smooth=True)
    t0, t1 = V(P['tail'][1]), V(P['tail'][2]); td = (t1 - t0).normalized()
    tup = V(1, 0, 0).cross(td).normalized()
    if tup.z < 0: tup = -tup
    for k in range(7):
        a = (k - 3) / 3
        d = (td + V(1, 0, 0) * a * 0.32 + V(0, 0, -0.12 * abs(a))).normalized()
        feather(tail, t0 + tup * (0.03 - 0.008 * abs(k - 3)), d, 0.85 - 0.18 * abs(a), 0.15, 0.03, tup,
                {tailb[1]: 1.0}, K_TAIL, curl=-0.08)
    cone(tail, V(P['tail'][0]) + V(0, 0, 0.02), t1 + V(0, 0, 0.02), 0.09, tailb[:2], region=R_BODY, sides=8, n=4)
    parts.append((tail, False, 0))
    # the hind legs: a stag's, a deep haunch, a slim shin back to the hock, the cannon straight down, the hoof
    hl = Part('HindLegs', smooth=True, subdiv=True)
    L = [V(p) for p in P['back_leg']]
    lp = [L[0] + V(-0.04, 0.0, 0.12), L[0], (L[0] + L[1]) / 2, L[1], (L[1] + L[2]) / 2, L[2], (L[2] + L[3]) / 2, L[3],
          L[3] + V(0, -0.03, -0.05)]
    loft(hl, lp, [(0.19, 0.24), (0.22, 0.28), (0.18, 0.23), (0.12, 0.14), (0.08, 0.09), (0.075, 0.085), (0.058, 0.064),
                  (0.064, 0.07), (0.066, 0.072)], R_LEG, ['hips', 'thigh.L', 'shin.L', 'foot.L', 'toe.L'], sides=10)
    parts.append((hl, True, 0))
    hoof = Part('Hooves', smooth=True)
    for dx in (0.028, -0.028):  # two toes: a cloven hoof
        b0 = L[3] + V(dx * 1.2, -0.03, -0.04)
        loft(hoof, [b0, b0 + V(dx * 0.2, -0.05, -0.06), b0 + V(dx * 0.3, -0.12, -0.12)],
             [(0.045, 0.05), (0.042, 0.045), (0.014, 0.012)], R_HOOF, ['toe.L'], sides=8)
    for i in range(len(hoof.verts)): hoof.fixed[i] = {'toe.L': 1.0}
    parts.append((hoof, True, 0))
    # the forelegs: a bird's, a feathered thigh ("trousers") down to the knee, a scaly shank, four toes with talons
    th_ = Part('ForeThighs', smooth=True, subdiv=True)
    F = [V(p) for p in P['front_leg']]
    loft(th_, [F[0] + V(-0.02, 0, 0.12), F[0], (F[0] + F[1]) / 2, F[1], F[1] + (F[2] - F[1]) * 0.3, F[1] + (F[2] - F[1]) * 0.45],
         [(0.17, 0.19), (0.19, 0.21), (0.18, 0.19), (0.15, 0.15), (0.12, 0.12), (0.09, 0.09)], R_THIGH,
         ['chest', 'upperarm.L', 'forearm.L'], sides=10)
    parts.append((th_, True, 0))
    fl = Part('ForeShanks', smooth=True, subdiv=True)
    loft(fl, [F[1] + (F[2] - F[1]) * 0.15, (F[1] + F[2]) / 2, F[2], (F[2] + F[3]) / 2, F[3] + V(0, 0, 0.02)],
         [(0.085, 0.085), (0.075, 0.075), (0.08, 0.075), (0.066, 0.06), (0.075, 0.066)], R_SCALE,
         ['forearm.L', 'hand.L', 'fingers.L'], sides=10)
    parts.append((fl, True, 0))
    feet = Part('ForeFeet', smooth=True)
    ank = F[3]
    for dx, tip in ((0.0, (0.0, -0.22, -0.06)), (0.07, (0.08, -0.18, -0.06)), (-0.07, (-0.08, -0.18, -0.06)),
                    (0.0, (0.0, 0.13, -0.05))):
        a0 = ank + V(dx * 0.3, 0, -0.01); t = ank + V(*tip)
        pts = bez(a0, (a0 + t) / 2 + V(0, 0, 0.04), t, 4)
        loft(feet, pts, [(0.042, 0.04), (0.037, 0.034), (0.032, 0.029), (0.027, 0.024)], R_SCALE, ['fingers.L'], sides=7)
        dd = (pts[-1] - pts[-2]).normalized()
        cone(feet, t, t + dd * 0.09 + V(0, 0, -0.08), 0.028, ['fingers.L'], region=R_TALON, sides=6, n=5,
             bend=dd * 0.03)
    for i in range(len(feet.verts)): feet.fixed[i] = {'fingers.L': 1.0}
    parts.append((feet, True, 0))
    return parts

# ---------------------------------------------------------------- painting
PALETTES = {
    # The core (Feralas's and Ashenvale's flocks): sapphire plumage, green-and-teal wings, a teal head paling to the
    # cheeks, a horn-grey beak with a dark hook, tan hide on the hindquarters with dark legs, ivory antlers.
    'hippogryph': dict(pl=rgb(44, 92, 182), pl_d=rgb(16, 30, 86), pl_l=rgb(120, 190, 236), breast=rgb(84, 150, 212),
                       f=rgb(34, 150, 122), fd=rgb(14, 48, 70), fl=rgb(150, 236, 196), tip=rgb(26, 46, 120),
                       under=rgb(90, 140, 190), hd=rgb(58, 150, 188), hd_l=rgb(178, 232, 238), hd_d=rgb(22, 56, 100),
                       fur=rgb(168, 128, 92), fur_l=rgb(226, 196, 156), fur_d=rgb(86, 58, 44), leg=rgb(62, 44, 40),
                       hoof=rgb(34, 28, 28), beak=rgb(206, 204, 192), beak_d=rgb(52, 50, 62), horn=rgb(226, 212, 176),
                       horn_d=rgb(110, 90, 70), talon=rgb(26, 22, 28), scale=rgb(70, 82, 110), scale_d=rgb(30, 36, 56),
                       mouth=rgb(120, 34, 50), tail=rgb(40, 120, 160)),
    # Variant a (Azshara's thunderheads): blue-black teal plumage and wings, a flame-orange breast and wing linings.
    'variant-a': dict(pl=rgb(22, 62, 78), pl_d=rgb(8, 20, 30), pl_l=rgb(70, 150, 160), breast=rgb(232, 96, 40),
                      f=rgb(26, 80, 92), fd=rgb(8, 22, 32), fl=rgb(90, 190, 190), tip=rgb(12, 20, 30),
                      under=rgb(220, 100, 44), hd=rgb(30, 86, 104), hd_l=rgb(110, 190, 196), hd_d=rgb(10, 28, 40),
                      fur=rgb(52, 46, 52), fur_l=rgb(100, 90, 96), fur_d=rgb(20, 16, 20), leg=rgb(22, 20, 24),
                      hoof=rgb(16, 14, 16), beak=rgb(60, 64, 76), beak_d=rgb(16, 16, 22), horn=rgb(214, 206, 186),
                      horn_d=rgb(90, 80, 70), talon=rgb(16, 14, 18), scale=rgb(40, 44, 56), scale_d=rgb(14, 16, 24),
                      mouth=rgb(120, 34, 50), tail=rgb(30, 90, 104)),
    # Variant b (the stagwings): white plumage, brown wings with dark tips, a white head, tan hide.
    'variant-b': dict(pl=rgb(226, 226, 230), pl_d=rgb(130, 130, 150), pl_l=rgb(255, 255, 255), breast=rgb(240, 236, 228),
                      f=rgb(140, 84, 50), fd=rgb(56, 30, 20), fl=rgb(230, 190, 150), tip=rgb(40, 24, 18),
                      under=rgb(220, 200, 180), hd=rgb(236, 236, 240), hd_l=rgb(255, 255, 255), hd_d=rgb(120, 120, 140),
                      fur=rgb(176, 130, 90), fur_l=rgb(232, 204, 166), fur_d=rgb(90, 60, 40), leg=rgb(70, 48, 38),
                      hoof=rgb(34, 28, 28), beak=rgb(240, 196, 90), beak_d=rgb(70, 50, 30), horn=rgb(226, 212, 176),
                      horn_d=rgb(110, 90, 70), talon=rgb(26, 22, 28), scale=rgb(214, 170, 80), scale_d=rgb(120, 80, 40),
                      mouth=rgb(120, 34, 50), tail=rgb(150, 96, 60)),
}

def paint(maps, PAL):
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W_ = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t, kind = par[..., 0], par[..., 1], ext[..., 0]
    nz = nor[..., 2]; aov = ao[..., 0]; P3 = pos[..., :3]
    rng = np.random.default_rng(5)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    def full(c): return np.broadcast_to(c, (H, W_, 3)).copy()
    col = full(PAL['pl'])
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2   # 0 on top, 1 underneath
    # -- plumage: rows of overlapping scalloped feathers, dark at the root, lit at the free end; the breast paler
    def plumage(sv, tv, rows, cols_, base, dark, light, breast_k):
        rv = sv * rows; row = np.floor(rv); fv = rv - row
        cu = tv * cols_ + 0.5 * (row % 2); fu = cu - np.floor(cu)
        tipk = ss(0.35, 1.0, fv) * (1 - ss(0.55, 1.0, np.abs(fu - 0.5) * 2))
        c = mx(base, light, tipk * 0.45)
        c = mx(c, dark, (1 - ss(0.0, 0.3, fv)) * 0.45)
        c = mx(c, dark, ss(0.38, 0.5, np.abs(fu - 0.5)) * 0.35)
        return mx(c, PAL['breast'], breast_k)
    # the trunk: hide behind, plumage in front (s past ~0.52, the boundary ragged), the breast paler underneath
    jag = 0.03 * np.sin(t * TAU * 7) + 0.02 * np.sin(t * TAU * 13 + 1.0)
    feath = ss(0.5, 0.56, s + jag)
    pl = plumage(s, t, 70, 12, PAL['pl'], PAL['pl_d'], PAL['pl_l'], ss(0.55, 0.9, round_) * 0.8)
    pl = mx(pl, PAL['pl_d'], (1 - ss(0.0, 0.3, round_)) * 0.35)  # (darker down the nape)
    pl = mx(pl, PAL['hd'], ss(0.85, 0.97, s) * 0.8)  # (into the head's colour)
    fur = mx(PAL['fur'], PAL['fur_l'], ss(0.45, 0.9, round_) * 0.8)
    fur = mx(fur, PAL['fur_d'], (1 - ss(0.0, 0.35, round_)) * 0.55)
    stroke = 0.5 + 0.5 * np.sin(s * TAU * 40 + np.sin(t * TAU * 6) * 2)
    fur = fur * (0.92 + 0.08 * stroke)[..., None]
    body = mx(fur, pl, feath)
    col = np.where((reg == R_BODY)[..., None], body, col)
    # the wing arms (s from 0.62): plumage like the shoulder
    # the feathered thighs of the forelegs
    thigh = plumage(s, t, 9, 8, PAL['pl'], PAL['pl_d'], PAL['pl_l'], ss(0.5, 0.9, round_) * 0.4)
    col = np.where((reg == R_THIGH)[..., None], thigh, col)
    # -- feather blades: dark at the root, the colour down the vane, raked barbs, a pale shaft, a lit rim; primaries
    #    tipped dark, undersides in the lining colour; plumes (ruff, cape, crest) in the plumage's colours
    edge_d = np.abs(round_ - 0.5) * 2
    top = round_ < 0.5
    plume = kind > 0.8; tailf = (kind > 0.6) & (kind < 0.8); prim = kind < 0.2
    fmain = np.where(plume[..., None], full(PAL['pl']), np.where(tailf[..., None], full(PAL['tail']), full(PAL['f'])))
    fdark = np.where(plume[..., None], full(PAL['pl_d']), full(PAL['fd']))
    flite = np.where(plume[..., None], full(PAL['pl_l']), full(PAL['fl']))
    base = mx(fdark, fmain, ss(0.0, 0.45, s))
    base = mx(base, flite, ss(0.55, 1.0, s) * 0.35)
    barb = 0.5 + 0.5 * np.sin((s * 24 - (1 - edge_d) * 5) * TAU * 0.5)
    base = base * (0.88 + 0.12 * barb)[..., None]
    base = mx(base, flite, ss(0.7, 1.0, 1 - edge_d) * 0.6)
    shaft = (1 - ss(0.0, 0.1, 1 - edge_d)) * ss(0.05, 0.2, s) * (1 - ss(0.85, 1.0, s))
    base = mx(base, flite * 1.05, shaft * 0.6)
    base = mx(base, full(PAL['tip']), (ss(0.7, 0.98, s) * (prim | tailf) * 0.6).astype(np.float32))
    under = np.where(plume[..., None], full(PAL['breast']), full(PAL['under']))
    base = mx(base, under, ((~top) * 0.5).astype(np.float32))
    col = np.where((reg == R_FEATHER)[..., None], base, col)
    # -- the head: small feathers in the head's colour, pale cheeks and throat, dark round the eyes and over the crown
    hdc = plumage(s, t, 14, 14, PAL['hd'], PAL['hd_d'], PAL['hd_l'], 0)
    hdc = mx(hdc, PAL['hd_l'], ss(0.45, 0.85, round_) * 0.6)
    hdc = mx(hdc, PAL['hd_d'], (1 - ss(0.0, 0.3, round_)) * 0.4)
    for X in (1, -1):
        e = np.array((EYE_C.x * X, EYE_C.y, EYE_C.z), dtype=np.float32)
        dd = np.linalg.norm(P3 - e, axis=2)
        hdc = mx(hdc, PAL['hd_d'] * 0.5, (1 - ss(0.045, 0.085, dd)) * 0.85)
        # a pale streak back from the eye, as the wiki's birds have
        back = P3 - e; along = back[..., 1] * 1.0
        streak = (1 - ss(0.0, 0.04, np.abs(back[..., 2] - 0.01 - along * 0.2))) * ss(0.04, 0.08, along) * (1 - ss(0.16, 0.26, along))
        hdc = mx(hdc, PAL['hd_l'], streak * 0.7)
    col = np.where((reg == R_HEAD)[..., None], hdc, col)
    # -- legs: the stag's hide darkening down the shanks; hooves glossy dark
    lg = mx(PAL['fur'], PAL['leg'], ss(0.25, 0.55, s))
    lg = mx(lg, PAL['fur_l'], ss(0.6, 1.0, round_) * (1 - ss(0.3, 0.5, s)) * 0.6)
    col = np.where((reg == R_LEG)[..., None], lg, col)
    hf = mx(PAL['hoof'], PAL['hoof'] * 2.2, ss(0.6, 0.0, round_) * 0.3)
    col = np.where((reg == R_HOOF)[..., None], hf, col)
    # -- the bird's shanks and toes: banded scutes
    band = (s * 18) % 1.0
    sc = mx(PAL['scale'], PAL['scale_d'], ss(0.7, 0.95, band) * 0.7 + ss(0.4, 1.0, round_) * 0.25)
    col = np.where((reg == R_SCALE)[..., None], sc, col)
    tl = mx(PAL['talon'], PAL['talon'] * 4.0, ss(0.4, 1.0, s) * 0.35)
    col = np.where((reg == R_TALON)[..., None], tl, col)
    # -- beak: horn, the hook dark; antlers ivory, dark at the burr and pale to the tines
    bk = mx(PAL['beak'], PAL['beak_d'], ss(0.5, 0.85, s))
    bk = mx(bk, PAL['beak'] * 1.1, (1 - ss(0.0, 0.25, round_)) * (1 - ss(0.5, 0.8, s)) * 0.4)
    col = np.where((reg == R_BEAK)[..., None], bk, col)
    hn = mx(PAL['horn_d'], PAL['horn'], ss(0.0, 0.35, s))
    hn = mx(hn, PAL['horn'] * 1.1, ss(0.6, 1.0, s) * 0.4)
    col = np.where((reg == R_HORN)[..., None], hn, col)
    col = np.where((reg == R_MOUTH)[..., None], full(PAL['mouth']), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.82 + 0.26 * np.clip(nz, -1, 1)
    occ = 0.5 + 0.5 * np.clip(aov, 0, 1) ** 1.1
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W_, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS) \
        .quantize(160, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# Clip settings for the dragon kit's five clips: the wings held high and half folded at rest, beating as it runs; a
# peck with the beak for the bite.
A = dict(size=1.0, wing_spread=0, wing_fold=0.0, wing_sweep=0, run_flap=26, jaw_open=34, bite_flare=18, death_drop=0.78)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig('Hippogryph_Rig', P)
segs = bone_segs(rig)
tmp = bpy.data.materials.new('tmp')
obs = []
for part, both, solid in body_parts() + wing_parts():
    obs.append(build_part(part, rig, segs, tmp, False, solid))
    if both: obs.append(build_part(part, rig, segs, tmp, True, solid))
body = join(obs, 'Hippogryph_Body')
maps = bake_maps(body, 1024)
TEX = None
for key in ('hippogryph', 'variant-a', 'variant-b'):
    img = save_png(paint(maps, PALETTES[key]), f'{OUT}/{key if key == "hippogryph" else "hippogryph-" + key}_texture.png')
    if key == 'hippogryph': TEX = img
TEX.pack()
mat = bpy.data.materials.new('hippogryph'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
eye = eyes('hippogryph', P, rig, glow_material('hippogryph', (1.0, 0.72, 0.2), 0.45), segs)
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print('HIPPOGRYPH triangles', tris, 'bones', len(rig.data.bones))
dragon_clips(rig, P, A)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/hippogryph.blend')
export(rig, [body, eye], f'{OUT}/hippogryph.glb')
