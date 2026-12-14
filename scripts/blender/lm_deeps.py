# The landmarks of the zones that were rooms and tunnels: the cave's mine head (a timbered adit in a heap of rock, rails
# and a loaded cart), the crypt's mausoleum (and obelisks), the swamp's sunken temple (and murloc huts), the
# snowfields' wrecked gnomish machine (and its scattered cogs), and the jungle's troll ziggurat (and tiki idols).
#
#   python scripts/blender/lm_deeps.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
ROCK = Paint('#4a4440', top='#6e665e', dark=0.45, blotch=0.4, var='#3a342e', freq=0.7)
TIMBER = Paint('#5a4028', top='#7a5a3a', dark=0.5, blotch=0.35, var='#463626')
IRON = Paint('#34302c', top='#5a544c', dark=0.55, blotch=0.3, var='#5a3a22')
DARK = Paint('#0c0a08', dark=1.0, blotch=0.0)
LAMP = Paint('#ffcf70', dark=1.0, blotch=0.0, glow=('#ffb040', 2.0))
ORE = Paint('#c89a3a', top='#ffd870', dark=0.6, blotch=0.3, up=0.5)
CRYPT = Paint('#5e5c62', top='#8a8890', dark=0.45, blotch=0.3, var='#4a4e44', freq=0.6)
CRYPT_D = Paint('#3e3c42', top='#58565c', dark=0.5, blotch=0.3)
BONE = Paint('#c8bc9c', top='#e8e0c8', dark=0.5, blotch=0.3, smooth=True)
GHOST = Paint('#6aff9a', dark=1.0, blotch=0.0, glow=('#50ff90', 1.4))
SUNK = Paint('#5e6258', top='#8e9084', dark=0.45, blotch=0.3, var='#4e5a46', freq=0.6)
REED = Paint('#7a6a3a', top='#a8945a', dark=0.5, blotch=0.4, var='#5a6a30', freq=1.6)
MUD = Paint('#3e3424', top='#5a4c34', dark=0.55, blotch=0.4)
BRASS = Paint('#6e5226', top='#a8854a', dark=0.5, blotch=0.35, up=0.35, var='#4e5a46')
STEEL = Paint('#5a626a', top='#8a929a', dark=0.5, blotch=0.3, up=0.35, var='#6a4a3a')
RED = Paint('#8a2620', top='#b8402e', dark=0.5, blotch=0.3)
SNOW = Paint('#d8e2ee', top='#f4f8ff', dark=0.8, blotch=0.12, smooth=True)
GREEN_GLOW = Paint('#7aff40', dark=1.0, glow=('#60ff30', 1.2))
JSTONE = Paint('#6a6a5a', top='#94927c', dark=0.45, blotch=0.4, var='#4a6a3a', freq=0.7)
JSTONE_D = Paint('#4a4a3e', top='#686852', dark=0.5, blotch=0.35, var='#3a5a2e')
VINE = Paint('#2e5a26', top='#4a7a30', dark=0.5, blotch=0.3, smooth=True)
TIKI = Paint('#6a4a2e', top='#8a6640', dark=0.5, blotch=0.35)
TEAL = Paint('#2a7a7a', dark=0.7, blotch=0.2)
TUSK = Paint('#e0d6b8', dark=0.6, smooth=True)

def minehead():
    k = Kit('lm_minehead', seed=51)
    # (The heap of rock it's cut into, higher behind.)
    for x, y, r, sz in ((0, 1.6, 3.4, 0.9), (-3.0, 1.0, 2.4, 0.75), (3.0, 1.2, 2.6, 0.8), (-1.5, 3.2, 2.8, 1.0), (1.8, 3.4, 2.6, 0.95), (-4.6, -0.2, 1.4, 0.7), (4.4, 0.0, 1.5, 0.7)):
        k.rock(r, (x, y, 0), scale=(1.1, 1.0, sz), paint=ROCK, sink=0.15)
    # (The adit: a black mouth framed in heavy timbers, braced, with a lamp on a hook and a sign board.)
    k.box((2.2, 1.6, 2.5), (0, -0.4, 0), paint=DARK)
    for s in (-1, 1):
        k.box((0.35, 0.35, 2.8), (s * 1.25, -1.3, 0), paint=TIMBER)
        k.tube([(s * 1.25, -1.3, 0.3), (s * 1.9, -1.9, -0.05)], 0.1, TIMBER, n=4)
    k.box((3.2, 0.4, 0.4), (0, -1.3, 2.8), paint=TIMBER)
    for s in (-1, 1): k.tube([(s * 1.25, -1.3, 2.4), (s * 0.7, -1.3, 2.8)], 0.08, TIMBER, n=4)
    k.box((1.1, 0.1, 0.45), (0, -1.55, 3.25), rot=(0, 0, 3), paint=TIMBER)
    k.tube([(0.9, -1.45, 2.8), (0.9, -1.5, 2.5)], 0.02, IRON, n=3); k.ball(0.14, (0.9, -1.5, 2.35), paint=LAMP)
    # (The rails running out of it, on sleepers.)
    for i in range(9): k.box((1.5, 0.22, 0.1), (0, -1.0 - i * 0.6, 0), paint=TIMBER)
    for s in (-1, 1): k.box((0.08, 5.6, 0.1), (s * 0.5, -3.4, 0.1), paint=IRON)
    k.export(OUT)

def minecart():
    k = Kit('lm_minecart', seed=52)
    k.box((1.0, 1.5, 0.8), (0, 0, 0.3), paint=IRON, taper=1.12)
    for x in (-0.5, 0.5):
        for y in (-0.5, 0.5): k.cyl(0.22, 0.22, 0.1, (x * 1.05, y, 0.22), rot=(0, 90, 0), n=8, paint=IRON)
    for i in range(7): k.rock(0.22 + k.r.random() * 0.1, (k.r.uniform(-0.3, 0.3), k.r.uniform(-0.55, 0.55), 1.05), paint=ORE if i % 2 else ROCK, scale=(1, 1, 0.8), sink=0.3)
    k.export(OUT)

def mausoleum():
    k = Kit('lm_mausoleum', seed=53)
    k.box((6.4, 7.4, 0.4), (0, 0.4, 0), paint=CRYPT_D)
    for i in range(3): k.box((3.0, 0.45, 0.2), (0, -3.4 - i * 0.4, 0.4 - (i + 1) * 0.13), paint=CRYPT_D)
    k.box((5.0, 5.0, 3.6), (0, 1.0, 0.4), paint=CRYPT, bevel=0.05)
    k.box((5.6, 5.6, 0.4), (0, 1.0, 4.0), paint=CRYPT_D)
    k.box((4.4, 4.4, 0.9), (0, 1.0, 4.4), paint=CRYPT, taper=0.7)  # (the stepped roof)
    k.box((1.6, 1.6, 0.6), (0, 1.0, 5.3), paint=CRYPT_D, taper=0.6)
    # (The porch: four columns under a pediment.)
    for x in (-2.1, -0.75, 0.75, 2.1):
        k.cyl(0.28, 0.25, 3.3, (x, -2.6, 0.4), n=8, paint=CRYPT)
        k.box((0.7, 0.7, 0.25), (x, -2.6, 3.65), paint=CRYPT_D)
    k.box((5.4, 1.6, 0.35), (0, -2.2, 3.85), paint=CRYPT_D)
    k.tube([(0, -3.0, 4.6), (0, -1.4, 4.6)], 1.0, CRYPT, n=3, flat=(3.3, 0.9), spin=math.pi / 2)  # (the pediment)
    k.box((1.6, 0.25, 2.6), (0, -1.55, 0.4), paint=DARK)  # (the doorway, its slab door ajar)
    k.box((0.9, 0.2, 2.5), (-0.55, -1.8, 0.4), rot=(0, 0, 30), paint=CRYPT_D)
    k.ball(0.32, (0, -1.45, 3.3), scale=(1, 0.6, 1.1), paint=BONE)  # (a skull over the door)
    for s in (-1, 1): k.ball(0.07, (s * 0.12, -1.65, 3.35), paint=GHOST)
    for s in (-1, 1): k.cyl(0.15, 0.12, 0.15, (s * 1.3, -2.0, 0.4), n=6, paint=IRON); k.ball(0.11, (s * 1.3, -2.0, 0.63), paint=GHOST)
    for i in range(5): k.rock(0.3 + k.r.random() * 0.3, (k.r.uniform(-3, 3), k.r.uniform(-4, 4), 0), paint=CRYPT_D)
    k.export(OUT)

def obelisk():
    k = Kit('lm_obelisk', seed=54)
    k.box((1.1, 1.1, 0.5), (0, 0, 0), paint=CRYPT_D)
    k.box((0.7, 0.7, 3.2), (0, 0, 0.5), paint=CRYPT, taper=0.6)
    k.cyl(0.32, 0.0, 0.5, (0, 0, 3.7), n=4, rot=(0, 0, 45), paint=CRYPT)
    k.box((0.3, 0.1, 0.5), (0, -0.33, 2.0), paint=GHOST)
    k.export(OUT)

def sunken():
    """The swamp's sunken temple: a broken platform tipped into the water, columns standing, leaning and fallen, an arch,
    and a great stone face half swallowed by the mire."""
    k = Kit('lm_sunken_ruin', seed=55)
    k.box((7.5, 6.0, 0.7), (0, 0, -0.35), rot=(4, -3, 6), paint=SUNK, jitter=0.05)
    for i, (x, y, h, lean) in enumerate(((-2.8, -1.2, 4.6, 0), (2.6, -2.2, 3.2, 14), (2.8, 2.0, 1.6, 0), (-2.6, 2.3, 2.4, -10))):
        k.cyl(0.45, 0.42, h, (x, y, 0), rot=(lean, lean * 0.5, 0), n=10, paint=SUNK)
        k.box((1.1, 1.1, 0.4), (x, y, 0), paint=SUNK)
        if h > 4: k.box((1.2, 1.2, 0.4), (x, y, h), paint=SUNK)
    k.tube([(-2.8, -1.2, 4.9), (-1.6, -1.6, 5.6), (-0.6, -1.8, 5.4)], [0.4, 0.35, 0.3], SUNK, n=6)  # (the arch, broken mid-span)
    k.cyl(0.45, 0.45, 4.0, (0.5, 4.6, 0.3), rot=(90, 0, 70), n=10, paint=SUNK)  # (a fallen column)
    # (The face: brow, eyes, nose and lips of a great stone head, its chin under the mire.)
    m = k.mark()
    k.ball(1.9, (0, 0, 0), scale=(1.0, 0.9, 1.15), paint=SUNK, sub=2)
    k.box((2.6, 0.6, 0.45), (0, -1.55, 0.6), paint=SUNK)
    for s in (-1, 1): k.ball(0.32, (s * 0.7, -1.62, 0.2), scale=(1.3, 0.5, 0.7), paint=Paint('#1a2016', dark=1.0))
    k.box((0.5, 0.6, 1.0), (0, -1.75, -0.6), paint=SUNK, taper=0.6)
    k.box((1.3, 0.4, 0.3), (0, -1.55, -1.1), paint=SUNK)
    k.group(m, (4.6, -0.4, 0.4), (-12, 8, -30))
    for i in range(6): k.tube([(k.r.uniform(-3, 3), k.r.uniform(-3, 3), 0.3), (k.r.uniform(-3, 3), k.r.uniform(-3, 3), 0.3)], 0.06, Paint('#2e4a26', top='#4a6a2e', dark=0.5, smooth=True), n=4)
    k.export(OUT)

def murloc_hut():
    k = Kit('lm_murloc_hut', seed=56)
    k.ball(1.8, (0, 0, 0), scale=(1.0, 1.0, 1.25), paint=REED, sub=2, jitter=0.12)
    k.cyl(1.85, 1.6, 0.4, (0, 0, 0), n=12, paint=MUD, jitter=0.05)
    k.box((0.9, 0.5, 1.1), (0, -1.65, 0), paint=Paint('#140e08', dark=1.0), taper=0.6)
    for i in range(6):  # (the reed spikes round its crown)
        a = i / 6 * math.tau
        k.tube([(math.cos(a) * 0.6, math.sin(a) * 0.6, 2.0), (math.cos(a) * 1.0, math.sin(a) * 1.0, 2.7)], [0.08, 0.01], REED, n=4)
    k.cyl(0.08, 0.05, 1.6, (0, 0, 2.0), n=5, paint=TIMBER)
    for s in (-1, 1): k.cyl(0.06, 0.05, 1.8, (s * 2.1, -0.6, 0), n=5, paint=TIMBER)
    k.tube([(-2.1, -0.6, 1.7), (0, -0.7, 1.45), (2.1, -0.6, 1.7)], 0.025, Paint('#5a4a30', dark=0.7, smooth=True), n=3)
    for x in (-1.2, -0.4, 0.4, 1.2): k.ball(0.12, (x, -0.75, 1.3), scale=(0.6, 0.4, 1.8), paint=Paint('#6a8a9a', top='#a0c0c8', dark=0.6))  # (fish drying)
    k.export(OUT)

def gnome_wreck():
    """A gnomish machine come down in the snow: a riveted brass boiler on its side, the cockpit cracked open, a rotor
    snapped off, pipes and a red fin, its stack still leaking a green glow, snow drifted against it."""
    k = Kit('lm_gnome_wreck', seed=57)
    k.cyl(1.5, 1.5, 4.2, (-2.0, 0, 1.2), rot=(0, 90, 8), n=12, paint=BRASS)
    for x in (-1.6, -0.4, 0.8, 1.9): k.cyl(1.56, 1.56, 0.15, (x, 0, 1.2 + (x + 2) * 0.14), rot=(0, 90, 8), n=12, paint=STEEL)
    k.ball(1.5, (2.2, 0.3, 1.8), scale=(0.7, 1, 1), paint=BRASS, sub=2)  # (the nose)
    k.ball(0.9, (-0.2, 0.0, 2.6), scale=(1.1, 0.9, 0.7), paint=Paint('#6ab0c0', top='#a8e0e8', dark=0.6, up=0.5), sub=2)  # (the cockpit's glass)
    k.box((1.2, 1.4, 0.15), (-0.4, -0.9, 2.7), rot=(30, 0, 0), paint=STEEL)
    k.cyl(0.35, 0.3, 1.6, (-1.2, 0.2, 2.4), rot=(-20, 0, 0), n=8, paint=STEEL)  # (the stack)
    k.disc(0.3, (-1.2, -0.35, 3.9), n=8, paint=GREEN_GLOW, rot=(-20, 0, 0))
    k.box((1.4, 0.15, 1.2), (-2.6, 0.2, 2.6), rot=(0, -20, 0), paint=RED, taper=0.6)  # (the fin)
    # (The rotor, snapped off and stuck in the snow.)
    k.cyl(0.18, 0.18, 0.7, (3.4, -2.6, 0), n=6, paint=STEEL)
    for a in (20, 140, 260): k.box((2.6, 0.35, 0.08), (3.4 + math.cos(math.radians(a)) * 1.3, -2.6 + math.sin(math.radians(a)) * 1.3, 0.6 + (0.8 if a == 140 else 0)), rot=(0, 18 if a == 140 else -6, a), paint=STEEL)
    for i in range(4): k.tube([(-1 + i * 0.6, 1.2, 0.6), (-0.6 + i * 0.6, 2.2, 0.3), (-0.2 + i * 0.6, 2.6, 0.0)], 0.08, BRASS, n=5)
    for x, y, r in ((-3.4, -1.0, 2.0), (0.6, 1.6, 2.0), (-1.0, -1.8, 1.6), (3.0, 1.4, 1.4)):
        k.ball(r, (x, y, -r * 0.35), scale=(1.4, 1.0, 0.55), paint=SNOW, sub=2, jitter=0.1)
    k.export(OUT)

def cog():
    k = Kit('lm_cog', seed=58)
    m = k.mark()
    k.cyl(0.8, 0.8, 0.25, (0, 0, -0.125), n=16, paint=BRASS)
    for i in range(10):
        a = i / 10 * 360
        k.box((0.28, 0.25, 0.25), (math.cos(math.radians(a)) * 0.92, math.sin(math.radians(a)) * 0.92, -0.125), rot=(0, 0, a), paint=BRASS)
    k.cyl(0.25, 0.25, 0.3, (0, 0, -0.15), n=8, paint=STEEL)
    k.group(m, (0, 0, 0.65), (80, 0, 0))
    k.ball(0.9, (0, 0, -0.3), scale=(1.4, 1.0, 0.5), paint=SNOW, sub=2)
    k.export(OUT)

def ziggurat():
    """The jungle trolls' ziggurat: three stepped tiers of mossy stone, a stair up the front, a shrine on top with a
    great tiki face, vines hanging and torches either side of the stair."""
    k = Kit('lm_ziggurat', seed=59)
    for i, (w, h) in enumerate(((10.0, 1.6), (7.6, 1.6), (5.2, 1.6))):
        z = i * 1.6
        k.box((w, w, h), (0, 0.6, z), paint=JSTONE, bevel=0.06, jitter=0.03)
        k.box((w + 0.3, w + 0.3, 0.25), (0, 0.6, z + h - 0.12), paint=JSTONE_D)
    for i in range(12):  # (the stair)
        k.box((2.4, 0.7, 0.4 * (i + 1)), (0, -4.7 + i * 0.4, 0), paint=JSTONE_D)
    for s in (-1, 1): k.box((0.5, 5.0, 0.6), (s * 1.45, -2.4, 0), rot=(-28, 0, 0), paint=JSTONE)
    # (The shrine: pillars, a lintel and the face.)
    for s in (-1, 1): k.box((0.7, 0.7, 2.4), (s * 1.5, 0.0, 4.8), paint=JSTONE)
    k.box((4.0, 1.6, 0.6), (0, 0.4, 7.2), paint=JSTONE_D)
    k.box((2.2, 1.2, 2.2), (0, 0.9, 4.8), paint=TIKI)
    k.box((1.6, 0.3, 0.3), (0, 0.25, 6.4), paint=TIKI)
    for s in (-1, 1):
        k.ball(0.25, (s * 0.5, 0.28, 6.0), scale=(1.2, 0.5, 0.8), paint=GREEN_GLOW)
        k.tube([(s * 0.5, 0.2, 5.0), (s * 0.75, -0.1, 5.4), (s * 0.7, -0.3, 5.9)], [0.12, 0.08, 0.01], TUSK, n=5)
    k.box((1.0, 0.25, 0.4), (0, 0.25, 5.1), paint=Paint('#1a100a', dark=1.0))
    for s in (-1, 1):
        k.cyl(0.12, 0.1, 1.4, (s * 2.2, -5.2, 0), n=6, paint=TIMBER); k.cyl(0.25, 0.0, 0.6, (s * 2.2, -5.2, 1.4), n=5, paint=Paint('#ff8a20', glow=('#ff7a10', 2.5)))
    for i in range(10):
        x, y = k.r.choice([(-5, 1), (5, 0), (-3.8, -3.2), (3.8, -3.2), (-2.6, 3.2), (2.6, 3.4)])
        x += k.r.uniform(-0.8, 0.8)
        z = 1.6 * k.r.randint(1, 3)
        k.tube([(x, y - 0.2, z), (x + 0.1, y - 0.35, z - 0.7), (x - 0.05, y - 0.3, z - 1.4)], [0.07, 0.05, 0.02], VINE, n=4)
    k.export(OUT)

def tiki():
    k = Kit('lm_tiki', seed=60)
    k.box((0.9, 0.9, 0.5), (0, 0, 0), paint=JSTONE)
    k.cyl(0.42, 0.38, 2.2, (0, 0, 0.5), n=8, paint=TIKI)
    k.box((1.0, 0.35, 0.25), (0, -0.25, 2.0), paint=TIKI)
    for s in (-1, 1):
        k.ball(0.13, (s * 0.18, -0.38, 1.8), scale=(1.2, 0.5, 0.8), paint=GREEN_GLOW)
        k.tube([(s * 0.2, -0.35, 1.2), (s * 0.35, -0.6, 1.45), (s * 0.3, -0.7, 1.75)], [0.07, 0.05, 0.01], TUSK, n=5)
    k.box((0.5, 0.15, 0.18), (0, -0.42, 1.3), paint=Paint('#1a100a', dark=1.0))
    for z, p in ((0.9, TEAL), (2.5, RED)): k.cyl(0.44, 0.43, 0.14, (0, 0, z), n=8, paint=p)
    for a in (-40, 0, 40): k.tube([(0, 0, 2.7), (math.sin(math.radians(a)) * 0.4, 0.1, 3.3)], [0.08, 0.01], Paint('#c04030', dark=0.6, smooth=True), n=4, flat=(1.0, 0.3))
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('minehead', minehead), ('minecart', minecart), ('mausoleum', mausoleum), ('obelisk', obelisk), ('sunken', sunken), ('hut', murloc_hut), ('gnome', gnome_wreck), ('cog', cog), ('ziggurat', ziggurat), ('tiki', tiki)):
    if not which or name in which: fn()
