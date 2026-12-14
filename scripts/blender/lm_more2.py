# More landmarks, so every zone has three or more: the cave's giant mushroom grove, the crypt's bone pit and
# necromancers' ritual circle, the swamp's wasp hive and stilt hut, the snowfields' raider longhouse and yeti cave, the
# jungle's dinosaur nest and tribal hut; then the desert's buried statue, bandit tent and troll altar, and the red
# canyons' harpy roost, great totem and bramble den. (The cave's spider nest is Moonwood's web nest, lm_more1.py.)
#
#   python scripts/blender/lm_more2.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)
STEM = Paint('#c8bca0', top='#e8dcc0', dark=0.5, blotch=0.3, smooth=True)
CAP_R = Paint('#8a3a5a', top='#c05a80', dark=0.5, blotch=0.4, var='#6a3a8a', smooth=True)
CAP_B = Paint('#2a6a8a', top='#4aa0b8', dark=0.5, blotch=0.4, var='#3a4a8a', smooth=True)
SPOT = Paint('#c0ffe0', dark=1.0, glow=('#80ffd0', 1.0))
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
EARTH = Paint('#3a3028', top='#584a3a', dark=0.5, blotch=0.4)
CRYPT = Paint('#5e5c62', top='#8a8890', dark=0.45, blotch=0.3, var='#4a4e44', freq=0.6)
GHOST = Paint('#6aff9a', dark=1.0, glow=('#50ff90', 1.4))
PURPLE = Paint('#b060ff', dark=1.0, glow=('#9a40ff', 1.6))
CANDLE = Paint('#e8e0c8', dark=0.7, smooth=True)
FLAME = Paint('#ffcf70', dark=1.0, glow=('#ffb040', 2.0))
BARK = Paint('#3a3028', top='#5a4a3a', dark=0.5, blotch=0.4, smooth=True)
HIVE = Paint('#9a7a40', top='#c8a458', dark=0.45, blotch=0.4, var='#7a5a30', freq=2.0)
WOOD = Paint('#5a4430', top='#806448', dark=0.5, blotch=0.35, var='#43503e')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
REED = Paint('#7a6a3a', top='#a8945a', dark=0.5, blotch=0.4, var='#5a6a30', freq=1.6)
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
SNOW = Paint('#d8e2ee', top='#f4f8ff', dark=0.8, blotch=0.12, smooth=True)
ICE = Paint('#8ab8d8', top='#c8e8f8', dark=0.6, blotch=0.3, up=0.4)
ICEROCK = Paint('#6a7888', top='#9aa8b8', dark=0.5, blotch=0.35, var='#5a6a80')
FURS = Paint('#6a5038', top='#8a6c4c', dark=0.5, blotch=0.4)
SHIELD_R = Paint('#8a2a20', top='#b0402e', dark=0.6)
SHIELD_B = Paint('#2a4a7a', top='#3a6aa0', dark=0.6)
FIRE = Paint('#ff8a20', top='#ffd060', dark=1.0, glow=('#ff7a10', 2.5))
NEST = Paint('#6a5a38', top='#8a7a4a', dark=0.5, blotch=0.4, var='#4a5a2a', smooth=True)
EGG = Paint('#d8d0a8', top='#f0e8c8', dark=0.7, blotch=0.4, var='#a8b878', smooth=True)
LEAF = Paint('#3a6a28', top='#5a8a34', dark=0.5, blotch=0.35, var='#4a5a20')
THATCH = Paint('#8a7240', top='#b09658', dark=0.5, blotch=0.45, var='#6a5a30', freq=1.4)
SAND = Paint('#b89868', top='#d8bc88', dark=0.6, blotch=0.3, smooth=True)
SANDSTONE = Paint('#a8885a', top='#d0b080', dark=0.45, blotch=0.35, var='#8a6a48', freq=0.6)
CLOTH_R = Paint('#8a3020', top='#b04a30', dark=0.5, blotch=0.35, var='#7a5a30')
CLOTH_Y = Paint('#a8883a', top='#d0b058', dark=0.5, blotch=0.35)
TROLLSTONE = Paint('#7a6a58', top='#a0907a', dark=0.45, blotch=0.35)
TUSK = Paint('#e0d6b8', dark=0.6, smooth=True)
TEAL = Paint('#2a7a7a', dark=0.7, blotch=0.2)
RED = Paint('#8a2620', top='#b8402e', dark=0.5, blotch=0.3)
RED_ROCK = Paint('#8a4a32', top='#b06a48', dark=0.45, blotch=0.4, var='#6a3a2a', freq=0.7)
FEATHER = Paint('#4a6a8a', top='#7aa0c0', dark=0.6, blotch=0.3, smooth=True)
TOTEMWOOD = Paint('#6a4a2e', top='#8a6640', dark=0.5, blotch=0.35)
THORN = Paint('#4a3a24', top='#6a5434', dark=0.5, blotch=0.35, smooth=True)
HIDE = Paint('#9a7448', top='#c09a68', dark=0.5, blotch=0.45, var='#6a4a2e', freq=1.4)

def shrooms():
    k = Kit('lm_giant_shrooms', seed=201)
    for x, y, h, r, cap in ((0, 0.6, 5.2, 2.6, CAP_R), (-3.0, -0.4, 3.4, 1.8, CAP_B), (2.8, -0.6, 3.0, 1.6, CAP_R), (-1.2, 3.2, 4.0, 2.0, CAP_B), (2.0, 2.8, 2.2, 1.2, CAP_B)):
        k.tube([(x, y, 0), (x + 0.2, y, h * 0.5), (x + 0.1, y + 0.1, h)], [r * 0.24, r * 0.18, r * 0.15], STEM, n=8)
        k.ball(r, (x + 0.1, y + 0.1, h), scale=(1, 1, 0.45), paint=cap, sub=2)
        k.ball(r * 0.9, (x + 0.1, y + 0.1, h - r * 0.12), scale=(1, 1, 0.2), paint=Paint('#e0c8b0', dark=0.7, smooth=True))
        for i in range(4):
            a = i * 1.7 + x
            k.ball(r * 0.14, (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, h + r * 0.32), scale=(1, 1, 0.5), paint=SPOT)
    for i in range(8):
        a = i / 8 * math.tau; d = 4 + k.r.random()
        k.tube([(math.cos(a) * d, math.sin(a) * d, 0), (math.cos(a) * d, math.sin(a) * d, 0.5)], [0.1, 0.08], STEM, n=5)
        k.ball(0.3, (math.cos(a) * d, math.sin(a) * d, 0.55), scale=(1, 1, 0.5), paint=CAP_B if i % 2 else CAP_R)
    k.export(OUT)

def bone_pit():
    """The ghouls' bone pit: a sunken hollow heaped with bones and skulls, a broken cart that brought them, stakes round it."""
    k = Kit('lm_bone_pit', seed=202)
    k.cyl(3.6, 3.0, 0.4, (0, 0, -0.35), n=14, paint=EARTH, jitter=0.1)
    for i in range(10): k.ball(0.9 + k.r.random() * 0.6, (k.r.uniform(-2, 2), k.r.uniform(-2, 2), -0.3), scale=(1.3, 1.1, 0.55), paint=Paint('#a89070', top='#d8c8a0', dark=0.6, blotch=0.5), jitter=0.15)
    for i in range(22):
        a = k.r.random() * math.tau; d = k.r.random() * 2.8
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0.3 + k.r.random() * 0.4)); q = p + Vector((k.r.uniform(-0.6, 0.6), k.r.uniform(-0.6, 0.6), k.r.uniform(-0.2, 0.3)))
        k.tube([p, q], 0.07, BONE, n=4)
    for i in range(7):
        a = k.r.random() * math.tau; d = k.r.random() * 2.4
        k.ball(0.22, (math.cos(a) * d, math.sin(a) * d, 0.55 + k.r.random() * 0.3), scale=(0.9, 1.1, 0.95), paint=BONE)
    for i in range(10):
        a = i / 10 * math.tau
        k.cyl(0.08, 0.0, 1.5, (math.cos(a) * 4.0, math.sin(a) * 4.0, 0), rot=(math.sin(a) * 15, -math.cos(a) * 15, 0), n=5, paint=WOOD_D)
    k.box((1.6, 1.0, 0.5), (3.2, -2.6, 0.2), rot=(10, 20, 30), paint=WOOD); k.cyl(0.5, 0.5, 0.1, (3.6, -3.3, 0.5), rot=(90, 0, 30), n=8, paint=WOOD_D)
    k.export(OUT)

def ritual_circle():
    """The bonecallers' ritual circle: a ring of leaning standing stones cut with glowing runes, a sigil glowing on the
    ground, an altar of black stone with a skull on it, candles."""
    k = Kit('lm_ritual_circle', seed=203)
    k.disc(3.2, (0, 0, 0.02), n=20, paint=Paint('#2a2830', dark=0.8, blotch=0.3))
    for i in range(10):
        a = i / 10 * math.tau
        k.box((1.5, 0.12, 0.03), (math.cos(a) * 2.6, math.sin(a) * 2.6, 0.03), rot=(0, 0, math.degrees(a) + 90), paint=PURPLE)
    for i in range(5):
        a1, a2 = i / 5 * math.tau, (i + 2) / 5 * math.tau
        p, q = Vector((math.cos(a1) * 2.4, math.sin(a1) * 2.4, 0.04)), Vector((math.cos(a2) * 2.4, math.sin(a2) * 2.4, 0.04))
        k.box(((q - p).length, 0.1, 0.03), ((p + q) / 2).to_tuple(), rot=(0, 0, math.degrees(math.atan2(q.y - p.y, q.x - p.x))), paint=PURPLE)
    k.box((1.6, 0.9, 1.0), (0, 0, 0), paint=Paint('#1e1c22', top='#3a3842', dark=0.6, blotch=0.3), taper=0.9)
    k.ball(0.25, (0, 0, 1.2), scale=(0.9, 1.1, 0.95), paint=BONE)
    for s in (-1, 1): k.ball(0.06, (s * 0.09, -0.22, 1.24), paint=PURPLE)
    for i in range(6):
        a = i / 6 * math.tau + 0.3
        k.box((0.9, 0.6, 2.6 + (i % 2) * 0.6), (math.cos(a) * 4.2, math.sin(a) * 4.2, -0.1), rot=(math.sin(a) * 8, -math.cos(a) * 8, math.degrees(a) + 90), paint=CRYPT, taper=0.75, jitter=0.05)
        k.box((0.3, 0.05, 0.9), (math.cos(a) * 3.88, math.sin(a) * 3.88, 1.0), rot=(0, 0, math.degrees(a) + 90), paint=PURPLE)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        k.cyl(0.07, 0.07, 0.3 + (i % 3) * 0.15, (math.cos(a) * 1.4, math.sin(a) * 1.4, 0), n=6, paint=CANDLE)
        k.ball(0.05, (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.38 + (i % 3) * 0.15), scale=(1, 1, 1.6), paint=FLAME)
    k.export(OUT)

def wasp_hive():
    """A great wasps' hive: a papery grey-gold hive hung from a dead swamp tree, a second smaller one on the ground."""
    k = Kit('lm_wasp_hive', seed=204)
    k.tube([(0, 0, 0), (0.2, 0.1, 2.5), (0.0, 0.0, 5.0), (-0.3, 0, 6.2)], [0.55, 0.4, 0.28, 0.1], BARK, n=7)
    for i, (a, z, L) in enumerate(((0.3, 4.3, 3.0), (2.8, 3.6, 2.4), (4.6, 5.0, 2.0))):
        k.tube([(0, 0, z), (math.cos(a) * L * 0.6, math.sin(a) * L * 0.6, z + 0.4), (math.cos(a) * L, math.sin(a) * L, z + 0.2)], [0.22, 0.14, 0.04], BARK, n=5)
    k.ball(1.2, (1.5, 0.5, 3.2), scale=(1, 1, 1.4), paint=HIVE, sub=2, jitter=0.08)
    for z in (2.6, 3.2, 3.8): k.cyl(1.22 - abs(z - 3.2) * 0.4, 1.22 - abs(z - 3.2) * 0.4, 0.14, (1.5, 0.5, z), n=12, paint=Paint('#6a5430', dark=0.6))
    k.ball(0.25, (1.5, -0.55, 2.6), scale=(1, 0.5, 1), paint=DARK)
    k.tube([(1.5, 0.5, 4.8), (1.3, 0.3, 4.4)], 0.12, BARK, n=4)
    k.ball(0.8, (-1.6, -1.2, 0.5), scale=(1.1, 1, 0.8), paint=HIVE, sub=2, jitter=0.08)
    k.ball(0.18, (-1.6, -1.95, 0.5), scale=(1, 0.5, 1), paint=DARK)
    for x, y in ((-2.4, 1.0), (2.2, -1.8)): k.ball(0.6, (x, y, 0), scale=(1.2, 1, 0.6), paint=Paint('#3a4a2a', top='#5a6a3a', dark=0.5, blotch=0.4), jitter=0.1)
    k.export(OUT)

def stilt_hut():
    """A fisher's hut on stilts over the mire, its reed roof sagging, a rickety walk out to it, a boat tied below."""
    k = Kit('lm_stilt_hut', seed=205)
    for x in (-1.4, 1.4):
        for y in (-1.2, 1.2): k.tube([(x, y, -0.3), (x * 0.95, y * 0.95, 1.6)], 0.12, WOOD_D, n=5)
    k.box((3.4, 3.0, 0.15), (0, 0, 1.6), paint=WOOD)
    k.box((2.8, 2.4, 1.8), (0, 0.1, 1.75), paint=WOOD, jitter=0.05)
    k.box((0.9, 0.1, 1.4), (0.5, -1.12, 1.75), paint=DARK)
    k.cyl(2.6, 0.2, 1.9, (0, 0.1, 3.4), n=8, paint=REED, jitter=0.08)
    for i in range(6): k.box((0.8, 0.5, 0.08), (0.5, -1.7 - i * 0.5, 1.5 - i * 0.18), rot=(0, 0, k.r.uniform(-8, 8)), paint=WOOD)
    for i in range(3): k.tube([(0.1, -2.0 - i, -0.3), (0.1, -2.0 - i, 1.3 - i * 0.2)], 0.06, WOOD_D, n=4)
    k.tube([(-2.0, -1.8, 0.15), (-1.2, -1.9, 0.05), (-0.2, -1.8, 0.15)], 0.32, WOOD_D, n=6, flat=(1.0, 0.5))
    k.tube([(-1.4, 1.3, 1.6), (-2.2, 1.6, 1.2), (-2.6, 1.6, 0.4)], 0.02, ROPE, n=3)
    k.export(OUT)

def longhouse():
    """A frost raiders' longhouse: a long low hall of logs, snow heaped on its steep roof, carved dragon-headed gable
    posts, painted shields along its side, a fire before the door."""
    k = Kit('lm_longhouse', seed=206)
    L, W = 8.0, 4.4
    for i in range(6): k.tube([(-L / 2, -W / 2 + 0.2, 0.2 + i * 0.36), (L / 2, -W / 2 + 0.2, 0.2 + i * 0.36)], 0.2, WOOD, n=6)
    for i in range(6): k.tube([(-L / 2, W / 2 - 0.2, 0.2 + i * 0.36), (L / 2, W / 2 - 0.2, 0.2 + i * 0.36)], 0.2, WOOD, n=6)
    for s in (-1, 1): k.box((0.4, W, 2.2), (s * L / 2, 0, 0), paint=WOOD_D)
    for s in (-1, 1): k.box((L + 0.8, W / 2 + 0.9, 0.25), (0, s * W / 4 * 1.05, 3.1), rot=(-s * 40, 0, 0), paint=WOOD_D)
    for s in (-1, 1): k.box((L + 0.6, W / 2 + 0.5, 0.25), (0, s * W / 4 * 1.0, 3.3), rot=(-s * 40, 0, 0), paint=SNOW)
    for s in (-1, 1):
        k.tube([(s * (L / 2 + 0.3), 0, 3.8), (s * (L / 2 + 0.6), -0.2, 4.6), (s * (L / 2 + 0.9), -0.5, 4.9)], [0.18, 0.15, 0.1], WOOD_D, n=5)
        k.tube([(s * (L / 2 + 0.3), 0, 3.8), (s * (L / 2 + 0.6), 0.2, 4.6), (s * (L / 2 + 0.9), 0.5, 4.9)], [0.18, 0.15, 0.1], WOOD_D, n=5)
    k.box((1.3, 0.2, 1.7), (0, -W / 2, 0), paint=DARK)
    for x in (-3.0, -1.8, 1.8, 3.0):
        k.cyl(0.45, 0.45, 0.1, (x, -W / 2 - 0.05, 1.3), rot=(90, 0, 0), n=10, paint=SHIELD_R if x < 0 else SHIELD_B)
        k.ball(0.1, (x, -W / 2 - 0.16, 1.3), paint=Paint('#8a8a8a', dark=0.6))
    for i in range(8): k.rock(0.25, (math.cos(i / 8 * math.tau) * 0.8, -W / 2 - 2.6 + math.sin(i / 8 * math.tau) * 0.8, 0), paint=ICEROCK)
    k.cyl(0.35, 0.0, 0.8, (0, -W / 2 - 2.6, 0.05), n=5, paint=FIRE)
    for x, y, r in ((-4.5, 1.5, 1.4), (4.6, -1.0, 1.2), (2.0, 3.0, 1.6)): k.ball(r, (x, y, -r * 0.4), scale=(1.5, 1, 0.5), paint=SNOW, sub=2)
    k.export(OUT)

def yeti_cave():
    """A yeti's cave: a heap of icy boulders with a dark mouth, icicles along its lip, a frozen carcass's bones before it."""
    k = Kit('lm_yeti_cave', seed=207)
    for x, y, r, sz in ((0, 1.6, 3.4, 0.9), (-3.0, 1.0, 2.4, 0.75), (3.0, 1.2, 2.6, 0.8), (-1.5, 3.4, 2.8, 1.0), (1.8, 3.6, 2.6, 0.95)):
        k.rock(r, (x, y, 0), scale=(1.1, 1.0, sz), paint=ICEROCK, sink=0.15)
        k.ball(r * 0.8, (x, y + 0.2, r * sz * 0.75), scale=(1.1, 1.0, 0.35), paint=SNOW)
    k.box((2.6, 1.6, 2.4), (0, -1.3, 0), paint=DARK, taper=0.6)
    k.box((3.8, 1.2, 0.5), (0, -1.5, 2.3), rot=(-6, 0, 0), paint=ICEROCK, jitter=0.1)
    for i in range(7): k.cyl(0.12, 0.0, 0.6 + (i % 3) * 0.3, (-1.5 + i * 0.5, -2.0, 2.3), rot=(180, 0, 0), n=5, paint=ICE)
    for i in range(3): k.cyl(0.4, 0.0, 1.6 + i * 0.5, (-3.6 + i * 0.4, -1.2 + i * 0.2, 0), rot=(10, -14, 0), n=5, paint=ICE)
    for i in range(6): k.tube([(k.r.uniform(-1.5, 1.5), k.r.uniform(-3.6, -2.4), 0.06), (k.r.uniform(-1.5, 1.5), k.r.uniform(-3.6, -2.4), 0.08)], 0.06, BONE, n=4)
    k.tube([(0.8, -3.2, 0.4), (1.4, -3.3, 0.9), (1.2, -3.4, 1.4)], [0.12, 0.08, 0.02], BONE, n=5)
    k.export(OUT)

def dino_nest():
    """A great reptile's nest: a ring of trampled earth, broken branches and ferns heaped high, big speckled eggs in it,
    one hatched."""
    k = Kit('lm_dino_nest', seed=208)
    k.cyl(3.4, 2.8, 0.9, (0, 0, 0), n=14, paint=NEST, cap=False, jitter=0.15, rings=2)
    k.disc(2.9, (0, 0, 0.35), n=14, paint=EARTH)
    for i in range(16):
        a = i / 16 * math.tau
        k.tube([(math.cos(a) * 3.4, math.sin(a) * 3.4, 0.2), (math.cos(a + 0.5) * 2.6, math.sin(a + 0.5) * 2.6, 1.1)], 0.1, BARK, n=4)
    for x, y in ((0, 0), (0.9, 0.5), (-0.8, 0.6), (0.2, -0.9), (-0.9, -0.6)):
        k.ball(0.5, (x, y, 0.85), scale=(0.8, 0.8, 1.1), paint=EGG, sub=2)
    k.ball(0.5, (1.4, -1.2, 0.7), scale=(0.8, 0.8, 0.6), paint=EGG, sub=2)
    for i in range(4): k.box((0.4, 0.3, 0.05), (1.1 + i * 0.3, -1.6 + i * 0.15, 0.4), rot=(30, 20, i * 50), paint=EGG)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        k.tube([(math.cos(a) * 3.6, math.sin(a) * 3.6, 0), (math.cos(a) * 4.2, math.sin(a) * 4.2, 1.2), (math.cos(a) * 4.6, math.sin(a) * 4.6, 1.6)], [0.18, 0.12, 0.02], LEAF, n=4, flat=(1.0, 0.25))
    k.export(OUT)

def jungle_hut():
    """A jungle tribe's hut: round, on a low platform, a tall thatched cone roof with a skull on its peak, masks by the
    door, bone and feather charms."""
    k = Kit('lm_jungle_hut', seed=209)
    k.cyl(2.8, 2.8, 0.5, (0, 0, 0), n=10, paint=WOOD)
    k.cyl(2.2, 2.2, 2.0, (0, 0, 0.5), n=10, paint=Paint('#8a6a44', top='#a8845a', dark=0.5, blotch=0.4, var='#6a5a3a'))
    k.cyl(3.2, 0.15, 3.0, (0, 0, 2.3), n=10, paint=THATCH, jitter=0.1, rings=3)
    k.ball(0.3, (0, -0.05, 5.45), scale=(0.9, 1.1, 0.95), paint=BONE)
    k.box((1.0, 0.4, 1.6), (0, -2.1, 0.5), paint=DARK)
    for s in (-1, 1):
        k.cyl(0.1, 0.08, 2.4, (s * 0.9, -2.5, 0), n=5, paint=WOOD_D)
        k.box((0.5, 0.15, 0.65), (s * 0.9, -2.62, 1.7), paint=Paint('#a04030', top='#d06040', dark=0.6))
        for z in (1.85,): k.ball(0.06, (s * 0.9 - 0.1, -2.7, z), paint=Paint('#f0e0a0', dark=1.0)); k.ball(0.06, (s * 0.9 + 0.1, -2.7, z), paint=Paint('#f0e0a0', dark=1.0))
    for i in range(3): k.box((1.0, 0.35, 0.12), (0, -2.9 - i * 0.35, 0.4 - i * 0.14), paint=WOOD_D)
    for a in (0.6, 2.2, 3.8, 5.0):
        k.tube([(math.cos(a) * 2.6, math.sin(a) * 2.6, 2.4), (math.cos(a) * 2.7, math.sin(a) * 2.7, 1.8)], 0.015, ROPE, n=3)
        k.tube([(math.cos(a) * 2.7, math.sin(a) * 2.7, 1.8), (math.cos(a) * 2.72, math.sin(a) * 2.72, 1.45)], [0.07, 0.01], Paint('#3a8a6a', dark=0.6, smooth=True), n=4, flat=(1.0, 0.3))
    k.export(OUT)

def buried_statue():
    """A colossal statue swallowed by the sand: a great crowned stone head tilted half under a dune, one hand rising
    from the sand beside it, a broken sword's hilt."""
    k = Kit('lm_buried_statue', seed=210)
    m = k.mark()
    k.ball(2.6, (0, 0, 0), scale=(0.9, 0.95, 1.15), paint=SANDSTONE, sub=2)
    k.box((3.4, 1.0, 0.7), (0, -1.9, 0.9), paint=SANDSTONE)  # (brow)
    for s in (-1, 1): k.ball(0.45, (s * 0.9, -2.3, 0.45), scale=(1.3, 0.4, 0.7), paint=Paint('#3a2a1a', dark=1.0))
    k.box((0.8, 1.0, 1.4), (0, -2.45, -0.7), paint=SANDSTONE, taper=0.6)
    k.box((1.8, 0.6, 0.4), (0, -2.2, -1.5), paint=SANDSTONE)
    for i in range(5):  # (the crown)
        a = (i - 2) * 0.45
        k.box((0.7, 0.4, 1.4), (math.sin(a) * 2.2, math.cos(a) * -0.2 - 0.2, 2.6), rot=(0, math.degrees(a), 0), paint=SANDSTONE, taper=0.5)
    k.cyl(2.5, 2.5, 0.4, (0, 0, 2.3), n=12, paint=SANDSTONE)
    k.group(m, (0, 0, 0.9), (-8, 14, 10))
    # (A hand rising from the sand, a sword's hilt.)
    k.box((1.2, 0.9, 2.4), (5.0, 1.2, -0.4), rot=(0, 10, 0), paint=SANDSTONE, taper=0.8)
    for i in range(4): k.box((0.26, 0.3, 1.3), (4.6 + i * 0.28, 1.0, 1.8), rot=(0, (i - 1.5) * 6, 0), paint=SANDSTONE)
    k.box((0.3, 0.3, 1.0), (5.5, 0.9, 1.4), rot=(0, 40, 0), paint=SANDSTONE)
    k.box((0.4, 0.4, 2.6), (-4.6, -1.8, -0.3), rot=(0, -20, 0), paint=Paint('#5a5650', top='#8a8680', dark=0.5))
    k.box((1.8, 0.4, 0.3), (-4.1, -1.8, 2.0), rot=(0, -20, 0), paint=Paint('#8a6a30', top='#b08a40', dark=0.5))
    for x, y, r in ((0, -2.8, 3.4), (-3.6, 1.6, 2.8), (4.0, -1.2, 2.4), (2.4, 3.0, 2.8)): k.ball(r, (x, y, -r * 0.55), scale=(1.5, 1, 0.75), paint=SAND, sub=2)
    k.export(OUT)

def bandit_tent():
    """A desert bandits' awning tent: striped cloth stretched over poles, rugs and cushions in its shade, chests of loot."""
    k = Kit('lm_bandit_tent', seed=211)
    for x in (-1.8, 1.8):
        for y in (-1.4, 1.4): k.cyl(0.07, 0.06, 2.6 if y > 0 else 2.0, (x, y, 0), n=5, paint=WOOD_D)
    for i in range(4):
        k.box((3.9, 0.75, 0.05), (0, -1.1 + i * 0.75, 2.0 + i * 0.2), rot=(15, 0, 0), paint=CLOTH_R if i % 2 else CLOTH_Y)
    k.box((2.6, 1.8, 0.04), (0, 0.2, 0.01), paint=Paint('#6a2a3a', top='#8a3a4a', dark=0.7, blotch=0.3))
    for x in (-0.6, 0.5): k.ball(0.35, (x, 0.8, 0.2), scale=(1.2, 1, 0.55), paint=CLOTH_Y)
    k.box((0.9, 0.6, 0.6), (1.2, 1.0, 0), paint=WOOD, bevel=0.03); k.box((0.92, 0.62, 0.12), (1.2, 1.0, 0.55), paint=Paint('#8a6a30', top='#c8a048', dark=0.5))
    for x in (-1.3, -1.7): k.cyl(0.25, 0.3, 0.7, (x, 1.0, 0), n=8, paint=Paint('#8a5a38', top='#a87048', dark=0.6))
    k.export(OUT)

def troll_altar():
    """The sand trolls' altar: a squat stone block hung with tusks and skulls, a tall stone idol behind it with a fanged
    face, torches either side."""
    k = Kit('lm_troll_altar', seed=212)
    k.box((4.4, 3.4, 0.4), (0, 0.4, 0), paint=TROLLSTONE)
    k.box((2.2, 1.2, 1.1), (0, -0.4, 0.4), paint=TROLLSTONE, bevel=0.05)
    k.box((2.0, 1.6, 4.0), (0, 1.2, 0.4), paint=TROLLSTONE, taper=0.75)
    k.box((2.2, 1.8, 0.5), (0, 1.2, 4.4), paint=TROLLSTONE)
    k.box((1.6, 0.3, 0.4), (0, 0.35, 3.4), paint=TROLLSTONE)
    for s in (-1, 1):
        k.ball(0.2, (s * 0.4, 0.3, 3.0), scale=(1.2, 0.5, 0.8), paint=Paint('#ff8a30', glow=('#ff7a20', 1.6)))
        k.tube([(s * 0.35, 0.35, 1.8), (s * 0.6, 0.0, 2.2), (s * 0.55, -0.2, 2.7)], [0.12, 0.08, 0.01], TUSK, n=5)
        k.cyl(0.12, 0.1, 1.5, (s * 2.0, -0.6, 0.4), n=6, paint=WOOD_D); k.cyl(0.25, 0.0, 0.6, (s * 2.0, -0.6, 1.9), n=5, paint=FIRE)
    k.box((0.9, 0.3, 0.3), (0, 0.32, 2.0), paint=DARK)
    for x in (-0.6, 0.0, 0.6): k.ball(0.2, (x, -0.4, 1.7), scale=(0.9, 1.1, 0.95), paint=BONE)
    for z, p in ((1.2, TEAL), (3.9, RED)): k.box((2.05, 1.65, 0.15), (0, 1.2, z), paint=p, taper=0.98)
    k.export(OUT)

def harpy_roost():
    """The harpies' roost: a great nest of sticks and bones heaped on a crag of red rock, feathers caught in it, eggs."""
    k = Kit('lm_harpy_roost', seed=213)
    for x, y, r, sz in ((0, 0, 2.8, 0.95), (-2.2, 0.6, 1.8, 0.9), (2.0, -0.6, 1.9, 1.0), (0.6, 2.0, 2.0, 1.1)):
        k.rock(r, (x, y, 0), scale=(1, 1, sz), paint=RED_ROCK, sink=0.1)
    k.cyl(2.8, 2.2, 0.9, (0, 0.3, 3.0), n=14, paint=NEST, cap=False, jitter=0.12, rings=2)
    k.cyl(2.5, 2.5, 0.5, (0, 0.3, 2.9), n=14, paint=EARTH)
    for i in range(18):
        a = i / 18 * math.tau
        k.tube([(math.cos(a) * 2.8, 0.3 + math.sin(a) * 2.8, 3.0), (math.cos(a + 0.6) * 2.4, 0.3 + math.sin(a + 0.6) * 2.4, 4.0)], 0.07, Paint('#5a4228', dark=0.6, smooth=True), n=4)
    for x, y in ((0.4, 0.4), (-0.5, 0.8), (0.1, -0.4)): k.ball(0.35, (x, y, 3.65), scale=(0.8, 0.8, 1.1), paint=Paint('#c8d0d8', top='#e8f0f8', dark=0.7, smooth=True))
    for i in range(7):
        a = k.r.random() * math.tau
        k.tube([(math.cos(a) * 2.7, 0.3 + math.sin(a) * 2.7, 3.6), (math.cos(a) * 3.3, 0.3 + math.sin(a) * 3.3, 4.2)], [0.12, 0.01], FEATHER, n=4, flat=(1.0, 0.25))
    for i in range(4): k.tube([(k.r.uniform(-3, 3), k.r.uniform(-3.5, -2), 0.06), (k.r.uniform(-3, 3), k.r.uniform(-3.5, -2), 0.08)], 0.06, BONE, n=4)
    k.export(OUT)

def great_totem():
    """A Blackmane tauren totem ground: a towering totem pole of stacked carved faces, wings at its top, round a
    stone-ringed fire, drums and hides on frames beside it."""
    k = Kit('lm_great_totem', seed=214)
    k.cyl(0.6, 0.55, 7.0, (0, 0, 0), n=10, paint=TOTEMWOOD)
    for i, z in enumerate((0.8, 2.4, 4.0, 5.6)):
        k.box((1.3, 0.5, 0.6), (0, -0.35, z), paint=TOTEMWOOD)
        for s in (-1, 1): k.ball(0.15, (s * 0.25, -0.6, z + 0.5), scale=(1.2, 0.5, 0.8), paint=Paint('#e8d8b0', dark=0.8))
        k.cyl(0.62, 0.62, 0.2, (0, 0, z + 1.1), n=10, paint=RED if i % 2 else TEAL)
    for s in (-1, 1): k.box((2.6, 0.2, 0.9), (s * 1.6, 0, 6.3), rot=(0, s * -18, 0), paint=TOTEMWOOD, taper=0.6)
    k.cyl(0.4, 0.0, 0.8, (0, 0, 7.0), n=6, paint=TOTEMWOOD)
    for s in (-1, 1):
        k.cyl(0.5, 0.5, 0.7, (s * 2.4, -1.5, 0), n=10, paint=TOTEMWOOD); k.disc(0.48, (s * 2.4, -1.5, 0.71), n=10, paint=HIDE)
        for x in (-0.6, 0.6): k.cyl(0.06, 0.06, 2.2, (s * 3.0 + x, 1.0, 0), n=5, paint=WOOD_D)
        k.plane((1.1, 1.6), (s * 3.0, 1.0, 1.3), rot=(90, 0, 0), paint=HIDE, sub=2, jitter=0.04)
    k.export(OUT)

def bramble_den():
    """A quillback bramble den: a mound of earth and thorn vines grown into a hollow, spiked with great thorns, a boar
    skull over its mouth."""
    k = Kit('lm_bramble_den', seed=215)
    k.ball(3.2, (0, 0.6, 0), scale=(1.2, 1, 0.75), paint=Paint('#6a4a32', top='#8a6a44', dark=0.5, blotch=0.4, var='#5a5a30'), sub=2, jitter=0.2)
    k.box((1.8, 1.2, 1.6), (0, -2.6, 0), paint=DARK, taper=0.6)
    for i in range(26):
        a = k.r.random() * math.tau; e = k.r.random() * 1.2
        p = Vector((math.cos(a) * math.cos(e) * 3.6, 0.6 + math.sin(a) * math.cos(e) * 3.0, math.sin(e) * 2.3))
        k.cyl(0.18, 0.0, 1.2 + k.r.random() * 0.8, p.to_tuple(), rot=(-math.sin(a) * 50, math.cos(a) * 50, 0), n=4, paint=THORN)
    for i in range(6):
        a = i / 6 * math.tau
        k.tube([(math.cos(a) * 3.6, 0.6 + math.sin(a) * 3.0, 0.3), (math.cos(a + 0.4) * 3.0, 0.6 + math.sin(a + 0.4) * 2.4, 1.8), (math.cos(a + 0.8) * 1.8, 0.6 + math.sin(a + 0.8) * 1.6, 2.4)], 0.14, THORN, n=5)
    k.ball(0.4, (0, -2.6, 1.9), scale=(0.9, 1.3, 0.8), paint=BONE)
    for s in (-1, 1): k.tube([(s * 0.3, -2.9, 1.8), (s * 0.6, -3.1, 2.1), (s * 0.55, -3.0, 2.5)], [0.08, 0.05, 0.01], TUSK, n=4)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('shrooms', shrooms), ('bonepit', bone_pit), ('ritual', ritual_circle), ('hive', wasp_hive), ('stilt', stilt_hut), ('longhouse', longhouse), ('yeti', yeti_cave), ('nest', dino_nest), ('jhut', jungle_hut),
                 ('statue', buried_statue), ('btent', bandit_tent), ('taltar', troll_altar), ('roost', harpy_roost), ('totem', great_totem), ('bramble', bramble_den)):
    if not which or name in which: fn()
