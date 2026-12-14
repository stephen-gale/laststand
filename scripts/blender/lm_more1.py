# More landmarks, so every zone has three or more: the peaks' ember altar, the cove's naga shrine and pirate lookout, the
# haunted woods' witch's hut, Moonwood's furbolg den and spider nest, and the plains' great beast bones and wolf den.
#
#   python scripts/blender/lm_more1.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
BASALT = Paint('#2b2b30', top='#55555e', dark=0.45, blotch=0.4, up=0.35, var='#3a302c', freq=0.8)
LAVA = Paint('#ff7a1a', top='#ffd060', dark=1.0, blotch=0.1, glow=('#ff6a10', 3.0))
RUNE = Paint('#ff9a30', dark=1.0, glow=('#ff8a20', 2.2))
CORAL = Paint('#c86a5a', top='#f0a080', dark=0.5, blotch=0.4, var='#a05a8a', smooth=True)
SEASTONE = Paint('#4a6a6e', top='#7a9a98', dark=0.45, blotch=0.4, var='#3a5a4a', freq=0.7)
SEAGLOW = Paint('#40e0d0', dark=1.0, glow=('#30d0ff', 1.6))
WOOD = Paint('#5a4430', top='#806448', dark=0.5, blotch=0.35, var='#43503e')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
RED = Paint('#8a2a20', top='#b0402e', dark=0.6, blotch=0.3)
BLACK = Paint('#1a1818', top='#302c2a', dark=0.7, blotch=0.2)
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
WITCHWOOD = Paint('#3a2e2a', top='#5a4a40', dark=0.5, blotch=0.4, var='#3a3a2a')
THATCH = Paint('#5a5030', top='#7a6e44', dark=0.5, blotch=0.45, var='#4a4a2a', freq=1.4)
GREEN = Paint('#7aff4a', dark=1.0, glow=('#6aff30', 1.2))
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)
BARK = Paint('#3a2a30', top='#5a4248', dark=0.5, blotch=0.4, var='#2a2a3a', smooth=True)
LEAF = Paint('#2e1a48', top='#4a2e6a', dark=0.5, blotch=0.35, var='#1e3a4a')
WEB = Paint('#d8d8e0', top='#f0f0f8', dark=0.8, blotch=0.15, smooth=True)
EARTH = Paint('#3a3028', top='#584a3a', dark=0.5, blotch=0.4)
FUR = Paint('#6a4a30', top='#8a6844', dark=0.55, blotch=0.4)
ROCK = Paint('#6a6458', top='#8e877a', dark=0.45, blotch=0.4, var='#5a6450', freq=0.7)
GRASSY = Paint('#4a6a2e', top='#6a8a3a', dark=0.55, blotch=0.4)
TEAL = Paint('#2a6a6a', dark=0.7, blotch=0.2)

def ember_altar():
    """The cinder golems' altar: a ring of basalt teeth round a cracked dais, a rune-cut stone on it glowing like a forge,
    lava welling in the cracks."""
    k = Kit('lm_ember_altar', seed=101)
    k.cyl(3.4, 3.1, 0.4, (0, 0, 0), n=10, paint=BASALT, jitter=0.06)
    k.cyl(2.2, 2.0, 0.35, (0, 0, 0.4), n=8, paint=BASALT)
    for i in range(6):
        a = i / 6 * math.tau
        k.box((1.8, 0.14, 0.06), (math.cos(a) * 1.5, math.sin(a) * 1.5, 0.76), rot=(0, 0, math.degrees(a)), paint=LAVA)
    k.box((1.1, 0.8, 1.9), (0, 0.2, 0.75), paint=BASALT, taper=0.8)
    for z in (1.2, 1.7, 2.2): k.box((0.7, 0.1, 0.12), (0, -0.21, z), paint=RUNE)
    k.ball(0.35, (0, 0.2, 2.85), paint=LAVA)
    for i in range(9):  # (the teeth)
        a = i / 9 * math.tau + 0.2
        if abs(math.sin(a / 2 - math.pi / 2)) < 0.15: continue
        k.cyl(0.55, 0.0, 2.4 + (i % 3) * 0.7, (math.cos(a) * 4.2, math.sin(a) * 4.2, -0.1), rot=(math.sin(a) * 12, -math.cos(a) * 12, i * 40), n=5, paint=BASALT, jitter=0.05)
    k.export(OUT)

def naga_shrine():
    """A naga shrine come up out of the sea: a coiled serpent of sea-green stone rearing over a basin of glowing water,
    coral grown over its plinth, broken columns round it."""
    k = Kit('lm_naga_shrine', seed=102)
    k.cyl(2.8, 2.6, 0.5, (0, 0, 0), n=12, paint=SEASTONE)
    k.cyl(1.6, 1.5, 0.3, (0, -0.6, 0.5), n=12, paint=SEASTONE)
    k.disc(1.4, (0, -0.6, 0.81), n=12, paint=SEAGLOW)
    coil = [Vector((math.cos(t) * (1.4 - t * 0.04), 1.4 + math.sin(t) * (1.1 - t * 0.04), 0.6 + t * 0.32)) for t in [i * 0.55 for i in range(16)]]
    coil += [coil[-1] + Vector((0, -0.6, 0.8)), coil[-1] + Vector((0, -1.3, 1.1))]
    k.tube(coil, [0.55 - i * 0.02 for i in range(len(coil))], SEASTONE, n=8)
    head = coil[-1]
    k.ball(0.6, head + Vector((0, -0.3, 0)), scale=(0.9, 1.4, 0.7), paint=SEASTONE)
    for s in (-1, 1):
        k.tube([head + Vector((s * 0.3, 0.2, 0.1)), head + Vector((s * 1.4, 0.6, 0.4)), head + Vector((s * 1.6, 1.0, -0.4))], [0.15, 0.08, 0.02], SEASTONE, n=5, flat=(1.0, 0.3))  # (the hood's fins)
        k.ball(0.11, head + Vector((s * 0.3, -0.75, 0.15)), paint=SEAGLOW)
    for i in range(7):
        a = k.r.random() * math.tau; d = 2.0 + k.r.random() * 0.8
        k.tube([(math.cos(a) * d, math.sin(a) * d, 0.3), (math.cos(a) * d * 1.05, math.sin(a) * d * 1.05, 0.9 + k.r.random() * 0.6)], [0.2, 0.05], CORAL, n=5)
    for a, h in ((2.3, 3.0), (4.0, 1.4), (5.6, 2.2)):
        k.cyl(0.35, 0.33, h, (math.cos(a) * 4.0, math.sin(a) * 4.0, 0), n=8, paint=SEASTONE)
        k.ball(0.3, (math.cos(a) * 4.0, math.sin(a) * 4.0 - 0.2, h * 0.6), scale=(1, 0.6, 1.3), paint=CORAL)
    k.export(OUT)

def lookout():
    """A pirates' lookout: a crow's nest on four stilts over the sand, a ladder up it, the black flag on top, a cannon and
    powder kegs at its foot."""
    k = Kit('lm_lookout', seed=103)
    for x in (-1, 1):
        for y in (-1, 1): k.tube([(x * 1.4, y * 1.4, 0), (x * 0.9, y * 0.9, 5.0)], 0.16, WOOD, n=6)
    for z in (1.8, 3.4):
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            f = 1.4 - z / 5 * 0.5
            k.tube([(a[0] * f, a[1] * f, z), (b[0] * f, b[1] * f, z + 0.5)], 0.07, WOOD_D, n=4)
    k.box((2.6, 2.6, 0.2), (0, 0, 5.0), paint=WOOD)
    for s in (-1, 1):
        k.box((2.6, 0.12, 0.9), (0, s * 1.25, 5.2), paint=WOOD_D)
        k.box((0.12, 2.6, 0.9), (s * 1.25, 0, 5.2), paint=WOOD_D)
    k.cyl(0.08, 0.06, 3.0, (0.8, 0.8, 5.2), n=5, paint=WOOD_D)
    k.plane((1.2, 0.8), (0.8 - 0.62, 0.8, 7.7), rot=(90, 0, 0), paint=BLACK, sub=2, jitter=0.05)
    k.ball(0.15, (0.2, 0.76, 7.75), scale=(1, 0.3, 1), paint=BONE)
    for i in range(8):  # (the ladder)
        k.box((0.7, 0.07, 0.07), (0, -1.6 + i * 0.06, 0.4 + i * 0.6), paint=WOOD_D)
    for s in (-1, 1): k.tube([(s * 0.35, -1.65, 0), (s * 0.35, -1.15, 5.0)], 0.05, WOOD_D, n=4)
    k.cyl(0.28, 0.22, 1.6, (2.4, -1.6, 0.45), rot=(0, 80, 30), n=8, paint=IRON)
    for x in (-0.25, 0.25): k.cyl(0.35, 0.35, 0.12, (2.0 + x, -1.4 + x * 0.6, 0.35), rot=(90, 0, 30), n=8, paint=WOOD_D)
    for x, y in ((-2.2, -1.0), (-2.5, -0.3)): k.cyl(0.32, 0.34, 0.7, (x, y, 0), n=8, paint=WOOD)
    k.export(OUT)

def witch_hut():
    """A hedge witch's hut: crooked, on stilts over a bog, a sagging thatch roof with a bent chimney, a green-lit window,
    a cauldron bubbling at the foot of its steps, charms of bone on strings."""
    k = Kit('lm_witch_hut', seed=104)
    for x in (-1.3, 1.3):
        for y in (-1.1, 1.1): k.tube([(x * 1.1, y * 1.1, 0), (x, y, 1.3)], 0.13, WITCHWOOD, n=5)
    m = k.mark()
    k.box((3.0, 2.6, 2.2), (0, 0, 1.3), paint=WITCHWOOD, jitter=0.06)
    k.box((1.0, 0.1, 1.5), (0.6, -1.33, 1.3), paint=DARK)  # (the door)
    k.box((0.6, 0.1, 0.5), (-0.8, -1.33, 2.4), paint=GREEN)  # (the window)
    for s in (-1, 1): k.box((3.6, 1.9, 0.18), (0, s * 0.75, 3.75), rot=(s * 42, 0, 0), paint=THATCH, jitter=0.1)
    k.tube([(-0.9, 0.7, 3.4), (-1.0, 0.8, 4.6), (-0.7, 0.9, 5.2), (-0.3, 0.8, 5.4)], [0.25, 0.22, 0.2, 0.2], Paint('#4a4040', top='#6a5a54', dark=0.5, blotch=0.4), n=6)
    k.group(m, (0, 0, 0), (0, 5, -6))
    for i in range(5): k.box((1.0, 0.35, 0.1), (0.6, -1.6 - i * 0.35, 1.2 - i * 0.26), paint=WITCHWOOD)
    k.cyl(0.6, 0.65, 0.75, (-1.2, -2.4, 0), n=10, paint=IRON); k.disc(0.55, (-1.2, -2.4, 0.76), n=10, paint=GREEN)
    for i in range(3): k.tube([(-1.6 + i * 0.4, -2.4, 0), (-1.4 + i * 0.2, -2.4, 0.15)], 0.08, WOOD_D, n=4)
    for x in (-1.0, 0.0):
        k.tube([(x, -1.5, 3.2), (x, -1.55, 2.5)], 0.015, ROPE, n=3); k.ball(0.12, (x, -1.55, 2.4), paint=BONE)
    k.export(OUT)

def furbolg_den():
    """A furbolg den: a great hollow stump, its mouth hung with a hide, a totem of carved wood and antlers by it, a ring of
    stones round the fire and leaf-thatch lean-tos."""
    k = Kit('lm_furbolg_den', seed=105)
    k.cyl(2.5, 2.2, 4.0, (0, 0.8, 0), n=11, paint=BARK, jitter=0.1, rings=3)
    for i in range(7):  # (its roots, sprawled over the ground)
        a = i / 7 * math.tau + 0.3
        k.tube([(math.cos(a) * 2.1, 0.8 + math.sin(a) * 2.1, 1.0), (math.cos(a) * 3.0, 0.8 + math.sin(a) * 3.0, 0.35), (math.cos(a) * 3.8, 0.8 + math.sin(a) * 3.8, 0.1)], [0.55, 0.42, 0.28], BARK, n=6, flat=(1.0, 0.7))
    for i in range(8):  # (the broken crown: splintered staves of wood, pale where they broke)
        a = i / 8 * math.tau
        k.box((0.7, 0.35, 0.6 + (i * 37 % 5) * 0.3), (math.cos(a) * 2.0, 0.8 + math.sin(a) * 2.0, 3.9), rot=(0, 0, math.degrees(a) + 90), paint=Paint('#5a4248', top='#a08a70', dark=0.6, blotch=0.3), taper=0.4)
    k.box((1.5, 0.7, 2.0), (0, -1.6, 0), paint=DARK, taper=0.6)
    k.plane((1.3, 1.6), (0.35, -2.0, 1.0), rot=(85, 0, 10), paint=FUR, sub=2, jitter=0.05)
    k.cyl(0.18, 0.15, 3.0, (2.6, -1.8, 0), n=6, paint=WOOD_D)
    k.ball(0.35, (2.6, -1.85, 3.1), scale=(0.8, 1.1, 0.8), paint=BONE)
    for s in (-1, 1): k.tube([(2.6 + s * 0.2, -1.8, 3.3), (2.6 + s * 0.7, -1.7, 3.8), (2.6 + s * 0.9, -1.8, 4.4)], [0.07, 0.05, 0.02], BONE, n=4)
    for z, p in ((1.0, TEAL), (1.9, RED)): k.cyl(0.2, 0.2, 0.2, (2.6, -1.8, z), n=6, paint=p)
    for s in (-1, 1): k.box((2.0, 1.4, 0.12), (s * 3.6, -0.6, 0.9), rot=(0, s * 50, s * 15), paint=LEAF, jitter=0.06)
    k.export(OUT)

def web_nest():
    """A spiders' nest: three dead trees bound together with sheets and strands of web, cocoons hanging, egg sacs at the
    foot, bones strewn."""
    k = Kit('lm_web_nest', seed=106)
    trees = [(-2.2, 0.6, 5.2), (2.0, 1.2, 4.6), (0.2, 2.6, 5.8)]
    for x, y, h in trees:
        k.tube([(x, y, 0), (x * 0.95, y * 0.95, h * 0.5), (x * 0.85, y * 0.9, h)], [0.35, 0.25, 0.08], BARK, n=6)
        for b in range(3):
            a = b * 2.1 + x; z = h * (0.45 + b * 0.15)
            k.tube([(x * 0.93, y * 0.93, z), (x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, z + 0.8)], [0.12, 0.03], BARK, n=4)
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        p, q = Vector(trees[a][:2] + (0,)), Vector(trees[b][:2] + (0,))
        for z0, z1 in ((1.2, 3.8), (2.4, 2.0), (3.4, 4.2)):
            k.tube([p * 0.92 + Vector((0, 0, z0)), (p + q) / 2 + Vector((0, 0, (z0 + z1) / 2 - 0.5)), q * 0.92 + Vector((0, 0, z1))], 0.035, WEB, n=3)
    mid = sum((Vector(t[:2] + (0,)) for t in trees), Vector()) / 3
    k.plane((3.6, 3.0), mid + Vector((0, 0, 3.2)), rot=(8, -6, 20), paint=Paint('#c8c8d4', top='#e8e8f0', dark=0.85, blotch=0.2), sub=4, sag=0.8, jitter=0.1)
    for x, y, z in ((-1.4, 0.8, 2.6), (1.2, 1.4, 2.2), (0.3, 2.0, 3.0)):
        k.tube([(x, y, z + 1.2), (x, y, z + 0.6)], 0.02, WEB, n=3)
        k.ball(0.35, (x, y, z), scale=(0.8, 0.8, 1.5), paint=WEB)
    for i in range(6): k.ball(0.28, (k.r.uniform(-1.2, 1.2), k.r.uniform(-0.6, 1.8), 0.15), scale=(1, 1, 0.8), paint=Paint('#d8d0b0', top='#eee6c8', dark=0.7, smooth=True))
    for i in range(4): k.tube([(k.r.uniform(-2, 2), k.r.uniform(-1.5, 0), 0.08), (k.r.uniform(-2, 2), k.r.uniform(-1.5, 0), 0.1)], 0.06, BONE, n=4)
    k.export(OUT)

def beast_bones():
    """The bones of some great horned beast, a kodo of the plains, dead long ago: the skull with its curling horns half
    sunk in the grass, the ribs arched up, a tusk."""
    k = Kit('lm_beast_bones', seed=107)
    k.ball(1.0, (-4.2, 0, 0.7), scale=(1.4, 1.0, 0.85), paint=BONE)
    k.box((1.8, 1.4, 1.0), (-5.4, 0, 0.0), paint=BONE, taper=0.7)
    for s in (-1, 1):
        k.ball(0.25, (-4.8, s * 0.65, 0.95), scale=(1.2, 0.6, 0.9), paint=DARK)
        k.tube([(-3.8, s * 0.7, 1.2), (-3.4, s * 1.6, 1.8), (-4.0, s * 2.3, 2.4), (-4.8, s * 2.2, 2.2), (-5.0, s * 1.8, 1.6)], [0.32, 0.26, 0.18, 0.1, 0.03], BONE, n=7)
    spine = [Vector((-3.0 + i * 0.7, 0, 1.6 + 0.6 * math.sin(i / 11 * math.pi))) for i in range(12)]
    for p in spine: k.tube([p - Vector((0.25, 0, 0)), p + Vector((0.25, 0, 0))], 0.3, BONE, n=6); k.tube([p, p + Vector((0, 0, 0.6))], [0.15, 0.03], BONE, n=4)
    for i in range(1, 9):
        p = spine[i]
        for s in (-1, 1):
            if (i, s) in ((3, 1), (6, -1)): continue
            k.tube([p, p + Vector((0.2, s * 1.4, 0.2)), p + Vector((0.4, s * 2.0, -0.9)), Vector((p.x + 0.5, s * 1.8, -0.1))], [0.14, 0.12, 0.1, 0.07], BONE, n=5)
    k.tube([(3.0, 1.6, 0.1), (4.2, 2.4, 0.2), (5.0, 2.2, 0.5)], [0.22, 0.15, 0.03], BONE, n=6)
    for i in range(5): k.box((0.6, 1.2, 0.1), (k.r.uniform(-4, 4), k.r.uniform(-2.5, 2.5), -0.02), rot=(0, 0, k.r.random() * 360), paint=GRASSY)
    k.export(OUT)

def wolf_den():
    """A wolf den: a mossy outcrop with a dark hollow under its lip, gnawed bones strewn before it, a dead tree on top."""
    k = Kit('lm_wolf_den', seed=108)
    for x, y, r, sz in ((0, 1.4, 3.0, 0.8), (-2.6, 0.8, 2.0, 0.7), (2.6, 1.0, 2.2, 0.75), (-1.0, 3.0, 2.4, 0.95), (1.6, 3.2, 2.2, 0.9)):
        k.rock(r, (x, y, 0), scale=(1.1, 1.0, sz), paint=ROCK, sink=0.15)
    k.box((2.2, 1.6, 1.6), (0, -1.2, 0), paint=DARK, taper=0.6)
    k.box((3.4, 1.4, 0.5), (0, -1.3, 1.6), rot=(-8, 0, 0), paint=ROCK, jitter=0.12)
    k.tube([(-0.6, 2.6, 2.4), (-0.4, 2.4, 3.6), (0.2, 2.6, 4.6)], [0.25, 0.15, 0.04], Paint('#5a4a3a', top='#7a6a5a', dark=0.5, smooth=True), n=5)
    k.tube([(-0.4, 2.4, 3.6), (-1.3, 2.0, 4.3)], [0.1, 0.02], Paint('#5a4a3a', dark=0.5, smooth=True), n=4)
    for i in range(7): k.tube([(k.r.uniform(-2, 2), k.r.uniform(-3, -1), 0.06), (k.r.uniform(-2, 2), k.r.uniform(-3, -1), 0.08)], 0.05, BONE, n=4)
    k.ball(0.22, (0.9, -2.2, 0.15), scale=(1.2, 0.9, 0.8), paint=BONE)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('ember', ember_altar), ('naga', naga_shrine), ('lookout', lookout), ('witch', witch_hut), ('furbolg', furbolg_den), ('web', web_nest), ('beast', beast_bones), ('wolf', wolf_den)):
    if not which or name in which: fn()

def watering_hole():
    """The plains' watering hole: a still pool in a muddy hollow, reeds and rushes round it, a few boulders, a lone
    dead tree leaning over it, the ground trampled by herds."""
    k = Kit('lm_watering_hole', seed=109)
    k.cyl(4.6, 4.2, 0.12, (0, 0, -0.05), n=16, paint=Paint('#5a4a30', top='#6e5a3a', dark=0.7, blotch=0.4), jitter=0.04)
    k.disc(3.4, (0, 0, 0.16), n=16, paint=Paint('#3a6a7a', top='#5a8a9a', dark=0.9, blotch=0.15, up=0.0))
    for i in range(14):
        a = k.r.random() * math.tau; d = 3.4 + k.r.random() * 1.0
        for j in range(3):
            x, y = math.cos(a) * d + k.r.uniform(-0.2, 0.2), math.sin(a) * d + k.r.uniform(-0.2, 0.2)
            k.tube([(x, y, 0), (x + 0.05, y, 0.6 + k.r.random() * 0.6)], [0.05, 0.01], GRASSY, n=3)
    for a, r in ((0.6, 0.9), (2.4, 0.7), (4.2, 1.1)): k.rock(r, (math.cos(a) * 4.6, math.sin(a) * 4.6, 0), paint=ROCK)
    k.tube([(-4.4, 2.0, 0), (-3.8, 1.6, 1.8), (-2.6, 1.0, 3.0), (-1.6, 0.6, 3.4)], [0.35, 0.25, 0.15, 0.04], Paint('#6a5a48', top='#8a7a64', dark=0.5, smooth=True), n=6)
    k.tube([(-3.8, 1.6, 1.8), (-4.6, 0.6, 2.8)], [0.15, 0.03], Paint('#6a5a48', dark=0.5, smooth=True), n=4)
    for i in range(5): k.ball(0.18, (k.r.uniform(-4, 4), k.r.uniform(-4.5, -3.6), 0.02), scale=(1.2, 0.8, 0.2), paint=Paint('#3a2e22', dark=0.8))
    k.export(OUT)

if not which or 'water' in which: watering_hole()
