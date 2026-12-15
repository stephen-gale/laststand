# Builds the swamp's snakes in Blender, headless, as new geometry on a rig of their own (a chain of bones from the
# tail's tip to the snout, a jaw), with their own clips, using the dragon kit's weighting, baking and keying helpers
# (scripts/blender/dragonkit.py). Neither pack has a usable snake: KayKit has none, and Quaternius's Easy Enemy snake
# is a chibi with four bones in its body, an IK pole, no death clip and a head too big to reshape.
#
# Two forms, the old world's commonest (reference brief: mobs/serpent/reference-brief.md on the models branch):
#   serpent  the Bogscale Serpent, the rearing hooded serpent of Wailing Caverns and Zul'Gurub (the Deviate Viper's
#            look): the body rises in an S from a tail curled on the ground into a huge oval hood, ribbed pale down
#            its front, dark on its back, edged all round with a flame-coloured frill of fins and dark spines; a
#            small lizard-like head on top with a crest of spikes, the jaws open on fangs and a forked tongue.
#   adder    the Bogscale Adder, a big ground snake (the pythons, moccasins and king snakes): long and thick, lying in
#            S-curves with the front third raised to strike, a broad viper's head, banded red, cream and black.
# The face is part of the body (the body's tube runs on through the skull to the snout, so the head is coloured and
# shaded with the body, never stuck on); the jaw hinges under it.
#
#   python scripts/blender/serpent.py <out dir> serpent|adder
#
# Writes <out>/<kind>.glb (<Kind>_Idle, _Slither, _Strike, _Hit, _Death), <out>/<kind>.blend,
# <out>/<kind>_texture.png and two colour variants' textures (-variant-a, -variant-b).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
from dragonkit import (Part, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser, merge, export,
                       resample, keyed, eyes, key_clip, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT, KIND = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
NAME = KIND.capitalize()

# Regions (the 'reg' UV's u, as region / 16)
R_BODY, R_JAW, R_FIN, R_SPINE, R_TOOTH, R_MOUTH, R_TONGUE, R_CREST = range(8)

# ---------------------------------------------------------------- the shape of each form (front -Y, up Z)
if KIND == 'serpent':
    PATH = [(0.62, -0.3, 0.06), (0.8, 0.05, 0.07), (0.78, 0.42, 0.09), (0.55, 0.62, 0.12), (0.25, 0.5, 0.16), (0.05, 0.26, 0.22),
            (0, 0.06, 0.42), (0, -0.04, 0.75), (0, -0.02, 1.1), (0, 0.05, 1.45), (0, 0.07, 1.8), (0, 0.02, 2.1),
            (0, -0.1, 2.33), (0, -0.27, 2.43), (0, -0.54, 2.44), (0, -0.86, 2.36)]
    N_RINGS, SIDES = 78, 16
    U_BASE, U_HEAD = 0.36, 0.9       # where the body leaves the ground; where the skull starts
    # (u, (half-width, half-depth)): the tail, the body thickening, the hood swelling wide and flat, the neck, the skull
    RADS = [(0.0, (0.015, 0.015)), (0.08, (0.05, 0.045)), (0.25, (0.13, 0.12)), (0.36, (0.2, 0.18)), (0.42, (0.24, 0.19)),
            (0.48, (0.38, 0.17)), (0.58, (0.53, 0.16)), (0.68, (0.6, 0.155)), (0.76, (0.57, 0.15)), (0.82, (0.45, 0.145)),
            (0.86, (0.28, 0.14)), (0.88, (0.18, 0.135)), (0.9, (0.18, 0.13)), (0.925, (0.2, 0.125)),
            (0.95, (0.175, 0.11)), (0.975, (0.135, 0.088)), (0.992, (0.1, 0.066)), (1.0, (0.0, 0.0))]
    FORWARD, TAILB = 9, 5             # bones up the body to the head, and back along the tail
    HOOD = (0.45, 0.875)              # where the frill runs
else:
    PATH = [(0.55, 2.0, 0.07), (0.15, 1.75, 0.09), (-0.35, 1.35, 0.12), (-0.25, 0.85, 0.14), (0.3, 0.5, 0.15),
            (0.4, 0.05, 0.15), (0.05, -0.25, 0.18), (-0.15, -0.45, 0.3), (-0.08, -0.6, 0.52), (0.0, -0.75, 0.62),
            (0.0, -1.02, 0.62), (0.0, -1.3, 0.56)]
    N_RINGS, SIDES = 72, 12
    U_BASE, U_HEAD = 0.5, 0.88
    RADS = [(0.0, (0.012, 0.012)), (0.08, (0.05, 0.045)), (0.3, (0.14, 0.13)), (0.5, (0.17, 0.155)), (0.7, (0.16, 0.15)),
            (0.82, (0.13, 0.12)), (0.87, (0.11, 0.1)), (0.885, (0.12, 0.098)), (0.91, (0.235, 0.1)), (0.94, (0.19, 0.088)),
            (0.97, (0.14, 0.07)), (0.99, (0.1, 0.055)), (1.0, (0.0, 0.0))]
    FORWARD, TAILB = 8, 6
    HOOD = None

EYE_U = 0.952 if KIND == 'serpent' else 0.95
BROW, BROW_AT, EYE_AT = (0.42, 0.25, 0.4) if KIND == 'serpent' else (0.42, 0.24, 0.39)
pts, fr = resample(PATH, N_RINGS)
# frames: the dorsal side kept to the sky (or, where the body rises upright, to the back), so the head's top is up
T = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
N = []
for t in T:
    up = V(0, 0, 1) + V(0, 1, 0) * 2 * abs(t.z) ** 3
    N.append((up - t * t.dot(up)).normalized())
B = [N[i].cross(T[i]).normalized() for i in range(len(pts))]   # the snake's left (+X when it faces -Y)
def at(u):
    """The centre, tangent, dorsal and side at fraction u along the body."""
    f = u * (len(pts) - 1); i = min(int(f), len(pts) - 2); k = f - i
    l = lambda a: (a[i] * (1 - k) + a[i + 1] * k)
    t = l(T).normalized(); n = l(N); n = (n - t * n.dot(t)).normalized()
    return l(pts), t, n, n.cross(t).normalized()
def rads(u): return keyed(RADS, u)

# ---------------------------------------------------------------- the rig: a chain of bones along the body
def ui(u): return pts[round(u * (len(pts) - 1))]
fwd_u = [U_BASE + (U_HEAD - U_BASE) * i / FORWARD for i in range(FORWARD + 1)]   # base .. skull
tail_u = [U_BASE - (U_BASE - 0.04) * i / TAILB for i in range(TAILB + 1)]           # base .. near the tip
BONES = {}   # name -> (u0, u1)
def make_rig():
    arm = bpy.data.armatures.new(f'{NAME}_Rig'); rig = bpy.data.objects.new(f'{NAME}_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    prev = 'root'
    for i in range(FORWARD):
        n = f'body_{i}'; bone(n, ui(fwd_u[i]), ui(fwd_u[i + 1]), prev); BONES[n] = (fwd_u[i], fwd_u[i + 1]); prev = n
    hp, _, hn, _ = at(U_HEAD)
    bone('head', ui(U_HEAD), ui(1.0), prev); BONES['head'] = (U_HEAD, 1.0)
    prev = 'root'   # (the tail hangs off the root, so the body can topple or rear without lifting it)
    for i in range(TAILB):
        n = f'tail_{i}'; bone(n, ui(tail_u[i]), ui(tail_u[i + 1]), prev); BONES[n] = (tail_u[i], tail_u[i + 1]); prev = n
    # the jaw: hinged under the back of the skull, out to the chin
    jh, jc = jaw_line()
    bone('jaw', jh, jc, 'head')
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type = 'STICK'
    return rig

def weights(u):
    """Each point's bones by how far along the body it is: tents centred on each bone's middle."""
    cs = [(b, (a + c) / 2, abs(c - a)) for b, (a, c) in BONES.items()]
    ws = {}
    for b, c, L in cs:
        w = max(0.0, 1 - abs(u - c) / (L * 0.9))
        if w > 0: ws[b] = w
    if u >= 1 - 1e-6 or u > (U_HEAD + 1) / 2: ws = {'head': 1.0}
    if not ws:
        b = min(cs, key=lambda x: abs(u - x[1]))[0]; ws = {b: 1.0}
    tot = sum(ws.values()); return {b: w / tot for b, w in ws.items()}

# ---------------------------------------------------------------- the body: one tube from the tail's tip to the snout
def head_shape(u, th):
    """Sections through the skull: flat on top, swelling at the jowls, a brow over each eye; elsewhere round."""
    if u < U_HEAD - 0.02: return 1.0
    k = ss(U_HEAD - 0.02, U_HEAD + 0.01, u)
    c, s_ = math.cos(th), math.sin(th)
    nsq = 2.7                                               # squarish sections: a boxy, dragon-like skull
    box = (abs(c) ** nsq + abs(s_) ** nsq) ** (-1 / nsq)
    flat = (1 - 0.2 * max(0, c) ** 3) * (1 + (box - 1) * 0.8)   # a flatter crown
    jowl = 1 + 0.1 * abs(s_) ** 2 * (1 - abs(c))           # the cheeks out to the sides
    # a heavy brow over each eye, swelling out of the skull and running back from the eye into it
    a = abs(math.atan2(s_, c))                            # 0 on top, pi underneath, either side
    d0 = u - (EYE_U + 0.004)
    du = d0 / (0.05 if d0 < 0 else 0.02)
    at_ = math.pi * BROW_AT + max(-0.12, min(0.2, d0 * 6))    # the ridge sweeps down toward the snout: a scowl
    brow = BROW * math.exp(-du * du) * math.exp(-((a - at_) / 0.17) ** 2)
    # and a groove under it, so the eye sits deep in its socket
    brow -= 0.1 * math.exp(-(d0 / 0.02) ** 2) * math.exp(-((a - math.pi * EYE_AT) / 0.14) ** 2)
    return 1 + (flat * jowl + brow - 1) * float(k)

# the vertices round each section bunched where the brows and the lips run (at 45 and 135 degrees from the top), so
# those edges can be crisp without more vertices everywhere
TH = [x + 0.55 * math.sin(4 * x) / 4 for x in (TAU * k / SIDES for k in range(SIDES))]

def body_part():
    p = Part('Body', smooth=True, subdiv=True)
    verts, faces, par, fixed, reg = [], [], [], [], []
    rings = []
    for i, c in enumerate(pts):
        u = fr[i]; rx, rz = rads(u)
        if rx == 0:
            verts.append(c); fixed.append(weights(u)); rings.append(None); continue
        ring = []
        for k in range(SIDES):
            th = TH[k]
            sc = head_shape(u, th)
            if HOOD and HOOD[0] - 0.05 < u < HOOD[1] + 0.02:
                # the hood: its front flat and a little hollow, its back gently domed
                cth = math.cos(th)
                sc *= 1 - 0.25 * max(0, -cth) ** 4 * float(ss(HOOD[0] - 0.05, HOOD[0] + 0.05, u))
            verts.append(c + (N[i] * math.cos(th) * rz + B[i] * math.sin(th) * rx) * sc)
            fixed.append(weights(u)); ring.append(len(verts) - 1)
        rings.append(ring)
    for i in range(len(pts) - 1):
        A, Bq = rings[i], rings[i + 1]; ua, ub = fr[i], fr[i + 1]
        for k in range(SIDES):
            k2 = (k + 1) % SIDES; va, vb = TH[k] / TAU, (TH[k + 1] if k + 1 < SIDES else TAU) / TAU
            if Bq is None:
                faces.append((A[k], A[k2], len(verts) - 1 if i + 1 == len(pts) - 1 else None))
                par.append([(ua, va), (ua, vb), (ub, (va + vb) / 2)])
            elif A is None:
                faces.append((0, Bq[k2], Bq[k])); par.append([(ua, (va + vb) / 2), (ub, vb), (ub, va)])
            else:
                faces.append((A[k], A[k2], Bq[k2], Bq[k])); par.append([(ua, va), (ua, vb), (ub, vb), (ub, va)])
    p.add(verts, faces, par, R_BODY, [])
    for i, f in enumerate(fixed): p.fixed[i] = f
    return p

def jaw_line():
    """The jaw's hinge (under the back of the skull) and chin (just behind the snout), the jaw dropped a little open."""
    hp, ht, hn, hb = at(U_HEAD + 0.012)
    tp, tt, tn, tb = at(0.985)
    rz0 = rads(U_HEAD + 0.012)[1]; rz1 = rads(0.985)[1]
    hinge = hp - hn * rz0 * 0.55
    chin = tp - tn * rz1 * 0.9 - tt * 0.02
    open_ = rad(34 if KIND == 'serpent' else 30)
    c1 = hinge + Matrix.Rotation(open_, 3, hb) @ (chin - hinge)
    c2 = hinge + Matrix.Rotation(-open_, 3, hb) @ (chin - hinge)
    chin = c1 if (c1 - hinge).dot(hn) < (c2 - hinge).dot(hn) else c2   # (whichever turns the chin down)
    return hinge, chin

def tube(part, path, rr, region, bones_w, sides=10, up=V(0, 0, 1), s0=0.0, s1=1.0, cap=True):
    """A small lofted piece with its own frames; rr[i] = (rx, rz) or 0 for a point; weights fixed to bones_w."""
    path = [V(q) for q in path]; n = len(path)
    verts, faces, par, rings = [], [], [], []
    for i, c in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        a = d.cross(up)
        if a.length < 1e-4: a = d.cross(V(0, -1, 0))
        a.normalize(); b = a.cross(d).normalized()
        r = rr[i]; rx, rz = (r, r) if not isinstance(r, (tuple, list)) else r
        if rx == 0:
            verts.append(c); rings.append(len(verts) - 1); continue
        ring = []
        for k in range(sides):
            th = TAU * k / sides
            verts.append(c + b * math.cos(th) * rz + a * math.sin(th) * rx); ring.append(len(verts) - 1)
        rings.append(ring)
    su = lambda i: s0 + (s1 - s0) * i / (n - 1)
    for i in range(n - 1):
        A, Bq = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides; va, vb = k / sides, (k + 1) / sides
            if isinstance(A, int):
                faces.append((A, Bq[k2], Bq[k])); par.append([(su(i), va), (su(i + 1), vb), (su(i + 1), va)])
            elif isinstance(Bq, int):
                faces.append((A[k], A[k2], Bq)); par.append([(su(i), va), (su(i), vb), (su(i + 1), va)])
            else:
                faces.append((A[k], A[k2], Bq[k2], Bq[k])); par.append([(su(i), va), (su(i), vb), (su(i + 1), vb), (su(i + 1), va)])
    if cap and not isinstance(rings[0], int):
        faces.append(tuple(reversed(rings[0]))); par.append([(s0, 0.5)] * sides)
    if cap and not isinstance(rings[-1], int):
        faces.append(tuple(rings[-1])); par.append([(s1, 0.5)] * sides)
    base = len(part.verts)
    part.add(verts, faces, par, region, [])
    for i in range(base, len(part.verts)): part.fixed[i] = bones_w
    return path

def spike(part, root, tip, r, w, region=R_SPINE, bend=V(0, 0, 0), sides=6, n=5, flat=1.0, up=V(0, 0, 1)):
    root, tip = V(root), V(tip); mid = (root + tip) / 2 + bend
    path = [root * (1 - t) ** 2 + mid * 2 * t * (1 - t) + tip * t * t for t in (i / (n - 1) for i in range(n))]
    rr = [(r * (1 - i / (n - 1)) ** 0.85 * flat, r * (1 - i / (n - 1)) ** 0.85) for i in range(n)]; rr[-1] = 0
    tube(part, path, rr, region, w, sides=sides, up=up)

def surf(u, th, out=0.0):
    """A point on the body's surface at u, th round (0 on top, pi under, pi/2 on the left), pushed out by `out`."""
    c, t, n, b = at(u); rx, rz = rads(u); sc = head_shape(u, th)
    return c + (n * math.cos(th) * (rz + out) + b * math.sin(th) * (rx + out)) * sc

def fin_part():
    """The hood's frill: a thick ribbon of fin all round each edge, scalloped between spines, and the spines."""
    fin = Part('Frill', smooth=True, subdiv=False)
    spines = Part('Spines', smooth=True, subdiv=False)
    if not HOOD: return [fin, spines]
    u0, u1 = HOOD; n = 64; nsp = 11
    for X in (1, -1):
        edge = []
        for j in range(n + 1):
            u = u0 + (u1 - u0) * j / n
            c, t, nn, b = at(u); rx, rz = rads(u)
            sw = math.sin(math.pi * (j / n)) ** 0.6                         # the frill widest round the middle
            ph = (j / n) * nsp; f = ph - math.floor(ph)
            scal = 0.35 + 0.65 * (1 - abs(f - 0.5) * 2) ** 2.2              # peaks at each spine
            width = (0.05 + 0.16 * sc_(sw)) * (0.55 + 0.45 * scal) * (0.6 + 0.4 * rx / 0.6)
            inner = c + b * X * (rx * 0.92)
            out_dir = (b * X + nn * 0.35).normalized()                       # swept a little back
            outer = inner + out_dir * width
            edge.append((inner, outer, nn, u, width))
        verts, faces, par = [], [], []
        for j, (inner, outer, nn, u, width) in enumerate(edge):
            th = 0.022
            verts += [inner + nn * th * 1.6, outer + nn * th * 0.4, outer - nn * th * 0.4, inner - nn * th * 1.6]
        for j in range(n):
            a = j * 4; b_ = a + 4
            for k in range(4):
                k2 = (k + 1) % 4
                faces.append((a + k, a + k2, b_ + k2, b_ + k) if X > 0 else (a + k2, a + k, b_ + k, b_ + k2))
                s_a = 0 if k in (0, 3) else 1; s_b = 0 if k2 in (0, 3) else 1
                par.append([(s_a, j / n), (s_b, j / n), (s_b, (j + 1) / n), (s_a, (j + 1) / n)] if X > 0 else
                           [(s_b, j / n), (s_a, j / n), (s_a, (j + 1) / n), (s_b, (j + 1) / n)])
        base = len(fin.verts)
        fin.add(verts, faces, par, R_FIN, [])
        for j in range(n + 1):
            w = weights(edge[j][3])
            for k in range(4): fin.fixed[base + j * 4 + k] = w
        # the spines: dark needles out through the frill's peaks, longest round the middle
        for i in range(nsp):
            j = int((i + 0.5) / nsp * n)
            inner, outer, nn, u, width = edge[j]
            d = (outer - inner).normalized()
            L = width + 0.1 + 0.08 * math.sin(math.pi * (i + 0.5) / nsp)
            spike(spines, inner - d * 0.02, inner + d * L + nn * 0.04, 0.03, weights(u), bend=nn * 0.03, up=nn)
    return [fin, spines]

def sc_(x): return x

def head_parts():
    """The jaw, the teeth, the tongue, a brow over each eye, the crest and the tail's fins."""
    h = Part('Head', smooth=True, subdiv=True)
    bits = Part('Bits', smooth=True, subdiv=False)
    hinge, chin = jaw_line()
    hp, ht, hn, hb = at(U_HEAD + 0.03)
    jd = (chin - hinge).normalized(); jup = hn - jd * hn.dot(jd); jup.normalize()
    L = (chin - hinge).length
    rx0 = rads(U_HEAD + 0.01)[0]
    jpath = [hinge - jd * 0.02 + jup * 0.01, hinge + jd * L * 0.25, hinge + jd * L * 0.55, hinge + jd * L * 0.85, chin + jd * 0.02]
    jr = [(rx0 * 0.7, 0.045), (rx0 * 0.88, 0.055), (rx0 * 0.78, 0.05), (rx0 * 0.52, 0.04), 0]
    if KIND == 'adder': jr = [(rx0 * 0.75, 0.04), (rx0 * 0.9, 0.045), (rx0 * 0.75, 0.04), (rx0 * 0.45, 0.032), 0]
    tube(h, jpath, jr, R_JAW, {'jaw': 1.0}, sides=12, up=jup, cap=False)
    # the fangs: two long ones at the front of the upper jaw, a row of small ones behind; small ones up from the jaw
    for X in (1, -1):
        for g, ln in [(0.972, 0.13 if KIND == 'serpent' else 0.11)] + [(0.958 - 0.011 * i, 0.05 - 0.003 * i) for i in range(6)]:
            root = surf(g, math.pi * (0.5 + 0.32), -0.004); root = root * 1  # (on the upper lip, underneath)
            root.x = abs(root.x) * X if abs(root.x) > 1e-4 else root.x
            rootp = surf(g, math.pi * (0.5 + 0.3) * (1 if X > 0 else -1) % TAU, -0.006)
            c, t, n, b = at(g)
            tip = rootp - n * ln + t * ln * 0.25
            spike(bits, rootp + n * 0.01, tip, 0.022 if ln > 0.08 else 0.014, {'head': 1.0}, region=R_TOOTH, bend=t * ln * 0.12, up=t)
        for g in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
            root = hinge + jd * L * (0.35 + g * 0.6) + jup * 0.035 + hb * X * rx0 * (0.62 - 0.3 * g)
            spike(bits, root, root + jup * 0.04 + jd * 0.005, 0.011, {'jaw': 1.0}, region=R_TOOTH, up=jd)
    # the forked tongue, out over the chin
    tl = [hinge + jd * L * 0.4 + jup * 0.02, hinge + jd * L * 0.85 + jup * 0.035, chin + jd * 0.12 + jup * 0.02]
    tube(bits, tl, [(0.02, 0.008), (0.018, 0.007), (0.014, 0.006)], R_TONGUE, {'jaw': 1.0}, sides=6, up=jup, cap=True)
    for X in (1, -1):
        a = tl[-1]; tip = a + jd * 0.1 + hb * X * 0.05 - jup * 0.02
        spike(bits, a, tip, 0.011, {'jaw': 1.0}, region=R_TONGUE, up=jup, sides=5, n=4)
    # the brows: a heavy shelf over each eye, rising out of the skull behind it and jutting low over the eye's front,
    # so the eye glares out from under it (part of the head: painted and shaded with it)
    for X in (1, -1):
        us = [EYE_U - 0.045, EYE_U - 0.02, EYE_U - 0.002, EYE_U + 0.014, EYE_U + 0.03]
        ths = [0.2, 0.235, 0.28, 0.31, 0.3]
        outs = [-0.035, 0.0, 0.016, 0.014, -0.025]
        bp = [surf(u, X * math.pi * th, o) for u, th, o in zip(us, ths, outs)]
        c, t, n, b = at(EYE_U)
        nrm = (bp[2] - c).normalized()
        rr = [(0.02, 0.016), (0.035, 0.03), (0.042, 0.036), (0.034, 0.03), (0.014, 0.012)]
        tube(h, bp, rr, R_BODY, {'head': 1.0}, sides=8, up=nrm, s0=EYE_U - 0.005, s1=EYE_U - 0.005)
    # the crest: spikes back along the top of the skull and neck (the serpent's tall and flame-coloured)
    if KIND == 'serpent':
        for i, (u, ln) in enumerate(((0.93, 0.14), (0.91, 0.2), (0.89, 0.24), (0.87, 0.2), (0.85, 0.14))):
            c, t, n, b = at(u); rz = rads(u)[1]
            root = c + n * rz * 0.85
            spike(bits, root, root + n * ln - t * ln * 0.75, 0.04, weights(u), region=R_CREST, bend=n * 0.03, up=b)
            for X in (1, -1):   # and smaller ones beside them, fanning out
                if i in (1, 2, 3):
                    r2 = c + n * rz * 0.6 + b * X * rads(u)[0] * 0.55
                    spike(bits, r2, r2 + (n * 0.8 + b * X * 0.6).normalized() * ln * 0.6 - t * ln * 0.5, 0.03, weights(u),
                          region=R_CREST, up=t)
        # cheek spikes: two each side, swept back from behind the jaw, as the references' frilled cheeks
        for X in (1, -1):
            for u, th, ln in ((U_HEAD + 0.018, 0.6, 0.17), (U_HEAD + 0.004, 0.52, 0.13)):
                c, t, n, b = at(u)
                root = surf(u, X * math.pi * th, -0.01)
                d = (b * X * 0.75 + t * 0.85 - n * 0.15).normalized()
                spike(bits, root, root + d * ln, 0.03, {'head': 1.0}, region=R_CREST, bend=n * 0.02, up=n)
        # fins along the top of the tail, small to the tip
        for i in range(9):
            u = 0.06 + 0.035 * i; c, t, n, b = at(u); rz = rads(u)[1]
            ln = 0.05 + 0.1 * (i / 8)
            spike(bits, c + n * rz * 0.8, c + n * (rz + ln) + t * ln * 0.6, 0.025 + 0.015 * i / 8, weights(u),
                  region=R_CREST, up=b, flat=0.4)
    else:
        # the rattle-tipped end of the tail: a few knobbed rings
        for i in range(4):
            u = 0.008 + 0.012 * i; c, t, n, b = at(u)
            tube(bits, [c - t * 0.018, c, c + t * 0.018], [0, (0.03 + 0.004 * i, 0.026 + 0.004 * i), 0], R_CREST,
                 weights(u), sides=8, up=n)
    return [h, bits]

def eye_spec():
    c, t, n, b = at(EYE_U)
    ec = surf(EYE_U, math.pi * EYE_AT, -0.004)
    en = (b * 0.8 + n * 0.2 - t * 0.3).normalized()
    r = 0.036 if KIND == 'serpent' else 0.038
    return ec, en, t, n, r

def make_eyes(ec, en, t, n, r, glow, dark):
    obs = []
    for X in (1, -1):
        c = V(ec.x * X, ec.y, ec.z); e = V(en.x * X, en.y, en.z)
        fwd = (-t - e * (-t).dot(e)).normalized(); up = e.cross(fwd).normalized()
        if up.dot(n) < 0: up = -up
        # the eye's long axis slanted, its front end lower: a glare along the scowling brow
        fwd = fwd - n * math.tan(rad(24)); fwd = (fwd - e * fwd.dot(e)).normalized()
        up = e.cross(fwd).normalized()
        if up.dot(n) < 0: up = -up
        M = Matrix((e, fwd, up)).transposed().to_4x4()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1)
        ob = bpy.context.active_object
        ob.matrix_world = Matrix.Translation(c) @ M @ Matrix.Diagonal((r * 0.75, r * 1.4, r * 0.78, 1))
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        ob.data.materials.append(glow); obs.append(ob)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=1)
        pu = bpy.context.active_object
        pu.matrix_world = Matrix.Translation(c + e * r * 0.62) @ M @ Matrix.Diagonal((r * 0.2, r * 0.16, r * 0.64, 1))
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        pu.data.materials.append(dark); obs.append(pu)
    for o in obs:
        g = o.vertex_groups.new(name='head'); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        for p in o.data.polygons: p.use_smooth = True
    return join(obs, f'{NAME}_Eyes')

# ---------------------------------------------------------------- painting
PALS = {
    'serpent': dict(  # the jungle's and Wailing Caverns' look: ivory ribs, dark teal back, a flame-coloured frill
        back=rgb(38, 62, 58), back_l=rgb(70, 104, 88), side=rgb(46, 118, 112), belly=rgb(240, 222, 178), belly_d=rgb(150, 112, 70),
        glow=rgb(250, 150, 60), head=rgb(58, 128, 104), head_l=rgb(150, 190, 140), fin_in=rgb(255, 196, 70), fin_out=rgb(214, 52, 34),
        spine=rgb(30, 26, 30), spine_l=rgb(120, 70, 60), crest=rgb(236, 96, 40), crest_l=rgb(255, 214, 110),
        mouth=rgb(150, 26, 36), tongue=rgb(214, 40, 50), tooth=rgb(244, 236, 210)),
    'serpent-variant-a': dict(  # Deviate: lilac ribs, violet back, blue frill
        back=rgb(60, 48, 96), back_l=rgb(100, 84, 140), side=rgb(80, 96, 170), belly=rgb(232, 214, 236), belly_d=rgb(140, 110, 150),
        glow=rgb(220, 140, 210), head=rgb(90, 86, 160), head_l=rgb(190, 176, 220), fin_in=rgb(250, 170, 200), fin_out=rgb(70, 70, 200),
        spine=rgb(28, 24, 40), spine_l=rgb(100, 80, 130), crest=rgb(90, 110, 230), crest_l=rgb(210, 160, 230),
        mouth=rgb(100, 30, 50), tongue=rgb(200, 40, 70), tooth=rgb(244, 236, 220)),
    'serpent-variant-b': dict(  # Razzashi: blue-black with cyan frill
        back=rgb(22, 32, 46), back_l=rgb(44, 64, 84), side=rgb(40, 80, 110), belly=rgb(130, 160, 180), belly_d=rgb(40, 60, 80),
        glow=rgb(80, 230, 220), head=rgb(60, 110, 120), head_l=rgb(150, 190, 190), fin_in=rgb(120, 250, 220), fin_out=rgb(30, 110, 200),
        spine=rgb(16, 20, 28), spine_l=rgb(60, 90, 110), crest=rgb(80, 220, 200), crest_l=rgb(200, 255, 240),
        mouth=rgb(90, 24, 36), tongue=rgb(200, 40, 50), tooth=rgb(236, 236, 220)),
    'adder': dict(  # king-snake bands: brick red, cream rings edged in black, a cream belly
        back=rgb(170, 52, 34), back_l=rgb(206, 86, 52), side=rgb(190, 70, 44), belly=rgb(236, 220, 178), belly_d=rgb(150, 120, 80),
        band=rgb(236, 222, 170), band_e=rgb(26, 20, 20), head=rgb(170, 52, 34), head_l=rgb(232, 210, 170),
        crest=rgb(40, 30, 28), crest_l=rgb(150, 120, 90), mouth=rgb(150, 28, 40), tongue=rgb(200, 40, 60), tooth=rgb(244, 236, 210),
        spine=rgb(30, 26, 30), spine_l=rgb(120, 70, 60)),
    'adder-variant-a': dict(  # an emerald boa: green with pale yellow-green bands
        back=rgb(46, 120, 48), back_l=rgb(90, 160, 70), side=rgb(60, 140, 60), belly=rgb(220, 230, 150), belly_d=rgb(120, 140, 70),
        band=rgb(200, 220, 110), band_e=rgb(20, 50, 24), head=rgb(46, 120, 48), head_l=rgb(210, 220, 150),
        crest=rgb(20, 50, 24), crest_l=rgb(120, 150, 80), mouth=rgb(150, 28, 40), tongue=rgb(200, 40, 60), tooth=rgb(244, 236, 210),
        spine=rgb(30, 26, 30), spine_l=rgb(120, 70, 60)),
    'adder-variant-b': dict(  # the Deviate python's pale white, faint grey bands
        back=rgb(214, 216, 210), back_l=rgb(240, 240, 234), side=rgb(220, 222, 214), belly=rgb(240, 236, 220), belly_d=rgb(170, 166, 150),
        band=rgb(170, 176, 176), band_e=rgb(110, 116, 120), head=rgb(214, 216, 210), head_l=rgb(240, 236, 224),
        crest=rgb(110, 116, 120), crest_l=rgb(200, 200, 196), mouth=rgb(150, 50, 60), tongue=rgb(200, 40, 60), tooth=rgb(244, 236, 210),
        spine=rgb(30, 26, 30), spine_l=rgb(120, 70, 60)),
}

def paint(maps, PAL, face):
    pos, nor, par, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t = par[..., 0], par[..., 1]
    nz = nor[..., 2]; aov = ao[..., 0]
    rng = np.random.default_rng(7)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    rnd = np.abs(((t + 0.5) % 1.0) - 0.5) * 2         # 0 along the spine, 0.5 at the sides, 1 down the belly
    head = ss(U_HEAD - 0.02, U_HEAD + 0.02, s)
    P3 = pos[..., :3]
    # -- the back: dark with rows of soft scales and a lighter mottle
    rows, cols = (150, 16) if KIND == 'serpent' else (170, 14)
    rv = s * rows; row = np.floor(rv); fv = rv - row
    cu = t * cols + 0.5 * (row % 2); fu = cu - np.floor(cu)
    sd = np.sqrt(((fu - 0.5) * 1.5) ** 2 + (fv * 0.9) ** 2)
    scale_sh = 0.82 + 0.18 * ss(0.1, 0.7, fv) - 0.12 * ss(0.55, 0.75, sd)
    mott = blotch(H, W, rng, cells=(40, 40), amt=1.0) - 1
    if KIND == 'serpent':
        col = mx(PAL['back'], PAL['back_l'], np.clip(0.5 + mott * 0.8, 0, 1) * 0.6)
        col = mx(col, PAL['side'], ss(0.25, 0.48, rnd))
        # the front: ribs (pale plates with dark grooves, bowed a little), glowing warm toward the hood's edges
        front = ss(0.52, 0.6, rnd)
        bow = (1 - rnd) * 0.9
        nr = 64
        pv = (s * nr + bow) % 1.0
        plate = mx(PAL['belly_d'], PAL['belly'], ss(0.0, 0.5, pv)) * (1 - 0.55 * ss(0.78, 1.0, pv))[..., None]
        plate = mx(plate, PAL['glow'], (1 - ss(0.56, 0.8, rnd)) * 0.75)
        # only the part of the body that rises: the tail's underside a plainer pale
        plate = mx(plate, PAL['belly'] * 0.85, 1 - ss(0.25, 0.36, s))
        col = mx(col, plate, front)
        # a dark seam where the back meets the front
        col = mx(col, PAL['back'] * 0.5, (1 - ss(0.0, 0.03, np.abs(rnd - 0.54))) * 0.7)
        col = col * np.where(front[..., None] > 0.5, 1.0, scale_sh[..., None])
    else:
        col = mx(PAL['back'], PAL['back_l'], np.clip(0.5 + mott * 0.8, 0, 1) * 0.5)
        # rings: cream bands edged in black, round the back and sides, fading out under the belly
        nb = 22
        f = (s * nb) % 1.0; dd = np.abs(f - 0.5)
        band = 1 - ss(0.08, 0.1, dd); edge = (1 - ss(0.17, 0.19, dd)) * (1 - band)
        body = (s > 0.04) & (s < U_HEAD - 0.01)
        col = mx(col, PAL['band'], band * body)
        col = mx(col, PAL['band_e'], edge * body)
        col = col * scale_sh[..., None]
        bel = ss(0.7, 0.8, rnd)
        pv = (s * 140) % 1.0
        plate = mx(PAL['belly_d'], PAL['belly'], ss(0.0, 0.5, pv)) * (1 - 0.3 * ss(0.82, 1.0, pv))[..., None]
        col = mx(col, plate, bel)
    # -- the head: the body's own colour running on, paler under the chin, eye sockets dark, nostrils
    hc = mx(PAL['head'], PAL['head_l'], ss(0.55, 0.8, rnd))
    hc = hc * scale_sh[..., None] ** 0.5
    if KIND == 'adder':
        # a dark mask from the snout back through the eyes, a cream band behind the head
        mask = (1 - ss(0.04, 0.09, np.abs(rnd - 0.38))) * ss(0.9, 0.93, s)
        hc = mx(hc, PAL['band_e'], mask * 0.9)
        hc = mx(hc, PAL['band'], (1 - ss(0.006, 0.014, np.abs(s - U_HEAD + 0.005))) * (1 - ss(0.6, 0.75, rnd)))
    col = mx(col, hc, head * (reg == R_BODY))
    for e in face['eyes']:
        d = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
        col = mx(col, PAL['back'] * 0.35, 0.85 * (1 - ss(face['eye_r'] * 1.0, face['eye_r'] * 1.9, d)) * (reg == R_BODY))
        # the brow's top shaded dark: a frown that reads from the game's camera
        above = (P3[..., 2] > e[2] + face['eye_r'] * 0.6) & (reg == R_BODY)
        col = mx(col, PAL['back'] * 0.6, 0.45 * (1 - ss(face['eye_r'] * 1.5, face['eye_r'] * 3.2, d)) * above)
    for q in face['nose']:
        d = np.linalg.norm(P3 - np.array(q, dtype=np.float32), axis=2)
        col = mx(col, PAL['mouth'] * 0.4, (1 - ss(0.012, 0.022, d)) * (reg == R_BODY))
    # the mouth: the upper jaw's underside (inside the open mouth) and the jaw's top
    col = mx(col, PAL['mouth'], (ss(0.8, 0.86, rnd) * ss(U_HEAD + 0.015, U_HEAD + 0.03, s) * (1 - ss(0.985, 0.995, s)) * (reg == R_BODY)))
    jaw = mx(PAL['head_l'], PAL['head'], ss(0.55, 0.8, 1 - rnd) * 0.0 + ss(0.6, 0.9, rnd) * 0)
    jaw = mx(PAL['head'], PAL['head_l'], ss(0.5, 0.75, rnd))
    jaw = mx(jaw, PAL['mouth'], 1 - ss(0.22, 0.3, rnd))
    col = np.where((reg == R_JAW)[..., None], jaw, col)
    # -- the frill: warm by the hood, deep red out to the edge, a dark rim; the spines dark, pale-tipped
    if 'fin_in' in PAL:
        fn = mx(PAL['fin_in'], PAL['fin_out'], ss(0.1, 0.85, s))
        fn = mx(fn, PAL['spine'], ss(0.9, 1.0, s) * 0.6)
        col = np.where((reg == R_FIN)[..., None], fn, col)
    sp = mx(PAL['spine'], PAL['spine_l'], ss(0.5, 1.0, s))
    col = np.where((reg == R_SPINE)[..., None], sp, col)
    cr = mx(PAL['crest'], PAL['crest_l'], ss(0.4, 1.0, s))
    col = np.where((reg == R_CREST)[..., None], cr, col)
    col = np.where((reg == R_TOOTH)[..., None], mx(PAL['tooth'] * 0.8, PAL['tooth'], ss(0, 0.7, s)), col)
    col = np.where((reg == R_TONGUE)[..., None], np.broadcast_to(PAL['tongue'], (H, W, 3)), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded; occlusion in the creases
    light = 0.8 + 0.28 * np.clip(nz, -1, 1)
    light = np.where(reg == R_FIN, 0.95 + 0.1 * np.abs(nz), light)
    occ = 0.45 + 0.55 * np.clip(aov, 0, 1) ** 1.2
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.04)[..., None]
    return np.clip(col, 0, 1)

def save_tex(col, path, res):
    img = bpy.data.images.new(os.path.basename(path)[:-4], res, res, alpha=False)
    img.pixels[:] = np.concatenate([col, np.ones((res, res, 1), dtype=np.float32)], axis=2).ravel()
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    return img

# ---------------------------------------------------------------- clips
FWD = [f'body_{i}' for i in range(FORWARD)]; TLB = [f'tail_{i}' for i in range(TAILB)]
def clips(rig):
    poser = Poser(rig)
    nF = len(FWD)
    def chain(bones, axis, angles):
        return {b: ([(axis, a)], None) for b, a in zip(bones, angles)}
    def wave(bones, axis, amp, ph, k, grow=0.0):
        """A travelling wave down a chain: each bone's turn is the difference of the wave's heading at its ends."""
        out = {}; prev = 0.0
        for i, b in enumerate(bones):
            th = rad(amp) * (1 + grow * i) * math.sin(ph - k * (i + 1))
            out[b] = ([(axis, th - prev)], None); prev = th
        return out
    if KIND == 'serpent':
        # Idle: the hood sways slowly side to side (a lag up the body), breathing, the head watching, the tail's tip curling
        def idle(t):
            ph = TAU * t
            return merge(wave(FWD, Y_, 5, ph, 0.45), chain(FWD, X_, [rad(1.2 * math.sin(ph * 2))] * nF),
                         {'head': ([(Z_, rad(10 * math.sin(ph + 0.8))), (X_, rad(4 * math.sin(ph * 2)))], None)},
                         wave(TLB, Z_, 7, ph, 0.9, 0.3), {'jaw': ([(X_, rad(3 * math.sin(ph * 2)))], None)})
        key_clip(rig, 'Serpent_Idle', 48, idle, poser)
        # Slither: the tail and base weaving in a travelling wave, the hood swaying and bobbing over it
        def run(t):
            ph = TAU * t
            return merge(wave(TLB, Z_, 20, ph, 1.0, 0.2), {'body_0': ([(Z_, rad(10 * math.sin(ph)))], None)},
                         wave(FWD, Y_, 6, ph + 1.0, 0.5), chain(FWD, X_, [rad(2.5 + 1.5 * math.cos(2 * ph))] * nF),
                         {'root': ([], (0, 0, 0.03 * math.cos(2 * ph)))}, {'head': ([(X_, rad(-6))], None)})
        key_clip(rig, 'Serpent_Slither', 24, run, poser)
        # Strike: drawn back with the jaws gaping (to 45%), the lunge down and forward (50%), back to rest
        def strike(t):
            wind = sm(t / 0.42) * (1 - sm((t - 0.44) / 0.08))
            hit = sm((t - 0.42) / 0.09) * (1 - sm((t - 0.6) / 0.38))
            lean = [rad(-3.0 * wind + 4.5 * hit) * (0.4 + 0.12 * i) for i in range(nF)]
            jaw = rad(28) * sm(t / 0.4) * (1 - sm((t - 0.5) / 0.06)) + rad(10) * hit
            return merge(chain(FWD, X_, lean), {'head': ([(X_, rad(-8 * wind + 6 * hit))], None)},
                         {'root': ([], (0, 0.18 * wind - 0.55 * hit, -0.12 * hit))}, {'jaw': ([(X_, jaw)], None)},
                         wave(TLB, Z_, 10, TAU * t, 1.0))
        key_clip(rig, 'Serpent_Strike', 24, strike, poser)
        def hit(t):
            e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
            return merge(chain(FWD, X_, [rad(-5 * e)] * nF), chain(FWD, Y_, [rad(4 * e)] * nF),
                         {'head': ([(X_, rad(-6 * e)), (Z_, rad(18 * e))], None), 'jaw': ([(X_, rad(20 * e))], None),
                          'root': ([], (0, 0.15 * e, 0))}, wave(TLB, Z_, 15 * e, 1.0, 1.0))
        key_clip(rig, 'Serpent_Hit', 12, hit, poser)
        # Death: the hood topples forward onto the ground, the body uncurling flat behind it, the head turned aside
        def death(t):
            k = sm(t / 0.7); k2 = sm((t - 0.3) / 0.6)
            # (the neck's forward bend unbent as it falls, so the head lies along the ground, not down into it)
            straight = [rad(74) * k if i == 0 else (rad(-19) * k if i >= nF - 3 else rad(1.5) * k) for i in range(nF)]
            return merge(chain(FWD, X_, straight), chain(FWD, Y_, [rad(3) * k2] * nF),
                         {'root': ([], (0, -0.05 * k, -0.3 * k))},
                         {'head': ([(X_, rad(-22) * k), (Z_, rad(25) * k2), (Y_, rad(40) * k2)], None), 'jaw': ([(X_, rad(25) * k2)], None)},
                         wave(TLB, Z_, 12 * k2, 1.2, 1.0))
        key_clip(rig, 'Serpent_Death', 30, death, poser)
    else:
        # the raised front: the bones past the ground's bend (the last few of the forward chain)
        def idle(t):
            ph = TAU * t
            return merge(wave(FWD, Z_, 3, ph, 0.6), chain(FWD[-4:], X_, [rad(1.5 * math.sin(2 * ph))] * 4),
                         {'head': ([(Z_, rad(8 * math.sin(ph + 1))), (X_, rad(3 * math.sin(2 * ph)))], None)},
                         wave(TLB, Z_, 4, ph, 0.8), {'tail_5': ([(Z_, rad(25 * math.sin(ph * 6)))], None)},
                         {'jaw': ([(X_, rad(2 * math.sin(ph * 2)))], None)})
        key_clip(rig, 'Adder_Idle', 48, idle, poser)
        def run(t):
            ph = TAU * t
            return merge(wave(TLB, Z_, 16, ph, 1.0, 0.15), {'body_0': ([(Z_, rad(12 * math.sin(ph)))], None)},
                         wave(FWD[:4], Z_, 12, ph + 1.0, 1.0), {'head': ([(X_, rad(-4))], None)})
        key_clip(rig, 'Adder_Slither', 24, run, poser)
        def strike(t):
            wind = sm(t / 0.42) * (1 - sm((t - 0.44) / 0.08))
            hit = sm((t - 0.42) / 0.09) * (1 - sm((t - 0.6) / 0.38))
            front = FWD[-4:]
            lean = [rad(-10 * wind + 3 * hit)] * 4
            jaw = rad(32) * sm(t / 0.4) * (1 - sm((t - 0.5) / 0.06)) + rad(10) * hit
            return merge(chain(front, X_, lean), {'head': ([(X_, rad(-6 * wind + 2 * hit))], None)},
                         {'root': ([], (0, 0.22 * wind - 0.6 * hit, 0))}, {'jaw': ([(X_, jaw)], None)},
                         wave(TLB, Z_, 8, TAU * t, 1.0))
        key_clip(rig, 'Adder_Strike', 24, strike, poser)
        def hit(t):
            e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
            return merge(chain(FWD[-4:], X_, [rad(-8 * e)] * 4), wave(FWD, Z_, 8 * e, 1.0, 1.0),
                         {'head': ([(X_, rad(-15 * e)), (Z_, rad(20 * e))], None), 'jaw': ([(X_, rad(20 * e))], None),
                          'root': ([], (0, 0.12 * e, 0))})
        key_clip(rig, 'Adder_Hit', 12, hit, poser)
        def death(t):
            k = sm(t / 0.6); k2 = sm((t - 0.3) / 0.6)
            return merge(chain(FWD[-4:], X_, [rad(5) * k] * 4), wave(FWD, Z_, 14 * k2, 2.0, 0.9), wave(TLB, Z_, 14 * k2, 0.6, 0.9),
                         {'head': ([(Y_, rad(50) * k2), (X_, rad(4) * k2)], None), 'jaw': ([(X_, rad(30) * k2)], None)})
        key_clip(rig, 'Adder_Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
parts = [body_part()] + fin_part() + head_parts()
obs = [build_part(p, rig, segs, tmp) for p in parts if p.verts]
body = join(obs, f'{NAME}_Body')
ec, en, et, enn, er = eye_spec()
face = {'eyes': [tuple(ec), (-ec.x, ec.y, ec.z)], 'eye_r': er,
        'nose': [tuple(surf(0.99, X * math.pi * 0.2, 0.0)) for X in (1, -1)]}
RES = 1024
maps = bake_maps(body, RES)
col = paint(maps, PALS[KIND], face)
img = save_tex(col, f'{OUT}/{KIND}_texture.png', RES); img.pack()
for v in ('variant-a', 'variant-b'):
    save_tex(paint(maps, PALS[f'{KIND}-{v}'], face), f'{OUT}/{KIND}-{v}_texture.png', RES)
mat = bpy.data.materials.new(KIND); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.7; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
pupil = bpy.data.materials.new(f'{KIND}_pupil'); pupil.use_nodes = True
pupil.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.01, 0.01, 1)
eye = make_eyes(ec, en, et, enn, er, glow_material(KIND, (0.95, 0.06, 0.03) if KIND == 'serpent' else (1.0, 0.22, 0.03), 0.5), pupil)
for ob in (body, eye):
    ob.parent = rig
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print(KIND.upper(), 'triangles', tris, 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KIND}.blend')
export(rig, [body, eye], f'{OUT}/{KIND}.glb')
