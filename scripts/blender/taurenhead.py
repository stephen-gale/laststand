# The tauren's bull head, shared by the Blackmane tauren (tauren.py, and so tauren_caster.py) and the playable
# cattle-folk (race.py): a beast's head, built of its own rather than the shared human head (head.py) reshaped.
#
# The Classic tauren head (reference brief: mobs/tauren/reference-brief.md on the models branch): a broad brow, a
# short blunt muzzle with a dark nose pad and big nostrils, small eyes set well apart under a heavy brow, a lower jaw a
# little open, droopy ears out under great horns that sweep out to the sides and then forward and up, a leather wrap at
# their roots. The men may wear a brass ring through the nose. The women (`female`): a finer, shorter muzzle, smaller
# horns that curve up, and the nose ring left off. `hair` adds the heroes' hair: a mop on the crown falling beside the
# face, the men a beard in two braids bound in brass, the women two long braids down the front (the mobs build their
# own mane, which runs on over the hump).
#
#   import taurenhead
#   taurenhead.build(H0, sw, female=False, k=1.0, neck=None, prefix='Tauren', material=None, ring=True, hair=False)
#     H0: the head's centre (the mob's is (0, -0.15, 1.43), well forward of the hump); k: the head's size about `neck`
#     (1 = the mobs'); sw: the gnollkit atlas swatches {'head', 'nose', 'eye', 'horn', 'fur', 'wrap', 'brass', 'hair'}
#     (K.rig must be set; material, or K.mat). The head's own swatch is wrapped round its loft: u from the back of the
#     skull (0) to the nose (1), v round it (0 the left side, 0.25 the top, 0.5 the right side, 0.75 under the jaw).
#   Returns the objects: <prefix>_Head, _Face, _Horns, _Ears_L, _Ears_R (and _Hair with `hair`).
import math
import numpy as np
from mathutils import Vector
from gnollkit import V, Part, tube, ball, blade_geo, swatch_uv

HB = {'head': 1.0}


def disc(part, sw, c, n, up, rx, ry, th, bones, sides=12):
    """A thick oval disc (a nose pad), facing n."""
    n = n.normalized(); a = up.cross(n).normalized(); b = n.cross(a)
    verts, faces, fuv = [], [], []
    for side_ in (1, -1):
        verts.append(c + n * th * side_ * 0.5)
        for i in range(sides):
            ang = 2 * math.pi * i / sides
            verts.append(c + a * math.cos(ang) * rx + b * (math.sin(ang) * ry) + n * th * side_ * 0.5 * 0.6)
    uvp = lambda i: swatch_uv(sw, 0.5 + 0.5 * math.cos(2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(2 * math.pi * i / sides))
    o = sides + 1
    for i in range(sides):
        i2 = (i + 1) % sides
        faces.append((0, 1 + i, 1 + i2)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(i), uvp(i2)])
        faces.append((o, o + 1 + i2, o + 1 + i)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(i2), uvp(i)])
        faces.append((1 + i, o + 1 + i, o + 1 + i2, 1 + i2)); fuv.append([uvp(i), uvp(i), uvp(i2), uvp(i2)])
    part.add(verts, faces, fuv, bones)


def build(H0, sw, female=False, k=1.0, neck=None, prefix='Tauren', material=None, ring=True, hair=False):
    H0 = Vector(H0)
    NECK = Vector(neck) if neck is not None else H0
    m = 0.88 if female else 1.0   # (the women's muzzle and horns, as a share of the men's)
    objs = []

    def done(part, **kw):
        if k == 1.0: return part.build(**kw)
        was = part.verts
        part.verts = [NECK + (p - NECK) * k for p in was]
        try: return part.build(**kw)
        finally: part.verts = was

    # ---- The head: a loft of rings along the facing (-Y), from the back of the skull to the muzzle's broad end ----
    RINGS = [(-0.17, 0.04, 0.1, 0.1), (-0.12, 0.05, 0.2, 0.19), (-0.03, 0.06, 0.235, 0.21), (0.05, 0.05, 0.23, 0.2),
             (0.11, 0.0, 0.2, 0.175), (0.17, -0.05, 0.185, 0.155), (0.22, -0.09, 0.18, 0.145), (0.26, -0.115, 0.175, 0.135),
             (0.29, -0.13, 0.165, 0.12), (0.31, -0.135, 0.14, 0.1)]
    TIP = 0.32
    if female:
        RINGS = [(f if f < 0.1 else 0.1 + (f - 0.1) * 0.85, z, rx * (1 if f < 0.1 else 0.9), rz * (1 if f < 0.1 else 0.9)) for f, z, rx, rz in RINGS]
        TIP = 0.1 + (TIP - 0.1) * 0.85
    head = Part(f'{prefix}_Head', material)
    NS = 14
    hv, hf = [], []
    def hu(f): return min(1, max(0, (f + 0.2) / (TIP + 0.2)))
    hv.append(H0 + V(0, 0.22, 0.04))
    for f, z, rx, rz in RINGS:
        for i in range(NS):
            a = 2 * math.pi * i / NS
            zz = math.sin(a) * rz * (0.8 if math.sin(a) < 0 else 1.0)
            top = math.sin(a) > 0.5
            xx = math.cos(a) * rx * (0.92 if top and f > 0.1 else 1.0) * (1.08 if math.sin(a) < -0.3 and f > 0.1 else 1.0)
            hv.append(H0 + V(xx, -f, z + zz))
    hv.append(H0 + V(0, -TIP, -0.13)); tip = len(hv) - 1
    rid = lambda i, j: 1 + i * NS + j % NS
    fu = []
    U = lambda i: hu(RINGS[i][0])
    for j in range(NS):
        v0, v1 = j / NS, (j + 1) / NS
        hf.append((0, rid(0, j + 1), rid(0, j))); fu.append([swatch_uv(sw['head'], 0, (v0 + v1) / 2), swatch_uv(sw['head'], U(0), v1), swatch_uv(sw['head'], U(0), v0)])
        for i in range(len(RINGS) - 1):
            hf.append((rid(i, j), rid(i, j + 1), rid(i + 1, j + 1), rid(i + 1, j)))
            fu.append([swatch_uv(sw['head'], U(i), v0), swatch_uv(sw['head'], U(i), v1), swatch_uv(sw['head'], U(i + 1), v1), swatch_uv(sw['head'], U(i + 1), v0)])
        n = len(RINGS) - 1
        hf.append((rid(n, j), rid(n, j + 1), tip)); fu.append([swatch_uv(sw['head'], U(n), v0), swatch_uv(sw['head'], U(n), v1), swatch_uv(sw['head'], 1, (v0 + v1) / 2)])
    head.add(hv, hf, fu, HB)
    if neck is not None:  # (the heroes: a thick neck down into the shoulders, so the head never floats when it tips)
        tube(head, sw['fur'], [tuple(NECK + V(0, 0.05, -0.12)), tuple(NECK + V(0, 0.0, 0.0)), tuple(H0 + V(0, 0.08, -0.12))],
             [0.16 * m, 0.15 * m, 0.15 * m], [{'chest': 1.0}, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
    objs.append(done(head, smooth=True))

    face = Part(f'{prefix}_Face', material)
    # The nose: a broad dark pad across the muzzle's end, two big nostrils, and (the men's) a heavy brass ring through it.
    disc(face, sw['nose'], H0 + V(0, -TIP - 0.005, -0.135), V(0, -1, 0.1), V(0, 0, 1), 0.16 * m, 0.105 * m, 0.05, HB)
    for s in (1, -1): ball(face, sw['nose'], tuple(H0 + V(s * 0.07 * m, -TIP - 0.03, -0.14)), (0.03, 0.014, 0.03), HB, rings=3, sides=6)
    if ring and not female:
        ring_pts = [tuple(H0 + V(0.075 * math.sin(a), -TIP - 0.05 - 0.02 * math.cos(a), -0.21 + 0.075 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 13)]
        tube(face, sw['brass'], ring_pts, [0.016] * 13, HB, sides=5)
    # Small eyes set well apart under a heavy brow.
    for s in (1, -1):
        ec = H0 + V(s * 0.15, -0.115, 0.075)
        ball(face, sw['eye'], tuple(ec), 0.042 * (1.08 if female else 1), HB, rings=5, sides=10, front=(s * 0.45, -1, 0.1))
        tube(face, sw['fur'], [tuple(ec + V(-s * 0.08, -0.03, 0.06)), tuple(ec + V(0, -0.03, 0.075)), tuple(ec + V(s * 0.08, 0.02, 0.055))],
             [0.04 * m, 0.05 * m, 0.035 * m], HB, sides=6)
    # The lower jaw, a little open under the muzzle.
    tube(face, sw['fur'], [tuple(H0 + V(0, -0.02, -0.12)), tuple(H0 + V(0, -0.14 * m, -0.2)), tuple(H0 + V(0, -0.23 * m, -0.23)), tuple(H0 + V(0, -0.28 * m, -0.22))],
         [0.15 * m, 0.13 * m, 0.1 * m, 0.0], HB, sides=10)
    objs.append(done(face))

    # The horns: thick, out to the sides from the top of the skull, then sweeping forward and up (the tauren's
    # signature), the base bound with a leather wrap. The women's smaller, curving up.
    horns = Part(f'{prefix}_Horns', material)
    for s in (1, -1):
        p = H0 + V(s * 0.17, 0.0, 0.17)
        if female:
            pts = [p, p + V(s * 0.09, 0.01, 0.04), p + V(s * 0.16, -0.01, 0.1), p + V(s * 0.19, -0.05, 0.18), p + V(s * 0.17, -0.08, 0.25)]
            tube(horns, sw['horn'], [tuple(x) for x in pts], [0.06, 0.052, 0.04, 0.024, 0.0], HB, sides=8)
        else:
            pts = [p, p + V(s * 0.12, 0.01, 0.03), p + V(s * 0.25, -0.02, 0.06), p + V(s * 0.35, -0.1, 0.12), p + V(s * 0.38, -0.2, 0.22), p + V(s * 0.36, -0.26, 0.3)]
            tube(horns, sw['horn'], [tuple(x) for x in pts], [0.075, 0.068, 0.056, 0.042, 0.024, 0.0], HB, sides=8)
        tube(horns, sw['wrap'], [tuple(p + V(s * 0.03, 0, 0.005)), tuple(p + V(s * 0.08, 0.005, 0.02))], [0.085 * m, 0.082 * m], HB, sides=8)
    objs.append(done(horns))

    # Ears: broad and droopy, out to the sides under the horns.
    ears = Part(f'{prefix}_Ears_L', material)
    EC = H0 + V(0.2, -0.07, 0.0)
    blade_geo(ears, sw['fur'], tuple(EC), V(1, -0.3, -0.35), V(0, -1, 0.1), 0.28, 0.16, t=0.05, bones=HB, bend=V(0, 0.0, -0.05),
              profile=(0.7, 1.0, 0.9, 0.55, 0.0))
    objs.append(done(ears)); objs.append(done(ears, mirror=True))

    if hair:
        h = Part(f'{prefix}_Hair', material)
        hr = np.random.default_rng(7)
        def lock(root, D, L, r, bones, droop=0.5):
            D = V(*D).normalized(); root = V(*root)
            pts = [root + D * (L * t) + V(0, 0, -droop) * (L * t * t) for t in (0, 0.33, 0.66, 1.0)]
            tube(h, sw['hair'], [tuple(p) for p in pts], [r, r * 0.95, r * 0.8, r * 0.45], bones, sides=5)
        # the mop: a dome of hair on the crown, parted down the middle, falling beside the face
        ball(h, sw['hair'], tuple(H0 + V(0, 0.08, 0.2)), (0.22, 0.17, 0.1), HB, rings=5, sides=12)
        for s_ in (1, -1):
            for i in range(5):
                x = 0.05 + 0.045 * i
                root = H0 + V(s_ * x, -0.07 + 0.03 * i, 0.22 - 0.012 * i)
                lock(tuple(root), (s_ * (0.55 + 0.1 * i), -0.25, -1.0), 0.2 + 0.06 * i + hr.uniform(-0.02, 0.03), 0.048, HB, droop=0.15)
        # down the back of the head onto the shoulders
        for i in range(8):
            a = (i - 3.5) / 3.5
            lock(tuple(H0 + V(a * 0.16, 0.12, 0.17)), (a * 0.4, 0.8, -0.4), 0.38 + hr.uniform(-0.04, 0.05), 0.05, {'head': 0.6, 'chest': 0.4}, droop=0.6)
        if not female:
            # the beard: a dark mass under the chin and two braids hanging from it, bound with brass
            ball(h, sw['hair'], tuple(H0 + V(0, -0.17, -0.26)), (0.14, 0.1, 0.1), HB, rings=4, sides=10)
            for s_ in (1, -1):
                bp = [H0 + V(s_ * 0.08, -0.17, -0.28), H0 + V(s_ * 0.09, -0.17, -0.42), H0 + V(s_ * 0.085, -0.14, -0.55), H0 + V(s_ * 0.08, -0.11, -0.66)]
                tube(h, sw['hair'], [tuple(p) for p in bp], [0.055, 0.05, 0.042, 0.0], HB, sides=6)
                for t in (0.3, 0.7):
                    c = bp[1].lerp(bp[2], t)
                    tube(h, sw['brass'], [tuple(c + V(0, 0, 0.025)), tuple(c - V(0, 0, 0.025))], [0.055, 0.055], HB, sides=6)
        else:
            # two long braids from behind the ears down over the front of the shoulders, bound with brass
            for s_ in (1, -1):
                bp = [H0 + V(s_ * 0.2, 0.04, 0.02), H0 + V(s_ * 0.24, -0.02, -0.2), H0 + V(s_ * 0.24, -0.06, -0.45), H0 + V(s_ * 0.22, -0.08, -0.7)]
                wts = [HB, HB, {'head': 0.4, 'chest': 0.6}, {'chest': 1.0}]
                tube(h, sw['hair'], [tuple(p) for p in bp], [0.065, 0.06, 0.05, 0.0], wts, sides=7)
                c = bp[1].lerp(bp[2], 0.6)
                tube(h, sw['brass'], [tuple(c + V(0, 0, 0.025)), tuple(c - V(0, 0, 0.025))], [0.062, 0.062], {'head': 0.5, 'chest': 0.5}, sides=7)
        objs.append(done(h, smooth=False))
    return objs
