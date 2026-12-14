# Builds the red canyons' wind serpents (models/windserpent source GLB) in Blender, headless: a winged serpent the old
# world's way, hanging in the air on its wings. Neither pack has the body plan (KayKit has no serpent; Quaternius's
# snake is a ground snake with no wings and a chibi head, its dragons legless chibi flyers), so this is new geometry on
# a rig of its own with its own clips, using the dragon kit's weighting, baking and keying helpers
# (scripts/blender/dragonkit.py), as the vulture does.
#
# What makes it read as a wind serpent at phone distance, from the old world's cloud serpents and thunderhawks:
#   - a long slender serpent standing upright in the air: the body rising to the shoulders, the neck curving up and
#     forward to the head, the tail hanging below and hooking forward at its end;
#   - a pale belly of ridged plates all the way down the front, scalloped scales on the back;
#   - two big wings from the shoulders, the arm rising to a long spike, the wing hanging from it as rows of big
#     overlapping scale-feathers, pale at the edges, the trailing edge a row of points;
#   - a small long-faced head, one smooth piece with the neck (no seam: the body's tube runs on into the snout), and a
#     tall crown of spiky plumes swept up and back, frills at the cheeks.
#
#   python scripts/blender/windserpent.py <out dir>
#
# Writes <out>/windserpent.glb (Idle, Fly, Bite, Breath, Hit, Death), <out>/windserpent.blend,
# <out>/windserpent_texture.png (green and gold, the Windfang Serpent), <out>/windserpent-cloud_texture.png (lilac and
# white, the Elder Skycoil, swapped in by the game) and the extra palettes <out>/windserpent-variant-a_texture.png
# (orange, the thunderhawks') and -variant-b (blue).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser,
                       merge, export, keyed, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
HS = 1.35   # the head drawn bigger than life, so the long face and the crown read from the game's camera

# Regions (the 'reg' UV's u, as region / 16); a feather's row in its v.
R_BODY, R_FEATHER, R_ARM, R_CREST, R_SPIKE, R_JAW, R_MOUTH, R_TOOTH = range(8)
K_TRAIL, K_MID, K_INNER = 0.1, 0.5, 0.9

# ---------------------------------------------------------------- the spine (front -Y, up Z, origin on the ground)
HD = V(0, -1, -0.16).normalized()            # the way the head points: forward, a little down
C = [V(p) for p in [(0, -0.30, 0.34), (0, -0.26, 0.15), (0, -0.08, 0.06), (0, 0.10, 0.20), (0, 0.16, 0.52),
                    (0, 0.12, 0.90), (0, 0.04, 1.24), (0, -0.02, 1.54), (0, -0.04, 1.82), (0, -0.02, 2.06),
                    (0, -0.04, 2.27), (0, -0.11, 2.42)]]
H0 = C[11]
C += [H0 + HD * (0.08 * HS) + V(0, 0, 0.015), H0 + HD * (0.17 * HS), H0 + HD * (0.27 * HS), H0 + HD * (0.35 * HS)]
U_HIPS, U_SHOULDER, U_HEAD = 6, 8, 11
# radii (across, front-to-back) along the spine, keyed by control point
RADII = [(0, (0.016, 0.016)), (1, (0.03, 0.03)), (2, (0.045, 0.045)), (3, (0.06, 0.06)), (4, (0.074, 0.074)),
         (5, (0.09, 0.088)), (6, (0.108, 0.104)), (7, (0.125, 0.122)), (8, (0.13, 0.125)), (9, (0.102, 0.1)),
         (10, (0.088, 0.088)), (11, (0.078 * HS, 0.082 * HS)), (12, (0.082 * HS, 0.088 * HS)),
         (13, (0.066 * HS, 0.064 * HS)), (14, (0.046 * HS, 0.04 * HS)), (15, (0.02 * HS, 0.017 * HS))]
WING = [V(p) for p in [(0.08, 0.03, 1.80), (0.46, 0.12, 2.00), (0.82, 0.08, 2.32), (1.22, 0.16, 2.92)]]
SPINE_BONES = ['tail_5', 'tail_4', 'tail_3', 'tail_2', 'tail_1', 'tail_0', 'hips', 'chest', 'neck_0', 'neck_1', 'neck_2']

def spline(pts, per=10):
    """Catmull-Rom through pts: [(point, u)] with u the control-point index (fractional), `per` samples a segment,
    more where a segment is long."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        n = max(3, int(per * (p2 - p1).length / 0.12))
        for k in range(n):
            t = k / n
            out.append((0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3), i + t))
    out.append((pts[-1], len(pts) - 1.0))
    return out

def frames(pts, n0, at):
    """Parallel-transported frames along pts: (tangent, belly normal, side) at each, seeded with n0 at index `at`."""
    T = []
    for i in range(len(pts)):
        T.append((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized())
    N = [None] * len(pts)
    n = (n0 - T[at] * n0.dot(T[at])).normalized(); N[at] = n
    for rng_, step in ((range(at + 1, len(pts)), -1), (range(at - 1, -1, -1), 1)):
        for i in rng_:
            prev = N[i + step]; q = T[i + step].rotation_difference(T[i])
            v = q @ prev; v = (v - T[i] * v.dot(T[i])).normalized(); N[i] = v
    S = [T[i].cross(N[i]).normalized() for i in range(len(pts))]
    return T, N, S

SAMP = spline(C, per=5)
SP = [p for p, u in SAMP]; SU = [u for p, u in SAMP]
iS = min(range(len(SU)), key=lambda i: abs(SU[i] - U_SHOULDER))
TT, NN, SS = frames(SP, V(0, -1, 0), iS)
def at_u(u):
    """The spine's point, belly normal and side (+X on the left) nearest control index u."""
    i = min(range(len(SU)), key=lambda k: abs(SU[k] - u))
    s = SS[i] if SS[i].x >= 0 else -SS[i]
    return SP[i], NN[i], s
HE = C[15]                                    # the snout's tip (the head bone's tail)
JAW0 = at_u(12.0)[0] + V(0, 0, -0.088 * HS) + HD * (0.01 * HS)   # the jaw's hinge
JAW1 = HE + V(0, 0, -0.07 * HS) + HD * (-0.03 * HS)

def make_rig():
    arm = bpy.data.armatures.new('WindSerpent_Rig'); rig = bpy.data.objects.new('WindSerpent_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', C[6], C[7], 'root'); bone('chest', C[7], C[8], 'hips')
    bone('neck_0', C[8], C[9], 'chest'); bone('neck_1', C[9], C[10], 'neck_0'); bone('neck_2', C[10], C[11], 'neck_1')
    bone('head', C[11], HE, 'neck_2'); bone('jaw', JAW0, JAW1, 'head')
    prev = 'hips'
    for i in range(6):
        bone(f'tail_{i}', C[6 - i], C[5 - i], prev); prev = f'tail_{i}'
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        bone(f'wing1.{s}', m(WING[0]), m(WING[1]), 'chest'); bone(f'wing2.{s}', m(WING[1]), m(WING[2]), f'wing1.{s}')
        bone(f'wing3.{s}', m(WING[2]), m(WING[3]), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the body: one smooth tube from tail tip to snout
def body_parts():
    parts = []
    body = Part('Body', smooth=True)
    sides = 16
    verts, faces, par, cand, fixed = [], [], [], [], []
    rings = []
    for i, (p, u) in enumerate(SAMP):
        rx, rz = keyed(RADII, u)
        if u < 11: rx, rz = rx * 1.15, rz * 1.15   # (a little stouter than life, to read at phone distance)
        n, sd = NN[i], SS[i]
        ridge = 0.5 + 0.5 * math.cos(u * TAU * 3.2) if u < 11 else 0.0   # (the belly's ridged plates)
        ring = []
        for k in range(sides):
            th = TAU * k / sides
            c = math.cos(th)
            sc = 1 + 0.06 * max(0.0, c) ** 1.5 * ridge
            if u > 11.2:   # the head: a flatter underside under the snout, a rounded crown
                sc *= 1 - 0.18 * max(0.0, c) ** 2 * ss(11.2, 12.5, u)
                # brows: a ridge grown out of the skull over each eye, highest at the front of the eye, swept back
                ang = math.atan2(abs(math.sin(th)), -c)     # (0 on top of the head, 90 degrees at the side)
                g = math.exp(-((ang - rad(42)) / rad(18)) ** 2) * math.exp(-((u - 12.75) / 0.4) ** 2)
                sc *= 1 + 0.24 * g
            verts.append(p + (n * math.cos(th) * rz + sd * math.sin(th) * rx) * sc); ring.append(len(verts) - 1)
        rings.append(ring)
    # a point at each end
    verts.append(SP[0] - TT[0] * 0.02); tip0 = len(verts) - 1
    verts.append(HE + HD * 0.012); tip1 = len(verts) - 1
    L = [0.0]
    for a, b in zip(SP, SP[1:]): L.append(L[-1] + (b - a).length)
    S_ = [l / L[-1] for l in L]
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((A[k], A[k2], B[k2], B[k]))
            par.append([(S_[i], k / sides), (S_[i], (k + 1) / sides), (S_[i + 1], (k + 1) / sides), (S_[i + 1], k / sides)])
    for k in range(sides):
        k2 = (k + 1) % sides
        faces.append((rings[0][k2], rings[0][k], tip0)); par.append([(0, (k + 1) / sides), (0, k / sides), (0, 0.5)])
        faces.append((rings[-1][k], rings[-1][k2], tip1)); par.append([(1, k / sides), (1, (k + 1) / sides), (1, 0.5)])
    body.add(verts, faces, par, R_BODY, SPINE_BONES + ['head'])
    # weights: along the spine by the control index each ring sits at (smooth across each joint)
    bone_at = lambda u: ('head' if u >= 11 else SPINE_BONES[min(10, int(u))])
    for i, ring in enumerate(rings):
        u = SU[i]
        w = {}
        b0 = bone_at(u)
        f = u - math.floor(u)
        if u >= 11.35: w = {'head': 1.0}
        elif u >= 11: k = (u - 11) / 0.35; w = {'head': 0.5 + 0.5 * k, 'neck_2': 0.5 - 0.5 * k}
        elif f < 0.3 and u > 0.3:
            k = 0.5 + f / 0.6; w = {b0: k, bone_at(u - 0.5): 1 - k}
        elif f > 0.7 and u < 10.7:
            k = 0.5 + (1 - f) / 0.6; w = {b0: k, bone_at(u + 0.5): 1 - k}
        else: w = {b0: 1.0}
        w = {b: x for b, x in w.items() if x > 0.01}
        for vi in ring: body.fixed[vi] = w
    body.fixed[tip0] = {'tail_5': 1.0}; body.fixed[tip1] = {'head': 1.0}
    parts.append((body, False, 0))
    S_HEAD = S_[min(range(len(SU)), key=lambda k: abs(SU[k] - 11))]
    return parts, S_HEAD

def head_parts():
    """The jaw, the mouth, fangs, brows, the crown of plumes, cheek frills and the neck's crest."""
    parts = []
    head = Part('HeadBits', smooth=True)
    hd = HD
    # the jaw: a slim lower bill tucked up under the snout, pale underneath
    jd = (JAW1 - JAW0).normalized()
    jp = [JAW0 - jd * 0.07 * HS + V(0, 0, 0.03 * HS), JAW0 - jd * 0.02 * HS + V(0, 0, 0.008 * HS), JAW0 + jd * 0.06 * HS,
          JAW0 + jd * 0.13 * HS, JAW0 + jd * 0.2 * HS, JAW1]
    loft(head, jp, [0, (0.05 * HS, 0.032 * HS), (0.056 * HS, 0.036 * HS), (0.046 * HS, 0.029 * HS), (0.031 * HS, 0.02 * HS), 0],
         R_JAW, ['jaw'], sides=12, up=(0, 0, 1), cap0=False, cap1=False)
    loft(head, [JAW0 + jd * 0.03 * HS + V(0, 0, 0.022 * HS), JAW0 + jd * 0.12 * HS + V(0, 0, 0.02 * HS),
                JAW0 + jd * 0.2 * HS + V(0, 0, 0.012 * HS)],
         [(0.034 * HS, 0.01 * HS), (0.026 * HS, 0.008 * HS), 0], R_MOUTH, ['jaw'], sides=8, cap1=False)
    nj = len(head.verts)
    for i in range(nj): head.fixed[i] = {'jaw': 1.0}
    # the mouth's roof (dark, seen when it opens) and two fangs at the front of the upper bill
    p13, n13, s13 = at_u(13.6)
    loft(head, [at_u(12.3)[0] + n13 * 0.045 * HS, p13 + n13 * 0.03 * HS, at_u(14.6)[0] + n13 * 0.012 * HS],
         [(0.04 * HS, 0.012 * HS), (0.032 * HS, 0.01 * HS), 0], R_MOUTH, ['head'], sides=8, up=(0, 0, 1), cap1=False)
    for X in (1, -1):
        r = at_u(14.2)[0] + V(0.026 * HS * X, 0, -0.024 * HS)
        cone(head, r, r + V(0.003 * X, -0.006, -0.05 * HS), 0.011 * HS, ['head'], region=R_TOOTH, sides=6, n=4,
             bend=V(0, 0.008, 0))
    for i in range(nj, len(head.verts)): head.fixed[i] = {'head': 1.0}
    parts.append((head, False, 0))
    # the crown: a tall fan of thick spiky plumes on the skull, swept up and back, splayed left and right so it reads
    # from the front as well as the side; the middle ones the tallest
    crest = Part('Crest', smooth=True)
    NCR = 11
    for k in range(NCR):
        f = k / (NCR - 1)
        u = 12.9 - 1.6 * f
        p, n, s = at_u(u)
        root = p - n * (keyed(RADII, u)[1] * 0.75)
        ang = rad(-10 + 105 * f)                      # from leaning a little forward to swept back
        d = (V(0, -math.sin(-ang), math.cos(ang)) if False else V(0, math.sin(ang), math.cos(ang)))
        spl = ((-1) ** k) * (0.12 + 0.22 * (1 - abs(f - 0.5) * 2))
        d = (d + V(spl, 0, 0)).normalized()
        Lc = (0.16 + 0.22 * math.sin(math.pi * (0.15 + 0.75 * f))) * HS
        side = V(1, 0, 0).cross(d).normalized()
        plume(crest, root, d, Lc, 0.058 * HS, 0.022 * HS, V(1, 0, 0), {'head': 1.0}, 0.3, curl=-0.1)
    # cheek frills: two per side, swept back from behind the jaw
    for X in (1, -1):
        for j, (u, L_, up_) in enumerate(((12.0, 0.15, 0.25), (11.6, 0.12, -0.05))):
            p, n, s = at_u(u)
            root = p + s * X * keyed(RADII, u)[0] * 0.7 + n * 0.01
            d = (V(0, 1, 0) * 0.8 + V(X, 0, 0) * 0.55 + V(0, 0, up_)).normalized()
            plume(crest, root, d, L_ * HS, 0.06 * HS, 0.02 * HS, V(0, 0, 1), {'head': 1.0}, 0.7, curl=0.05)
    # the neck's crest: a row of small swept spines down the back of the neck
    for k in range(6):
        u = 10.9 - 0.45 * k
        p, n, s = at_u(u)
        bn = 'neck_2' if u > 10 else ('neck_1' if u > 9 else 'neck_0')
        root = p - n * keyed(RADII, u)[1] * 0.8
        d = (-n * 0.7 + V(0, 0, -1) * 0.55).normalized()
        plume(crest, root, d, (0.13 - 0.012 * k) * (1.1 if k < 2 else 1.0), 0.05, 0.018, V(1, 0, 0), {bn: 1.0}, 0.5,
              curl=0.05)
    parts.append((crest, False, 0))
    return parts

def plume(part, root, d, length, width, thick, n_up, weights, kind, curl=0.1, region=R_CREST, prof=None):
    """A thick, pointed blade from root along d, broad in the plane whose normal is n_up, cambered by curl; rigid."""
    d = V(d).normalized(); n_up = V(n_up); n_up = (n_up - d * n_up.dot(d)).normalized()
    prof = prof or [(0.0, 0.45), (0.18, 0.9), (0.45, 1.0), (0.75, 0.6), (1.0, 0.0)]
    pts, rads = [], []
    for f, w in prof:
        pts.append(V(root) + d * (length * f) - n_up * (curl * length * f * f))
        rads.append((width * 0.5 * w, thick * (0.4 + 0.6 * w)) if w > 0 else 0)
    b = len(part.verts)
    loft(part, pts, rads, region, list(weights), sides=6, up=tuple(n_up), cap1=False, extra=kind)
    for i in range(b, len(part.verts)): part.fixed[i] = dict(weights)

# ---------------------------------------------------------------- the wings
def wing_path(u):
    """A point on the left wing's arm (u from 0 at the shoulder to 3 at the tip) and the bone weights there."""
    i = min(2, int(u)); f = u - i
    p = WING[i] + (WING[i + 1] - WING[i]) * f
    bones = ['wing1.L', 'wing2.L', 'wing3.L']
    if i == 0 and f < 0.2: w = {'chest': 0.5 - f * 2.5, 'wing1.L': 0.5 + f * 2.5}
    elif f < 0.15 and i > 0: k = 0.5 + f / 0.3; w = {bones[i - 1]: 1 - k, bones[i]: k}
    elif f > 0.85 and i < 2: k = 0.5 + (1 - f) / 0.3; w = {bones[i]: k, bones[i + 1]: 1 - k}
    else: w = {bones[i]: 1.0}
    return p, {b: x for b, x in w.items() if x > 0.01}

# the wing's trailing edge, from by the body (k = 0) to the wing's tip (k = 1)
TRAIL = [(0.0, (0.15, 0.16, 1.38)), (0.3, (0.48, 0.2, 1.46)), (0.6, (0.86, 0.2, 1.72)), (0.82, (1.1, 0.2, 2.2)),
         (1.0, (1.3, 0.2, 2.78))]
def wing_parts():
    arm = Part('WingArm', smooth=True)
    fe = Part('WingFeathers', smooth=True)
    W = WING
    path = [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2], W[2] + (W[3] - W[2]) * 0.5, W[3]]
    loft(arm, path, [(0.07, 0.07), (0.055, 0.05), (0.048, 0.044), (0.04, 0.036), (0.038, 0.034), (0.026, 0.024), 0],
         R_ARM, ['chest', 'wing1.L', 'wing2.L', 'wing3.L'], sides=10, up=(0, -1, 0), cap1=False)
    # spurs: a hooked claw at the wrist, a smaller one at the elbow
    cone(arm, W[2] + V(0, -0.01, 0.02), W[2] + V(0.02, -0.04, 0.2), 0.03, ['wing2.L', 'wing3.L'], region=R_SPIKE,
         sides=7, n=5, bend=V(-0.04, 0, 0))
    cone(arm, W[1] + V(0, -0.01, 0.02), W[1] + V(-0.02, 0.02, 0.13), 0.024, ['wing1.L', 'wing2.L'], region=R_SPIKE,
         sides=7, n=5, bend=V(-0.03, 0, 0))
    fwd = V(0, -1, 0)
    # three rows of big scale-feathers hanging from the arm to the trailing edge: the trailing row longest, each row
    # in front of the last (the front face is what the camera sees); pointed tips make the trailing edge's teeth
    for row, (N, frac, wd, kind, z) in enumerate(((13, 1.0, 0.2, K_TRAIL, 0.0), (11, 0.66, 0.2, K_MID, 0.022),
                                                  (9, 0.36, 0.18, K_INNER, 0.04))):
        for i in range(N):
            k = (i + 0.5 * (row % 2)) / (N - 0.5)
            k = min(k, 0.97)
            u = 0.12 + 2.78 * k
            p, w = wing_path(u)
            te = V(keyed(TRAIL, k))
            d = te - p
            L = d.length * frac + (0.05 if row == 0 else 0.06)
            d = d.normalized()
            n_up = fwd  # (broad face to the front)
            width = wd * (1.0 - 0.35 * k * k) * (1.15 if row == 0 else 1.0)
            plume(fe, p + fwd * z + d * 0.02, d, L, width, 0.022, n_up, w, kind, curl=0.06, region=R_FEATHER,
                  prof=[(0.0, 0.55), (0.25, 1.0), (0.6, 0.95), (0.85, 0.55), (1.0, 0.0)])
    return [(arm, True, 0), (fe, True, 0)]

# ---------------------------------------------------------------- painting
PALETTES = {
    # The Windfang Serpent (the old world's venomous cloud serpents and vale screechers): green scales, a gold belly,
    # green wings paling to gold at the edges, a green crown tipped gold.
    'windserpent': dict(b=rgb(40, 140, 58), bd=rgb(12, 56, 30), bl=rgb(150, 214, 84), side=rgb(150, 186, 52),
                        belly=rgb(240, 214, 116), belly_d=rgb(150, 106, 40), f=rgb(60, 156, 62), fd=rgb(16, 66, 40),
                        fl=rgb(206, 222, 96), tip=rgb(252, 236, 150), crest=rgb(52, 168, 96), crest_d=rgb(14, 70, 48),
                        crest_tip=rgb(236, 250, 170), spike=rgb(40, 44, 30), spike_l=rgb(236, 224, 170),
                        mouth=rgb(120, 24, 40), tooth=rgb(246, 238, 210)),
    # The Elder Skycoil (the old world's elder cloud serpents of Thousand Needles): violet-blue scales, a lavender-white
    # belly, lilac wings paling to white, a white crown.
    'cloud': dict(b=rgb(96, 78, 186), bd=rgb(34, 24, 96), bl=rgb(190, 170, 250), side=rgb(150, 128, 226),
                  belly=rgb(238, 230, 252), belly_d=rgb(130, 110, 180), f=rgb(176, 136, 232), fd=rgb(84, 56, 160),
                  fl=rgb(236, 222, 255), tip=rgb(255, 255, 255), crest=rgb(236, 230, 255), crest_d=rgb(150, 120, 220),
                  crest_tip=rgb(255, 255, 255), spike=rgb(60, 44, 100), spike_l=rgb(240, 236, 255),
                  mouth=rgb(120, 30, 70), tooth=rgb(250, 246, 240)),
    # Variant a, orange (the thunderhawks'): orange scales, a cream belly, wings orange to yellow.
    'variant-a': dict(b=rgb(206, 92, 30), bd=rgb(110, 30, 14), bl=rgb(250, 176, 80), side=rgb(232, 150, 60),
                      belly=rgb(246, 224, 150), belly_d=rgb(160, 100, 50), f=rgb(222, 118, 40), fd=rgb(120, 40, 20),
                      fl=rgb(252, 204, 100), tip=rgb(255, 242, 170), crest=rgb(236, 150, 50), crest_d=rgb(130, 50, 20),
                      crest_tip=rgb(255, 236, 150), spike=rgb(50, 30, 20), spike_l=rgb(240, 220, 170),
                      mouth=rgb(120, 24, 30), tooth=rgb(246, 238, 210)),
    # Variant b, blue (a storm serpent): blue scales, a pale blue belly, wings blue to ice.
    'variant-b': dict(b=rgb(40, 96, 200), bd=rgb(14, 30, 90), bl=rgb(140, 200, 255), side=rgb(90, 150, 230),
                      belly=rgb(206, 228, 250), belly_d=rgb(90, 120, 170), f=rgb(60, 128, 220), fd=rgb(20, 46, 120),
                      fl=rgb(176, 222, 255), tip=rgb(240, 250, 255), crest=rgb(120, 190, 250), crest_d=rgb(30, 70, 150),
                      crest_tip=rgb(240, 250, 255), spike=rgb(30, 36, 60), spike_l=rgb(220, 232, 250),
                      mouth=rgb(110, 24, 50), tooth=rgb(246, 244, 236)),
}

def paint(maps, PAL, face, s_head):
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t, kind = par[..., 0], par[..., 1], ext[..., 0]
    nz = nor[..., 2]; aov = ao[..., 0]
    rng = np.random.default_rng(7)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    col = np.broadcast_to(PAL['b'], (H, W, 3)).copy()
    belly_k = 1 - np.abs(((t + 0.5) % 1.0) - 0.5) * 2  # the body tube: 1 at the belly, 0 down the spine
    back = 1 - belly_k
    head = ss(s_head - 0.01, s_head + 0.02, s)
    # -- the body: scalloped scales in rows down the back and flanks, each dark at its root and lit at its free edge
    rows = 150 * (1 - 0.35 * head); cols_ = 14
    rv = s * rows; row = np.floor(rv); fv = rv - row
    cu = t * cols_ + 0.5 * (row % 2); fu = cu - np.floor(cu)
    sc = mx(PAL['b'], PAL['bl'], (1 - ss(0.0, 0.55, 1 - fv)) * 0.0 + ss(0.35, 1.0, fv) * 0.5 *
            (1 - ss(0.55, 1.0, np.abs(fu - 0.5) * 2)))
    sc = mx(sc, PAL['bd'], (ss(0.0, 0.25, 1 - fv) * 0 + (1 - ss(0.0, 0.3, fv)) * 0.55))
    sc = mx(sc, PAL['bd'], ss(0.38, 0.5, np.abs(fu - 0.5)) * 0.45)
    sc = mx(sc, PAL['bd'], ss(0.8, 1.0, back) * 0.35)                       # (a darker stripe down the spine)
    sc = mx(sc, PAL['side'], ss(0.55, 0.3, back) * 0.55)                    # (the flanks warm toward the belly)
    # -- the belly: ridged plates, pale, a dark groove between each
    NB = 96
    band = (s * NB) % 1.0
    bl = mx(PAL['belly'], PAL['belly_d'], ss(0.72, 0.95, band) * 0.75)
    bl = mx(bl, PAL['belly'] * 1.08, (1 - ss(0.0, 0.25, band)) * 0.4)
    bl = mx(bl, PAL['belly_d'], ss(0.72, 0.6, belly_k) * 0.35)
    bel = ss(0.6, 0.7, belly_k) * (1 - head * 0.0)
    # under the head: the pale chin carries on, plates finer
    body = mx(sc, bl, bel)
    # the head: smaller scales, a dark socket round each eye, nostrils
    P3 = pos[..., :3]
    for e in face['eyes']:
        dd = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
        body = mx(body, PAL['bd'] * 0.6, (1 - ss(face['eye_r'] * 0.9, face['eye_r'] * 1.7, dd)) * 0.85 * head)
    for nn in face['nostrils']:
        dd = np.linalg.norm(P3 - np.array(nn, dtype=np.float32), axis=2)
        body = mx(body, PAL['bd'] * 0.4, (1 - ss(0.006, 0.014, dd)) * 0.9)
    col = np.where((reg == R_BODY)[..., None], body, col)
    # -- the wings' arm: scaled like the back, banded
    ab = mx(PAL['b'], PAL['bd'], ss(0.6, 0.95, (s * 30) % 1.0) * 0.45)
    col = np.where((reg == R_ARM)[..., None], ab, col)
    # -- wing scale-feathers: dark at the root, the colour down the vane, paling to the tip; a lit rim and a pale shaft
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2
    edge_d = np.abs(round_ - 0.5) * 2               # 1 at the shaft (front or back), 0 at the edge
    front = round_ < 0.5
    fb = mx(PAL['fd'], PAL['f'], ss(0.0, 0.4, s))
    fb = mx(fb, PAL['fl'], ss(0.35, 0.9, s) * (0.7 + 0.3 * (kind < 0.2)))
    fb = mx(fb, PAL['tip'], ss(0.78, 1.0, s) * 0.75)
    fb = mx(fb, PAL['fl'], ss(0.72, 1.0, 1 - edge_d) * 0.6)
    shaft = (1 - ss(0.0, 0.12, 1 - edge_d)) * ss(0.05, 0.2, s) * (1 - ss(0.8, 1.0, s))
    fb = mx(fb, PAL['fd'], shaft * 0.35)
    fb = mx(fb, PAL['fd'], (kind > 0.8) * 0.12)
    fb = mx(fb, PAL['fd'] * 0.8 + PAL['f'] * 0.2, (~front) * 0.25)
    col = np.where((reg == R_FEATHER)[..., None], fb, col)
    # -- the crown and frills: the crest colour, dark at the root, pale tipped
    cr = mx(PAL['crest_d'], PAL['crest'], ss(0.0, 0.25, s))
    cr = mx(cr, PAL['crest_tip'], ss(0.3, 0.9, s) * 0.9)
    cr = mx(cr, PAL['crest_tip'], ss(0.7, 1.0, 1 - edge_d) * 0.35)
    col = np.where((reg == R_CREST)[..., None], cr, col)
    # -- spurs: dark at the root, horn pale at the tip
    sp = mx(PAL['spike'], PAL['spike_l'], ss(0.2, 0.95, s))
    col = np.where((reg == R_SPIKE)[..., None], sp, col)
    # -- the jaw: the body colour on the sides, the pale plated chin underneath
    jb = mx(PAL['b'], PAL['side'], 0.35)
    jc = mx(PAL['belly'], PAL['belly_d'], ss(0.75, 0.95, (s * 14) % 1.0) * 0.6)
    col = np.where((reg == R_JAW)[..., None], mx(jb, jc, ss(0.5, 0.75, round_)), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    tt = mx(PAL['tooth'] * 0.7, PAL['tooth'], ss(0.0, 0.6, s))
    col = np.where((reg == R_TOOTH)[..., None], tt, col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.82 + 0.24 * np.clip(nz, -1, 1)
    occ = 0.45 + 0.55 * np.clip(aov, 0, 1) ** 1.1
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    """Saved at the game's 512 px in 128 flat colours, no dithering (painted at 1024 first so the edges are clean)."""
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS) \
        .quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# ---------------------------------------------------------------- clips
LIFT = 0.22   # how high it hovers (its tail's hook off the ground)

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
    def wings(up, mid=0.0, tip=0.0, sweep=0.0):
        """Both wings: the arm raised `up` degrees, the forearm and hand bent up by mid and tip, swept back by sweep."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            d[f'wing3.{s}'] = ([(Y_, -X * rad(tip))], None)
        return d
    def flap(ph, base, amp):
        """One beat at phase ph: the arm leading, the forearm and hand lagging (a whip), swept back on the upstroke."""
        a = math.sin(ph); up_k = max(0.0, math.cos(ph))
        return wings(base + amp * a, amp * 0.35 * math.sin(ph - 0.7), amp * 0.4 * math.sin(ph - 1.3), -8 * up_k)
    def tail(ph, amp, sway=0.0, curl=0.0):
        """A wave running down the tail (pitch), a sideways sway, and `curl` bending the hook tighter."""
        return {f'tail_{i}': ([(X_, rad(amp * (0.5 + 0.12 * i) * math.sin(ph - i * 0.9) + curl * (i / 5))),
                               (Y_, rad(sway * math.sin(ph * 0.5 - i * 0.7)))], None) for i in range(6)}
    def neck(pitch, yaw=0.0, head=0.0, jaw=4.0):
        d = {f'neck_{i}': ([(X_, rad(pitch) / 3), (Z_, rad(yaw) / 3)], None) for i in range(3)}
        d['head'] = ([(X_, rad(head))], None); d['jaw'] = ([(X_, rad(-jaw))], None)
        return d
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    # Idle: hanging in the air, two slow beats a loop, the body rising on each downstroke, a wave down the tail, the
    # head turning to look about
    def idle(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 6, 20), body(3 * math.sin(ph + 0.6), 0, 0.06 * math.sin(ph - 1.2)),
                     tail(TAU * t * 2, 9, 5), neck(-3 + 4 * math.sin(ph + 0.5), 12 * math.sin(TAU * t), 2 * math.sin(ph)))
    key_clip(rig, 'Idle', 48, idle, poser)
    # Fly: leaning into it, two quick deep beats a loop, the tail streaming out behind in a quicker wave
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 8, 40), body(30 + 3 * math.sin(ph), 0, 0.05 * math.sin(ph - 1.2)),
                     tail(TAU * t * 2, 12, 4, -30), neck(-26, 0, -6))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Bite: rear back and up with the wings thrown high (to 45%), then the lunge: a downstroke driving it forward, the
    # neck striking out and the jaw snapping, the blow landing at 55%; back to the hover
    def bite(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.45) / 0.1))
        strike = sm((t - 0.44) / 0.11) * (1 - sm((t - 0.68) / 0.32))
        hover = math.sin(TAU * t) * (1 - wind - strike) * 0.5
        return merge(wings(14 + 22 * wind - 36 * strike + 16 * hover, 4 * wind - 20 * strike, -6 * wind - 26 * strike),
                     body(-16 * wind + 26 * strike, 0.16 * wind - 0.4 * strike, 0.14 * wind - 0.08 * strike),
                     tail(TAU * t, 8, 3, 20 * wind - 10 * strike),
                     neck(-40 * wind + 40 * strike, 0, -10 * wind + 14 * strike, 4 + 40 * wind * (1 - strike) + 10 * strike * 0))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Breath (the elders' lightning breath): rear back drawing breath, the jaw opening (to 45%), then the head thrust
    # forward and down at its foe, the jaw wide, the breath loosed at 50%, held a moment; back to the hover
    def breath(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.44) / 0.1))
        out = sm((t - 0.42) / 0.1) * (1 - sm((t - 0.75) / 0.25))
        return merge(wings(14 + 18 * wind - 20 * out, 2 * wind - 10 * out, -6 * wind - 16 * out),
                     body(-12 * wind + 16 * out, 0.12 * wind - 0.15 * out, 0.1 * wind),
                     tail(TAU * t, 8, 3, 16 * wind - 6 * out),
                     neck(-34 * wind + 30 * out, 0, -8 * wind + 18 * out, 4 + 24 * wind + 40 * out))
    key_clip(rig, 'Breath', 30, breath, poser)
    # Hit: knocked back in the air, the wings flung up, the head thrown back
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(14 + 16 * e, 2 * e, -4 * e), body(-18 * e, 0.2 * e, 0.06 * e, 8 * e), tail(TAU * t, 6, 3, 18 * e),
                     neck(-28 * e, 16 * e, -12 * e, 4 + 26 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the beat fails, it drops out of the air and falls forward onto its belly, the tail flopping out behind,
    # the wings falling open across the ground, the neck sagging aside
    def death(t):
        k = sm(t / 0.5); k2 = sm((t - 0.25) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(14 + 24 * fl - 22 * k2, -8 * k2, -14 * k2, 6 * k2),
                     body(84 * k2, -0.1 * k2, -(LIFT + 1.12) * k2 - 0.25 * k * (1 - k2), 6 * k2),
                     {f'tail_{i}': ([(X_, rad(-14 * k2 * (1 if i < 3 else 1.6))), (Y_, rad(10 * k2 * math.sin(i)))], None)
                      for i in range(6)},
                     neck(-50 * k2, 40 * k2, -10 * k2, 4 + 24 * k2))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
obs = []
bparts, S_HEAD = body_parts()
for part, both, solid in bparts + head_parts() + wing_parts():
    obs.append(build_part(part, rig, segs, tmp, False, solid))
    if both: obs.append(build_part(part, rig, segs, tmp, True, solid))
body = join(obs, 'WindSerpent_Body')
maps = bake_maps(body, 1024)
p, n, s = at_u(12.75)
EYE = p + s * 0.066 * HS - n * 0.008 * HS + HD * 0.004
pn, nn, sn = at_u(14.55)
NOS = pn + sn * 0.022 * HS - nn * 0.022 * HS
face = dict(eyes=[tuple(EYE), (-EYE.x, EYE.y, EYE.z)], eye_r=0.024 * HS, nostrils=[tuple(NOS), (-NOS.x, NOS.y, NOS.z)])
TEX = None
for key in ('windserpent', 'cloud', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key], face, S_HEAD)
    img = save_png(col, f'{OUT}/{key if key == "windserpent" else "windserpent-" + key}_texture.png')
    if key == 'windserpent': TEX = img
TEX.pack()
_px = np.array(TEX.pixels[:]).reshape(TEX.size[1], TEX.size[0], 4)[..., :3].sum(2)
_y, _x = np.unravel_index(np.argmin(_px), _px.shape)
DARK_UV = ((_x + 0.5) / TEX.size[0], (_y + 0.5) / TEX.size[1])
mat = bpy.data.materials.new('windserpent'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.8; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for nm in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[nm])
# the eyes: set in under the brows, slit-pupilled, a little glow so they catch the eye from above
obs = []
for X in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1)
    e = bpy.context.active_object
    e.scale = (0.012 * HS, 0.02 * HS, 0.014 * HS); e.location = (EYE.x * X - 0.003 * X, EYE.y, EYE.z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    g = e.vertex_groups.new(name='head'); g.add(list(range(len(e.data.vertices))), 1.0, 'REPLACE')
    for pl in e.data.polygons: pl.use_smooth = True
    obs.append(e)
pup = []
for X in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=1)
    q = bpy.context.active_object
    q.scale = (0.006 * HS, 0.004 * HS, 0.012 * HS); q.location = (EYE.x * X + 0.008 * HS * X, EYE.y, EYE.z)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    g = q.vertex_groups.new(name='head'); g.add(list(range(len(q.data.vertices))), 1.0, 'REPLACE')
    pup.append(q)
eye = join(obs, 'WindSerpent_Eyes')
eye.data.materials.clear(); eye.data.materials.append(glow_material('windserpent', (1.0, 0.62, 0.12), 0.45))
pm = pup[0]
for q in pup: q.data.materials.clear(); q.data.materials.append(mat)
pupil = join(pup, 'WindSerpent_Pupils')
# (the pupils painted from the texture's darkest texel: one material for the whole body)
uvp = pupil.data.uv_layers.new(name='UVMap')
for l in uvp.data: l.uv = DARK_UV
body = join([body, pupil], 'WindSerpent_Body')
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in (body, eye))
print('WINDSERPENT triangles', tris, 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/windserpent.blend')
export(rig, [body, eye], f'{OUT}/windserpent.glb')
