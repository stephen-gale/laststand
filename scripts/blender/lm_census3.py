# The census's third batch (2026-12-16, Steve: "ensure all WoW landmarks outside of dungeons are considered"): the
# sweep through every Classic zone's named places found these still missing. Our own designs; each piece stands on the
# ground at the origin, its front (where its camp stands) toward -Y.
#
#   Brightwood Forest:  abbey (Northshire), mage tower (Azora)
#   Highbough Wilds:    twin colossi (the Twin Colossals), dream gate (the Emerald portal trees)
#   Mistvale:           great moon tree (Raynewood, Aessina's tree)
#   Duskpine Forest:    dark spire (Karazhan from outside)
#   Greycrag Fells:     violet dome (Dalaran under its dome)
#   Skyspire Canyons:   dig site (Uldaman, Bael Modan), great lift, oil derrick (the Sludge Fen), racetrack (the Flats)
#   Blighted Marches:   hero's tomb (Uther's), necropolis (Naxxramas overhead)
#   Ashen Steppes:      black crag (Blackrock Mountain's chain bridge), ash pillar (the Pillar of Ash)
#   Dun Khaldar:        frozen lake ruins (Kel'Theril)
#   Sunscorch Expanse:  hourglass cave (the Caverns of Time)
#   Sorrowtide Coast:   lighthouse (Westfall's, Sentry Point), shark arch (Booty Bay's jaws)
#
#   python scripts/blender/lm_census3.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from lm_census import (STONE, STONE_D, WOOD, WOOD_D, CHAR, ASH, CANVAS, RED, HIDE, BONE, IRON, FIRE, EMBER, MOSS, IVY,
                       at, crenels, sack, barrel, crate, fire, MOON, MOON_D, MOON_TRIM, column)

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

SLATE = Paint('#3a4250', top='#4e5868', dark=0.55, blotch=0.3, refine=False)
ROOF_R = Paint('#6a3a26', top='#8a4e32', dark=0.5, blotch=0.35, var='#5a3020')
LIGHT = Paint('#ffd070', dark=1.0, glow=('#ffb040', 0.8))
GOLD = Paint('#c8a040', top='#f0d070', dark=0.55, blotch=0.25)
BRONZE = Paint('#8a6a34', top='#c09a50', dark=0.5, blotch=0.3)
ROCK = Paint('#6a5e52', top='#8a7c6a', dark=0.45, blotch=0.4, var='#5a5048', freq=0.6, refine=False)
SAND = Paint('#d8b878', top='#ecd09a', dark=0.85, blotch=0.25)
SANDST = Paint('#b8885a', top='#d8a878', dark=0.45, blotch=0.35, var='#a07048', freq=0.7, refine=False)
RED_R = Paint('#9a4a30', top='#c06a44', dark=0.45, blotch=0.4, var='#7a3a26', freq=0.6, refine=False)
BLACK = Paint('#26221f', top='#3e3732', dark=0.5, blotch=0.4, var='#1e1a18', freq=0.6, refine=False)
LAVA = Paint('#ff6a10', dark=1.0, glow=('#ff5008', 1.4))
VIOLET = Paint('#b080ff', dark=1.0, glow=('#9060f0', 1.4))
GREEN_GLOW = Paint('#60ff90', dark=1.0, glow=('#30e060', 1.4))
ICE = Paint('#b8d8ea', top='#e4f2fa', dark=0.9, blotch=0.15, smooth=True)
SNOW = Paint('#e8eef4', top='#ffffff', dark=0.75, blotch=0.15, smooth=True)
WHITE = Paint('#d8d4cc', top='#f0ece4', dark=0.5, blotch=0.25)
LEAF_V = Paint('#6a4ab0', top='#9a7ae0', dark=0.6, blotch=0.4, var='#4a3a90', smooth=True)
BARK = Paint('#4a3a3a', top='#6a5a58', dark=0.5, blotch=0.35, var='#3a2e30')
OIL = Paint('#0e0c0c', dark=1.0, blotch=0.1, glow=('#201a30', 0.15))


def spire(k, x, y, z, r, h, n, paint):
    k.cyl(r, 0.0, h, (x, y, z), n=n, paint=paint)


# ---------------------------------------------------------------- Brightwood Forest

def abbey():
    """Northshire in our own design: a long stone abbey with a steep slate roof, a square bell tower with a spire at its
    west end, a tall arched door and a round window on the front, buttresses down its sides, a low wall and a cart."""
    k = Kit('lm_abbey', seed=901)
    L, W, H = 9.0, 5.0, 5.2
    k.box((W, L, H), (0, 2.5, 0), paint=STONE, jitter=0.02)
    for i in range(6):  # (the roof, stepped gable rows)
        w = W + 0.6 - i * (W + 0.6) / 6
        k.box((w, L + 0.4, 0.55), (0, 2.5, H + i * 0.55), paint=SLATE)
    for s in (-1, 1):
        for j in range(4):
            k.box((0.6, 0.9, 3.6), (s * (W / 2 + 0.25), -0.6 + j * 2.4, 0), taper=0.7, paint=STONE_D)
            k.box((0.2, 0.9, 1.6), (s * (W / 2 + 0.02), 0.6 + j * 2.4, 2.2), paint=Paint('#e8c060', dark=1.0, glow=('#ffb040', 0.4)))
    # (Front: door, round window, bell tower beside it.)
    k.box((1.6, 0.3, 2.6), (0, -2.05, 0), paint=WOOD_D, bevel=0.03)
    k.cyl(0.8, 0.8, 0.3, (0, -2.05, 2.6), rot=(90, 0, 0), n=10, paint=WOOD_D)
    k.cyl(0.9, 0.9, 0.25, (0, -2.1, 4.5), rot=(90, 0, 0), n=12, paint=Paint('#d070a0', dark=1.0, glow=('#c05080', 0.5)))
    k.cyl(1.05, 1.05, 0.2, (0, -2.05, 4.5), rot=(90, 0, 0), n=12, paint=STONE_D)
    tx = W / 2 + 1.3
    k.box((2.6, 2.6, 9.0), (tx, -0.6, 0), paint=STONE, jitter=0.02)
    k.box((2.9, 2.9, 0.4), (tx, -0.6, 9.0), paint=STONE_D)
    for sx in (-1, 1):
        k.box((0.5, 2.0, 1.4), (tx + sx * 1.32, -0.6, 7.0), paint=Paint('#1e1a18', dark=0.6))
        k.box((2.0, 0.5, 1.4), (tx, -0.6 + sx * 1.32, 7.0), paint=Paint('#1e1a18', dark=0.6))
    k.cyl(0.5, 0.45, 0.7, (tx, -0.6, 7.0), n=8, paint=BRONZE)
    k.cyl(1.9, 0.0, 4.2, (tx, -0.6, 9.4), n=4, rot=(0, 0, 45), paint=SLATE)
    k.cyl(0.05, 0.05, 1.0, (tx, -0.6, 13.6), n=4, paint=GOLD)
    k.box((0.6, 0.08, 0.08), (tx, -0.6, 14.2), paint=GOLD)
    # (Low wall in front, gap at the door, a cart.)
    for x0, x1 in ((-6.5, -1.6), (1.6, 6.5)):
        k.box((x1 - x0, 0.5, 0.9), ((x0 + x1) / 2, -4.8, 0), paint=STONE_D, jitter=0.05)
    k.box((1.6, 2.4, 0.5), (-4.2, -2.6, 0.5), paint=WOOD)
    for sy in (-1, 1): k.cyl(0.5, 0.5, 0.15, (-5.05, -2.6 + sy * 0.8, 0.5), rot=(0, 90, 0), n=10, paint=WOOD_D)
    sack(k, -4.0, -2.2, 1.0); sack(k, -4.4, -3.0, 1.0)
    k.export(OUT)


def mage_tower():
    """Azora in our own design: a slender round tower of pale stone, a balcony ring near the top, a tall violet cone with a
    gold finial, glowing windows climbing it, a violet crystal floating over a little rune circle by the door."""
    k = Kit('lm_mage_tower', seed=902)
    k.cyl(2.4, 2.2, 0.6, (0, 0, 0), n=14, paint=STONE_D)
    k.cyl(1.9, 1.5, 11.0, (0, 0, 0.6), n=14, rings=5, paint=WHITE, jitter=0.02)
    for z in (4.0, 8.0): k.cyl(1.8 - z * 0.036 + 0.08, 1.8 - z * 0.036 + 0.06, 0.25, (0, 0, z), n=14, paint=MOON_TRIM)
    for i, z in enumerate((2.6, 5.0, 7.4, 9.6)):
        a = -math.pi / 2 + (i - 1.5) * 0.7
        r = 1.9 - z * 0.036
        k.box((0.45, 0.3, 0.9), (math.cos(a) * r, math.sin(a) * r, z), rot=(0, 0, math.degrees(a) + 90), paint=VIOLET)
    k.cyl(2.3, 2.3, 0.3, (0, 0, 11.4), n=14, paint=STONE_D)
    for i in range(14):
        a = i / 14 * math.tau
        k.box((0.18, 0.18, 0.8), at(a, 2.2, 11.7), paint=STONE_D)
    k.cyl(2.35, 2.35, 0.12, (0, 0, 12.45), n=14, paint=STONE_D)
    k.cyl(1.4, 1.4, 1.6, (0, 0, 11.7), n=12, paint=WHITE)
    k.cyl(2.0, 0.0, 5.2, (0, 0, 13.2), n=12, rings=3, paint=Paint('#4a2e8a', top='#7a5ac0', dark=0.5, blotch=0.3))
    k.ball(0.25, (0, 0, 18.5), paint=GOLD, sub=2)
    k.box((1.0, 0.3, 2.0), (0, -1.88, 0.6), paint=WOOD_D, bevel=0.03)
    k.disc(1.4, (2.6, -3.0, 0.04), n=16, paint=Paint('#8060d0', dark=1.0, glow=('#7050c0', 0.6)))
    k.cyl(1.0, 1.0, 0.1, (2.6, -3.0, 0.0), n=16, paint=STONE_D)
    k.ball(0.5, (2.6, -3.0, 2.0), scale=(0.6, 0.6, 1.3), paint=VIOLET, sub=1)
    for i in range(4):
        k.box((0.3, 0.3, 0.7), (2.6 + math.cos(i * 1.57 + 0.4) * 1.6, -3.0 + math.sin(i * 1.57 + 0.4) * 1.6, 0), paint=STONE_D)
    k.export(OUT)


# ---------------------------------------------------------------- Highbough Wilds

def twin_colossi():
    """The Twin Colossals in our own design: two towering knuckles of weathered rock, stacked and leaning toward each
    other so they all but touch overhead, vines down their faces, trees clinging to their tops, boulders at their feet."""
    k = Kit('lm_twin_colossi', seed=903)
    G = Paint('#3a6a2e', top='#5a8a3a', dark=0.6, blotch=0.4, smooth=True)
    for s in (-1, 1):
        x0 = s * 4.6
        segs = [(3.4, 0.0), (3.0, 3.4), (2.7, 6.6), (2.4, 9.6), (2.2, 12.4)]
        for i, (r, z) in enumerate(segs):
            lean = -s * (i * 0.45) ** 1.3
            k.rock(r, (x0 + lean, 0.2 * i * s, z + r * 0.45), scale=(1.0, 0.9, 1.15), paint=ROCK, rough=0.18, sink=0.0, sub=1)
        top = (x0 - s * (4 * 0.45) ** 1.3 * 1.15, 0.6 * s, 15.6)
        k.ball(1.9, top, scale=(1.2, 1.1, 0.7), paint=G, sub=2, jitter=0.2)
        k.cyl(0.2, 0.15, 2.0, (top[0] + 0.4, top[1], 14.4), n=5, paint=WOOD_D)
        for j in range(3):
            k.tube([(x0 - s * 1.5 + j * 0.6, -2.6, 12 - j * 2), (x0 - s * 1.2 + j * 0.5, -2.9, 6 - j), (x0 - s * 1.4 + j * 0.6, -2.7, 0.2)], 0.12, IVY, n=4)
    for i in range(7):
        k.rock(0.6 + k.r.random() * 0.7, (k.r.uniform(-8, 8), k.r.uniform(-4, 3), 0), paint=ROCK, sub=1)
    k.export(OUT)


def dream_gate():
    """The Emerald portal trees in our own design: four great old trees twisted round a ring of mossy stones, their
    trunks bowing in to meet overhead; a pool of green mist glows between them and motes hang in the air."""
    k = Kit('lm_dream_gate', seed=904)
    TRUNK = Paint('#5a4430', top='#7a6046', dark=0.5, blotch=0.35, var='#4a3a28', smooth=True)
    CAN = Paint('#2e6a3a', top='#4e9a50', dark=0.65, blotch=0.4, var='#2a5a3a', smooth=True)
    k.disc(3.2, (0, 0, 0.05), n=20, paint=Paint('#80ffb0', dark=1.0, glow=('#40e080', 0.9)))
    for i in range(12):
        a = i / 12 * math.tau
        k.box((0.9, 0.6, 0.45), at(a, 3.6), rot=(0, 0, math.degrees(a)), paint=MOSS, bevel=0.05)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        base = at(a, 5.2)
        pts = [(base[0], base[1], 0.0), (math.cos(a) * 5.0, math.sin(a) * 5.0, 3.0),
               (math.cos(a + 0.3) * 4.0, math.sin(a + 0.3) * 4.0, 6.0), (math.cos(a + 0.6) * 2.0, math.sin(a + 0.6) * 2.0, 8.6)]
        k.tube(pts, [1.0, 0.8, 0.6, 0.4], paint=TRUNK, n=8, twist=0.0)
        for j in range(3):
            ra = a + (j - 1) * 0.5
            k.tube([(base[0], base[1], 0.3), (math.cos(ra) * 6.6, math.sin(ra) * 6.6, 0.0)], [0.45, 0.15], paint=TRUNK, n=6)
        k.ball(2.6, (math.cos(a + 0.4) * 3.6, math.sin(a + 0.4) * 3.6, 8.4), scale=(1.3, 1.3, 0.75), paint=CAN, sub=2, jitter=0.25)
    for i in range(10):
        a = k.r.random() * math.tau
        k.ball(0.12, at(a, k.r.uniform(0.5, 3.0), k.r.uniform(0.8, 3.2)), paint=Paint('#c0ffd0', dark=1.0, glow=('#80ffb0', 1.5)), sub=1)
    k.export(OUT)


# ---------------------------------------------------------------- Mistvale

def moon_tree():
    """Raynewood in our own design: one vast gnarled tree, a lantern-lit stair winding up round its trunk to a ring of
    platforms high in a violet crown, great roots arching out over the ground, a little shrine in a hollow at its foot."""
    k = Kit('lm_moon_tree', seed=905)
    k.cyl(2.6, 1.6, 13.0, (0, 0, 0), n=12, rings=5, paint=BARK, jitter=0.08)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        k.tube([at(a, 1.8, 1.6), at(a, 4.0, 1.4), at(a, 6.0, 0.0)], [0.9, 0.55, 0.25], paint=BARK, n=6)
    for i in range(18):  # (the stair, round the trunk)
        a = -math.pi / 2 + i * 0.55
        z = 0.4 + i * 0.55
        r = 2.6 - z * 0.077 + 0.7
        k.box((1.2, 0.6, 0.15), at(a, r, z), rot=(0, 0, math.degrees(a) + 90), paint=Paint('#8a7a9a', top='#a898b8', dark=0.6))
        if i % 4 == 2: k.ball(0.18, at(a, r + 0.55, z + 0.9), paint=Paint('#a0e0ff', dark=1.0, glow=('#80c0ff', 1.6)), sub=1)
    k.cyl(4.6, 4.6, 0.3, (0, 0, 10.4), n=16, paint=Paint('#8a7a9a', top='#a898b8', dark=0.6))
    for i in range(16):
        k.box((0.12, 0.12, 0.8), at(i / 16 * math.tau, 4.5, 10.7), paint=MOON_D)
    for i in range(6):
        a = i / 6 * math.tau
        k.tube([at(a, 1.4, 11.5), at(a, 4.0, 13.5), at(a + 0.3, 6.0, 14.5)], [0.6, 0.35, 0.15], paint=BARK, n=6)
        k.ball(3.0, at(a + 0.25, 5.0, 15.2), scale=(1.2, 1.2, 0.6), paint=LEAF_V, sub=2, jitter=0.25)
    k.ball(3.6, (0, 0, 16.4), scale=(1.4, 1.4, 0.7), paint=LEAF_V, sub=2, jitter=0.25)
    # (Shrine in a hollow at its foot, facing the camp.)
    k.box((1.6, 0.5, 2.2), (0, -2.45, 0), paint=Paint('#1a1420', dark=0.6))
    k.box((0.9, 0.6, 0.9), (0, -3.0, 0), paint=MOON, bevel=0.04)
    k.ball(0.3, (0, -3.0, 1.2), paint=Paint('#c0a0ff', dark=1.0, glow=('#a080ff', 1.4)), sub=2)
    k.export(OUT)


# ---------------------------------------------------------------- Duskpine Forest

def dark_spire():
    """Karazhan from outside, in our own design: a tall, thin, tiered tower of dark stone, octagonal, each tier narrower,
    lit violet at its slit windows; a crooked spire on top, flying buttresses at its foot, a broken curtain wall and a
    gate before it."""
    k = Kit('lm_dark_spire', seed=906)
    DS = Paint('#3a3440', top='#544a5c', dark=0.5, blotch=0.35, var='#2e2834', freq=0.7)
    z = 0.0
    for i, (r, h) in enumerate(((3.4, 4.0), (2.8, 4.5), (2.3, 4.5), (1.9, 4.0), (1.5, 3.4))):
        k.cyl(r, r * 0.95, h, (0, 0, z), n=8, rings=2, paint=DS, jitter=0.02)
        k.cyl(r + 0.3, r + 0.3, 0.35, (0, 0, z + h), n=8, paint=STONE_D)
        for j in range(4):
            a = j / 4 * math.tau + math.pi / 8 + (0 if i % 2 else math.pi / 4)
            k.box((0.3, 0.3, 1.2), at(a, r * 0.98, z + h * 0.45), rot=(0, 0, math.degrees(a)), paint=VIOLET)
        z += h + 0.35
    k.tube([(0, 0, z), (0.2, 0, z + 2.5), (0.6, 0.1, z + 4.5)], [1.4, 0.6, 0.02], paint=SLATE, n=8)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        k.tube([at(a, 6.0, 0.0), at(a, 5.4, 2.5), at(a, 3.4, 4.2)], [0.5, 0.4, 0.35], paint=DS, n=5)
    # (The gate, front, in a broken wall.)
    for s in (-1, 1):
        k.box((1.4, 1.4, 4.0), (s * 2.0, -6.0, 0), paint=DS, jitter=0.03)
        k.cyl(0.9, 0.0, 1.6, (s * 2.0, -6.0, 4.0), n=8, paint=SLATE)
        k.box((3.6, 0.8, 2.2 - 0.6 * (s > 0)), (s * 5.0, -5.8, 0), rot=(0, 0, -s * 12), paint=DS, jitter=0.05)
    k.box((2.8, 0.6, 0.6), (0, -6.0, 3.4), paint=DS)
    for i in range(5): k.rock(0.5 + k.r.random() * 0.5, (k.r.uniform(-7, 7), k.r.uniform(-5, -2), 0), paint=DS)
    k.export(OUT)


# ---------------------------------------------------------------- Greycrag Fells

def violet_dome():
    """Dalaran under its dome, in our own design: the ruin of a mage town's walls, three slender violet-capped spires
    rising from it, and the shield over them drawn as glowing violet arcs, meridians of light meeting at a crown."""
    k = Kit('lm_violet_dome', seed=907)
    R = 8.0
    for i in range(10):  # (meridians)
        a = i / 10 * math.tau
        pts = [at(a, R * math.cos(t * math.pi / 2 / 6), R * 0.85 * math.sin(t * math.pi / 2 / 6)) for t in range(7)]
        k.tube(pts, 0.1, paint=VIOLET, n=4, cap=False)
    for zf in (0.35, 0.7):  # (and two rings)
        z = R * 0.85 * zf
        rr = R * math.cos(math.asin(zf))
        k.cyl(rr, rr, 0.12, (0, 0, z), n=24, paint=VIOLET, cap=False)
    k.ball(0.5, (0, 0, R * 0.85), paint=VIOLET, sub=1)
    for x, y, h in ((0.0, 1.4, 8.4), (-2.6, -0.6, 5.6), (2.8, -0.2, 6.4)):
        k.cyl(0.9, 0.75, h, (x, y, 0), n=10, rings=2, paint=WHITE)
        k.cyl(1.05, 1.05, 0.25, (x, y, h), n=10, paint=MOON_TRIM)
        k.cyl(1.0, 0.0, 2.2, (x, y, h + 0.25), n=10, paint=Paint('#5a3a9a', top='#8a6ad0', dark=0.5))
        k.box((0.3, 0.2, 0.7), (x, y - 0.8, h * 0.6), paint=VIOLET)
    for i in range(12):  # (broken town wall round the foot)
        a = i / 12 * math.tau
        if abs(math.sin(a) + 1) < 0.3: continue  # (open toward the camp)
        k.box((3.4, 0.7, 1.0 + 1.6 * abs(math.sin(i * 1.7))), at(a, R - 0.8), rot=(0, 0, math.degrees(a) + 90), paint=STONE, jitter=0.05)
    k.export(OUT)


# ---------------------------------------------------------------- Skyspire Canyons

def dig_site():
    """An excavation in our own design (Uldaman's, Bael Modan's): heaped spoil round a dug floor, a carved stone face of
    some old titan half freed from the earth, a timber hoist with a bucket on a rope, a tent, crates, picks and a ladder."""
    k = Kit('lm_dig_site', seed=908)
    DIRT = Paint('#8a5a3a', top='#a8724a', dark=0.55, blotch=0.4, var='#7a4a30', refine=False)
    k.disc(4.2, (0, 0.6, 0.03), n=18, paint=Paint('#5a3a28', dark=0.8, blotch=0.3))
    for i in range(14):
        a = i / 14 * math.tau
        if -2.0 < a - 1.5 * math.pi < -1.0 + 0.0: continue
        k.rock(1.1 + 0.4 * math.sin(i * 1.3), at(a, 5.0), scale=(1.4, 1.0, 0.45), paint=DIRT, rough=0.15, sub=1)
    # (The titan's face, half buried at the back.)
    TS = Paint('#8a8a7e', top='#aaa898', dark=0.5, blotch=0.3, var='#7a7a6a', refine=False)
    k.box((3.4, 1.8, 3.6), (0, 3.0, -0.6), rot=(-14, 0, 0), paint=TS, bevel=0.15)
    k.box((3.6, 1.4, 0.7), (0, 2.6, 2.6), rot=(-14, 0, 0), paint=TS)
    for s in (-1, 1): k.box((0.8, 0.3, 0.35), (s * 0.8, 2.05, 1.9), rot=(-14, 0, 0), paint=Paint('#60d0ff', dark=1.0, glow=('#40b0ff', 1.0)))
    k.box((0.6, 0.6, 1.0), (0, 1.9, 0.9), rot=(-14, 0, 0), paint=TS)
    k.box((2.0, 0.6, 0.4), (0, 1.8, 0.0), paint=TS)
    for i in range(5): k.box((0.18, 0.4, 1.4), (-1.6 + i * 0.8, 3.4, 2.6), rot=(-20, 0, 0), paint=TS)  # (beard)
    # (The hoist.)
    for s in (-1, 1): k.box((0.25, 0.25, 4.6), (2.6 + s * 0.9, -0.6, 0), rot=(0, s * -10, 0), paint=WOOD_D)
    k.box((2.4, 0.25, 0.25), (2.6, -0.6, 4.4), paint=WOOD_D)
    k.tube([(2.6, -0.6, 4.4), (2.6, -0.6, 1.4)], 0.03, paint=CANVAS, n=4)
    k.cyl(0.3, 0.25, 0.5, (2.6, -0.6, 0.9), n=8, paint=WOOD)
    # (Tent, crates, a ladder leaning on the spoil, picks.)
    k.cyl(1.7, 0.1, 2.0, (-3.4, -2.0, 0), n=4, rot=(0, 0, 45), paint=CANVAS)
    crate(k, -1.6, -3.0, 0, 0.8, 15); crate(k, -1.0, -3.6, 0, 0.6, -10); crate(k, -1.4, -3.2, 0.8, 0.5, 30)
    k.box((0.5, 0.1, 3.0), (4.4, 2.0, 0), rot=(0, -40, 20), paint=WOOD)
    for x in (0.8, 1.4): k.box((0.08, 0.08, 1.2), (x, -2.8, 0.1), rot=(0, 30, 20), paint=WOOD); k.box((0.7, 0.1, 0.1), (x + 0.3, -2.8, 1.1), rot=(0, 30, 20), paint=IRON)
    k.export(OUT)


def great_lift():
    """The great lift in our own design (Thousand Needles'): a sheer red cliff face behind, a tall timber tower against it
    with a winch house on top, two great wheels, ropes running down to a railed platform at its foot."""
    k = Kit('lm_great_lift', seed=909)
    for i in range(7):  # (the cliff)
        x = -7.2 + i * 2.4
        k.rock(2.4 + 0.3 * math.sin(i * 2.2), (x, 3.6, 0), scale=(0.9, 0.9, 4.2 + 0.6 * math.cos(i * 1.4)), paint=RED_R, rough=0.15, sink=0.0, sub=1)
    for sx in (-1, 1):
        for sy in (0, 1):
            k.box((0.35, 0.35, 12.0), (sx * 1.5, 0.4 + sy * 1.6, 0), paint=WOOD_D)
    for z in (2.5, 5.0, 7.5, 10.0):
        for sy in (0, 1): k.box((3.3, 0.18, 0.2), (0, 0.4 + sy * 1.6, z), paint=WOOD)
        for s in (-1, 1): k.box((0.2, 3.0, 0.2), (s * 1.5, 0.4, z), rot=(25 * s, 0, 0), paint=WOOD)
    k.box((4.0, 3.0, 2.2), (0, 1.2, 12.0), paint=WOOD)
    k.cyl(2.8, 0.2, 1.4, (0, 1.2, 14.2), n=4, rot=(0, 0, 45), paint=HIDE)
    for s in (-1, 1): k.cyl(1.1, 1.1, 0.25, (s * 2.1, 0.0, 13.0), rot=(0, 90, 0), n=12, paint=WOOD_D)
    for s in (-1, 1): k.tube([(s * 0.8, 0.0, 12.0), (s * 0.8, -0.2, 0.9)], 0.05, paint=CANVAS, n=4)
    k.box((3.0, 2.6, 0.3), (0, -0.4, 0.4), paint=WOOD)
    for s in (-1, 1): k.box((0.1, 2.6, 0.9), (s * 1.45, -0.4, 0.7), paint=WOOD_D)
    barrel(k, 2.6, -2.2); crate(k, -2.6, -2.0, 0, 0.8, 10)
    k.export(OUT)


def oil_derrick():
    """The Venture Co.'s oil works in our own design: a tall iron lattice derrick, a rocking pump beside it, a black pool
    of oil, pipes snaking off to rusted tanks, barrels and spilled black puddles."""
    k = Kit('lm_oil_derrick', seed=910)
    RUST = Paint('#6a4030', top='#8a5a40', dark=0.5, blotch=0.45, var='#4a2e22')
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 1.8, sy * 1.8, 0), (sx * 0.4, sy * 0.4, 11)], 0.12, paint=IRON, n=4)
    for z in (2.0, 4.0, 6.0, 8.0):
        r = 1.8 - 1.4 * z / 11
        for s in (-1, 1):
            k.box((r * 2, 0.1, 0.1), (0, s * r, z), paint=IRON)
            k.box((0.1, r * 2, 0.1), (s * r, 0, z), paint=IRON)
        k.box((r * 2.8, 0.08, 0.08), (0, -r, z + 1.0), rot=(0, 35, 0), paint=IRON)
    k.box((1.4, 1.4, 0.3), (0, 0, 11), paint=RUST)
    k.disc(2.6, (0, -0.4, 0.04), n=16, paint=OIL)
    # (Pump jack.)
    k.box((0.4, 1.2, 2.2), (-3.6, 0.6, 0), paint=RUST)
    k.box((4.0, 0.3, 0.4), (-3.6, 0.6, 2.4), rot=(0, 12, 0), paint=RUST)
    k.box((0.6, 0.6, 1.0), (-5.4, 0.6, 2.2), rot=(0, 12, 0), paint=IRON)
    # (Tanks and pipes.)
    for x, y in ((4.2, 1.8), (4.6, -1.4)):
        k.cyl(1.3, 1.3, 2.6, (x, y, 0), n=12, paint=RUST)
        k.cyl(1.3, 0.3, 0.4, (x, y, 2.6), n=12, paint=IRON)
    k.tube([(0.6, 0.4, 0.3), (2.0, 0.8, 0.3), (2.9, 1.8, 0.5)], 0.18, paint=IRON, n=6)
    k.tube([(0.6, -0.2, 0.3), (2.6, -1.0, 0.3), (3.3, -1.4, 0.7)], 0.18, paint=IRON, n=6)
    for x, y in ((2.0, -3.0), (2.8, -3.2), (2.4, -2.4)): barrel(k, x, y)
    k.disc(0.9, (3.0, -2.0, 0.03), n=10, paint=OIL)
    k.export(OUT)


def racetrack():
    """The Shimmering Flats' racetrack in our own design: a salt-white oval scored with tyre ruts, chequered posts at the
    start line, a little timber grandstand under a striped awning, a rocket car up on blocks."""
    k = Kit('lm_racetrack', seed=911)
    SALT = Paint('#ece6da', top='#fffaf0', dark=0.95, blotch=0.12)
    k.disc(9.0, (0, 0, 0.03), n=28, paint=SALT)
    k.cyl(6.4, 6.4, 0.06, (0, 0, 0.03), n=28, paint=Paint('#a89c8a', dark=0.9, blotch=0.2), cap=False)
    k.cyl(5.6, 5.6, 0.06, (0, 0, 0.03), n=28, paint=Paint('#a89c8a', dark=0.9, blotch=0.2), cap=False)
    CHK = Paint('#202020', dark=1.0)
    for s in (-1, 1):
        k.box((0.2, 0.2, 2.6), (s * 0.9 + 0.0, -6.0 + s * 0.9, 0), paint=WHITE)
    for i in range(6):
        k.box((0.3, 0.05, 0.3), (-0.9 + i * 0.36, -6.0, 2.4 - (i % 2) * 0.3), paint=CHK if i % 2 else WHITE)
    # (Grandstand at the back.)
    for j in range(3):
        k.box((5.0, 0.8, 0.5 + j * 0.5), (0, 6.2 + j * 0.8, 0), paint=WOOD)
    for s in (-1, 1): k.box((0.2, 0.2, 3.2), (s * 2.4, 6.0, 0), paint=WOOD_D)
    for i in range(6):
        k.box((0.9, 2.8, 0.1), (-2.25 + i * 0.9, 7.0, 3.2), rot=(12, 0, 0), paint=RED if i % 2 else WHITE)
    # (Rocket car on blocks.)
    k.box((0.8, 0.8, 0.4), (-4.0, -2.0, 0), paint=STONE_D); k.box((0.8, 0.8, 0.4), (-4.0, 1.0, 0), paint=STONE_D)
    k.cyl(0.55, 0.55, 3.8, (-4.0, -2.4, 0.9), rot=(-90, 0, 0), n=10, paint=Paint('#c8402a', top='#e06040', dark=0.6))
    k.cyl(0.55, 0.0, 1.0, (-4.0, 1.4, 0.9), rot=(-90, 0, 0), n=10, paint=IRON)
    k.cyl(0.35, 0.2, 0.6, (-4.0, -2.4, 0.9), rot=(90, 0, 0), n=8, paint=IRON)
    for s in (-1, 1): k.box((1.2, 0.1, 0.8), (-4.0 + s * 0.6, -2.0, 1.2), paint=IRON)
    k.export(OUT)


# ---------------------------------------------------------------- Blighted Marches

def hero_tomb():
    """Uther's resting place in our own design: an open tomb of pale stone on a stepped plinth, four columns under a low
    dome, a stone knight kneeling on his hammer before it, braziers either side, the grass round it still green."""
    k = Kit('lm_hero_tomb', seed=912)
    for i in range(3): k.box((8.0 - i * 1.2, 8.0 - i * 1.2, 0.35), (0, 1.0, i * 0.35), paint=WHITE, bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.42, 0.38, 4.2, (sx * 2.0, 1.0 + sy * 2.0, 1.05), n=10, paint=WHITE)
    k.box((5.4, 5.4, 0.6), (0, 1.0, 5.25), paint=WHITE, bevel=0.05)
    k.ball(2.4, (0, 1.0, 5.85), scale=(1, 1, 0.7), paint=Paint('#a8b0a0', top='#c8d0c0', dark=0.5), sub=2)
    k.box((2.2, 1.0, 0.9), (0, 1.0, 1.05), paint=MOON_D, bevel=0.05)  # (the sarcophagus)
    # (The kneeling knight, front.)
    KS = Paint('#9a9a94', top='#c8c8c0', dark=0.45, blotch=0.25)
    k.box((1.2, 1.2, 0.6), (0, -3.6, 0), paint=STONE_D)
    k.box((0.9, 0.7, 1.3), (0, -3.6, 1.0), paint=KS, bevel=0.1)
    k.box((0.8, 0.5, 0.5), (0, -3.3, 0.6), paint=KS)
    k.ball(0.32, (0, -3.6, 2.6), paint=KS, sub=2)
    for s in (-1, 1): k.ball(0.3, (s * 0.55, -3.6, 2.15), paint=KS, sub=1)
    k.box((0.14, 0.14, 1.8), (0, -4.2, 0.6), paint=KS)
    k.box((0.7, 0.45, 0.45), (0, -4.2, 0.6), paint=KS)
    for s in (-1, 1):
        k.cyl(0.25, 0.4, 1.2, (s * 3.4, -2.6, 0), n=8, paint=IRON)
        k.cyl(0.25, 0.0, 0.6, (s * 3.4, -2.6, 1.2), n=6, paint=FIRE)
    k.export(OUT)


def necropolis():
    """A Scourge necropolis in our own design (Naxxramas), hanging in the air: an upturned stepped citadel of dark stone
    lit green underneath, spikes round its rim, chains dropping from it to a ring of jagged rocks round a pool of blight
    it keeps fed, so nobody walks under it."""
    k = Kit('lm_necropolis', seed=913)
    NS = Paint('#2e3036', top='#464a52', dark=0.6, blotch=0.3, var='#26282c', refine=False)
    Z = 10.0
    for i, (r, h) in enumerate(((5.0, 1.0), (4.0, 1.0), (3.0, 1.0), (1.8, 1.0))):
        k.cyl(r, r, h, (0, 0, Z - (i + 1) * h), n=8, paint=NS)
    k.cyl(0.9, 0.0, 3.0, (0, 0, Z - 4.0), rot=(180, 0, 0), n=8, paint=NS)
    k.disc(1.6, (0, 0, Z - 4.05), rot=(180, 0, 0), n=8, paint=GREEN_GLOW)
    k.cyl(5.2, 5.2, 0.4, (0, 0, Z), n=8, paint=STONE_D)
    for i in range(8):
        a = i / 8 * math.tau + math.pi / 8
        k.cyl(0.5, 0.0, 2.6, at(a, 4.8, Z + 0.4), n=5, paint=BONE)
    for (x, y, h) in ((0, 0, 3.0), (2.2, 1.0, 1.8), (-2.0, -1.4, 2.0)):
        k.box((1.4, 1.4, h), (x, y, Z + 0.4), paint=NS)
        k.cyl(1.0, 0.0, 1.2, (x, y, Z + 0.4 + h), n=4, rot=(0, 0, 45), paint=NS)
        k.box((0.4, 0.2, 0.6), (x, y - 0.72, Z + 0.4 + h * 0.6), paint=GREEN_GLOW)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        k.tube([at(a, 3.6, Z - 1.0), at(a, 3.8, 3.0), at(a, 3.4, 0.5)], 0.08, paint=IRON, n=4)
    for i in range(10):
        a = i / 10 * math.tau
        k.cyl(0.8, 0.1, 2.0 + 1.0 * abs(math.sin(i * 2.1)), at(a, 3.6), rot=(10 * math.sin(i), 10 * math.cos(i), 0), n=5, paint=NS)
    k.disc(3.2, (0, 0, 0.05), n=16, paint=Paint('#8aff60', dark=1.0, glow=('#50e030', 0.9)))
    k.export(OUT)


# ---------------------------------------------------------------- Ashen Steppes

def black_crag():
    """Blackrock's chain bridge in our own design: a black crag rising from a moat of lava, a dark iron gate in its face,
    and a bridge of planks slung on great chains across the moat to it, fire glowing in the crag's cracks."""
    k = Kit('lm_black_crag', seed=914)
    for i in range(5):
        a = i / 5 * math.tau
        k.rock(3.0 + 0.5 * math.sin(i * 1.9), (math.cos(a) * 1.6, 3.4 + math.sin(a) * 1.4, 0), scale=(1.0, 1.0, 2.4 + 0.6 * math.cos(i * 2.3)), paint=BLACK, rough=0.2, sink=0.0, sub=1)
    k.rock(2.0, (0.4, 3.6, 7.0), scale=(1.0, 1.0, 1.6), paint=BLACK, rough=0.25, sink=0.0, sub=1)
    k.box((2.0, 0.8, 2.8), (0, 0.4, 0), paint=IRON)
    k.box((2.4, 0.6, 0.4), (0, 0.3, 2.8), paint=IRON)
    for i in range(4): k.box((0.12, 0.65, 2.6), (-0.75 + i * 0.5, -0.05, 0.1), paint=Paint('#ff7a20', dark=1.0, glow=('#ff6010', 0.6)) if i == 1 else IRON)
    for x, y, z in ((-2.4, 0.9, 3.0), (2.0, 1.2, 4.6), (-1.0, 1.8, 6.4)):
        k.box((0.18, 0.3, 1.4), (x, y, z), rot=(0, 20, 0), paint=LAVA)
    # (The moat, a crescent before it, and the bridge across.)
    for i in range(9):
        a = math.pi * (1.1 + 0.8 * i / 8)
        k.disc(1.6, (math.cos(a) * 4.0, 2.4 + math.sin(a) * 4.0, 0.06), n=10, paint=LAVA)
    for j in range(8):
        y = -4.4 + j * 0.6
        sag = 0.25 * math.sin(math.pi * j / 7)
        k.box((1.6, 0.5, 0.12), (0, y, 0.5 - sag), paint=WOOD_D)
    for s in (-1, 1):
        k.tube([(s * 0.85, -4.6, 0.6), (s * 0.85, -2.4, 0.35), (s * 0.85, -0.2, 1.4)], 0.07, paint=IRON, n=4)
        k.tube([(s * 0.85, -4.6, 1.5), (s * 0.85, -2.4, 1.2), (s * 0.85, -0.2, 2.6)], 0.05, paint=IRON, n=4)
        k.box((0.3, 0.3, 1.8), (s * 0.85, -4.7, 0), paint=IRON)
    k.export(OUT)


def ash_pillar():
    """The Pillar of Ash in our own design: a tall ragged column of grey-black rock, cracked and glowing at its seams,
    smoke billowing off its crown, cinders and slag heaped round its foot."""
    k = Kit('lm_ash_pillar', seed=915)
    z = 0.0
    for i, r in enumerate((2.6, 2.2, 2.0, 1.8, 1.6, 1.4)):
        k.rock(r, (0.2 * math.sin(i * 1.7), 0.2 * math.cos(i * 1.3), z + r * 0.6), scale=(1, 1, 1.0), paint=Paint('#3a3634', top='#5a5450', dark=0.5, blotch=0.4, refine=False), rough=0.22, sink=0.0, sub=1)
        z += r * 1.15
    for i in range(6):
        a = i * 1.1
        k.box((0.2, 0.25, 1.5), at(a, 1.9 - i * 0.12, 1.2 + i * 1.8), rot=(0, 15 * math.sin(i), math.degrees(a)), paint=LAVA)
    SMOKE = Paint('#6a6664', top='#9a9694', dark=0.75, blotch=0.3, smooth=True)
    for i, (x, y, dz, r) in enumerate(((0, 0, 1.0, 1.6), (0.8, 0.4, 2.4, 2.0), (1.8, 0.6, 3.8, 2.3), (3.0, 1.0, 5.0, 2.4))):
        k.ball(r, (x, y, z + dz), scale=(1.2, 1.0, 0.8), paint=SMOKE, sub=2, jitter=0.2)
    for i in range(9):
        a = i / 9 * math.tau
        k.rock(0.5 + 0.3 * math.sin(i * 2.3), at(a, 3.4), paint=BLACK, sub=1)
    k.disc(3.2, (0, 0, 0.04), n=16, paint=Paint('#2a2624', dark=0.9, blotch=0.4))
    for i in range(5): k.disc(0.5, at(i * 1.3, 2.5, 0.06), n=8, paint=EMBER)
    k.export(OUT)


# ---------------------------------------------------------------- Dun Khaldar

def frozen_lake():
    """Lake Kel'Theril's ruins in our own design: a round frozen lake, pale and cracked, the white columns and broken
    arches of an elven town standing up through the ice, a fallen statue lying on it, snow drifted along the shore."""
    k = Kit('lm_frozen_lake', seed=916)
    k.disc(7.0, (0, 1.0, 0.04), n=24, paint=ICE)
    for i in range(6):
        a = i / 6 * math.tau + 0.3
        k.tube([(0, 1.0, 0.08), at(a, 3.0 + i % 2), (math.cos(a + 0.3) * 6.0, 1.0 + math.sin(a + 0.3) * 6.0, 0.08)], 0.03,
               paint=Paint('#ffffff', dark=1.0), n=3)
    for x, y, h, br in ((-3.0, 3.6, 4.6, False), (-1.0, 4.4, 2.0, True), (1.8, 4.2, 5.0, False), (3.8, 2.0, 1.4, True), (-4.2, 0.6, 3.0, False)):
        column(k, x, y, h, paint=MOON, broken=br, trim=MOON_TRIM)
        if not br: k.ball(0.6, (x, y, h + 0.8), scale=(1.2, 1.2, 0.4), paint=SNOW, sub=1)
    pts = [(-0.6 + 2.4 * math.cos(math.pi * t / 6), 3.9, 5.2 + 1.3 * math.sin(math.pi * t / 6)) for t in range(7)]
    k.tube(pts, 0.32, paint=MOON, n=6)
    # (The fallen statue, an elf priestess lying on the ice.)
    k.box((0.9, 3.0, 0.7), (1.2, -0.2, 0.1), rot=(0, 0, 20), paint=MOON, bevel=0.15)
    k.ball(0.45, (1.8, -1.9, 0.5), paint=MOON, sub=2)
    k.box((0.3, 1.6, 0.3), (0.6, -1.3, 0.7), rot=(0, 0, 40), paint=MOON)
    for i in range(9):
        a = i / 9 * math.tau
        k.ball(1.4, (math.cos(a) * 7.4, 1.0 + math.sin(a) * 7.4, 0), scale=(1.6, 1.0, 0.35), paint=SNOW, sub=2, jitter=0.2)
    k.export(OUT)


# ---------------------------------------------------------------- Sunscorch Expanse

def hourglass_cave():
    """The Caverns of Time's mouth in our own design: a great sandstone mound with a deep arched cave mouth, a huge
    bronze hourglass standing on its brow, sand pouring in a gold stream, a ramp of drift sand leading in."""
    k = Kit('lm_hourglass_cave', seed=917)
    for i in range(7):
        a = math.pi * (0.0 + i / 6)
        k.rock(3.2 + 0.4 * math.sin(i * 2.0), (math.cos(a) * 4.6, 3.4 + math.sin(a) * 2.6, 0), scale=(1.1, 1.0, 1.3), paint=SANDST, rough=0.18, sink=0.0, sub=1)
    k.rock(4.0, (0, 4.0, 2.0), scale=(1.4, 1.0, 1.1), paint=SANDST, rough=0.15, sink=0.0, sub=1)
    k.box((3.0, 2.0, 3.6), (0, 0.8, 0), paint=Paint('#140e0a', dark=0.7))
    pts = [(1.8 * math.cos(math.pi * t / 8), 0.0, 3.4 + 1.4 * math.sin(math.pi * t / 8)) for t in range(9)]
    k.tube(pts, 0.5, paint=SANDST, n=6)
    for s in (-1, 1): k.box((1.0, 1.0, 3.6), (s * 1.9, 0.0, 0), paint=SANDST)
    # (The hourglass on top.)
    H = (0.0, 3.6, 7.4)
    for dz in (0.0, 4.2): k.cyl(1.4, 1.4, 0.3, (H[0], H[1], H[2] + dz), n=10, paint=BRONZE)
    for i in range(3):
        a = i / 3 * math.tau
        k.cyl(0.12, 0.12, 4.2, (H[0] + math.cos(a) * 1.25, H[1] + math.sin(a) * 1.25, H[2]), n=5, paint=BRONZE)
    GLASS = Paint('#d8e8f0', dark=1.0, glow=('#a0c8e0', 0.35), smooth=True)
    k.cyl(1.0, 0.15, 2.0, (H[0], H[1], H[2] + 2.3), n=10, paint=GLASS)
    k.cyl(0.15, 1.0, 2.0, (H[0], H[1], H[2] + 0.3), n=10, paint=GLASS)
    k.cyl(0.9, 0.0, 0.9, (H[0], H[1], H[2] + 0.35), n=10, paint=Paint('#ffd060', dark=1.0, glow=('#ffb030', 0.9)))
    k.tube([(0, 1.0, 7.2), (0, -0.2, 4.2), (0, -0.6, 0.4)], 0.12, paint=Paint('#ffd060', dark=1.0, glow=('#ffb030', 0.8)), n=4)
    k.ball(2.0, (0, -2.4, 0), scale=(1.8, 1.6, 0.3), paint=SAND, sub=2)
    k.export(OUT)


# ---------------------------------------------------------------- Sorrowtide Coast

def lighthouse():
    """A lighthouse in our own design (Westfall's, Sentry Point's): a tapering white tower banded red on a heap of
    rocks, a lantern room with a great glowing lamp, a railed gallery, a keeper's cottage at its foot."""
    k = Kit('lm_lighthouse', seed=918)
    for i in range(8):
        a = i / 8 * math.tau
        k.rock(1.6, at(a, 2.4), scale=(1.2, 1.0, 0.6), paint=STONE_D, sub=1)
    k.cyl(3.0, 2.8, 0.8, (0, 0, 0), n=12, paint=STONE)
    z = 0.8
    for i in range(5):
        r0 = 2.0 - i * 0.18
        k.cyl(r0, r0 - 0.18, 2.0, (0, 0, z), n=12, paint=WHITE if i % 2 == 0 else RED)
        z += 2.0
    k.cyl(1.6, 1.6, 0.25, (0, 0, z), n=12, paint=IRON)
    for i in range(12): k.box((0.08, 0.08, 0.7), at(i / 12 * math.tau, 1.5, z + 0.25), paint=IRON)
    k.cyl(0.9, 0.9, 1.6, (0, 0, z + 0.25), n=8, paint=Paint('#fff0b0', dark=1.0, glow=('#ffe080', 2.2)))
    k.cyl(1.2, 0.1, 1.1, (0, 0, z + 1.85), n=8, paint=RED)
    k.box((0.9, 0.3, 1.7), (0, -1.95, 0.8), paint=WOOD_D)
    # (The keeper's cottage.)
    k.box((3.0, 2.6, 2.2), (3.8, -1.6, 0), paint=WHITE)
    k.cyl(2.4, 0.1, 1.6, (3.8, -1.6, 2.2), n=4, rot=(0, 0, 45), paint=SLATE)
    k.box((0.7, 0.2, 1.4), (3.8, -2.92, 0), paint=WOOD_D)
    barrel(k, 1.6, -3.0)
    k.export(OUT)


def shark_arch():
    """A port's gateway in our own design (Booty Bay's): the jaws of some monstrous shark set up on the rocks as an arch,
    rows of great white teeth along both jaws, ropes and lanterns strung from them, a jetty of planks running under."""
    k = Kit('lm_shark_arch', seed=919)
    for s in (-1, 1):
        k.rock(1.8, (s * 4.4, 0.4, 0), scale=(1.2, 1.4, 0.8), paint=STONE_D, sub=1)
    # (The two jaws: upper arching high, lower a low curve, as an open mouth.)
    up = [(4.2 * math.cos(math.pi * t / 10), 0.0, 1.0 + 7.0 * math.sin(math.pi * t / 10)) for t in range(11)]
    lo = [(4.0 * math.cos(math.pi * t / 10), -0.4 - 3.2 * math.sin(math.pi * t / 10), 0.3) for t in range(11)]
    k.tube(up, 0.55, paint=BONE, n=7)
    k.tube(lo, 0.45, paint=BONE, n=7)
    for t in range(1, 10):
        a = math.pi * t / 10
        x, z = 4.2 * math.cos(a), 1.0 + 7.0 * math.sin(a)
        nx, nz = -math.cos(a), -math.sin(a)  # (teeth point into the mouth)
        k.cyl(0.32, 0.0, 1.1, (x + nx * 0.3, 0.0, z + nz * 0.3), rot=(0, math.degrees(math.atan2(nx, nz)), 0), n=5, paint=Paint('#f4efe0', dark=0.6))
        if 1 < t < 9:
            x2, y2 = 4.0 * math.cos(a), -0.4 - 3.2 * math.sin(a)
            if abs(x2) > 1.9: k.cyl(0.22, 0.0, 0.7, (x2, y2, 0.6), n=5, paint=Paint('#f4efe0', dark=0.6))
    for t in (3, 7):
        a = math.pi * t / 10
        k.tube([(4.2 * math.cos(a), 0, 1.0 + 7.0 * math.sin(a)), (4.2 * math.cos(a) * 0.8, -0.1, 5.0)], 0.03, paint=CANVAS, n=3)
        k.ball(0.25, (4.2 * math.cos(a) * 0.8, -0.1, 4.8), paint=LIGHT, sub=1)
    for j in range(10):
        k.box((3.0, 0.6, 0.15), (0, -4.0 + j * 0.8, 0.25), rot=(0, 0, 3 * math.sin(j)), paint=WOOD)
    for s in (-1, 1):
        for y in (-3.8, -0.2, 3.0): k.cyl(0.15, 0.15, 1.2, (s * 1.6, y, 0), n=6, paint=WOOD_D)
    k.export(OUT)


PIECES = {'abbey': abbey, 'magetower': mage_tower, 'colossi': twin_colossi, 'dreamgate': dream_gate, 'moontree': moon_tree,
          'darkspire': dark_spire, 'violetdome': violet_dome, 'digsite': dig_site, 'greatlift': great_lift,
          'derrick': oil_derrick, 'racetrack': racetrack, 'herotomb': hero_tomb, 'necropolis': necropolis,
          'blackcrag': black_crag, 'ashpillar': ash_pillar, 'frozenlake': frozen_lake, 'hourglass': hourglass_cave,
          'lighthouse': lighthouse, 'sharkarch': shark_arch}
if __name__ == '__main__':
    which = ARGS[1:]
    for name, fn in PIECES.items():
        if not which or name in which: fn()
