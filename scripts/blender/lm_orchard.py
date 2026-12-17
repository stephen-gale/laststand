# The Goldmeadows' orchard (2026-12-17, Steve: the Old Dam "doesn't suit" the grasslands, "remove and replace with a
# different landmark"): Elwynn's vineyards and Westfall's orchards in our own design, the boars in among the windfalls.
#
#   lm_orchard     the cider press under a thatched shed on a stone footing, the screw press and its vat, barrels,
#                  crates and baskets of apples, a ladder, a handcart heaped with apples. Front (its camp) toward -Y.
#   lm_apple_tree  a short gnarled apple tree, a round crown of leaf clumps hung with red apples, windfalls at its foot
#   lm_apple_tree_b  the same, another shape (seed)
#
#   python scripts/blender/lm_orchard.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from lm_census import STONE, STONE_D, WOOD, WOOD_D, THATCH, IRON, CANVAS, barrel, crate, sack

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

BARK = Paint('#5a4430', top='#76583c', dark=0.5, blotch=0.4, var='#4a3a2a', freq=1.4)
LEAF = Paint('#4e7a2c', top='#7aa83e', dark=0.55, blotch=0.4, var='#5e8a30', freq=1.2, smooth=True)
LEAF_B = Paint('#5a8030', top='#8ab446', dark=0.55, blotch=0.4, var='#4a7028', freq=1.2, smooth=True)
APPLE = Paint('#b82a1c', top='#e0482c', dark=0.6, blotch=0.25, smooth=True)
APPLE_G = Paint('#9aa830', top='#c8c848', dark=0.6, blotch=0.25, smooth=True)
CIDER = Paint('#c88a2a', dark=1.0, glow=('#a86a1a', 0.15))
WICKER = Paint('#a07c48', top='#c8a466', dark=0.55, blotch=0.4, var='#8a6a3a', freq=2.2)


def apples(k, n, cx, cy, z, spread, paint=APPLE, r=0.11):
    for _ in range(n):
        a = k.r.random() * math.tau; d = spread * math.sqrt(k.r.random())
        k.ball(r * k.r.uniform(0.85, 1.15), (cx + math.cos(a) * d, cy + math.sin(a) * d, z + r * 0.8), paint=paint if k.r.random() < 0.85 else APPLE_G, sub=1)


def basket(k, x, y, full=True):
    k.cyl(0.32, 0.38, 0.42, (x, y, 0), n=10, paint=WICKER)
    k.tube([(x - 0.34, y, 0.42), (x, y, 0.72), (x + 0.34, y, 0.42)], 0.025, WICKER, n=4)
    if full: apples(k, 7, x, y, 0.32, 0.22)


def apple_crate(k, x, y, z=0.0, rz=0):
    c0 = k.mark()
    k.box((0.9, 0.6, 0.42), (0, 0, 0), paint=WOOD, bevel=0.02)
    apples(k, 9, 0, 0, 0.3, 0.3)
    k.group(c0, (x, y, z), (0, 0, rz))


def orchard():
    k = Kit('lm_orchard', seed=1701)
    # ---- the press shed (back, middle): stone footing, four posts, a thatched roof pitched front to back ----
    sx, sy, W, D = 0.0, 2.4, 5.2, 3.6
    k.box((W + 0.4, D + 0.4, 0.3), (sx, sy, 0), paint=STONE, jitter=0.03)
    for px in (-1, 1):
        for py in (-1, 1):
            k.box((0.26, 0.26, 2.8), (sx + px * W / 2, sy + py * D / 2, 0.3), paint=WOOD_D)
        k.box((0.2, D + 0.2, 0.22), (sx + px * W / 2, sy, 2.95), paint=WOOD_D)
    for py in (-1, 1): k.box((W + 0.2, 0.2, 0.22), (sx, sy + py * D / 2, 2.95), paint=WOOD_D)
    TH = Paint('#9a7e44', top='#c4a462', dark=0.5, blotch=0.25, var='#80683a', freq=2.6, smooth=True)
    pitch = math.radians(38); run = D / 2 + 0.7  # (two steep slopes, ridge along x, each laid as three overlapping courses)
    for s in (-1, 1):
        for c in range(3):
            t0 = c / 3; d = run * (1 - t0) - run / 6
            k.box((W + 1.0 - c * 0.06, run / 3 + 0.3, 0.26), (sx, sy + s * d * math.cos(pitch), 3.05 + (run - d) * math.sin(pitch) - 0.1),
                  rot=(s * math.degrees(pitch), 0, 0), paint=TH, jitter=0.03)
    k.box((W + 1.1, 0.42, 0.32), (sx, sy, 3.05 + run * math.sin(pitch) - 0.12), paint=Paint('#6a5630', top='#8a7444', dark=0.5, blotch=0.3, smooth=True))
    for s in (-1, 1):  # (gable boards)
        k.box((0.12, D + 0.4, run * math.sin(pitch)), (sx + s * (W / 2 + 0.05), sy, 3.05), taper=0.05, paint=WOOD)
    k.box((W, 0.12, 1.1), (sx, sy + D / 2 - 0.05, 0.3), paint=WOOD)  # (a low back wall of boards)
    # the screw press: a round vat on a stone base, two uprights, a crossbeam, the great screw and its turning bar
    px, py = sx - 0.6, sy + 0.2
    k.cyl(1.05, 1.1, 0.35, (px, py, 0.3), n=12, paint=STONE_D)
    k.cyl(0.85, 0.85, 0.6, (px, py, 0.65), n=14, paint=WOOD)
    for h in (0.75, 1.1): k.cyl(0.88, 0.88, 0.06, (px, py, h), n=14, paint=IRON)
    k.disc(0.8, (px, py, 1.2), n=14, paint=CIDER)
    k.cyl(0.7, 0.7, 0.18, (px, py, 1.45), n=12, paint=WOOD_D)  # (the pressing board)
    for s in (-1, 1): k.box((0.26, 0.3, 2.3), (px + s * 1.15, py, 0.3), paint=WOOD_D)
    k.box((2.7, 0.34, 0.34), (px, py, 2.45), paint=WOOD_D)
    k.cyl(0.12, 0.12, 1.1, (px, py, 1.55), n=8, paint=WOOD)
    k.box((1.6, 0.1, 0.1), (px, py, 2.05), rot=(0, 0, 30), paint=WOOD)
    k.box((0.3, 0.5, 0.12), (px, py - 0.95, 0.75), rot=(-20, 0, 0), paint=WOOD)  # (the spout, a bucket under it)
    k.cyl(0.2, 0.24, 0.3, (px, py - 1.3, 0.3), n=8, paint=WOOD_D)
    # barrels along the side, one on its side with a tap; a heap of pressed apples by the press
    for i, (bx, by) in enumerate(((1.6, 3.4), (2.2, 2.6), (1.5, 2.2))):
        barrel(k, bx, by, 0.3)
    k.cyl(0.38, 0.38, 0.95, (1.9, 1.2, 0.3 + 0.38), rot=(90, 0, 90), n=10, paint=WOOD)
    k.box((0.08, 0.08, 0.18), (1.9, 0.7, 0.62), rot=(90, 0, 0), paint=IRON)
    apples(k, 14, -2.0, 3.2, 0.3, 0.5, paint=Paint('#8a4a22', top='#a8602c', dark=0.55, smooth=True), r=0.1)
    # ---- the yard in front: stacked crates of apples, baskets, sacks, a ladder against a crate stack, the handcart ----
    apple_crate(k, -3.6, -0.2, 0, 8); apple_crate(k, -3.5, 0.5, 0, -4); apple_crate(k, -3.55, 0.15, 0.42, 12)
    crate(k, -4.4, 1.3, 0, 0.8, 20)
    basket(k, -2.4, -1.0); basket(k, -1.7, -1.4); basket(k, 3.2, -0.6, full=False)
    sack(k, 3.8, 0.4); sack(k, 4.1, -0.2)
    lad = k.mark()  # (a long orchard ladder, narrowing to its top)
    for s in (-1, 1): k.box((0.08, 0.08, 3.4), (s * 0.28, 0, 0), rot=(0, -s * 2.5, 0), paint=WOOD)
    for i in range(8): k.box((0.56 - i * 0.02, 0.06, 0.06), (0, 0, 0.3 + i * 0.42), paint=WOOD)
    k.group(lad, (3.9, 2.1, 0.05), (-22, 0, 80))
    cart = k.mark()  # (a two-wheeled handcart, heaped)
    k.box((1.3, 1.9, 0.1), (0, 0, 0.55), paint=WOOD)
    for s in (-1, 1): k.box((0.08, 1.9, 0.38), (s * 0.63, 0, 0.62), paint=WOOD)
    k.box((1.3, 0.08, 0.38), (0, 0.93, 0.62), paint=WOOD)
    for s in (-1, 1): k.cyl(0.45, 0.45, 0.1, (s * 0.72, 0.2, 0.45), rot=(0, 90, 0), n=10, paint=WOOD_D)
    for s in (-0.4, 0.4): k.tube([(s, -0.95, 0.6), (s * 0.9, -2.0, 0.42)], 0.05, WOOD_D, n=4)
    apples(k, 26, 0, 0, 0.6, 0.6)
    apples(k, 8, 0, 0.1, 0.78, 0.35)
    k.group(cart, (2.2, -1.8, 0), (0, 0, 35))
    # windfalls trodden about the yard
    for _ in range(4): apples(k, 3, k.r.uniform(-4, 4), k.r.uniform(-2.5, -0.5), 0, 0.4)
    k.export(OUT)


def apple_tree(name, seed, leaf):
    """Low and broad, as orchard trees are kept: a short trunk forking into three or four limbs, a round crown of leaf
    clumps, apples hung in it and windfalls at its foot."""
    k = Kit(name, seed=seed)
    h = k.r.uniform(1.3, 1.6)
    k.tube([(0, 0, 0), (0.05, 0.03, h * 0.5), (k.r.uniform(-0.1, 0.1), k.r.uniform(-0.1, 0.1), h)], [0.24, 0.18, 0.16], BARK, n=8)
    k.cyl(0.36, 0.22, 0.25, (0, 0, 0), n=8, paint=BARK)  # (flared root foot)
    tips = []
    n = k.r.choice((3, 4))
    for i in range(n):
        a = i / n * math.tau + k.r.uniform(-0.3, 0.3)
        d = k.r.uniform(0.9, 1.3); z = h + k.r.uniform(0.9, 1.4)
        mid = (math.cos(a) * d * 0.45, math.sin(a) * d * 0.45, h + (z - h) * 0.55)
        tip = (math.cos(a) * d, math.sin(a) * d, z)
        k.tube([(0, 0, h - 0.1), mid, tip], [0.13, 0.09, 0.05], BARK, n=6)
        tips.append(tip)
    # the crown: clumps round each limb's tip and one over the middle, squashed into a broad dome
    clumps = [(t[0] * 1.1, t[1] * 1.1, t[2] + 0.25, k.r.uniform(0.85, 1.05)) for t in tips]
    clumps.append((0, 0, h + 1.9, 1.05))
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        clumps.append((math.cos(a) * 0.8, math.sin(a) * 0.8, h + 1.25, 0.8))
    for (x, y, z, r) in clumps:
        k.ball(r, (x, y, z), scale=(1.0, 1.0, 0.78), paint=leaf, sub=2, jitter=0.07)
    # apples hung in the outside of the crown
    for _ in range(22):
        x, y, z, r = clumps[k.r.randrange(len(clumps))]
        a = k.r.random() * math.tau; e = k.r.uniform(-0.6, 0.3)
        p = (x + math.cos(a) * math.cos(e) * r * 0.98, y + math.sin(a) * math.cos(e) * r * 0.98, z + math.sin(e) * r * 0.78)
        k.ball(0.11, p, paint=APPLE if k.r.random() < 0.85 else APPLE_G, sub=1)
    # windfalls under it
    for _ in range(6):
        a = k.r.random() * math.tau; d = k.r.uniform(0.5, 1.6)
        k.ball(0.1, (math.cos(a) * d, math.sin(a) * d, 0.07), scale=(1, 1, 0.85), paint=APPLE if k.r.random() < 0.7 else Paint('#7a3a1e', dark=0.6, smooth=True), sub=1)
    k.export(OUT)


BUILD = {'orchard': orchard, 'apple_tree': lambda: apple_tree('lm_apple_tree', 1702, LEAF), 'apple_tree_b': lambda: apple_tree('lm_apple_tree_b', 1703, LEAF_B)}
for nm in (ARGS[1:] or list(BUILD)): BUILD[nm]()
