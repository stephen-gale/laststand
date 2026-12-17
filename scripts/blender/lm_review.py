# Two landmarks from the landmark fit review (2026-12-17, Steve: "a review of other landmarks that need repositioning or
# swapping"), in the places of two that had lost their people:
#
#   lm_orc_warcamp  the Weeping Fen's orc war camp (the Wetlands' Dragonmaw, in our own design), in the Wasp Hive's place:
#                   a crescent of sharpened stakes behind, two hide tents, a war banner, a fire ring, and a red dragon's
#                   eggs in a straw nest under a great chained post. Front (its camp) toward -Y.
#   lm_snow_den     Dun Khaldar's furbolg den (Winterspring's Winterfall, in our own design), in the Longhouse's place:
#                   a great hollow pine stump capped and drifted with snow, a hide over its mouth, a frost-painted totem,
#                   a snowy lean-to and a fire ring. Front toward -Y.
#
#   python scripts/blender/lm_review.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

WOOD = Paint('#5a4430', top='#806448', dark=0.5, blotch=0.35, var='#43503e')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
STAKE = Paint('#6a5034', top='#a08458', dark=0.5, blotch=0.35, var='#4e3e2a', freq=1.6)
HIDE = Paint('#8a5a36', top='#b07c4c', dark=0.5, blotch=0.4, var='#6e4428', freq=1.8)
HIDE_D = Paint('#5e3a24', top='#80563a', dark=0.5, blotch=0.4, var='#4a2e1e', freq=1.8)
BANNER = Paint('#7a1a14', top='#a82a1e', dark=0.6, blotch=0.3, var='#5a1410')
BLACK = Paint('#1a1818', top='#302c2a', dark=0.7, blotch=0.2)
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
STONE = Paint('#5e5a54', top='#86817a', dark=0.45, blotch=0.4, var='#4e5048', freq=0.8)
STRAW = Paint('#a88a40', top='#d4b45e', dark=0.5, blotch=0.3, var='#8a6e34', freq=2.4)
EGG = Paint('#8a2418', top='#d0502c', dark=0.55, blotch=0.45, var='#5a1810', freq=1.6, smooth=True)
EMBER = Paint('#ff7a1a', top='#ffd060', dark=1.0, blotch=0.1, glow=('#ff6a10', 2.4))
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)
PINE = Paint('#4a3a30', top='#6e5a48', dark=0.5, blotch=0.4, var='#3a3430', smooth=True)
SPLINTER = Paint('#5a4a40', top='#b0a088', dark=0.6, blotch=0.3)
SNOW = Paint('#e8eef4', top='#ffffff', dark=0.85, blotch=0.15, var='#d0dcea', smooth=True)
FUR = Paint('#d8d0c0', top='#f0ece4', dark=0.55, blotch=0.35, var='#b0a898')
FROST = Paint('#6ab0e0', dark=0.8, blotch=0.2)
NEEDLE = Paint('#2e4a3a', top='#4a6a54', dark=0.5, blotch=0.35)


def fire_ring(k, x, y, n=7, r=0.7):
    for i in range(n):
        a = i / n * math.tau
        k.rock(0.22, (x + math.cos(a) * r, y + math.sin(a) * r, 0), paint=STONE, sub=1)
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        k.tube([(x + math.cos(a) * 0.45, y + math.sin(a) * 0.45, 0.08), (x - math.cos(a) * 0.1, y - math.sin(a) * 0.1, 0.35)], 0.07, WOOD_D, n=5)
    k.ball(0.32, (x, y, 0.12), scale=(1, 1, 0.5), paint=EMBER)


def tent(k, x, y, r, h, paint, rz=0):
    """A hide tent: a six-sided cone of hides on poles, the poles' ends crossed above its peak, a dark doorway."""
    k.cyl(r, 0.12, h, (x, y, 0), n=6, paint=paint, jitter=0.05, rings=2)
    for i in range(3):
        a = i / 3 * math.tau + rz
        k.tube([(x + math.cos(a) * 0.1, y + math.sin(a) * 0.1, h - 0.2), (x - math.cos(a) * 0.35, y - math.sin(a) * 0.35, h + 0.7)], 0.06, WOOD_D, n=4)
    a = rz - math.pi / 2  # (the door toward the front)
    k.box((0.8, 0.3, 1.2), (x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78, 0), rot=(0, 0, math.degrees(a) + 90), paint=DARK, taper=0.4)


def orc_warcamp():
    k = Kit('lm_orc_warcamp', seed=1712)
    # ---- the stakes: a crescent behind, sharpened logs leaning out, lashed in threes ----
    for i in range(15):
        a = math.radians(200 + i * 140 / 14)  # (round the back, from left to right)
        R = 7.2 + k.r.uniform(-0.2, 0.2)
        x, y = math.cos(a) * R, math.sin(a) * R + 0.4
        if i in (4, 10): continue  # (gaps)
        h = k.r.uniform(2.4, 3.2)
        lean = 0.35
        top = (x * (1 + lean / R * 1.0), y + (y - 0.4) / R * lean, h)
        k.tube([(x, y, -0.2), (x + (top[0] - x) * 0.85, y + (top[1] - y) * 0.85, h * 0.85), top], [0.2, 0.18, 0.02], STAKE, n=6)
        if i % 3 == 1: k.cyl(0.24, 0.24, 0.18, (x * 1.01, y, 1.0), n=6, paint=ROPE)
    # ---- two hide tents either side, a smaller one behind ----
    tent(k, -3.6, 1.6, 1.8, 3.2, HIDE, rz=-0.3)
    tent(k, 3.8, 1.2, 1.6, 2.9, HIDE_D, rz=0.35)
    tent(k, 0.6, 4.4, 1.3, 2.4, HIDE, rz=0.0)
    # ---- the war banner: a tall pole, a crossbar, a red cloth with a black claw on it, skulls lashed below ----
    bx, by = -1.4, 2.2
    k.cyl(0.13, 0.1, 6.2, (bx, by, 0), n=6, paint=WOOD_D)
    k.tube([(bx - 1.0, by, 5.7), (bx + 1.0, by, 5.7)], 0.07, WOOD_D, n=4)
    k.plane((1.8, 2.6), (bx, by - 0.12, 4.35), rot=(90, 0, 0), paint=BANNER, sub=2, jitter=0.04)
    for t in (-1, 0, 1):  # (the claw: three black hooked talons)
        k.tube([(bx + t * 0.35, by - 0.15, 4.9), (bx + t * 0.4, by - 0.16, 4.3), (bx + t * 0.25, by - 0.17, 3.85)], [0.11, 0.08, 0.02], BLACK, n=4)
    for s in (-1, 1): k.tube([(bx + s * 1.0, by, 5.7), (bx + s * 0.9, by - 0.1, 5.0)], 0.02, ROPE, n=3)
    for z in (1.6, 2.1): k.ball(0.2, (bx, by - 0.18, z), scale=(0.85, 1, 1), paint=BONE)
    # ---- the dragon's eggs: a straw nest under a great post, its heavy chain slack across the eggs ----
    ex, ey = 2.2, -1.4
    k.cyl(1.25, 1.4, 0.35, (ex, ey, 0), n=12, paint=STRAW, jitter=0.08)
    for i in range(14):
        a = i / 14 * math.tau
        k.tube([(ex + math.cos(a) * 1.2, ey + math.sin(a) * 1.2, 0.3), (ex + math.cos(a + 0.5) * 1.35, ey + math.sin(a + 0.5) * 1.35, 0.42)], 0.05, STRAW, n=3)
    for (dx, dy, s) in ((-0.35, 0.1, 1.0), (0.4, 0.25, 0.9), (0.05, -0.4, 0.95), (0.55, -0.35, 0.8)):
        k.ball(0.46 * s, (ex + dx, ey + dy, 0.62 * s + 0.15), scale=(0.8, 0.8, 1.35), paint=EGG, sub=2)
    k.cyl(0.32, 0.26, 2.6, (ex + 1.4, ey + 0.9, 0), n=7, paint=WOOD_D, jitter=0.03)
    k.cyl(0.36, 0.36, 0.3, (ex + 1.4, ey + 0.9, 2.0), n=8, paint=IRON)
    pts = [(ex + 1.4, ey + 0.9, 2.1), (ex + 0.8, ey + 0.4, 1.0), (ex + 0.1, ey + 0.0, 0.95), (ex - 0.6, ey - 0.3, 0.5), (ex - 1.3, ey - 0.6, 0.05)]
    for j in range(len(pts) - 1):  # (the chain: a link at a time, turned alternately)
        for t in (0.0, 0.33, 0.66):
            p = [pts[j][c] + (pts[j + 1][c] - pts[j][c]) * t for c in range(3)]
            k.ball(0.12, p, scale=(1.6, 0.5, 1.0) if int(t * 3) % 2 == 0 else (1.6, 1.0, 0.5), paint=IRON)
    # ---- the fire ring in front, a weapon rack and a drum beside ----
    fire_ring(k, -0.4, -1.6)
    k.box((2.2, 0.16, 0.16), (-4.2, -1.6, 1.1), paint=WOOD_D)
    for s in (-1, 1): k.box((0.16, 0.5, 1.3), (-4.2 + s * 1.0, -1.6, 0), paint=WOOD_D)
    for i, dx in enumerate((-0.6, 0.0, 0.6)):
        k.box((0.08, 0.08, 1.4), (-4.2 + dx, -1.5, 0.1), rot=(8, 0, 0), paint=WOOD)
        k.box((0.5, 0.1, 0.4) if i != 1 else (0.12, 0.1, 0.6), (-4.2 + dx, -1.4, 1.35), rot=(8, 0, 0), paint=IRON)
    k.cyl(0.55, 0.5, 0.8, (4.6, -1.8, 0), n=10, paint=HIDE_D)
    k.disc(0.5, (4.6, -1.8, 0.81), n=10, paint=Paint('#c8a878', top='#e0c898', dark=0.6))
    k.export(OUT)


def snow_den():
    k = Kit('lm_snow_den', seed=1713)
    # ---- the stump: a great hollow pine, its splintered crown capped with snow, roots sprawled under drifts ----
    k.cyl(2.6, 2.3, 4.2, (0, 0.8, 0), n=11, paint=PINE, jitter=0.1, rings=3)
    for i in range(7):
        a = i / 7 * math.tau + 0.3
        k.tube([(math.cos(a) * 2.2, 0.8 + math.sin(a) * 2.2, 1.0), (math.cos(a) * 3.1, 0.8 + math.sin(a) * 3.1, 0.35), (math.cos(a) * 3.9, 0.8 + math.sin(a) * 3.9, 0.1)], [0.55, 0.42, 0.28], PINE, n=6, flat=(1.0, 0.7))
    for i in range(8):
        a = i / 8 * math.tau
        h = 0.6 + (i * 37 % 5) * 0.3
        k.box((0.7, 0.35, h), (math.cos(a) * 2.1, 0.8 + math.sin(a) * 2.1, 4.1), rot=(0, 0, math.degrees(a) + 90), paint=SPLINTER, taper=0.4)
        k.ball(0.42, (math.cos(a) * 2.1, 0.8 + math.sin(a) * 2.1, 4.15 + h * 0.35), scale=(1.1, 0.8, 0.45), paint=SNOW)
    k.cyl(2.25, 2.2, 0.35, (0, 0.8, 3.95), n=11, paint=SNOW, jitter=0.05)  # (snow lying in the hollow crown)
    for i in range(6):  # (drifts banked against the trunk, none across the mouth)
        a = math.radians(-20 + i * 44)
        k.ball(1.0, (math.cos(a) * 2.7, 0.8 + math.sin(a) * 2.7, 0.0), scale=(1.4, 1.0, 0.55), paint=SNOW, sub=2)
    # ---- the mouth: dark, a white pelt hung over half of it ----
    k.box((1.6, 0.8, 2.1), (0, -1.65, 0), paint=DARK, taper=0.6)
    k.plane((1.3, 1.7), (0.38, -2.08, 1.05), rot=(85, 0, 10), paint=FUR, sub=2, jitter=0.05)
    # ---- the totem: a pole painted with frost-blue rings, a bear's skull on top, feathers ----
    tx, ty = 2.8, -1.9
    k.cyl(0.19, 0.15, 3.2, (tx, ty, 0), n=6, paint=WOOD_D)
    for z in (0.9, 1.6, 2.3): k.cyl(0.21, 0.21, 0.18, (tx, ty, z), n=6, paint=FROST if z != 1.6 else FUR)
    k.ball(0.42, (tx, ty - 0.05, 3.3), scale=(0.85, 1.25, 0.75), paint=BONE)
    for s in (-1, 1): k.ball(0.11, (tx + s * 0.17, ty - 0.42, 3.38), paint=DARK)
    for s in (-1, 1): k.tube([(tx + s * 0.2, ty, 2.9), (tx + s * 0.5, ty - 0.1, 2.4)], [0.05, 0.02], Paint('#3a6aa0', top='#7ab0e0', dark=0.6), n=3)
    k.ball(0.6, (tx, ty, 0.0), scale=(1.2, 1.2, 0.4), paint=SNOW)
    # ---- the lean-to: poles and pine boughs against a log, snow along its ridge ----
    lx, ly = -3.8, -0.2
    k.tube([(lx - 1.2, ly + 0.9, 0.0), (lx + 1.2, ly + 0.9, 0.0)], 0.28, WOOD_D, n=6)
    for dx in (-1.0, 0.0, 1.0): k.tube([(lx + dx, ly - 0.9, 0.0), (lx + dx, ly + 0.9, 1.9)], 0.07, WOOD_D, n=4)
    k.box((2.6, 2.3, 0.14), (lx, ly - 0.05, 0.9), rot=(-48, 0, 0), paint=NEEDLE, jitter=0.06)
    k.box((2.7, 0.7, 0.22), (lx, ly + 0.55, 1.6), rot=(-48, 0, 0), paint=SNOW, jitter=0.04)
    fire_ring(k, -1.4, -2.6, n=6, r=0.6)
    k.export(OUT)


BUILD = {'lm_orc_warcamp': orc_warcamp, 'lm_snow_den': snow_den}
for name in (ARGS[1:] or BUILD):
    BUILD[name]()
