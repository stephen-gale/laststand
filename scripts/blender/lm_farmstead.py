# The wild plains' farmstead, Westfall-style (Steve, 2026-12-15: a farmstead for the harvest golems): a plastered,
# timber-framed farmhouse under a red shingle roof with a stone chimney, a round windmill with four canvas sails, a
# fenced patch of golden wheat, haystacks, a cart heaped with pumpkins and an empty scarecrow post (its scarecrow
# walked off). The golems' camp stands in front of it.
#
# And the fields round the golems' camps (Steve, 2026-12-15: "loads more fields below and around where they spawn"):
# flat 4 m patches, one per scenery cell, laid in a patchwork (src/engine/landmarks.ts, golemFields): golden wheat,
# ploughed furrows, cabbage rows and a pumpkin patch. Low, so the golems and you stand in them.
#
#   python scripts/blender/lm_farmstead.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
DARK = Paint('#141010', dark=1.0, blotch=0.0)
PLASTER = Paint('#cdbb92', top='#e8dcb6', dark=0.55, blotch=0.3, var='#b8a47c', freq=0.9)
TIMBER = Paint('#4a3222', top='#64462e', dark=0.5, blotch=0.3)
ROOF = Paint('#8a3622', top='#b8563a', dark=0.55, blotch=0.35, var='#7a4a2a', freq=1.4)
STONE = Paint('#6a665e', top='#8e8a80', dark=0.45, blotch=0.35, var='#5a5a50', freq=0.8)
WOOD = Paint('#6a4a2e', top='#8a6844', dark=0.5, blotch=0.35)
WOOD_D = Paint('#3e2c1e', top='#5a4430', dark=0.5, blotch=0.3)
CANVAS = Paint('#d8ccaa', top='#efe6c8', dark=0.5, blotch=0.3, var='#bcae88', smooth=True)
WHEAT = Paint('#b08a30', top='#f0d070', dark=0.6, blotch=0.35, var='#c8a040', freq=1.8)
HAY = Paint('#b89440', top='#e0c068', dark=0.55, blotch=0.4, var='#9a7a34', freq=1.6)
SOIL = Paint('#4a3624', top='#5e4630', dark=0.5, blotch=0.4)
PUMPKIN = Paint('#c8601a', top='#f0902a', dark=0.55, blotch=0.25, smooth=True)
STEM = Paint('#3a5a20', dark=0.5, smooth=True)
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
WINDOW = Paint('#2a2418', top='#4a3c24', dark=0.8, blotch=0.1)


def farmstead():
    k = Kit('lm_farmstead', seed=411)
    # ---- The farmhouse (behind and left of the camp): stone footing, plaster between dark timbers, a red roof ----
    hx, hy, W, L, H = -3.2, 2.4, 5.2, 4.0, 2.6
    k.box((W + 0.3, L + 0.3, 0.45), (hx, hy, 0), paint=STONE, jitter=0.03)
    k.box((W, L, H), (hx, hy, 0.4), paint=PLASTER)
    for sx in (-1, 1):  # (corner posts)
        for sy in (-1, 1): k.box((0.22, 0.22, H + 0.05), (hx + sx * W / 2, hy + sy * L / 2, 0.4), paint=TIMBER)
    for z in (0.45, 0.4 + H - 0.05):  # (sill and wall plate)
        for sy in (-1, 1): k.box((W + 0.1, 0.16, 0.16), (hx, hy + sy * (L / 2 + 0.02), z), paint=TIMBER)
        for sx in (-1, 1): k.box((0.16, L + 0.1, 0.16), (hx + sx * (W / 2 + 0.02), hy, z), paint=TIMBER)
    for x in (-1.3, 1.3):  # (studs and braces on the front and back)
        for sy in (-1, 1):
            k.box((0.16, 0.14, H), (hx + x, hy + sy * (L / 2 + 0.03), 0.4), paint=TIMBER)
            k.box((0.13, 0.12, 1.6), (hx + x * 0.55, hy + sy * (L / 2 + 0.04), 0.9), rot=(0, 38 * (1 if x > 0 else -1), 0), paint=TIMBER)
    for sx in (-1, 1): k.box((0.14, 0.13, 1.7), (hx + sx * (W / 2 + 0.04), hy, 0.9), rot=(38, 0, 0), paint=TIMBER)
    # door and windows on the front (-Y)
    k.box((0.95, 0.12, 1.75), (hx + 0.2, hy - L / 2 - 0.03, 0.45), paint=WOOD_D)
    k.box((1.15, 0.14, 0.14), (hx + 0.2, hy - L / 2 - 0.05, 2.2), paint=TIMBER)
    for x in (-1.75, 1.75):
        k.box((0.75, 0.1, 0.65), (hx + x, hy - L / 2 - 0.03, 1.35), paint=WINDOW)
        k.box((0.95, 0.14, 0.12), (hx + x, hy - L / 2 - 0.06, 1.25), paint=TIMBER)
        k.box((0.75, 0.1, 0.65), (hx + x, hy + L / 2 + 0.03, 1.35), paint=WINDOW)
    for sx in (-1, 1): k.box((0.1, 0.75, 0.65), (hx + sx * (W / 2 + 0.03), hy, 1.35), paint=WINDOW)
    # gables (plaster triangles: stacked tapered boxes) and the roof
    top = 0.4 + H
    ridge = 1.7
    for sy in (-1, 1):
        for i in range(6):
            w = W * (1 - (i + 1.0) / 6) + 0.1
            k.box((w, 0.16, ridge / 6), (hx, hy + sy * L / 2, top + i * ridge / 6), paint=PLASTER)
    pitch = math.degrees(math.atan2(ridge, W / 2))
    slope = math.hypot(W / 2, ridge) + 0.55
    for sx in (-1, 1):
        k.box((slope, L + 0.8, 0.16), (hx + sx * (W / 4 + 0.12), hy, top + ridge / 2 - 0.22), rot=(0, sx * pitch, 0), paint=ROOF, jitter=0.02)
        for i in range(5):  # (shingle courses)
            t = (i + 0.5) / 5
            k.box((0.1, L + 0.82, 0.06), (hx + sx * (W / 2 + 0.25) * (1 - t), hy, top + ridge * t - 0.05), rot=(0, sx * pitch, 0), paint=ROOF)
    k.box((0.24, L + 0.9, 0.24), (hx, hy, top + ridge - 0.1), paint=TIMBER)
    k.box((0.75, 0.75, 4.9), (hx - W / 2 + 0.7, hy + 0.9, 0), paint=STONE, jitter=0.04)  # (the chimney)
    k.box((0.85, 0.85, 0.2), (hx - W / 2 + 0.7, hy + 0.9, 4.9), paint=STONE)

    # ---- The windmill (behind, right): a round plastered tower, a cap, four canvas sails facing the camp ----
    mx, my = 4.2, 3.2
    k.cyl(1.45, 1.5, 0.5, (mx, my, 0), n=12, paint=STONE, jitter=0.03)
    k.cyl(1.35, 0.95, 5.6, (mx, my, 0.45), n=12, paint=PLASTER)
    for z in (0.45, 2.3, 4.0): k.cyl(1.38 - 0.07 * z, 1.36 - 0.07 * z, 0.18, (mx, my, z), n=12, paint=TIMBER)
    k.box((0.8, 0.1, 1.6), (mx, my - 1.33, 0.5), rot=(-4, 0, 0), paint=WOOD_D)
    k.box((0.45, 0.1, 0.5), (mx, my - 1.0, 3.2), rot=(-8, 0, 0), paint=WINDOW)
    k.cyl(1.2, 0.0, 1.6, (mx, my, 6.0), n=12, paint=ROOF)
    hub = (mx, my - 1.25, 5.6)
    k.cyl(0.18, 0.18, 0.6, (mx, my - 0.85, 5.6), rot=(90, 0, 0), n=8, paint=WOOD_D)
    k.ball(0.26, hub, paint=WOOD_D)
    for i in range(4):
        a = math.radians(20 + 90 * i)
        d = (math.cos(a), 0, math.sin(a)); n = (-math.sin(a), 0, math.cos(a))
        p = lambda r, s=0.0: (hub[0] + d[0] * r + n[0] * s, hub[1] - 0.05, hub[2] + d[2] * r + n[2] * s)
        k.tube([p(0.1), p(3.6)], 0.07, WOOD_D, n=4)  # (the stock)
        for s in (0.15, 0.75):  # (the lattice's edges)
            k.tube([p(1.0, s), p(3.5, s)], 0.03, WOOD, n=3)
        for j in range(6):
            r = 1.0 + j * 0.5
            k.tube([p(r, 0.15), p(r, 0.75)], 0.025, WOOD, n=3)
        k.plane((2.4, 0.56), (hub[0] + d[0] * 2.25 + n[0] * 0.45, hub[1] - 0.03, hub[2] + d[2] * 2.25 + n[2] * 0.45),
                rot=(90, -math.degrees(a), 0), paint=CANVAS, sub=2, sag=0.04)

    # ---- The wheat field (front right, beside the camp's flank), fenced; haystacks; the pumpkin cart ----
    fx, fy, FW, FL = 4.4, -2.6, 3.6, 3.4
    k.box((FW, FL, 0.08), (fx, fy, 0), paint=SOIL)
    for i in range(6):
        y = fy - FL / 2 + 0.3 + i * (FL - 0.6) / 5
        k.box((FW - 0.3, 0.34, 0.85), (fx, y, 0.05), paint=WHEAT, taper=0.55, jitter=0.06)
        for j in range(5):  # (ears standing above the row)
            x = fx - FW / 2 + 0.4 + j * (FW - 0.8) / 4 + k.r.uniform(-0.1, 0.1)
            k.cyl(0.07, 0.0, 0.35, (x, y + k.r.uniform(-0.06, 0.06), 0.85), n=4, paint=WHEAT)
    posts = [(fx - FW / 2 - 0.2, fy + FL / 2 + 0.2), (fx + FW / 2 + 0.2, fy + FL / 2 + 0.2), (fx + FW / 2 + 0.2, fy - FL / 2 - 0.2), (fx - FW / 2 - 0.2, fy - FL / 2 - 0.2)]
    for (ax, ay), (bx, by) in zip(posts, posts[1:]):
        steps = max(2, int(math.hypot(bx - ax, by - ay) / 1.3))
        for s in range(steps + 1):
            t = s / steps
            k.box((0.14, 0.14, 1.0), (ax + (bx - ax) * t, ay + (by - ay) * t, 0), rot=(0, 0, k.r.uniform(-6, 6)), paint=WOOD)
        for z in (0.45, 0.85): k.tube([(ax, ay, z), (bx, by, z + k.r.uniform(-0.05, 0.05))], 0.045, WOOD, n=4)
    for x, y, r in ((-6.4, -0.6, 0.95), (-6.0, 1.3, 0.8), (0.9, 4.6, 0.9)):
        k.ball(r, (x, y, 0), scale=(1.0, 1.0, 1.15), paint=HAY, jitter=0.08)
        k.cyl(r * 0.35, 0.0, r * 0.5, (x, y, r * 1.05), n=8, paint=HAY)
    # the cart, heaped with pumpkins
    c0 = k.mark()
    k.box((1.4, 2.2, 0.1), (0, 0, 0.55), paint=WOOD)
    for s in (-1, 1): k.box((0.08, 2.2, 0.4), (s * 0.68, 0, 0.62), paint=WOOD)
    k.box((1.4, 0.08, 0.4), (0, 1.07, 0.62), paint=WOOD)
    for s in (-1, 1): k.cyl(0.45, 0.45, 0.1, (s * 0.76, 0.3, 0.45), rot=(0, 90, 0), n=10, paint=WOOD_D)
    for s in (-0.35, 0.35): k.tube([(s, -1.1, 0.6), (s * 0.6, -2.2, 0.35)], 0.05, WOOD_D, n=4)
    for (x, y) in ((-0.3, -0.5), (0.3, -0.4), (0, 0.2), (-0.32, 0.6), (0.32, 0.7), (0, -0.05)):
        z = 0.85 if (x, y) != (0, -0.05) else 1.15
        k.ball(0.28, (x, y, z - 0.2), scale=(1.1, 1.1, 0.8), paint=PUMPKIN)
        k.cyl(0.03, 0.03, 0.12, (x, y, z + 0.02), n=4, paint=STEM)
    k.group(c0, (-1.2, -2.8, 0), (0, 0, -25))
    # the empty scarecrow post (its scarecrow walked off), a hat dropped at its foot
    k.box((0.16, 0.16, 2.3), (2.4, -0.2, 0), paint=WOOD)
    k.box((1.5, 0.12, 0.12), (2.4, -0.2, 1.7), paint=WOOD)
    k.tube([(2.33, -0.12, 1.2), (2.47, -0.28, 1.6), (2.33, -0.12, 1.75)], 0.03, ROPE, n=4)
    k.cyl(0.42, 0.42, 0.04, (2.9, -0.7, 0.0), n=12, paint=Paint('#6a4a2e', top='#8a6844', dark=0.5, blotch=0.3))
    k.cyl(0.22, 0.18, 0.18, (2.9, -0.7, 0.04), n=10, paint=Paint('#6a4a2e', top='#8a6844', dark=0.5, blotch=0.3))
    k.export(OUT)


def field(name, seed, crop):
    """A 4 m patch of Westfall's tired farmland (Steve, 2026-12-15: "more bare and less vibrant, like the crops in
    Westfall"): dusty tan soil in low ridges, the crop thin and patchy on it, everything muted so it sits under the fight."""
    k = Kit(name, seed=seed)
    S = 3.96
    k.box((S, S, 0.05), (0, 0, 0.07), paint=F_SOIL)  # (lifted clear of the ground: the hills bend it less than the terrain mesh)
    rows = 6
    # (No ridges: on the game's low sun they striped the ground; the rows show in the crop alone.)
    def sparse(paint, r0, h0, keep, n=7, cone=True):
        for i in range(rows):
            y = -S / 2 + S / rows * (i + 0.5)
            for j in range(n):
                if k.r.random() > keep: continue
                x = -S / 2 + S / n * (j + 0.5) + k.r.uniform(-0.15, 0.15)
                r, h = r0 * k.r.uniform(0.7, 1.2), h0 * k.r.uniform(0.6, 1.2)
                if cone: k.cyl(r, r * 0.25, h, (x, y + k.r.uniform(-0.05, 0.05), 0.11), rot=(k.r.uniform(-12, 12), k.r.uniform(-12, 12), 0), n=4, paint=paint)
                else: k.cyl(r, r * 0.6, h, (x, y, 0.11), n=5, paint=paint)
    if crop == 'wheat': sparse(F_STRAW, 0.13, 0.42, 0.55)       # (thin dry wheat, gaps in the rows)
    elif crop == 'furrow': sparse(F_STRAW, 0.08, 0.14, 0.15)    # (ploughed, a little stubble)
    elif crop == 'cabbage': sparse(F_SPROUT, 0.1, 0.14, 0.45, cone=False)  # (dull sprouts)
    elif crop == 'pumpkin':
        sparse(F_VINE, 0.12, 0.08, 0.5, cone=False)
        for x, y in ((-1.1, -0.95), (0.8, 0.35)):
            k.ball(0.2, (x + k.r.uniform(-0.1, 0.1), y, 0.18), scale=(1.15, 1.1, 0.75), paint=F_PUMPKIN, sub=1)
    k.export(OUT)


def fence_broken():
    """A 4 m run of weathered split-rail fence along a field's edge: three posts, one leaning, a rail snapped and
    hanging, another fallen in the dirt."""
    k = Kit('lm_fence_broken', seed=611)
    xs = (-1.9, 0.0, 1.9)
    for x, lean in zip(xs, (0, 9, -4)):
        k.box((0.16, 0.16, 1.15), (x, 0, 0), rot=(0, lean, k.r.uniform(-8, 8)), paint=WOOD, jitter=0.02)
    k.tube([(-1.9, 0, 0.85), (0.05, 0.02, 0.83)], 0.05, WOOD, n=5)                    # (top rail, left half)
    k.tube([(0.05, 0.0, 0.82), (1.1, 0.04, 0.55), (1.3, 0.05, 0.38)], 0.05, WOOD, n=5)  # (snapped, hanging)
    k.tube([(-1.9, 0, 0.45), (0.0, 0.0, 0.47), (1.9, 0.02, 0.44)], 0.05, WOOD, n=5)    # (low rail)
    k.tube([(0.6, -0.35, 0.05), (1.9, -0.55, 0.05)], 0.05, WOOD_D, n=5)                # (one fallen)
    k.export(OUT)


def hay_bale():
    """A round bale of hay on its side, twine round it."""
    k = Kit('lm_haybale', seed=612)
    k.cyl(0.6, 0.6, 1.0, (0, 0.5, 0.58), rot=(90, 0, 0), n=12, paint=BALE, jitter=0.03)
    for y in (-0.25, 0.25): k.cyl(0.615, 0.615, 0.05, (0, y + 0.025, 0.58), rot=(90, 0, 0), n=12, paint=TWINE)
    k.export(OUT)


def hay_stack():
    """Square bales stacked two high, a loose one tipped beside them."""
    k = Kit('lm_haystack', seed=613)
    for x, y, z, r in ((-0.5, 0, 0, 3), (0.5, 0.05, 0, -4), (0.0, 0.02, 0.5, 8)):
        k.box((0.95, 0.6, 0.5), (x, y, z), rot=(0, 0, r), paint=BALE, jitter=0.03)
    k.box((0.95, 0.6, 0.5), (0.3, -0.9, 0), rot=(0, 0, 60), paint=BALE, jitter=0.03)
    k.export(OUT)


def hay_roost():
    """The flight master's gryphon roost (Steve, 2026-12-17: "a gryphon, perched in hay"): a low, wide bed of loose hay
    heaped into a rim like a nest, tufts sticking up round it, a round bale at its back and straw strewn about."""
    k = Kit('lm_hay_roost', seed=614)
    k.ball(1.0, (0, 0, -0.06), scale=(1.55, 1.35, 0.3), paint=HAY, sub=3, jitter=0.07)  # (the bed, low in the middle)
    n = 22
    for i in range(n):  # (the rim: lumps of hay heaped round it)
        a = i / n * math.tau + k.r.random() * 0.15
        rx, ry = math.cos(a) * 1.45, math.sin(a) * 1.25
        k.ball(0.34 + k.r.random() * 0.12, (rx, ry, 0.04), scale=(1.3, 1.0, 0.62), rot=(0, 0, math.degrees(a) + 90), paint=HAY, sub=2, jitter=0.05)
    for i in range(30):  # (tufts sticking up out of the rim, leaning out)
        a = k.r.random() * math.tau; d = 1.2 + k.r.random() * 0.45
        x, y = math.cos(a) * d * 1.05, math.sin(a) * d * 0.92
        lean = 0.18 + k.r.random() * 0.25; h = 0.28 + k.r.random() * 0.22
        k.tube([(x, y, 0.12), (x + math.cos(a) * lean * 0.5, y + math.sin(a) * lean * 0.5, 0.12 + h * 0.6), (x + math.cos(a) * lean, y + math.sin(a) * lean, 0.12 + h)],
               [0.07, 0.045, 0.0], paint=WHEAT, n=5)
    for i in range(26):  # (straw strewn round it)
        a = k.r.random() * math.tau; d = 1.85 + k.r.random() * 0.8; t = k.r.random() * math.tau; l = 0.25 + k.r.random() * 0.2
        x, y = math.cos(a) * d, math.sin(a) * d
        k.tube([(x - math.cos(t) * l, y - math.sin(t) * l, 0.02), (x + math.cos(t) * l, y + math.sin(t) * l, 0.02)], 0.022, paint=WHEAT, n=4)
    k.cyl(0.55, 0.55, 0.9, (-0.6, -1.95, 0.53), rot=(90, 0, 70), n=12, paint=BALE, jitter=0.03)  # (a bale at its back)
    for t in (-0.22, 0.22): k.cyl(0.565, 0.565, 0.05, (-0.6 + t * 0.94, -1.95 - t * 0.34, 0.53), rot=(90, 0, 70), n=12, paint=TWINE)
    k.export(OUT)


BALE = Paint('#a08a54', top='#bca468', dark=0.55, blotch=0.4, var='#8e7c48', freq=1.6)
TWINE = Paint('#5a4630', dark=0.7, smooth=True)

F_SOIL = Paint('#ac9670', top='#b29c76', dark=1.0, blotch=0.25, freq=0.8)
F_RIDGE = Paint('#c8b28a', top='#d0ba90', dark=1.0, blotch=0.25)
F_STRAW = Paint('#8e7c52', top='#a69462', dark=0.45, blotch=0.3, var='#7e7448')
F_SPROUT = Paint('#5e6438', top='#6e7444', dark=0.45, blotch=0.3)
F_VINE = Paint('#585a34', top='#666840', dark=0.45, blotch=0.3)
F_PUMPKIN = Paint('#8a5a2e', top='#a06c38', dark=0.5, blotch=0.3, smooth=True)
which = ARGS[1:]
if not which or 'farmstead' in which: farmstead()
for nm, fn in (('fence', fence_broken), ('bale', hay_bale), ('stack', hay_stack), ('roost', hay_roost)):
    if not which or nm in which: fn()
for nm, sd, crop in (('lm_field_wheat', 501, 'wheat'), ('lm_field_furrow', 502, 'furrow'), ('lm_field_cabbage', 503, 'cabbage'), ('lm_field_pumpkin', 504, 'pumpkin')):
    if not which or crop in which: field(nm, sd, crop)
