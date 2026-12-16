# The Jadeblight Weald's trees (Steve, 2026-12-16: "We need some new trees. They need to look sickly"), after Classic
# Felwood's: original designs in the landmarks' hand-painted vertex colours (propkit.py).
#   - lm_feltree_giant:   a great pale trunk, flared on its roots, a thin withered crown high up and dead limbs under it
#   - lm_feltree_twisted: a dark trunk twisted and leaning, gnarled limbs, clumps of sick olive leaf, rotten strands hanging
#   - lm_feltree_weeping: a blighted weeper, its boughs arching over and trailing strands of yellowing leaf
#   - lm_feltree_snag:    a dead snag, split and bent, a few rusty tufts, fel-green fungus shelves up it
#   - lm_feltree_rust:    a mid-sized tree gone over to rust and brown, its crown thinning
#
#   python scripts/blender/lm_feltrees.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector, noise

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

BARK_PALE = Paint('#6e6c52', top='#8e8a66', dark=0.5, blotch=0.5, var='#4e5a3a', freq=1.6, refine=False)
BARK_DARK = Paint('#2a2418', top='#3e3626', dark=0.55, blotch=0.45, var='#263020', freq=2.0, refine=False)
BARK_ROT = Paint('#3a3424', top='#56503a', dark=0.5, blotch=0.5, var='#3a4a26', freq=2.2, refine=False)
LEAF_SICK = Paint('#3a3a14', top='#56561c', dark=0.5, blotch=0.3, var='#4e4418', freq=0.9, smooth=True)
LEAF_RUST = Paint('#3a2014', top='#563418', dark=0.5, blotch=0.3, var='#4a3a18', freq=0.9, smooth=True)
LEAF_DUSK = Paint('#24261a', top='#383c1e', dark=0.5, blotch=0.3, var='#3a2a2e', freq=0.9, smooth=True)
LEAF_YELLOW = Paint('#4e4a1a', top='#6a6224', dark=0.5, blotch=0.3, var='#5a4a1a', freq=0.9, smooth=True)
FUNGUS = Paint('#8ac83a', dark=0.9, glow=('#6aff40', 0.55))
MUSH = Paint('#b08a2a', top='#d8b040', dark=0.6, blotch=0.3, smooth=True)
SOIL = Paint('#2e2618', top='#3e3420', dark=0.55, blotch=0.4, var='#2a3018')

def bend(k, a, b, segs, amt, seed):
    """Points from a to b, knocked sideways by noise so a limb wanders rather than runs straight."""
    a, b = Vector(a), Vector(b); o = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    pts = []
    for i in range(segs + 1):
        t = i / segs; p = a.lerp(b, t)
        w = math.sin(t * math.pi) * amt
        p += Vector((noise.noise(p * 0.6 + o), noise.noise(p * 0.6 + o + Vector((7, 0, 0))), 0.3 * noise.noise(p * 0.6 + o + Vector((0, 7, 0))))) * w
        pts.append(p)
    return pts

def limb(k, a, b, r0, r1, paint, segs=5, amt=0.6, seed=1, n=6):
    pts = bend(k, a, b, segs, amt, seed)
    k.tube(pts, [r0 + (r1 - r0) * i / segs for i in range(segs + 1)], paint, n=n)
    return pts

def clump(k, at, r, paint, squash=0.62):
    """A clump of leaves: a lumpy, flattened ball."""
    at = Vector(at)
    k.ball(r, at, scale=(1, 1, squash), paint=paint, sub=2 if r > 1.05 else 1, jitter=r * 0.4)
    for i in range(2):  # (lumps on it, so it reads as leaf, not a ball)
        a = k.r.uniform(0, math.tau)
        k.ball(r * 0.55, at + Vector((math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, k.r.uniform(-0.1, 0.25) * r)), scale=(1, 1, squash), paint=paint, sub=1, jitter=r * 0.25)

def strands(k, at, r, count, length, paint):
    """Rotten strands hanging from under a clump."""
    for i in range(count):
        a = k.r.uniform(0, math.tau); d = k.r.uniform(0.2, 0.85) * r
        top = Vector(at) + Vector((math.cos(a) * d, math.sin(a) * d, -r * 0.3))
        L = length * k.r.uniform(0.6, 1.2)
        k.tube([top, top + Vector((0.05, 0.03, -L * 0.5)), top + Vector((0.1, 0.0, -L))], [0.05, 0.035, 0.01], paint, n=3, cap=False)

def roots(k, base_r, count, paint, reach=1.6, seed=3):
    for i in range(count):
        a = i / count * math.tau + k.r.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        R = reach * k.r.uniform(0.8, 1.2)
        k.tube([d * base_r * 0.4 + Vector((0, 0, 1.1)), d * base_r * 0.95 + Vector((0, 0, 0.45)), d * (base_r + R * 0.5) + Vector((0, 0, 0.05)), d * (base_r + R) + Vector((0, 0, -0.15))],
               [base_r * 0.42, base_r * 0.34, base_r * 0.2, 0.04], paint, n=5)

def shelves(k, trunk_pts, radii, count, z0, z1):
    """Fel-green bracket fungus up a trunk."""
    for i in range(count):
        z = k.r.uniform(z0, z1)
        j = min(range(len(trunk_pts)), key=lambda q: abs(trunk_pts[q].z - z))
        c, r = trunk_pts[j], radii[j]
        a = k.r.uniform(0, math.tau)
        k.ball(0.22 + r * 0.25, c + Vector((math.cos(a) * r * 0.95, math.sin(a) * r * 0.95, 0)), scale=(1, 1, 0.3), paint=FUNGUS, sub=1)

def mushrooms(k, count, ring):
    for i in range(count):
        a = k.r.uniform(0, math.tau); d = ring * k.r.uniform(0.8, 1.3)
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        h = k.r.uniform(0.15, 0.35)
        k.cyl(0.04, 0.03, h, p, paint=MUSH, n=5)
        k.ball(0.1 + h * 0.3, p + Vector((0, 0, h)), scale=(1, 1, 0.45), paint=MUSH, sub=1)

def giant():
    """A great pale trunk 12 m tall, flared on its roots, a thin withered crown at the top, dead limbs under it."""
    k = Kit('lm_feltree_giant', seed=701)
    pts = bend(k, (0, 0, -0.3), (0.5, 0.2, 9.5), 9, 0.5, 1); radii = [1.15 - 0.6 * i / 9 for i in range(10)]
    k.tube(pts, radii, BARK_PALE, n=10)
    roots(k, 1.15, 7, BARK_PALE, 2.2)
    top = pts[-1]
    tips = []
    for i in range(5):
        a = i / 5 * math.tau + k.r.uniform(-0.3, 0.3); z0 = top.z - k.r.uniform(0.2, 1.8)
        base = Vector((top.x, top.y, z0))
        tip = base + Vector((math.cos(a) * k.r.uniform(2.4, 3.4), math.sin(a) * k.r.uniform(2.4, 3.4), k.r.uniform(1.0, 2.2)))
        limb(k, base, tip, 0.32, 0.08, BARK_PALE, 4, 0.5, i + 10); tips.append(tip)
    for i, t in enumerate(tips):
        p = [LEAF_DUSK, LEAF_RUST, LEAF_SICK][i % 3]
        clump(k, t, k.r.uniform(1.3, 1.8), p)
        clump(k, t + Vector((k.r.uniform(-1, 1), k.r.uniform(-1, 1), -0.6)), k.r.uniform(0.9, 1.2), [LEAF_RUST, LEAF_SICK, LEAF_DUSK][i % 3])
        strands(k, t, 1.2, 3, 1.6, BARK_ROT)
    clump(k, top + Vector((0, 0, 1.4)), 1.6, LEAF_DUSK)
    for i in range(4):  # (dead limbs lower down, bare)
        a = k.r.uniform(0, math.tau); z = k.r.uniform(4.0, 6.8)
        j = min(range(len(pts)), key=lambda q: abs(pts[q].z - z)); base = pts[j]
        limb(k, base, base + Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, k.r.uniform(-0.4, 0.9))), 0.18, 0.03, BARK_PALE, 3, 0.4, i + 30, n=5)
    shelves(k, pts, radii, 6, 1.2, 6.0)
    mushrooms(k, 6, 2.4)
    k.export(OUT)

def twisted():
    """A dark trunk twisted and leaning, 8 m, three gnarled limbs, clumps of sick olive leaf, rotten strands hanging."""
    k = Kit('lm_feltree_twisted', seed=702)
    pts = [Vector(p) for p in [(0, 0, -0.3), (0.3, 0, 1.0), (0.1, 0.2, 2.0), (0.7, 0.1, 3.0), (1.3, -0.2, 3.9), (1.5, -0.3, 4.6)]]
    radii = [0.7, 0.55, 0.5, 0.46, 0.4, 0.34]
    k.tube(pts, radii, BARK_DARK, n=8, twist=0.35)
    roots(k, 0.7, 5, BARK_DARK, 1.4)
    top = pts[-1]
    ends = [(-1.8, 1.0, 2.6), (2.6, 1.2, 2.2), (0.8, -2.4, 2.4), (2.2, -1.0, 3.2)]
    for i, e in enumerate(ends):
        tip = top + Vector(e)
        mid = limb(k, top, tip, 0.3, 0.07, BARK_DARK, 5, 0.9, i + 3)
        clump(k, tip, k.r.uniform(1.2, 1.6), [LEAF_SICK, LEAF_DUSK, LEAF_SICK, LEAF_RUST][i])
        clump(k, mid[3] + Vector((0, 0, 0.3)), k.r.uniform(0.8, 1.0), [LEAF_DUSK, LEAF_SICK, LEAF_RUST, LEAF_SICK][i])
        strands(k, tip, 1.3, 4, 1.8, LEAF_DUSK)
    clump(k, top + Vector((0.3, 0, 1.6)), 1.4, LEAF_SICK)
    shelves(k, pts, radii, 3, 0.8, 3.0)
    mushrooms(k, 4, 1.4)
    k.export(OUT)

def weeping():
    """A blighted weeper, 7 m: boughs arching up and over, trailing long strands of yellowing leaf."""
    k = Kit('lm_feltree_weeping', seed=703)
    pts = bend(k, (0, 0, -0.3), (0.2, 0.1, 4.2), 5, 0.4, 2); radii = [0.6, 0.5, 0.44, 0.4, 0.36, 0.3]
    k.tube(pts, radii, BARK_ROT, n=8)
    roots(k, 0.6, 5, BARK_ROT, 1.2)
    top = pts[-1]
    for i in range(7):
        a = i / 7 * math.tau + k.r.uniform(-0.2, 0.2); d = Vector((math.cos(a), math.sin(a), 0))
        crest = top + d * 1.6 + Vector((0, 0, 1.6 + k.r.uniform(-0.3, 0.5)))
        end = top + d * 3.0 + Vector((0, 0, 0.6))
        k.tube([top, top + d * 0.7 + Vector((0, 0, 1.0)), crest, end], [0.2, 0.16, 0.1, 0.05], BARK_ROT, n=5)
        clump(k, crest, 0.9, [LEAF_YELLOW, LEAF_SICK][i % 2], 0.5)
        for j in range(5):  # (trailing strands of leaf, flat ribbons)
            t = 0.3 + j * 0.15; s = crest.lerp(end, t) + Vector((k.r.uniform(-0.3, 0.3), k.r.uniform(-0.3, 0.3), 0))
            L = k.r.uniform(2.0, 3.6) * (1 - t * 0.4)
            k.tube([s, s + d * 0.25 + Vector((0, 0, -L * 0.5)), s + d * 0.35 + Vector((0, 0, -L))], [0.16, 0.13, 0.05], [LEAF_YELLOW, LEAF_SICK, LEAF_RUST][(i + j) % 3], n=4, flat=(1.0, 0.35), cap=False)
    clump(k, top + Vector((0, 0, 1.5)), 1.3, LEAF_SICK, 0.55)
    shelves(k, pts, radii, 3, 0.6, 3.0)
    k.export(OUT)

def snag():
    """A dead snag, 6 m: split and bent, bare limbs reaching out, a few rusty tufts, fel-green fungus shelves."""
    k = Kit('lm_feltree_snag', seed=704)
    pts = [Vector(p) for p in [(0, 0, -0.3), (0.1, 0, 1.2), (-0.2, 0.1, 2.4), (0.1, 0.3, 3.4), (0.6, 0.2, 4.2), (0.9, 0.1, 4.8)]]
    radii = [0.62, 0.5, 0.44, 0.38, 0.26, 0.12]
    k.tube(pts, radii, BARK_DARK, n=7, twist=0.25)
    roots(k, 0.62, 5, BARK_DARK, 1.3)
    k.tube([pts[3], pts[3] + Vector((-0.7, -0.2, 1.4)), pts[3] + Vector((-1.0, -0.5, 2.2))], [0.24, 0.12, 0.02], BARK_DARK, n=5)  # (the split top's other half)
    for i, e in enumerate([(-2.0, 0.6, 0.8), (1.9, 1.2, 0.5), (0.4, -2.2, 1.0), (-1.2, -1.6, 0.2)]):
        base = pts[2 + i % 3]
        tip = base + Vector(e)
        mid = limb(k, base, tip, 0.17, 0.02, BARK_DARK, 4, 0.7, i + 40, n=5)
        limb(k, mid[2], mid[2] + Vector((e[1] * 0.4, -e[0] * 0.4, 0.8)), 0.07, 0.01, BARK_DARK, 2, 0.3, i + 50, n=4)
        if i % 2 == 0: clump(k, tip, 0.55, LEAF_RUST, 0.7)
    shelves(k, pts, radii, 6, 0.6, 3.6)
    mushrooms(k, 5, 1.2)
    k.export(OUT)

def rust():
    """A mid-sized tree, 7 m, gone over to rust and brown, its crown thinning, bare twigs through it."""
    k = Kit('lm_feltree_rust', seed=705)
    pts = bend(k, (0, 0, -0.3), (-0.3, 0.2, 3.6), 5, 0.6, 5); radii = [0.55, 0.45, 0.4, 0.36, 0.32, 0.28]
    k.tube(pts, radii, BARK_ROT, n=7)
    roots(k, 0.55, 4, BARK_ROT, 1.1)
    top = pts[-1]
    for i in range(5):
        a = i / 5 * math.tau + 0.4; tip = top + Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, k.r.uniform(1.4, 2.4)))
        limb(k, top - Vector((0, 0, 0.4)), tip, 0.18, 0.05, BARK_ROT, 4, 0.5, i + 60, n=5)
        clump(k, tip, k.r.uniform(1.0, 1.35), [LEAF_RUST, LEAF_RUST, LEAF_SICK, LEAF_DUSK, LEAF_RUST][i])
        limb(k, tip, tip + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.9)), 0.05, 0.01, BARK_ROT, 2, 0.2, i + 70, n=4)  # (a bare twig poking out)
    clump(k, top + Vector((0, 0, 2.3)), 1.3, LEAF_RUST)
    mushrooms(k, 3, 1.0)
    k.export(OUT)

ALL = {'lm_feltree_giant': giant, 'lm_feltree_twisted': twisted, 'lm_feltree_weeping': weeping, 'lm_feltree_snag': snag, 'lm_feltree_rust': rust}
for name in (ARGS[1:] or ALL):
    ALL[name]()
