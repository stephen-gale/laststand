# More landmarks, so every zone has five: the peaks' dragon egg clutch and Embervein gate, the cove's jetty and buried
# treasure, the haunted woods' ruined barn and wraith stones, Moonwood's fel circle and sentinel tower, the plains'
# raided caravan and centaur barrow, the cave's crystal cluster and kobold candle camp, the graveyard's weeping angel
# and gravedigger's yard, the swamp's great mangrove and ooze pit, the snowfields' ice spires and gnome drill, the
# jungle's fallen idol head and tar pit, the desert's oasis and sandstone ruins, and the red canyons' raptor nest.
#
#   python scripts/blender/lm_more3.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)
BASALT = Paint('#2b2b30', top='#55555e', dark=0.45, blotch=0.4, up=0.35, var='#3a302c', freq=0.8)
EMBER = Paint('#ff7a1a', top='#ffd060', dark=1.0, blotch=0.1, glow=('#ff6a10', 2.6))
RUNE = Paint('#ff9a30', dark=1.0, glow=('#ff8a20', 2.2))
FLAME = Paint('#ffcf70', dark=1.0, glow=('#ffb040', 2.0))
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
BRASS = Paint('#7a6030', top='#a08040', dark=0.6, blotch=0.3)
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
WOOD = Paint('#5a4430', top='#806448', dark=0.5, blotch=0.35, var='#43503e')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
WOOD_G = Paint('#4a4640', top='#6a6458', dark=0.5, blotch=0.4, var='#3a3a30')  # (weathered grey, the haunted barn's)
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
SAND = Paint('#b89868', top='#d8bc88', dark=0.6, blotch=0.3, smooth=True)
SANDSTONE = Paint('#a8885a', top='#d0b080', dark=0.45, blotch=0.35, var='#8a6a48', freq=0.6)
GOLD = Paint('#c8962a', top='#ffd860', dark=0.7, blotch=0.25, up=0.4)
CLOTH_R = Paint('#8a3020', top='#b04a30', dark=0.5, blotch=0.35, var='#7a5a30')
CANVAS = Paint('#b0a080', top='#d0c4a0', dark=0.5, blotch=0.35, var='#8a7a5a', smooth=True)
HAY = Paint('#6a6038', top='#8a7c48', dark=0.5, blotch=0.45, var='#4a4a30', freq=1.6)
STONE = Paint('#5a5a58', top='#82807a', dark=0.45, blotch=0.35, var='#4a5048', freq=0.7)
CRYPT = Paint('#6a6870', top='#9a98a0', dark=0.45, blotch=0.3, var='#58605a', freq=0.6)
SPECTRE = Paint('#70f0d0', dark=1.0, glow=('#40e0c0', 1.8))
CHAIN = Paint('#3a3836', dark=0.7, smooth=True)
MOONSTONE = Paint('#c8c4d8', top='#eeeaf8', dark=0.5, blotch=0.25, var='#a8a8c8', freq=0.7)
VIOLET = Paint('#4a2e6a', top='#6a4a90', dark=0.5, blotch=0.3, var='#2e3a6a')
MOONGLOW = Paint('#a0d8ff', dark=1.0, glow=('#80c8ff', 1.6))
FEL = Paint('#8aff40', dark=1.0, glow=('#60ff20', 2.2))
FELSTONE = Paint('#3a3a2e', top='#5a5a44', dark=0.45, blotch=0.4, var='#2e3a20', freq=0.8)
BARK_P = Paint('#2a2028', top='#44343e', dark=0.5, blotch=0.4, smooth=True)
GRASS = Paint('#5a7a34', top='#7a9a44', dark=0.55, blotch=0.4, var='#6a7a3a')
EARTH = Paint('#3a3028', top='#584a3a', dark=0.5, blotch=0.4)
FEATHER = Paint('#a83a2a', dark=0.6, smooth=True)
HIDE = Paint('#9a7448', top='#c09a68', dark=0.5, blotch=0.45, var='#6a4a2e', freq=1.4)
CAVEROCK = Paint('#4a4440', top='#6a625a', dark=0.45, blotch=0.4, var='#3a3a40', freq=0.8)
CRYSTAL = Paint('#9a70ff', dark=1.0, glow=('#8a60ff', 1.5))
CRYSTAL_B = Paint('#60c8ff', dark=1.0, glow=('#40b0ff', 1.5))
WAX = Paint('#d8cc98', top='#f0e8c0', dark=0.6, blotch=0.3, smooth=True)
SACK = Paint('#8a7450', top='#a89068', dark=0.5, blotch=0.4)
SLATE = Paint('#3a3e48', top='#545a66', dark=0.5, blotch=0.3)
MUD = Paint('#3a3424', top='#4e4630', dark=0.6, blotch=0.4)
BARK = Paint('#3a3226', top='#56483a', dark=0.5, blotch=0.4, var='#3a4026', smooth=True)
LEAF = Paint('#2e5a24', top='#4a7a30', dark=0.5, blotch=0.4, var='#4a5a1e')
MOSS = Paint('#5a6a3a', top='#7a8a4a', dark=0.6, blotch=0.4, smooth=True)
OOZE = Paint('#6ad030', top='#9aff50', dark=1.0, glow=('#50c020', 0.9))
ICE = Paint('#7ab0d8', top='#c8ecff', dark=0.55, blotch=0.3, up=0.4, var='#9ac8e8')
SNOW = Paint('#d8e2ee', top='#f4f8ff', dark=0.8, blotch=0.12, smooth=True)
ICEROCK = Paint('#6a7888', top='#9aa8b8', dark=0.5, blotch=0.35, var='#5a6a80')
RAD = Paint('#9aff50', dark=1.0, glow=('#80ff30', 1.4))
JUNGLESTONE = Paint('#6a7060', top='#8a9078', dark=0.45, blotch=0.4, var='#4a6a3a', freq=0.6)
TAR = Paint('#0a0808', top='#1e1a18', dark=1.0, blotch=0.1, up=0.6)
WATER = Paint('#2a7a8a', top='#4aa0b0', dark=0.9, blotch=0.15, up=0.0)
PALM = Paint('#6a5a40', top='#8a7a58', dark=0.5, blotch=0.4, smooth=True)
FROND = Paint('#3a7a28', top='#5a9a34', dark=0.5, blotch=0.3, var='#6a8a2a')
RED_ROCK = Paint('#8a4a32', top='#b06a48', dark=0.45, blotch=0.4, var='#6a3a2a', freq=0.7)
EGG_R = Paint('#5a1a16', top='#8a2a20', dark=0.55, blotch=0.5, var='#3a1a2a', freq=2.0, smooth=True)
EGG_S = Paint('#c8b888', top='#e8dcb0', dark=0.6, blotch=0.5, var='#8a7a5a', freq=3.0, smooth=True)

def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)

# ---------------------------------------------------------------- dragon peaks
def egg_clutch():
    """A dragon's clutch: a scorched hollow ringed with basalt teeth, great dark-red eggs bedded in glowing embers, one
    hatched and broken, bones of a meal beside it."""
    k = Kit('lm_egg_clutch', seed=301)
    k.cyl(3.6, 3.2, 0.3, (0, 0, -0.15), n=16, paint=BASALT, jitter=0.08)
    k.disc(2.7, (0, 0, 0.16), n=16, paint=Paint('#2a1a14', top='#3a241a', dark=0.8, blotch=0.4))
    for i in range(14):
        a = k.r.random() * math.tau; d = k.r.random() * 2.2
        k.ball(0.18 + k.r.random() * 0.12, at(a, d, 0.16), scale=(1, 1, 0.5), paint=EMBER)
    for i, (a, d) in enumerate(((0.3, 0.6), (1.6, 1.3), (2.9, 1.1), (4.1, 1.4), (5.3, 0.9), (0.9, 1.9))):
        h = 1.0 + (i % 3) * 0.15
        k.ball(0.55, at(a, d, 0.2 + h * 0.55), scale=(1, 1, h * 1.25), rot=(k.r.uniform(-12, 12), k.r.uniform(-12, 12), 0), paint=EGG_R, sub=2)
    # (The hatched one: a cup of shell, its lid broken off beside it.)
    k.cyl(0.6, 0.45, 0.6, at(3.6, 2.0, 0.15), n=10, paint=EGG_R, cap=False, jitter=0.06)
    for j in range(4): k.ball(0.25, at(3.6 + j * 0.4, 2.6, 0.2), scale=(1, 0.7, 0.25), rot=(30, 0, j * 50), paint=EGG_R)
    for i in range(11):
        a = i / 11 * math.tau + 0.2
        k.cyl(0.55, 0.0, 1.4 + k.r.random() * 1.2, at(a, 3.6), rot=(math.sin(a) * 12, -math.cos(a) * 12, k.r.random() * 60), n=5, paint=BASALT, jitter=0.08)
    for i in range(5):
        p = Vector(at(-1.0 + i * 0.2, -3.0)); k.tube([p, p + Vector((0.7, -0.3, 0.2))], 0.07, BONE, n=4)
    k.export(OUT)

def dwarf_gate():
    """The Embervein dwarves' gate: a square door cut into a crag of basalt, its lintel and posts dressed stone carved
    with glowing runes, iron doors ajar on the dark, a squat stone dwarf with a hammer standing guard each side,
    braziers burning."""
    k = Kit('lm_dwarf_gate', seed=302)
    for x, y, r, s in ((0, 1.6, 3.4, (1.5, 0.9, 1.1)), (-3.6, 1.2, 2.4, (1, 1, 1.0)), (3.8, 1.4, 2.6, (1, 1, 0.9)), (-1.6, 3.2, 2.6, (1.2, 1, 1.2)), (2.0, 3.4, 2.8, (1.2, 1, 1.1))):
        k.rock(r, (x, y, 0), scale=s, paint=BASALT, rough=0.22, sink=0.15)
    F = Paint('#4a4644', top='#6a6460', dark=0.5, blotch=0.3)
    for s in (-1, 1): k.box((0.9, 1.2, 3.6), (s * 1.6, -0.6, 0), paint=F)
    k.box((4.4, 1.4, 1.0), (0, -0.6, 3.6), paint=F)
    k.box((3.4, 1.2, 0.5), (0, -0.6, 4.6), paint=F, taper=0.8)
    k.box((2.3, 0.2, 3.6), (0, -0.2, 0), paint=DARK)
    for s in (-1, 1): k.box((1.1, 0.14, 3.4), (s * 1.0, -0.6 - 0.35, 0), rot=(0, 0, s * 28), paint=IRON)
    for x in (-1.2, -0.6, 0, 0.6, 1.2): k.box((0.3, 0.05, 0.5), (x, -1.32, 3.85), paint=RUNE)
    for s in (-1, 1): k.box((0.3, 0.05, 1.6), (s * 1.6, -1.22, 1.0), paint=RUNE)
    # (The guardian statues: stout, bearded, hammers held down before them.)
    for s in (-1, 1):
        x = s * 3.4; y = -1.6
        k.box((1.4, 1.4, 0.7), (x, y, 0), paint=F)
        k.box((1.2, 0.9, 1.6), (x, y, 0.7), paint=STONE, taper=0.85)
        k.ball(0.5, (x, y, 2.6), scale=(1, 0.95, 1), paint=STONE)
        k.cyl(0.42, 0.05, 1.0, (x, y - 0.35, 1.8), rot=(-14, 0, 0), n=6, paint=STONE)  # (the beard)
        k.cyl(0.55, 0.5, 0.25, (x, y, 2.85), n=8, paint=STONE)
        for t in (-1, 1): k.ball(0.32, (x + t * 0.75, y, 2.1), paint=STONE)
        k.tube([(x, y - 0.7, 0.75), (x, y - 0.7, 1.9)], 0.08, STONE, n=5)
        k.box((0.7, 0.4, 0.45), (x, y - 0.7, 0.4), paint=STONE)
        k.cyl(0.35, 0.25, 0.7, (s * 2.4, -2.8, 0), n=6, paint=IRON)
        k.cyl(0.38, 0.38, 0.15, (s * 2.4, -2.8, 0.7), n=6, paint=IRON)
        k.cyl(0.3, 0.0, 0.7, (s * 2.4, -2.8, 0.8), n=6, paint=FLAME)
    k.export(OUT)

# ---------------------------------------------------------------- pirate cove
def jetty():
    """The pirates' jetty: a boardwalk of planks on piles running out over the shallows, mooring posts with rope, crates
    stacked at its foot, a lantern on a post, a skiff tied at its end."""
    k = Kit('lm_jetty', seed=303)
    for i in range(22):
        y = 3.0 - i * 0.45
        k.box((2.4 + k.r.uniform(-0.1, 0.1), 0.4, 0.08), (k.r.uniform(-0.05, 0.05), y, 0.2), rot=(0, k.r.uniform(-2, 2), k.r.uniform(-3, 3)), paint=WOOD)
    for s in (-1, 1):
        k.box((0.14, 10.2, 0.14), (s * 1.0, -2.0, 0.08), paint=WOOD_D)
        for y in (2.8, 0.2, -2.4, -5.0, -6.8):
            k.cyl(0.14, 0.13, 1.0 if y > -6 else 1.4, (s * 1.25, y, -0.3), n=6, paint=WOOD_D)
            if y < -6: k.tube([(s * 1.25, y, 0.85), (s * 1.6, y - 0.6, 0.7), (s * 2.2, y - 1.0, 0.45)], 0.03, ROPE, n=4)
    k.cyl(0.07, 0.07, 2.2, (1.25, 0.2, 0.7), n=5, paint=WOOD_D)
    k.box((0.6, 0.06, 0.06), (1.1, 0.2, 2.85), paint=WOOD_D)
    k.box((0.24, 0.24, 0.34), (0.85, 0.2, 2.45), paint=IRON); k.ball(0.09, (0.85, 0.2, 2.62), paint=FLAME)
    for x, y, z, r in ((-1.2, 4.2, 0, 10), (-0.7, 4.6, 0, -15), (-1.0, 4.4, 0.8, 30), (0.9, 4.0, 0, 5)):
        k.box((0.8, 0.8, 0.8), (x, y, z), rot=(0, 0, r), paint=Paint('#6a5034', top='#8a6c48', dark=0.5, blotch=0.35))
    k.cyl(0.4, 0.4, 0.9, (1.7, 4.6, 0), n=10, paint=WOOD)
    for z in (0.15, 0.75): k.cyl(0.42, 0.42, 0.06, (1.7, 4.6, z), n=10, paint=IRON)
    # (The skiff, tied off the end.)
    s0 = k.mark()
    k.box((1.0, 2.8, 0.5), (0, 0, -0.1), paint=WOOD_D, taper=1.25)
    k.box((0.8, 2.6, 0.1), (0, 0, 0.3), paint=WOOD)
    k.box((0.8, 0.2, 0.06), (0, 0.2, 0.4), paint=WOOD_D)
    k.group(s0, (2.6, -6.6, 0), (0, 0, 12))
    k.export(OUT)

def treasure():
    """Buried treasure dug up: a heap of sand, a chest half out of it with gold spilling, coins strewn, a shovel stuck
    in the heap, a skeleton sprawled where its digger fell, a broken spar for a marker with a rag of black flag."""
    k = Kit('lm_buried_treasure', seed=304)
    k.ball(2.4, (0.4, 1.0, -0.5), scale=(1.3, 1, 0.55), paint=SAND, sub=2, jitter=0.1)
    k.cyl(1.4, 1.2, 0.2, (-0.6, -0.8, -0.12), n=12, paint=Paint('#6a5434', dark=0.7, blotch=0.3))
    c0 = k.mark()
    k.box((1.3, 0.85, 0.65), (0, 0, 0), paint=Paint('#6a4024', top='#8a5a34', dark=0.5, blotch=0.35))
    for x in (-0.5, 0.5): k.box((0.1, 0.9, 0.7), (x, 0, 0), paint=BRASS)
    k.box((1.3, 0.85, 0.2), (0, 0.42, 0.65), rot=(-70, 0, 0), paint=Paint('#6a4024', top='#8a5a34', dark=0.5))
    k.ball(0.62, (0, 0, 0.55), scale=(1, 0.65, 0.35), paint=GOLD)
    k.group(c0, (-0.6, -0.7, 0.05), (-8, 5, 15))
    for i in range(24):
        a = k.r.random() * math.tau; d = 0.6 + k.r.random() * 1.6
        k.cyl(0.08, 0.08, 0.03, (-0.6 + math.cos(a) * d, -0.9 + math.sin(a) * d * 0.7, 0.02), rot=(k.r.uniform(-20, 20), k.r.uniform(-20, 20), 0), n=6, paint=GOLD)
    for i in range(3): k.ball(0.14, (-1.6 + i * 0.25, -1.6, 0.1), paint=Paint('#a02a40', dark=0.7, glow=('#ff3050', 0.4)))
    k.tube([(1.4, 0.6, 0.6), (1.6, 0.5, 1.8)], 0.04, WOOD, n=5); k.box((0.32, 0.05, 0.42), (1.35, 0.62, 0.2), rot=(0, 10, 0), paint=IRON)
    # (The skeleton, on its back, one arm toward the chest.)
    k.ball(0.17, (1.8, -1.4, 0.16), scale=(0.9, 1.1, 0.9), paint=BONE)
    k.tube([(1.9, -1.2, 0.1), (2.3, -0.4, 0.08)], 0.05, BONE, n=4)
    for j in range(4): k.tube([(2.0 + j * 0.1 - 0.25, -1.0 + j * 0.15, 0.1), (2.0 + j * 0.1, -1.05 + j * 0.15, 0.2), (2.0 + j * 0.1 + 0.25, -1.0 + j * 0.15, 0.1)], 0.025, BONE, n=4)
    for s in (-1, 1): k.tube([(2.3 + s * 0.1, -0.4, 0.08), (2.6 + s * 0.3, 0.4, 0.06), (2.7 + s * 0.4, 1.1, 0.06)], 0.04, BONE, n=4)
    k.tube([(1.75, -1.15, 0.12), (1.2, -1.2, 0.1), (0.5, -1.0, 0.15)], 0.03, BONE, n=4)
    k.tube([(2.4, 1.6, 0), (2.5, 1.7, 2.6)], [0.12, 0.08], WOOD_D, n=6)
    k.plane((0.9, 0.6), (2.95, 1.72, 2.2), rot=(90, 0, 4), paint=Paint('#1a1818', dark=0.8), sub=2, jitter=0.06)
    k.export(OUT)

# ---------------------------------------------------------------- haunted woods
def ruined_barn():
    """A dead farm's barn: grey boards gone gappy, the roof fallen in on one side, the loft door hanging, rotten hay heaped
    in the yard, a broken cart wheel, a pitchfork left standing."""
    k = Kit('lm_ruined_barn', seed=305)
    W, L, H = 5.0, 6.0, 3.0
    for x in (-W / 2, W / 2):
        for y in (-L / 2, 0, L / 2): k.box((0.25, 0.25, H), (x, y, 0), paint=WOOD_D)
    # (Walls of boards, some missing.)
    for x in (-W / 2, W / 2):
        for i in range(int(L / 0.36)):
            if k.r.random() < 0.18: continue
            y = -L / 2 + 0.18 + i * 0.36; h = H - (k.r.random() * 1.2 if x > 0 and y < 0 else 0)
            k.box((0.06, 0.32, h), (x, y, 0), rot=(0, k.r.uniform(-2, 2), 0), paint=WOOD_G)
    for i in range(int(W / 0.36)):
        x = -W / 2 + 0.18 + i * 0.36
        if k.r.random() < 0.15: continue
        gable = H + (W / 2 - abs(x)) * 0.8
        k.box((0.32, 0.06, gable), (x, L / 2, 0), paint=WOOD_G)
        if abs(x) > 1.1 or k.r.random() < 0.3: k.box((0.32, 0.06, gable), (x, -L / 2, 0), paint=WOOD_G)
    k.box((2.2, 0.1, 2.6), (0, -L / 2 + 0.1, 0), paint=DARK)
    k.box((1.0, 0.08, 1.6), (1.2, -L / 2 - 0.6, 0), rot=(0, 0, 50), paint=WOOD_G)  # (a door off its hinge)
    k.box((0.9, 0.06, 0.8), (0, -L / 2 - 0.04, 3.4), rot=(0, 14, 0), paint=WOOD_G)
    # (The roof: one slope whole, the other broken through.)
    pitch = math.degrees(math.atan2(W / 2 * 0.8, W / 2))
    k.box((W / 2 + 0.6, L + 0.6, 0.12), (-W / 4 - 0.15, 0, H + W / 4 * 0.8 - 0.1), rot=(0, pitch, 0), paint=Paint('#3a3836', top='#4e4a44', dark=0.6, blotch=0.4))
    for i in range(6):
        y = -L / 2 + 0.4 + i * 1.05
        if i in (2, 3): continue
        k.box((W / 2 + 0.3, 0.6, 0.1), (W / 4 + 0.1, y, H + W / 4 * 0.8 - 0.15 - (0.6 if i == 1 or i == 4 else 0)), rot=(0, -pitch - (14 if i in (1, 4) else 0), 0), paint=Paint('#3a3836', top='#4e4a44', dark=0.6, blotch=0.4))
    for y in (-L / 2, -L / 4, 0, L / 4, L / 2): k.box((0.16, 0.16, 0.16), (0, y, H + W / 2 * 0.8 - 0.1), paint=WOOD_D)
    k.box((0.16, L, 0.16), (0, 0, H + W / 2 * 0.8 - 0.1), rot=(0, 0, 0), paint=WOOD_D)
    k.box((2.0, 0.2, 0.2), (1.6, 0.4, H - 0.4), rot=(0, 40, 10), paint=WOOD_D)  # (a fallen beam)
    for x, y, r in ((-3.8, -2.0, 1.0), (-4.2, 0.2, 0.8), (3.9, 1.6, 0.9)): k.ball(r, (x, y, 0), scale=(1.2, 1, 0.75), paint=HAY, jitter=0.12)
    k.cyl(0.55, 0.55, 0.08, (3.6, -3.2, 0.25), rot=(78, 0, 30), n=10, paint=WOOD_D)
    k.tube([(-3.4, -3.6, 0), (-3.3, -3.5, 1.7)], 0.03, WOOD, n=4)
    for t in (-1, 0, 1): k.tube([(-3.3 + t * 0.08, -3.5, 1.7), (-3.3 + t * 0.1, -3.5, 2.0)], 0.015, IRON, n=3)
    k.export(OUT)

def wraith_stones():
    """Where the wraiths gather: five broken black pillars in a ring, chains hanging from them, a stone brazier in the
    middle burning with a cold spectral flame, a ring of pale runes in the ground."""
    k = Kit('lm_wraith_stones', seed=306)
    k.disc(3.8, (0, 0, 0.02), n=20, paint=Paint('#2a2a2e', top='#3a3a40', dark=0.8, blotch=0.3))
    for i in range(12):
        a = i / 12 * math.tau
        k.box((0.9, 0.1, 0.03), at(a, 2.9, 0.03), rot=(0, 0, math.degrees(a) + 90), paint=SPECTRE)
    P = Paint('#24242a', top='#3e3e48', dark=0.5, blotch=0.35, var='#2a3030', freq=0.8)
    for i in range(5):
        a = i / 5 * math.tau + 0.6; h = 3.6 - (i % 3) * 0.9
        x, y, _ = at(a, 4.0)
        k.box((0.8, 0.8, 0.4), (x, y, 0), paint=P)
        k.cyl(0.32, 0.3, h, (x, y, 0.4), n=8, paint=P, jitter=0.04)
        k.cyl(0.36, 0.2, 0.4, (x, y, 0.4 + h), rot=(k.r.uniform(-20, 20), k.r.uniform(-20, 20), 0), n=8, paint=P, jitter=0.1)
        if i % 2 == 0: k.tube([(x, y, h - 0.2), at(a, 3.3, h - 1.4), at(a, 2.9, h - 1.0)], 0.04, CHAIN, n=4)
        if i == 3: k.box((0.7, 0.7, 2.0), at(a + 0.3, 4.6), rot=(80, 0, math.degrees(a)), paint=P)
    k.cyl(0.7, 0.5, 0.9, (0, 0, 0), n=8, paint=P)
    k.cyl(0.9, 0.9, 0.3, (0, 0, 0.9), n=8, paint=P)
    k.cyl(0.6, 0.0, 1.5, (0, 0, 1.2), n=7, paint=SPECTRE)
    for j in range(3): k.cyl(0.22, 0.0, 0.8, at(j * 2.1, 0.45, 1.2), n=5, paint=SPECTRE)
    for i in range(6):
        a = k.r.random() * math.tau; d = 1.5 + k.r.random() * 1.5
        k.ball(0.17, at(a, d, 0.1), scale=(0.9, 1.1, 0.95), paint=BONE)
    k.export(OUT)

# ---------------------------------------------------------------- Moonwood
def fel_circle():
    """The satyrs' fel circle: white night-elf stones toppled and stained, a horned brazier of black iron burning green,
    a fel sigil cracked into the ground, a tree twisted dead beside it, goat skulls on stakes."""
    k = Kit('lm_fel_circle', seed=307)
    k.disc(3.6, (0, 0, 0.02), n=20, paint=Paint('#1e2418', top='#2e3424', dark=0.8, blotch=0.4))
    for i in range(7):
        a1, a2 = i / 7 * math.tau, (i + 3) / 7 * math.tau
        p, q = Vector(at(a1, 2.6, 0.04)), Vector(at(a2, 2.6, 0.04))
        k.box(((q - p).length, 0.1, 0.03), ((p + q) / 2).to_tuple(), rot=(0, 0, math.degrees(math.atan2(q.y - p.y, q.x - p.x))), paint=FEL)
    for i in range(6):
        a = i / 6 * math.tau + 0.4; x, y, _ = at(a, 4.2)
        if i in (1, 4):
            k.box((0.7, 0.7, 2.2), (x, y, 0.3), rot=(84, 0, math.degrees(a) + 30), paint=MOONSTONE)  # (toppled)
        else:
            k.box((0.8, 0.8, 2.8 - (i % 2) * 0.8), (x, y, -0.1), rot=(k.r.uniform(-8, 8), k.r.uniform(-8, 8), math.degrees(a)), paint=MOONSTONE, taper=0.8)
            k.box((0.5, 0.05, 0.8), at(a, 3.78, 1.0), rot=(0, 0, math.degrees(a) + 90), paint=FEL)
        k.ball(0.5, (x, y, 0), scale=(1.2, 1, 0.5), paint=FELSTONE)
    k.cyl(0.55, 0.35, 0.8, (0, 0, 0), n=6, paint=IRON)
    k.cyl(0.8, 0.6, 0.4, (0, 0, 0.8), n=6, paint=IRON)
    for j in range(4):
        a = j / 4 * math.tau + 0.4
        k.tube([at(a, 0.7, 1.1), at(a, 1.0, 1.5), at(a, 0.8, 1.9)], [0.1, 0.07, 0.01], IRON, n=5)
    k.cyl(0.55, 0.0, 1.4, (0, 0, 1.15), n=7, paint=FEL)
    k.tube([(-2.8, 2.4, 0), (-2.6, 2.2, 2.2), (-2.0, 1.8, 3.4), (-1.2, 1.6, 4.0)], [0.4, 0.28, 0.16, 0.03], BARK_P, n=6, twist=0.3)
    for a, z, L in ((2.2, 2.4, 1.6), (4.0, 3.0, 1.4), (0.8, 3.4, 1.2)):
        k.tube([(-2.6, 2.2, z), (-2.6 + math.cos(a) * L * 0.6, 2.2 + math.sin(a) * L * 0.6, z + 0.5), (-2.6 + math.cos(a) * L, 2.2 + math.sin(a) * L, z + 0.3)], [0.1, 0.06, 0.01], BARK_P, n=4)
    for x, y in ((2.6, -2.6), (-2.4, -3.0)):
        k.tube([(x, y, 0), (x, y, 1.7)], 0.05, WOOD_D, n=4)
        k.ball(0.2, (x, y - 0.05, 1.8), scale=(0.8, 1.3, 0.8), paint=BONE)
        for s in (-1, 1): k.tube([(x + s * 0.12, y, 1.9), (x + s * 0.3, y + 0.1, 2.1), (x + s * 0.35, y - 0.1, 2.3)], [0.05, 0.03, 0.005], Paint('#2a2420', dark=0.7, smooth=True), n=4)
    k.export(OUT)

def sentinel_tower():
    """A night elf sentinel tower: a slender shaft of white stone on a round plinth, a balcony ring near its top under a
    sweeping violet roof that curls up at its points like a crescent, moon lanterns, an arched door."""
    k = Kit('lm_sentinel_tower', seed=308)
    k.cyl(2.6, 2.4, 0.4, (0, 0, 0), n=12, paint=MOONSTONE)
    k.cyl(2.0, 1.9, 0.3, (0, 0, 0.4), n=12, paint=MOONSTONE)
    k.cyl(1.6, 1.15, 6.5, (0, 0, 0.7), n=10, paint=MOONSTONE, rings=4)
    for z in (2.4, 4.4): k.cyl(1.5 - (z - 0.7) * 0.07, 1.5 - (z - 0.7) * 0.07, 0.18, (0, 0, z), n=10, paint=VIOLET)
    k.box((1.0, 0.3, 1.8), (0, -1.5, 0.7), paint=DARK); k.cyl(0.5, 0.5, 0.3, (0, -1.5, 2.5), rot=(90, 0, 0), n=10, paint=DARK)
    for z in (3.4, 5.4): k.box((0.3, 0.2, 0.6), (0, -1.3 + (z - 3.4) * 0.05, z), paint=MOONGLOW)
    # (The balcony and its rail, the curved roof, the spire.)
    k.cyl(2.2, 2.0, 0.3, (0, 0, 7.0), n=14, paint=MOONSTONE)
    for i in range(14):
        a = i / 14 * math.tau
        k.cyl(0.06, 0.06, 0.7, at(a, 2.0, 7.3), n=4, paint=MOONSTONE)
    k.cyl(2.05, 2.05, 0.08, (0, 0, 8.0), n=14, paint=MOONSTONE, cap=False)
    k.cyl(1.05, 1.0, 1.4, (0, 0, 7.3), n=10, paint=MOONSTONE)
    k.cyl(2.8, 0.2, 1.8, (0, 0, 8.6), n=8, paint=VIOLET)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        k.tube([at(a, 0.6, 9.4), at(a, 2.2, 8.7), at(a, 3.0, 8.9), at(a, 3.2, 9.5)], [0.22, 0.16, 0.08, 0.01], VIOLET, n=5)
    k.cyl(0.12, 0.0, 1.6, (0, 0, 10.3), n=6, paint=MOONSTONE)
    k.tube([(-0.35, 0, 11.6), (-0.1, 0, 12.0), (0.25, 0, 11.95), (0.4, 0, 11.6)], [0.03, 0.08, 0.06, 0.01], MOONGLOW, n=5)  # (the crescent)
    for s in (-1, 1):
        k.cyl(0.08, 0.08, 1.6, (s * 1.8, -2.4, 0), n=5, paint=MOONSTONE)
        k.tube([(s * 1.8, -2.4, 1.6), (s * 1.8, -2.65, 1.9)], 0.04, MOONSTONE, n=4)
        k.ball(0.18, (s * 1.8, -2.75, 1.75), scale=(1, 1, 1.3), paint=MOONGLOW)
    k.export(OUT)

# ---------------------------------------------------------------- wild plains
def caravan():
    """A caravan the centaurs fell on: a wagon tipped on its side, its canvas torn off the hoops, a wheel broken away,
    crates and sacks spilled across the grass, arrows standing in the ground and the boards."""
    k = Kit('lm_caravan', seed=309)
    w0 = k.mark()
    k.box((2.0, 4.2, 0.12), (0, 0, 0.6), paint=WOOD)
    for s in (-1, 1): k.box((0.1, 4.2, 0.7), (s * 0.95, 0, 0.7), paint=WOOD)
    k.box((2.0, 0.1, 0.7), (0, -2.05, 0.7), paint=WOOD)
    for i in range(4):
        y = -1.6 + i * 1.05
        k.tube([(-1.0, y, 1.3), (-0.8, y, 2.2), (0, y, 2.5), (0.8, y, 2.2), (1.0, y, 1.3)], 0.04, WOOD_D, n=4)
    k.plane((1.6, 2.2), (0.55, 1.0, 2.3), rot=(0, 40, 0), paint=CANVAS, sub=3, sag=0.2, jitter=0.06)
    for s in (-1, 1): k.cyl(0.55, 0.55, 0.1, (s * 1.05 - (0.05 if s < 0 else 0), -1.3, 0.55), rot=(0, 90, 0), n=10, paint=WOOD_D)
    k.cyl(0.55, 0.55, 0.1, (1.0, 1.4, 0.55), rot=(0, 90, 0), n=10, paint=WOOD_D)
    k.box((0.12, 2.4, 0.12), (0, -3.2, 0.5), paint=WOOD_D)
    k.group(w0, (0, 0, -0.35), (6, 14, 20))  # (down on the corner whose wheel came off)
    k.cyl(0.55, 0.55, 0.1, (-2.6, -1.4, 0.0), rot=(0, 0, 0), n=10, paint=WOOD_D)
    for x, y, r in ((2.4, -1.6, 20), (2.8, -0.6, -10), (3.2, 1.2, 45), (-2.4, 1.6, 5)):
        k.box((0.7, 0.7, 0.6), (x, y, 0), rot=(0, 0, r), paint=Paint('#6a5034', top='#8a6c48', dark=0.5, blotch=0.35))
    k.box((0.6, 0.6, 0.55), (2.6, -1.1, 0.6), rot=(0, 0, 70), paint=Paint('#6a5034', top='#8a6c48', dark=0.5, blotch=0.35))
    for x, y in ((1.8, 2.6), (2.4, 2.4), (-1.8, -2.6), (-1.2, -2.9)): k.ball(0.4, (x, y, 0.2), scale=(1, 0.8, 0.6), paint=SACK)
    for i in range(12):
        x, y = k.r.uniform(-3.5, 3.5), k.r.uniform(-3.5, 3.5)
        if abs(x) < 1.6 and abs(y) < 2.4: continue
        tilt = (k.r.uniform(-30, 30), k.r.uniform(-30, 30), 0)
        k.cyl(0.02, 0.02, 0.8, (x, y, 0), rot=tilt, n=3, paint=WOOD)
        k.ball(0.06, (x, y, 0), paint=FEATHER)
    k.export(OUT)

def burial_mound():
    """The centaurs' barrow: a long grassy mound ringed by standing stones, its mouth closed with a great slab, war
    spears planted along its crest hung with feathers, a horned skull on a pole before it."""
    k = Kit('lm_burial_mound', seed=310)
    k.ball(3.6, (0, 0.8, -0.6), scale=(1.1, 1.3, 0.62), paint=GRASS, sub=2, jitter=0.15)
    k.box((1.6, 0.6, 1.8), (0, -3.6, 0), paint=STONE, taper=0.9, jitter=0.04)
    for s in (-1, 1): k.box((0.7, 0.8, 2.3), (s * 1.1, -3.6, 0), paint=STONE, taper=0.85)
    k.box((3.2, 0.9, 0.6), (0, -3.6, 2.1), paint=STONE)
    for i in range(10):
        a = i / 10 * math.tau + 0.3
        if abs(math.sin(a) + 1) < 0.25: continue
        x, y = math.cos(a) * 5.0, 0.8 + math.sin(a) * 5.6
        k.box((0.7, 0.5, 1.8 + (i % 3) * 0.5), (x, y, -0.1), rot=(k.r.uniform(-6, 6), k.r.uniform(-6, 6), math.degrees(a)), paint=STONE, taper=0.75, jitter=0.05)
    for i in range(5):
        y = -1.8 + i * 1.3; z = 1.5 - abs(y - 0.8) * 0.25
        k.tube([(k.r.uniform(-0.3, 0.3), y, z - 0.4), (0, y, z + 1.8)], 0.04, WOOD_D, n=4)
        k.cyl(0.07, 0.0, 0.3, (0, y, z + 1.8), n=4, paint=IRON)
        k.tube([(0, y, z + 1.6), (0.15, y, z + 1.3)], [0.05, 0.01], FEATHER, n=3, flat=(1, 0.3))
    k.tube([(0, -5.6, 0), (0, -5.6, 2.4)], 0.07, WOOD_D, n=5)
    k.ball(0.3, (0, -5.75, 2.4), scale=(0.9, 1.4, 0.8), paint=BONE)
    for s in (-1, 1): k.tube([(s * 0.2, -5.6, 2.55), (s * 0.55, -5.6, 2.7), (s * 0.7, -5.7, 3.05)], [0.07, 0.05, 0.01], BONE, n=4)
    k.export(OUT)

# ---------------------------------------------------------------- the cave
def crystals():
    """A crystal outcrop the rockcallers draw on: great violet and blue crystals breaking out of a rock mass, shards
    scattered round it, glowing."""
    k = Kit('lm_crystals', seed=311)
    for x, y, r in ((0, 0.6, 1.8), (-1.6, 1.2, 1.3), (1.5, 1.0, 1.4), (0.4, 2.2, 1.2)): k.rock(r, (x, y, 0), scale=(1.2, 1, 0.7), paint=CAVEROCK)
    for i, (x, y, h, r, tx, ty, p) in enumerate(((0, 0.4, 4.2, 0.55, 0, 0, CRYSTAL), (-0.9, 0.6, 3.0, 0.42, -18, 8, CRYSTAL_B), (0.9, 0.2, 2.8, 0.4, 14, -10, CRYSTAL), (-0.3, 1.4, 3.4, 0.45, -6, 18, CRYSTAL_B),
                                                  (1.6, 1.4, 2.2, 0.35, 24, 12, CRYSTAL_B), (-1.8, 1.6, 2.0, 0.32, -26, 14, CRYSTAL), (0.6, -0.8, 1.6, 0.3, 10, -28, CRYSTAL_B), (-1.2, -0.4, 1.3, 0.26, -22, -24, CRYSTAL))):
        k.cyl(r, r * 0.85, h * 0.78, (x, y, 0.3), rot=(tx, ty, i * 17), n=6, paint=p)
        top = Vector((0, 0, h * 0.78)); top.rotate(__import__('mathutils').Euler((math.radians(tx), math.radians(ty), math.radians(i * 17))))
        k.cyl(r * 0.85, 0.0, h * 0.25, (x + top.x, y + top.y, 0.3 + top.z), rot=(tx, ty, i * 17), n=6, paint=p)
    for i in range(10):
        a = k.r.random() * math.tau; d = 2.6 + k.r.random() * 1.6
        k.cyl(0.12, 0.0, 0.5 + k.r.random() * 0.4, at(a, d), rot=(k.r.uniform(-30, 30), k.r.uniform(-30, 30), 0), n=5, paint=CRYSTAL if i % 2 else CRYSTAL_B)
    k.export(OUT)

def kobold_camp():
    """The kobolds' candle camp: a lean-to of planks against a boulder, a great heap of melted wax and candles on a flat
    rock (their pride), sacks and a crate, picks stood against the rock, a mine lamp hung on a post."""
    k = Kit('lm_kobold_camp', seed=312)
    k.rock(1.7, (0, 2.7, 0), scale=(1.4, 1, 0.95), paint=CAVEROCK)
    for i in range(6):
        x = -2.0 + i * 0.6
        k.box((0.5, 0.08, 2.6), (x, 0.2, 0), rot=(-34, 0, k.r.uniform(-3, 3)), paint=WOOD if i % 2 else WOOD_D)
    k.box((3.8, 0.15, 0.15), (-0.5, 1.0, 2.1), paint=WOOD_D)
    k.box((1.6, 0.8, 0.12), (-0.6, -0.2, 0), paint=Paint('#5a4a30', dark=0.6))  # (a bed of sacking)
    k.cyl(1.2, 1.0, 0.5, (2.2, -1.4, 0), n=9, paint=CAVEROCK, jitter=0.06)
    k.ball(0.9, (2.2, -1.4, 0.5), scale=(1, 1, 0.55), paint=WAX, sub=2, jitter=0.06)
    for i in range(13):
        a = k.r.random() * math.tau; d = k.r.random() * 0.8
        x, y = 2.2 + math.cos(a) * d, -1.4 + math.sin(a) * d
        z = 0.5 + 0.5 * math.sqrt(max(0, 1 - (d / 0.9) ** 2)) - 0.05; h = 0.2 + k.r.random() * 0.4
        k.cyl(0.07, 0.07, h, (x, y, z), n=5, paint=WAX)
        k.ball(0.05, (x, y, z + h + 0.06), scale=(1, 1, 1.7), paint=FLAME)
    for i in range(6):
        a = i / 6 * math.tau; d = 1.3
        k.tube([(2.2 + math.cos(a) * 1.0, -1.4 + math.sin(a) * 1.0, 0.5), (2.2 + math.cos(a) * d, -1.4 + math.sin(a) * d, 0.1)], [0.08, 0.03], WAX, n=4)
    for x, y in ((-2.6, -1.0), (-2.2, -1.5)): k.ball(0.38, (x, y, 0.2), scale=(1, 0.8, 0.65), paint=SACK)
    k.box((0.7, 0.7, 0.6), (-3.2, -0.2, 0), rot=(0, 0, 18), paint=Paint('#6a5034', top='#8a6c48', dark=0.5, blotch=0.35))
    for x in (0.9, 1.3):
        k.tube([(x, 0.9, 0), (x + 0.1, 1.2, 1.3)], 0.03, WOOD, n=4)
        k.tube([(x - 0.35, 1.25, 1.3), (x + 0.1, 1.2, 1.4), (x + 0.5, 1.2, 1.25)], [0.01, 0.05, 0.01], IRON, n=4)
    k.tube([(-3.0, -2.2, 0), (-3.0, -2.2, 2.2), (-2.6, -2.3, 2.3)], 0.05, WOOD_D, n=4)
    k.box((0.2, 0.2, 0.3), (-2.6, -2.3, 1.85), paint=IRON); k.ball(0.07, (-2.6, -2.3, 2.0), paint=FLAME)
    k.export(OUT)

# ---------------------------------------------------------------- the graveyard
def angel_statue():
    """A weeping angel over a noble grave: a stepped plinth, a robed figure with its head bowed in its hands and its
    wings half spread, stone benches and urns either side, a low railing round it."""
    k = Kit('lm_angel_statue', seed=313)
    k.box((3.2, 3.2, 0.3), (0, 0, 0), paint=CRYPT); k.box((2.4, 2.4, 0.35), (0, 0, 0.3), paint=CRYPT); k.box((1.5, 1.5, 1.2), (0, 0, 0.65), paint=CRYPT, taper=0.9)
    k.box((1.0, 0.05, 0.4), (0, -0.72, 1.0), paint=Paint('#4a4850', dark=0.6))
    A = Paint('#9a98a0', top='#c8c6cc', dark=0.5, blotch=0.3, var='#8a9a88', freq=0.9)
    k.cyl(0.55, 0.3, 1.8, (0, 0, 1.85), n=10, paint=A, jitter=0.03)
    k.cyl(0.3, 0.22, 0.5, (0, 0, 3.65), n=8, paint=A)
    k.ball(0.24, (0, -0.12, 4.15), scale=(0.9, 1, 1.05), rot=(28, 0, 0), paint=A)
    for s in (-1, 1):
        k.tube([(s * 0.3, 0, 3.95), (s * 0.35, -0.3, 3.7), (s * 0.12, -0.38, 4.05)], 0.08, A, n=5)
        k.tube([(s * 0.2, 0.25, 3.8), (s * 0.9, 0.55, 4.3), (s * 1.5, 0.6, 4.1), (s * 1.6, 0.5, 3.0), (s * 1.1, 0.35, 2.4)], [0.12, 0.2, 0.18, 0.12, 0.02], A, n=6, flat=(1.0, 0.25))
    for s in (-1, 1):
        k.box((0.5, 1.6, 0.12), (s * 2.6, 0, 0.45), paint=CRYPT)
        for y in (-0.6, 0.6): k.box((0.4, 0.2, 0.45), (s * 2.6, y, 0), paint=CRYPT)
        k.cyl(0.25, 0.2, 0.5, (s * 1.4, -1.4, 0.3), n=8, paint=CRYPT)
        k.ball(0.3, (s * 1.4, -1.4, 0.95), scale=(1, 1, 0.9), paint=CRYPT)
    for i in range(16):
        a = i / 16 * math.tau
        if abs(math.sin(a) + 1) < 0.1: continue
        x, y = math.cos(a) * 3.6, math.sin(a) * 3.6
        k.cyl(0.04, 0.04, 0.9, (x, y, 0), n=4, paint=IRON); k.cyl(0.06, 0.0, 0.15, (x, y, 0.9), n=4, paint=IRON)
    k.tube([at(a, 3.6, 0.75) for a in [math.tau * (i / 16) for i in range(-3, 12)]], 0.03, IRON, n=4, cap=True)
    k.export(OUT)

def gravedigger():
    """The gravedigger's yard: a little stone shed under a slate roof, three graves dug open with their earth heaped
    beside them, coffins waiting, a shovel in the heap, a lantern on a hook, a barrow."""
    k = Kit('lm_gravedigger', seed=314)
    k.box((3.0, 2.4, 2.2), (0, 1.6, 0), paint=CRYPT, jitter=0.03)
    k.box((1.0, 0.1, 1.7), (-0.6, 0.39, 0), paint=DARK)
    k.box((0.5, 0.1, 0.5), (0.8, 0.39, 1.2), paint=Paint('#ffcf70', dark=1.0, glow=('#ffb040', 0.8)))
    for s in (-1, 1): k.box((3.6, 1.6, 0.12), (0, 1.6 + s * 0.65, 2.25), rot=(s * -32, 0, 0), paint=SLATE)
    for s in (-1, 1): k.box((0.1, 2.4, 0.9), (s * 1.5, 1.6, 2.2), taper=0.05, paint=CRYPT)
    k.cyl(0.18, 0.18, 0.8, (1.1, 2.2, 2.3), n=6, paint=CRYPT)
    for i, x in enumerate((-2.6, -0.4, 1.8)):
        y = -2.0
        k.box((0.9, 2.0, 0.05), (x, y, 0.01), paint=DARK)
        k.ball(0.75, (x + 0.85, y, 0), scale=(0.7, 1.3, 0.55), paint=EARTH, jitter=0.08)
        k.box((0.5, 0.25, 0.7), (x, y + 1.15, 0), paint=CRYPT, taper=0.85)
    k.tube([(2.75, -2.0, 0.2), (2.9, -2.2, 1.5)], 0.035, WOOD, n=4); k.box((0.28, 0.05, 0.36), (2.72, -1.98, 0.1), rot=(0, 10, 0), paint=IRON)
    for x, y, r in ((-3.4, 0.6, 80), (2.6, 0.4, 100)):
        k.box((0.75, 2.0, 0.5), (x, y, 0), rot=(0, 0, r), paint=Paint('#4a3424', top='#5e4430', dark=0.5), taper=0.85)
    k.box((0.8, 1.2, 0.4), (-1.9, 0.0, 0.3), rot=(0, 0, 20), paint=WOOD)
    k.cyl(0.3, 0.3, 0.06, (-1.9 + 0.2, -0.65, 0.3), rot=(90, 0, 20), n=8, paint=WOOD_D)
    k.export(OUT)

# ---------------------------------------------------------------- the swamp
def mangrove():
    """A great mangrove: its trunk held up off the mire on arching roots you can see between, a wide canopy dripping
    with moss, a hollow in its heart."""
    k = Kit('lm_mangrove', seed=315)
    for i in range(9):
        a = i / 9 * math.tau + k.r.uniform(-0.2, 0.2); d = 3.2 + k.r.random() * 0.8
        k.tube([at(a, d, -0.2), at(a, d * 0.8, 1.2), at(a, d * 0.45, 2.2), at(a, 0.4, 2.8)], [0.2, 0.22, 0.28, 0.4], BARK, n=6)
    k.tube([(0, 0, 2.4), (0.2, 0.1, 4.5), (0, 0, 6.5)], [0.95, 0.75, 0.55], BARK, n=9)
    k.box((0.7, 0.2, 1.0), (0, -0.85, 3.2), paint=DARK)
    for a, L, z in ((0.3, 3.4, 6.0), (1.9, 3.0, 6.4), (3.4, 3.6, 5.8), (4.9, 3.0, 6.2)):
        k.tube([(0, 0, z - 0.5), at(a, L * 0.6, z + 0.6), at(a, L, z + 0.8)], [0.35, 0.2, 0.08], BARK, n=6)
    for a, d, z, r in ((0, 0, 7.4, 2.8), (0.3, 3.0, 7.0, 2.0), (1.9, 2.8, 7.3, 2.1), (3.4, 3.2, 6.8, 2.2), (4.9, 2.8, 7.1, 1.9)):
        k.ball(r, at(a, d, z), scale=(1.1, 1.1, 0.55), paint=LEAF, jitter=0.25)
    for i in range(14):
        a = k.r.random() * math.tau; d = 1.5 + k.r.random() * 2.5; z = 6.2 + k.r.random() * 0.6
        k.tube([at(a, d, z), at(a + 0.05, d, z - 1.2 - k.r.random() * 1.2)], [0.08, 0.01], MOSS, n=3)
    k.export(OUT)

def ooze_pit():
    """A bubbling ooze pit: a hollow in the mire full of green-glowing slime, swelling into bubbles, a rim of black mud
    and stones, bones and a drowned cart sinking in it."""
    k = Kit('lm_ooze_pit', seed=316)
    k.cyl(4.2, 3.6, 0.35, (0, 0, -0.1), n=18, paint=MUD, jitter=0.12)
    k.disc(3.4, (0, 0, 0.27), n=18, paint=OOZE)
    for i in range(9):
        a = k.r.random() * math.tau; d = k.r.random() * 2.8; r = 0.15 + k.r.random() * 0.35
        k.ball(r, at(a, d, 0.2), scale=(1, 1, 0.8), paint=OOZE, sub=2)
    for i in range(9):
        a = i / 9 * math.tau + k.r.uniform(-0.2, 0.2)
        k.rock(0.5 + k.r.random() * 0.4, at(a, 4.1), paint=Paint('#3a3a32', top='#5a5a48', dark=0.5, blotch=0.4))
    k.box((1.4, 0.9, 0.5), (1.3, 1.0, -0.05), rot=(22, -14, 30), paint=WOOD_D)
    k.cyl(0.45, 0.45, 0.08, (2.0, 0.3, 0.2), rot=(60, 0, 30), n=8, paint=WOOD_D)
    for i in range(5):
        p = Vector(at(k.r.random() * math.tau, 1.0 + k.r.random() * 2.0, 0.15))
        k.tube([p, p + Vector((k.r.uniform(-0.3, 0.3), k.r.uniform(-0.3, 0.3), 0.5))], 0.06, BONE, n=4)
    k.ball(0.22, (-1.2, -1.0, 0.3), scale=(0.9, 1.1, 0.95), paint=BONE)
    k.export(OUT)

# ---------------------------------------------------------------- the snowfields
def ice_spire():
    """A crown of ice: great jagged shards of blue ice bursting up out of a frozen rock, snow drifted round its foot,
    smaller shards scattered."""
    k = Kit('lm_ice_spire', seed=317)
    k.rock(2.0, (0, 0.4, 0), scale=(1.3, 1.1, 0.6), paint=ICEROCK)
    for i, (x, y, h, r, tx, ty) in enumerate(((0, 0.3, 6.0, 0.7, 0, 0), (-1.1, 0.6, 4.2, 0.55, -18, 6), (1.2, 0.2, 4.6, 0.6, 16, -8), (0.2, 1.4, 3.6, 0.5, 4, 20),
                                               (-0.6, -0.8, 2.6, 0.4, -10, -24), (1.0, -0.9, 2.0, 0.35, 20, -22), (-1.8, -0.2, 1.8, 0.35, -30, -4))):
        k.cyl(r, 0.0, h, (x, y, 0), rot=(tx, ty, i * 23), n=5, paint=ICE, jitter=0.05)
    for i in range(8):
        a = k.r.random() * math.tau; d = 2.6 + k.r.random() * 1.8
        k.cyl(0.25, 0.0, 0.8 + k.r.random() * 0.8, at(a, d), rot=(k.r.uniform(-25, 25), k.r.uniform(-25, 25), 0), n=4, paint=ICE)
    for a in (0.5, 2.2, 3.9, 5.4): k.ball(1.3, at(a, 2.2, -0.3), scale=(1.3, 1, 0.4), paint=SNOW, sub=2)
    k.export(OUT)

def gnome_drill():
    """The leper gnomes' drilling rig: a tower of girders over a great drill bit screwed into the snow, a boiler on legs
    piping into it, a heap of leaking barrels glowing green, cogs and scrap strewn."""
    k = Kit('lm_gnome_drill', seed=318)
    for a in (0.8, 0.8 + math.tau / 3, 0.8 + 2 * math.tau / 3):
        k.tube([at(a, 2.0, 0), (0, 0, 5.4)], 0.12, IRON, n=5)
        k.tube([at(a, 1.3, 1.8), at(a + math.tau / 3, 1.3, 1.8)], 0.06, IRON, n=4)
    k.cyl(0.5, 0.5, 0.5, (0, 0, 5.0), n=10, paint=BRASS)
    k.cyl(0.12, 0.12, 3.6, (0, 0, 1.4), n=6, paint=IRON)
    k.cyl(0.55, 0.55, 0.6, (0, 0, 1.0), n=10, paint=BRASS)
    k.cyl(0.4, 0.0, 1.3, (0, 0, -0.3), n=8, paint=Paint('#6a6e74', top='#9aa0a8', dark=0.5), jitter=0.0)
    k.tube([at(t * 2.0, 0.42 - t * 0.04, -0.2 + t * 0.12) for t in range(9)], 0.05, IRON, n=4)
    k.ball(0.9, (0, 0, -0.3), scale=(1.4, 1.4, 0.4), paint=Paint('#5a5048', top='#7a6e60', dark=0.6))
    # (The boiler.)
    k.cyl(0.8, 0.8, 2.0, (2.4, 1.6, 0.8), rot=(0, 90, 30), n=12, paint=Paint('#5a6a7a', top='#7a8a9a', dark=0.5, blotch=0.3))
    for x in (2.0, 2.8):
        for s in (-1, 1): k.cyl(0.06, 0.06, 0.8, (x, 1.6 + s * 0.5, 0), n=4, paint=IRON)
    k.cyl(0.18, 0.12, 1.2, (2.6, 1.9, 1.4), n=6, paint=IRON)
    k.tube([(1.8, 1.2, 1.0), (1.0, 0.6, 1.4), (0.4, 0.2, 1.3)], 0.1, BRASS, n=6)
    for x, y, z, tilt in ((-2.0, 1.2, 0, 0), (-2.6, 0.6, 0, 0), (-2.3, 0.9, 0.85, 0), (-1.8, -0.4, 0.35, 85)):
        k.cyl(0.35, 0.35, 0.8, (x, y, z), rot=(tilt, 0, 20), n=10, paint=Paint('#4a5a3a', top='#6a7a4a', dark=0.5, blotch=0.4))
        k.disc(0.3, (x, y, z + 0.81) if not tilt else (x, y - 0.4, z + 0.35), n=10, paint=RAD, rot=(tilt, 0, 20))
    k.ball(0.6, (-1.6, -1.2, 0.02), scale=(1.4, 1, 0.06), paint=RAD)
    for i in range(3):
        a = k.r.random() * math.tau
        k.cyl(0.4, 0.4, 0.12, at(a, 3.2), rot=(k.r.uniform(0, 70), 0, k.r.random() * 90), n=10, paint=BRASS)
    k.export(OUT)

# ---------------------------------------------------------------- the jungle
def idol_head():
    """A fallen troll god's head: a vast carved stone head, tusked and heavy-browed, toppled on its side and sunk into the
    jungle floor, moss on it and vines hanging, its eyes once inlaid with jade."""
    k = Kit('lm_idol_head', seed=319)
    h0 = k.mark()
    k.box((3.0, 2.6, 3.6), (0, 0, 0), paint=JUNGLESTONE, taper=0.9, jitter=0.06)
    k.box((3.4, 1.0, 0.6), (0, -1.1, 2.4), paint=JUNGLESTONE, jitter=0.04)  # (the brow)
    k.box((0.8, 1.4, 1.6), (0, -1.6, 0.9), paint=JUNGLESTONE, taper=0.7)  # (the nose)
    for s in (-1, 1):
        k.box((0.7, 0.3, 0.45), (s * 0.85, -1.35, 2.0), paint=Paint('#2a9a6a', dark=0.8, glow=('#30c080', 0.6)))
        k.tube([(s * 0.9, -1.4, 0.4), (s * 1.2, -2.0, 0.6), (s * 1.3, -2.3, 1.3)], [0.22, 0.15, 0.02], Paint('#b0a888', top='#d8d0b0', dark=0.5), n=6)
        k.box((0.6, 1.6, 2.0), (s * 1.75, 0.2, 1.0), rot=(0, s * 10, 0), paint=JUNGLESTONE, taper=0.5)  # (ears)
    k.box((2.4, 0.5, 0.4), (0, -1.4, 0.15), paint=DARK)
    k.box((3.2, 2.8, 0.9), (0, 0.1, 3.6), paint=JUNGLESTONE, taper=0.7)  # (the headdress)
    for x in (-1.2, 0, 1.2): k.box((0.6, 0.4, 1.4), (x, -0.8, 3.8), paint=JUNGLESTONE, taper=0.4)
    k.group(h0, (0, 0, -0.9), (-10, 9, 12))  # (sunk to its chin, leaning)
    for x, y, z in ((0.3, 0.4, 3.6), (-1.0, 0.6, 3.3), (1.2, -0.2, 3.1)): k.ball(0.75, (x, y, z), scale=(1.3, 1.1, 0.3), paint=MOSS, jitter=0.08)
    for i in range(6):
        x = k.r.uniform(-1.4, 1.4)
        k.tube([(x, -1.0, 3.1), (x + 0.05, -1.5, 2.6), (x + 0.1, -1.55, 1.6 + k.r.random() * 0.6)], [0.05, 0.04, 0.02], LEAF, n=3)
    for a in (2.2, 3.4, 4.4): k.rock(0.6, at(a, 3.6), paint=JUNGLESTONE)
    k.export(OUT)

def tar_pit():
    """A tar pit: a black glossy pool in a crust of dried mud, a great beast's ribs and skull sinking in it, bubbles
    swelling, ferns at its edge."""
    k = Kit('lm_tar_pit', seed=320)
    k.cyl(4.4, 3.8, 0.3, (0, 0, -0.1), n=18, paint=Paint('#5a4a34', top='#6e5c40', dark=0.6, blotch=0.4), jitter=0.12)
    k.disc(3.5, (0, 0, 0.21), n=18, paint=TAR)
    for i in range(7):
        a = k.r.random() * math.tau; d = k.r.random() * 2.8
        k.ball(0.15 + k.r.random() * 0.25, at(a, d, 0.2), scale=(1, 1, 0.6), paint=TAR, sub=2)
    spine = [Vector((-2.4 + t * 0.6, 0.6 + math.sin(t * 0.5) * 0.3, 0.6 - abs(t - 4) * 0.08)) for t in range(9)]
    k.tube(spine, [0.18] * 9, BONE, n=6)
    for i, p in enumerate(spine[1:7]):
        for s in (-1, 1):
            k.tube([p, p + Vector((0.1, s * 0.9, 0.3)), p + Vector((0.15, s * 1.4, -0.3)), p + Vector((0.2, s * 1.3, -0.9))], [0.08, 0.07, 0.06, 0.04], BONE, n=4)
    k.ball(0.6, (-3.0, 0.3, 0.45), scale=(1.5, 0.8, 0.7), rot=(0, -20, 10), paint=BONE)
    k.tube([(-3.6, 0.1, 0.3), (-4.0, -0.1, 0.1)], [0.25, 0.15], BONE, n=5)
    for i in range(6):
        a = k.r.random() * math.tau; d = 4.2
        for j in range(5):
            b = j / 5 * math.tau
            k.tube([at(a, d, 0), (math.cos(a) * d + math.cos(b) * 0.7, math.sin(a) * d + math.sin(b) * 0.7, 0.6)], [0.05, 0.01], LEAF, n=3, flat=(1, 0.3))
    k.export(OUT)

# ---------------------------------------------------------------- the desert
def oasis():
    """An oasis: a still blue pool in a ring of damp sand and reeds, three palms leaning over it, rocks at its edge."""
    k = Kit('lm_oasis', seed=321)
    k.cyl(4.6, 4.2, 0.12, (0, 0, -0.05), n=18, paint=Paint('#8a7450', top='#a08860', dark=0.7, blotch=0.4), jitter=0.04)
    k.disc(3.5, (0, 0, 0.16), n=18, paint=WATER)
    for i in range(12):
        a = k.r.random() * math.tau; d = 3.4 + k.r.random() * 0.9
        for j in range(3):
            x, y = math.cos(a) * d + k.r.uniform(-0.2, 0.2), math.sin(a) * d + k.r.uniform(-0.2, 0.2)
            k.tube([(x, y, 0), (x + 0.05, y, 0.6 + k.r.random() * 0.6)], [0.05, 0.01], FROND, n=3)
    for a, h, lean in ((0.8, 5.5, 0.9), (2.6, 4.6, 1.2), (4.6, 6.0, 0.7)):
        base = Vector(at(a, 4.4)); dirn = Vector((-math.cos(a), -math.sin(a), 0))
        pts = [base + dirn * (lean * (t / 4) ** 1.6 * 1.6) + Vector((0, 0, h * t / 4)) for t in range(5)]
        k.tube(pts, [0.28, 0.24, 0.2, 0.18, 0.16], PALM, n=7)
        top = pts[-1]
        for j in range(7):
            b = j / 7 * math.tau
            k.tube([top, top + Vector((math.cos(b) * 1.2, math.sin(b) * 1.2, 0.4)), top + Vector((math.cos(b) * 2.3, math.sin(b) * 2.3, -0.4))], [0.06, 0.32, 0.02], FROND, n=4, flat=(1, 0.15))
        k.ball(0.3, top + Vector((0, 0, -0.2)), paint=Paint('#5a4028', dark=0.6))
    for a, r in ((1.6, 0.8), (3.6, 1.0), (5.5, 0.7)): k.rock(r, at(a, 4.5), paint=SANDSTONE)
    k.export(OUT)

def desert_ruins():
    """The ruins of an old sandstone temple the sand trolls hold: a gateway arch still standing, columns broken at
    different heights, a fallen one in pieces, wall blocks half buried, a carved face in the keystone."""
    k = Kit('lm_desert_ruins', seed=322)
    for s in (-1, 1):
        k.box((1.0, 1.0, 4.2), (s * 1.6, 0, 0), paint=SANDSTONE, jitter=0.04)
        k.box((1.3, 1.3, 0.4), (s * 1.6, 0, 0), paint=SANDSTONE)
    k.box((4.6, 1.2, 0.9), (0, 0, 4.2), paint=SANDSTONE, jitter=0.04)
    k.box((0.8, 0.2, 0.7), (0, -0.6, 4.3), paint=Paint('#8a6a48', top='#a8885a', dark=0.5))
    for i, (x, y, h) in enumerate(((-4.4, 2.4, 3.4), (4.2, 2.6, 2.2), (-4.6, 5.0, 1.4), (4.4, 5.2, 3.0))):
        k.cyl(0.55, 0.5, h, (x, y, 0), n=10, paint=SANDSTONE, jitter=0.03)
        k.box((1.3, 1.3, 0.35), (x, y, 0), paint=SANDSTONE)
        if h > 2.8: k.box((1.3, 1.3, 0.35), (x, y, h), paint=SANDSTONE)
    for j in range(3): k.cyl(0.5, 0.5, 1.1, (-1.8 + j * 1.2, 4.2 + j * 0.2, 0.45), rot=(0, 90, 8 + j * 6), n=10, paint=SANDSTONE)
    for x, y, s in ((2.6, 3.6, (1.4, 0.8, 0.8)), (3.2, 4.4, (1.2, 1.0, 0.6)), (-2.8, 1.2, (1.0, 1.4, 0.7)), (0.8, 5.4, (1.6, 0.8, 0.9))):
        k.box(s, (x, y, -0.2), rot=(k.r.uniform(-8, 8), k.r.uniform(-8, 8), k.r.uniform(-20, 20)), paint=SANDSTONE)
    for a in (1.0, 2.0, 4.2): k.ball(1.3, at(a, 4.6, -0.3), scale=(1.4, 1, 0.4), paint=SAND, sub=2)
    k.export(OUT)

# ---------------------------------------------------------------- the red canyons
def raptor_nest():
    """The raptors' nest: a hollow scraped under a red rock overhang, ringed with boulders, a clutch of speckled eggs in
    a bed of dry grass, the bones of their kills strewn about."""
    k = Kit('lm_raptor_nest', seed=323)
    for x, y, r, s in ((-2.4, 1.6, 2.0, (1.2, 1, 1.4)), (2.4, 1.8, 2.2, (1.2, 1, 1.3)), (0, 3.0, 2.4, (1.4, 1, 1.5))):
        k.rock(r, (x, y, 0), scale=s, paint=RED_ROCK, sink=0.1)
    k.box((5.6, 2.6, 0.7), (0, 1.4, 3.0), rot=(-10, 0, 0), paint=RED_ROCK, jitter=0.25, taper=0.8)
    k.cyl(1.6, 1.8, 0.35, (0, -0.2, 0), n=12, paint=Paint('#8a7444', top='#b09658', dark=0.5, blotch=0.45, var='#6a5a30', freq=1.6), jitter=0.1)
    for i in range(18):
        a = k.r.random() * math.tau
        k.tube([at(a, 1.5, 0.3), at(a + 0.6, 1.9, 0.2)], 0.04, Paint('#a89058', dark=0.6), n=3)
    for i, (a, d) in enumerate(((0.3, 0.3), (1.7, 0.7), (3.0, 0.6), (4.3, 0.8), (5.5, 0.5))):
        k.ball(0.28, at(a, d, 0.55), scale=(1, 1, 1.3), rot=(k.r.uniform(-15, 15), k.r.uniform(-15, 15), 0), paint=EGG_S, sub=2)
    for i in range(5):
        a = k.r.random() * math.tau; d = 2.8 + k.r.random() * 1.6
        p = Vector(at(a, d, 0.1)); k.tube([p, p + Vector((k.r.uniform(-0.7, 0.7), k.r.uniform(-0.7, 0.7), 0.1))], 0.07, BONE, n=4)
    k.ball(0.35, (2.2, -2.2, 0.2), scale=(1.4, 0.8, 0.7), paint=BONE)
    for i in range(4):
        x = -3.4 + k.r.random() * 1.0
        k.rock(0.6 + k.r.random() * 0.3, (x, -1.2 + i * 0.8, 0), paint=RED_ROCK)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('eggs', egg_clutch), ('gate', dwarf_gate), ('jetty', jetty), ('treasure', treasure), ('barn', ruined_barn), ('wraith', wraith_stones), ('fel', fel_circle),
                 ('tower', sentinel_tower), ('caravan', caravan), ('barrow', burial_mound), ('crystals', crystals), ('kobold', kobold_camp), ('angel', angel_statue),
                 ('digger', gravedigger), ('mangrove', mangrove), ('ooze', ooze_pit), ('ice', ice_spire), ('drill', gnome_drill), ('idol', idol_head), ('tar', tar_pit),
                 ('oasis', oasis), ('ruins', desert_ruins), ('raptors', raptor_nest)):
    if not which or name in which: fn()
