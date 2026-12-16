# The Hinterlands' (the Greycrag Fells's) own landmarks (2026-12-16): the gryphons' aerie at the foot of the great crag (as
# Aerie Peak's: timber platforms and nests built into a grey crag, a green banner over them) and the forest trolls'
# thatched huts (as the Vilebranch and Witherbark villages). The highland keep, stone circle and troll terraces are
# lm_more4.py's.
#
#   python scripts/blender/lm_hinterlands.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
ROCK = Paint('#6a6a66', top='#9a9890', dark=0.45, blotch=0.4, var='#5a6052', freq=0.6)
ROCK_D = Paint('#4e4e4a', top='#76746c', dark=0.45, blotch=0.4, var='#4a5044', freq=0.6)
MOSS = Paint('#4a6a2e', top='#6a8a3a', dark=0.6, blotch=0.4, smooth=True)
WOOD = Paint('#6a4a2c', top='#8a6a44', dark=0.5, blotch=0.35, var='#5a3e26')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
TWIG = Paint('#7a5a34', top='#a8844e', dark=0.55, blotch=0.45, var='#5e4428', freq=2.2)
STRAW = Paint('#b8984e', top='#dcc072', dark=0.5, blotch=0.4, var='#a08040', freq=1.8)
EGG = Paint('#e8e0c8', top='#fff8e4', dark=0.3, blotch=0.25, smooth=True, var='#c8b890')
GREEN = Paint('#1e5a2e', top='#2e7a3e', dark=0.55, blotch=0.3)
GOLD = Paint('#c8a040', top='#f0d070', dark=0.4, blotch=0.2)
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
THATCH = Paint('#7a6a3a', top='#a08c50', dark=0.55, blotch=0.45, var='#5a5a2a', freq=2.0)
HIDE = Paint('#8a6a48', top='#b08e66', dark=0.5, blotch=0.4, var='#6a4e34')
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
PAINT_R = Paint('#8a2a1e', dark=0.6, blotch=0.3)
TSTONE = Paint('#6a7058', top='#8e9474', dark=0.45, blotch=0.4, var='#5a6a44', freq=0.6)

def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)

def nest(k, x, y, z, r=1.1, eggs=2):
    """A gryphon's nest: a thick ring of twigs, straw in its hollow, an egg or two."""
    for i in range(14):
        a = i / 14 * math.tau
        a2 = a + 0.9
        k.tube([(x + math.cos(a) * r, y + math.sin(a) * r, z + 0.15), (x + math.cos(a2) * r * 1.05, y + math.sin(a2) * r * 1.05, z + 0.32)], [0.16, 0.12], TWIG, n=5)
    k.ball(r * 0.85, (x, y, z + 0.05), scale=(1, 1, 0.22), paint=STRAW, sub=2)
    for e in range(eggs):
        a = e * 2.3 + 0.4
        k.ball(0.22, (x + math.cos(a) * 0.3, y + math.sin(a) * 0.3, z + 0.3), scale=(0.85, 0.85, 1.15), paint=EGG, sub=2)

def platform(k, x, y, z, w, d, posts=True):
    """A timber deck on stout posts, planks across, a rail along its open sides."""
    k.box((w, d, 0.25), (x, y, z), paint=WOOD)
    for i in range(int(w / 0.6)):
        k.box((0.05, d + 0.02, 0.27), (x - w / 2 + 0.3 + i * 0.6, y, z), paint=WOOD_D)
    if posts:
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.cyl(0.16, 0.16, z, (x + sx * (w / 2 - 0.25), y + sy * (d / 2 - 0.25), 0), n=6, paint=WOOD_D)
    for sx in (-1, 1):
        k.cyl(0.08, 0.08, 1.0, (x + sx * (w / 2 - 0.1), y - d / 2 + 0.1, z + 0.25), n=5, paint=WOOD_D)
    k.box((w, 0.1, 0.1), (x, y - d / 2 + 0.1, z + 1.15), paint=WOOD_D)

def aerie():
    """The gryphons' aerie at the foot of the great crag: a tall grey crag behind (its back at +Y), a stone stair up its
    flank, two timber decks built out from its face, a nest on each and two more in its ledges, a green and gold
    banner on a tall pole, a feed trough and hay below."""
    k = Kit('lm_aerie', seed=611)
    # The crag: boulders heaped into a spire, broadest at its foot, leaning back.
    for x, y, z, r, s in ((0, 3.2, 0, 3.6, (1.5, 1.2, 1.3)), (-3.4, 2.6, 0, 2.6, (1.2, 1.1, 1.1)), (3.6, 2.4, 0, 2.6, (1.1, 1.2, 1.2)),
                          (0.4, 3.6, 3.8, 2.8, (1.2, 1.0, 1.4)), (-1.6, 3.4, 6.8, 2.2, (1.1, 1.0, 1.4)), (1.4, 3.8, 7.4, 2.0, (1.0, 1.0, 1.4)),
                          (0.0, 4.0, 10.0, 1.7, (1.0, 0.9, 1.5)), (0.4, 4.2, 12.4, 1.1, (0.9, 0.9, 1.6))):
        k.rock(r, (x, y + 2.4, z), scale=s, paint=ROCK if z < 6 else ROCK_D, rough=0.3, sink=0.2 if z == 0 else 0.0, sub=1)
    for x, y in ((-2.6, 1.0), (2.8, 1.2), (-1.0, 1.6)):
        k.ball(0.9, (x, y, 0.1), scale=(1.4, 1.0, 0.3), paint=MOSS)
    # The stair up its west flank: rough steps of stone.
    for j in range(10):
        k.box((1.3, 0.8, 0.35), (-4.4 + j * 0.12, 0.6 + j * 0.3, 0.35 * j), paint=ROCK, jitter=0.04)
    # The decks out from its face, a nest on each; two more nests in the crag's ledges.
    platform(k, 0.6, -0.2, 3.4, 4.4, 2.8)
    platform(k, -1.2, 1.4, 7.0, 3.4, 2.4)
    nest(k, 1.3, -0.1, 3.65, 1.0, 2)
    nest(k, -1.5, 1.4, 7.25, 0.9, 1)
    nest(k, 2.6, 4.0, 10.2, 0.8, 2)
    nest(k, 0.4, 6.2, 13.6, 0.7, 1)
    # A ladder from the lower deck to the upper.
    for sx in (-0.3, 0.3): k.box((0.08, 0.08, 3.6), (-0.6 + sx, 0.4, 3.6), rot=(-8, 0, 0), paint=WOOD_D)
    for j in range(7): k.box((0.7, 0.07, 0.07), (-0.6, 0.4 + j * 0.07, 3.9 + j * 0.48), paint=WOOD)
    # The banner: a tall pole on the lower deck, green with a gold band and a gold gryphon's wing.
    k.cyl(0.1, 0.08, 7.5, (2.4, -0.3, 3.4), n=6, paint=WOOD_D)
    k.cyl(0.18, 0.0, 0.4, (2.4, -0.3, 10.9), n=6, paint=GOLD)
    k.box((1.6, 0.06, 0.08), (3.1, -0.3, 10.6), paint=WOOD_D)
    k.plane((1.5, 2.6), (3.1, -0.36, 9.3), rot=(90, 0, 0), paint=GREEN, sub=2, jitter=0.05)
    k.box((1.5, 0.04, 0.18), (3.1, -0.4, 8.6), paint=GOLD)
    k.tube([(2.7, -0.42, 9.2), (3.1, -0.42, 9.8), (3.5, -0.42, 10.0)], [0.12, 0.1, 0.02], GOLD, n=5, flat=(1, 0.25))
    # Below: a feed trough, a heap of hay, an iron-bound chest of feed.
    k.box((2.2, 0.8, 0.6), (-2.2, -1.6, 0), paint=WOOD)
    k.box((2.0, 0.6, 0.1), (-2.2, -1.6, 0.55), paint=STRAW)
    k.ball(1.0, (3.4, -1.8, 0), scale=(1.2, 1.0, 0.7), paint=STRAW, sub=2)
    k.box((0.9, 0.6, 0.6), (-4.2, -0.6, 0), paint=WOOD)
    k.box((0.92, 0.1, 0.62), (-4.2, -0.6, 0), paint=IRON)
    k.export(OUT)

def troll_hut():
    """A forest troll's hut: a low ring wall of green-grey stones, a hide-and-timber wall over it, a tall shaggy cone of
    thatch, crossed poles at its peak, a doorway (toward -Y) framed by two curved tusks, a painted skull over it."""
    k = Kit('lm_troll_hut', seed=612)
    k.cyl(2.5, 2.5, 0.5, (0, 0, 0), n=12, paint=TSTONE, jitter=0.05)
    k.cyl(2.35, 2.25, 1.6, (0, 0, 0.5), n=12, paint=HIDE)
    for i in range(10):
        a = i / 10 * math.tau
        k.cyl(0.1, 0.1, 1.7, at(a, 2.32, 0.4), n=5, paint=WOOD_D)
    k.cyl(2.9, 0.15, 3.0, (0, 0, 2.0), n=14, paint=THATCH, jitter=0.08)
    k.cyl(2.95, 2.6, 0.3, (0, 0, 1.95), n=14, paint=THATCH, jitter=0.1)
    for a in (0.4, 1.2, 2.3):
        k.tube([at(a, 0.2, 4.6), at(a, -0.3, 5.6)], [0.08, 0.05], WOOD_D, n=5)
        k.tube([at(a + math.pi, 0.2, 4.6), at(a + math.pi, -0.3, 5.6)], [0.08, 0.05], WOOD_D, n=5)
    k.box((1.1, 0.2, 1.6), (0, -2.35, 0.5), paint=Paint('#141010', dark=1.0))
    for s in (-1, 1):
        k.tube([(s * 0.8, -2.5, 0.2), (s * 0.95, -2.8, 1.2), (s * 0.7, -2.9, 2.0), (s * 0.35, -2.75, 2.4)], [0.16, 0.14, 0.1, 0.02], BONE, n=6)
    k.ball(0.28, (0, -2.55, 2.35), scale=(1, 0.9, 1.05), paint=BONE, sub=2)
    k.box((0.36, 0.05, 0.06), (0, -2.8, 2.4), paint=PAINT_R)
    for s in (-1, 1): k.ball(0.06, (s * 0.1, -2.8, 2.36), paint=Paint('#141010', dark=1.0))
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('aerie', aerie), ('hut', troll_hut)):
    if not which or name in which: fn()
