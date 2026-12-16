# The landmarks the WoW zone census found missing (2026-12-16, Steve: "build all 22"): each zone's best-known sight in
# Classic that we had no set piece for, in our own design. Each piece stands on the ground at the origin, its front
# (where its camp stands) toward -Y.
#
#   Brightwood Forest:  windmill (Westfall's mills), burnt village (Moonbrook), gnoll camp (the Riverpaw's)
#   Highbough Wilds:    great ruin (Dire Maul's gate), ogre camp (the Gordunni's)
#   Blighted Marches:   Scourge ziggurat, plague cauldron, fallen town gate (Stratholme, Andorhal)
#   Thornmaw Jungle:    troll arena (the Gurubashi Arena), hunters' camp (Nesingwary's)
#   Skyspire Canyons:   logging camp (Windshear Crag's)
#   Duskpine Forest:    dark keep (Shadowfang Keep)
#   Mistvale:           Highborne ruins (Bashal'Aran, Ameth'Aran), the great glaive (the Master's Glaive)
#   Sunscorch Expanse:  scarab gate (Ahn'Qiraj's wall and gong)
#
#   python scripts/blender/lm_census.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

STONE = Paint('#7a746a', top='#a8a092', dark=0.45, blotch=0.35, var='#6a6a5a', freq=0.7)
STONE_D = Paint('#55504a', top='#7a746a', dark=0.5, blotch=0.35, freq=0.7)
WOOD = Paint('#6a4a2c', top='#8a6a44', dark=0.5, blotch=0.35, var='#5a3e26')
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
CHAR = Paint('#1e1a16', top='#3a322a', dark=0.6, blotch=0.45, var='#2a2018', freq=1.6)
ASH = Paint('#4a4642', top='#6a6460', dark=0.5, blotch=0.4)
THATCH = Paint('#8a7240', top='#b0985a', dark=0.55, blotch=0.45, var='#6a5a30', freq=2.0)
CANVAS = Paint('#c8bc9c', top='#e4dcc0', dark=0.45, blotch=0.3, var='#a89c7c')
SAIL = Paint('#b8ac8c', top='#dcd2b4', dark=0.4, blotch=0.35, var='#9a8e70')
RED = Paint('#8a2a1e', top='#a83a2a', dark=0.5, blotch=0.3)
HIDE = Paint('#8a6a48', top='#b08e66', dark=0.5, blotch=0.4, var='#6a4e34')
HIDE_D = Paint('#5e4430', top='#7e5e42', dark=0.5, blotch=0.4)
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
FIRE = Paint('#ff8a20', dark=1.0, glow=('#ff7010', 2.0))
EMBER = Paint('#ff5a10', dark=1.0, glow=('#e04008', 1.2))
MOSS = Paint('#4a6a2e', top='#6a8a3a', dark=0.6, blotch=0.4, smooth=True)
IVY = Paint('#3a5a24', top='#5a7a34', dark=0.55, blotch=0.4)


def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)


def crenels(k, x0, x1, y, z, paint, step=0.9, size=(0.5, 0.5, 0.55), along='x', skip=()):
    """Merlons along a wall top, from x0 to x1 at y (or along y if along='y')."""
    n = max(1, int(abs(x1 - x0) / step))
    for i in range(n + 1):
        if i in skip: continue
        t = x0 + (x1 - x0) * i / n
        loc = (t, y, z) if along == 'x' else (y, t, z)
        k.box(size, loc, paint=paint, bevel=0.03)


def sack(k, x, y, z=0.0, paint=CANVAS):
    k.ball(0.32, (x, y, z + 0.28), scale=(1, 0.9, 1.1), paint=paint, sub=2, jitter=0.03)


def barrel(k, x, y, z=0.0):
    k.cyl(0.36, 0.36, 0.95, (x, y, z), n=10, paint=WOOD)
    for h in (0.18, 0.75): k.cyl(0.38, 0.38, 0.06, (x, y, z + h), n=10, paint=IRON)


def crate(k, x, y, z=0.0, s=0.8, rz=0):
    k.box((s, s, s), (x, y, z), rot=(0, 0, rz), paint=WOOD, bevel=0.03)


def fire(k, x, y, r=0.7):
    """A ring of stones round a bed of embers and low flames."""
    for i in range(9):
        a = i / 9 * math.tau
        k.rock(0.2, (x + math.cos(a) * r, y + math.sin(a) * r, 0), paint=STONE_D)
    k.disc(r * 0.8, (x, y, 0.05), n=10, paint=EMBER)
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        k.tube([(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, 0.1), (x + math.cos(a + 2.6) * r * 0.5, y + math.sin(a + 2.6) * r * 0.5, 0.25)], 0.08, CHAR, n=5)
    k.cyl(r * 0.45, 0.0, 0.9, (x, y, 0.08), n=6, paint=FIRE)


# ---------------------------------------------------------------- Brightwood Forest

def windmill():
    """Westfall's windmill: a tapering round tower of fieldstone with a timber cap, four lattice sails with patched canvas
    on a hub facing the camp, a door and a little window, sacks of grain and a cart by the door."""
    k = Kit('lm_windmill', seed=701)
    k.cyl(2.5, 1.85, 6.4, (0, 0, 0), n=14, paint=STONE, rings=4, jitter=0.04)
    k.cyl(2.6, 2.6, 0.4, (0, 0, 0), n=14, paint=STONE_D)
    for z in (2.2, 4.4):  # (timber bands)
        r = 2.5 - (2.5 - 1.85) * z / 6.4 + 0.04
        k.cyl(r, r - 0.02, 0.18, (0, 0, z), n=14, paint=WOOD_D)
    # (The cap: a timber drum and a steep shingled cone, a little ridge finial.)
    k.cyl(2.05, 2.05, 0.5, (0, 0, 6.35), n=14, paint=WOOD_D)
    k.cyl(2.3, 0.15, 2.6, (0, 0, 6.8), n=14, paint=Paint('#6a3a26', top='#8a4e32', dark=0.5, blotch=0.35, var='#5a3020'), rings=3)
    k.cyl(0.12, 0.0, 0.6, (0, 0, 9.35), n=6, paint=WOOD_D)
    # (Door, window.)
    k.box((1.0, 0.3, 1.8), (0, -2.38, 0.35), paint=WOOD_D, bevel=0.03)
    k.box((1.2, 0.2, 0.15), (0, -2.42, 2.15), paint=WOOD_D)
    k.box((0.5, 0.2, 0.6), (0.3, -2.08, 3.6), rot=(8, 0, 0), paint=Paint('#e8c060', dark=1.0, glow=('#ffb040', 0.5)))
    # (The hub and four sails, a little turned.)
    hub = (0, -2.35, 7.0)
    k.cyl(0.35, 0.3, 0.9, hub, rot=(90, 0, 0), n=10, paint=WOOD_D)
    s0 = k.mark()
    for i in range(4):
        a = math.radians(i * 90 + 20)
        ca, sa = math.cos(a), math.sin(a)
        L = 4.6
        k.box((0.18, 0.18, L), (0, 0, 0.2), rot=(0, math.degrees(a), 0), paint=WOOD)
        # (The lattice on one side of the stock, canvas on it, one sail torn short.)
        w = 1.1; L2 = L if i != 2 else 3.0
        for j in range(5):
            t = 0.9 + j * (L2 - 0.9) / 4
            k.box((w, 0.08, 0.07), (0, 0, 0), rot=(0, math.degrees(a), 0), paint=WOOD_D)
            k.transform(k.parts[-1][0], (ca * 0 + sa * t + ca * w / 2 * 0 + (-sa) * 0, 0, 0))
            k.transform(k.parts[-1][0], (ca * w / 2 * 1.0, 0, 0)) if False else None
        k.plane((w * 0.95, L2 - 0.9), (0, 0, 0), rot=(90, -math.degrees(a), 0), paint=SAIL, sub=2, sag=0.05)
    # (Rebuilt simply below: the loop above lays the stocks; the lattice and canvas are placed by hand per sail.)
    del k.parts[s0:]
    for i in range(4):
        a = math.radians(i * 90 + 20)
        L = 4.6; L2 = L if i != 2 else 3.0; w = 1.1
        st = k.mark()
        k.box((0.2, 0.16, L), (0, 0, 0), paint=WOOD)  # (stock, up the sail's own Z)
        for j in range(5):
            z = 0.9 + j * (L2 - 0.9) / 4
            k.box((w, 0.08, 0.08), (w / 2, 0, z), paint=WOOD_D)
        k.box((0.08, 0.08, L2 - 0.9), (w, 0, 0.9), paint=WOOD_D)
        k.plane((w * 0.92, L2 - 0.9), (w / 2, 0.06, 0.9 + (L2 - 0.9) / 2), rot=(90, 0, 0), paint=SAIL, sub=3, sag=0.06)
        k.group(st, (hub[0], hub[1] - 0.55, hub[2]), (0, math.degrees(a), 0))
    # (By the door: sacks, a barrel, a hand cart.)
    for x, y in ((1.5, -2.6), (1.9, -2.3), (1.7, -2.9)): sack(k, x, y)
    barrel(k, -1.7, -2.4)
    k.box((1.4, 0.9, 0.12), (-2.6, -3.4, 0.45), rot=(0, -6, 20), paint=WOOD)
    k.cyl(0.4, 0.4, 0.08, (-2.6, -3.9, 0.4), rot=(90, 0, 20), n=10, paint=WOOD_D)
    k.tube([(-2.0, -3.8, 0.55), (-1.0, -4.3, 0.75)], 0.05, WOOD_D, n=5)
    k.export(OUT)


def cottage(k, x, y, rz, w=5.0, d=3.6, fallen=0.5, seed=0):
    """A burnt cottage: stone footing and half walls, a chimney still standing, charred posts and a few roof beams
    fallen in, ash on the floor."""
    st = k.mark()
    k.box((w, d, 0.1), (0, 0, 0), paint=ASH)
    for sx in (-1, 1):  # (gable ends: stone, broken)
        h = 1.9 if sx < 0 else 1.1
        k.box((0.4, d, h), (sx * (w / 2 - 0.2), 0, 0), paint=STONE, jitter=0.06)
    for sy in (-1, 1):
        k.box((w * 0.35, 0.35, 0.9), (-w * 0.3, sy * (d / 2 - 0.17), 0), paint=STONE, jitter=0.06)
        k.box((w * 0.25, 0.35, 0.5), (w * 0.3, sy * (d / 2 - 0.17), 0), paint=STONE, jitter=0.06)
    k.box((0.9, 0.9, 3.8), (-w / 2 - 0.2, 0.5, 0), paint=STONE_D, taper=0.85, jitter=0.03)  # (the chimney)
    for px, py in ((-w / 2 + 0.4, -d / 2 + 0.3), (w / 2 - 0.4, -d / 2 + 0.3), (-w / 2 + 0.4, d / 2 - 0.3), (0.2, d / 2 - 0.3)):
        k.box((0.24, 0.24, 2.2 + (px > 0) * -0.8), (px, py, 0), paint=CHAR)
    k.box((w * 0.9, 0.22, 0.22), (-0.2, -d / 2 + 0.3, 2.1), rot=(0, 8, 0), paint=CHAR)
    for i in range(4):  # (rafters fallen in)
        k.box((0.18, d * 0.9, 0.18), (-1.5 + i * 0.9, 0.2, 0.2), rot=(35 + i * 9, 0, 10 * (i - 1.5)), paint=CHAR)
    k.box((1.6, 1.3, 0.12), (0.8, 0.4, 0.15), rot=(0, 18, 30), paint=Paint('#4a3a2a', top='#6a5236', dark=0.6, blotch=0.5))  # (a slab of fallen thatch, burnt)
    k.group(st, (x, y, 0), (0, 0, rz))


def burnt_village():
    """Moonbrook as the outlaws left it: three burnt cottages round a little green, a stone well with its winch in the
    middle, a broken cart, a red outlaw banner on a pole over the well, crates of loot."""
    k = Kit('lm_burnt_village', seed=702)
    cottage(k, -5.0, 2.0, 70)
    cottage(k, 1.0, 5.6, 0, w=5.6)
    cottage(k, 6.0, 1.4, -75, w=4.6)
    # (The well.)
    k.cyl(0.95, 0.95, 0.85, (0, -0.4, 0), n=12, paint=STONE)
    k.disc(0.75, (0, -0.4, 0.8), n=12, paint=Paint('#1a2a30', dark=0.8))
    for sx in (-1, 1): k.box((0.16, 0.16, 1.9), (sx * 0.85, -0.4, 0.6), paint=WOOD_D)
    k.box((1.9, 0.16, 0.16), (0, -0.4, 2.4), paint=WOOD_D)
    k.cyl(0.13, 0.13, 1.5, (-0.75, -0.4, 2.05), rot=(0, 90, 0), n=6, paint=WOOD)
    # (The outlaws' banner, a red cloth on a pole leaning by the well.)
    k.cyl(0.06, 0.05, 4.4, (1.3, 0.3, 0), rot=(4, -6, 0), n=6, paint=WOOD_D)
    k.plane((0.9, 1.3), (1.85, 0.3, 3.6), rot=(90, 0, 0), paint=RED, sub=3, sag=0.05)
    # (A broken cart, a wheel off.)
    k.box((1.8, 1.0, 0.12), (-2.6, -3.0, 0.4), rot=(0, 12, 25), paint=WOOD)
    k.cyl(0.45, 0.45, 0.08, (-2.1, -3.6, 0.0), rot=(90, 0, 25), n=10, paint=WOOD_D)
    k.cyl(0.45, 0.45, 0.08, (-3.4, -2.2, 0.0), rot=(5, 0, 0), n=10, paint=WOOD_D)
    for x, y, rz in ((2.4, -2.4, 15), (3.1, -2.0, 40)): crate(k, x, y, 0, 0.7, rz)
    crate(k, 2.7, -2.2, 0.7, 0.55, 5)
    sack(k, 3.4, -2.8); barrel(k, -1.5, 3.0)
    k.export(OUT)


def gnoll_camp():
    """The Riverpaw's camp: two hide lean-tos on crooked poles round a bonfire with a spit, a fence of sharpened stakes
    behind, a rack of drying pelts, a skull on a pole, bones gnawed and thrown about."""
    k = Kit('lm_gnoll_camp', seed=703)
    fire(k, 0, 0, 0.8)
    for sx in (-1, 1): k.tube([(sx * 1.1, 0, 0), (sx * 0.9, 0, 1.3)], 0.06, WOOD_D, n=5)
    k.tube([(-1.0, 0, 1.25), (1.0, 0, 1.25)], 0.05, WOOD_D, n=5)
    k.ball(0.35, (0, 0, 1.15), scale=(1.4, 0.7, 0.7), paint=Paint('#7a3a22', top='#a8562e', dark=0.5, blotch=0.3), sub=2)
    for s, a in ((-1, 2.4), (1, 0.75)):  # (lean-tos: a ridge pole on two forks, hides slung over, open toward the fire)
        st = k.mark()
        for x in (-1.3, 1.3): k.tube([(x, 0.6, 0), (x, 0.0, 2.1)], 0.08, WOOD_D, n=5)
        k.tube([(-1.6, 0.0, 2.05), (1.6, 0.05, 2.1)], 0.08, WOOD_D, n=5)
        k.plane((3.0, 2.6), (0, 0.95, 1.05), rot=(-52, 0, 0), paint=HIDE, sub=3, sag=0.12, jitter=0.04)
        k.plane((1.4, 1.2), (-0.7, 1.4, 0.05), rot=(0, 0, 10), paint=HIDE_D, sub=1)
        k.group(st, at(a, 3.6), (0, 0, math.degrees(a) - 90))
    # (Stakes in an arc behind.)
    for i in range(13):
        a = math.pi * (0.15 + 0.7 * i / 12)
        d = 5.4 + 0.2 * math.sin(i * 1.7)
        k.cyl(0.12, 0.0, 1.6 + 0.3 * math.sin(i * 2.3), at(a, d), rot=(math.sin(i) * 10, 8, 0), n=5, paint=WOOD)
    # (Pelt rack.)
    st = k.mark()
    for x in (-0.9, 0.9): k.cyl(0.07, 0.06, 1.8, (x, 0, 0), n=5, paint=WOOD_D)
    k.tube([(-1.0, 0, 1.7), (1.0, 0, 1.7)], 0.05, WOOD_D, n=5)
    k.plane((0.7, 1.0), (-0.45, 0.02, 1.2), rot=(90, 0, 0), paint=HIDE, sub=1)
    k.plane((0.7, 0.9), (0.45, 0.02, 1.25), rot=(90, 0, 0), paint=Paint('#6a6a68', top='#8a8a86', dark=0.5, blotch=0.4), sub=1)
    k.group(st, (-3.6, -1.4, 0), (0, 0, 70))
    # (Skull pole.)
    k.cyl(0.06, 0.05, 2.2, (2.6, -2.0, 0), n=5, paint=WOOD_D)
    k.ball(0.22, (2.6, -2.0, 2.25), scale=(0.9, 1.2, 0.9), paint=BONE)
    for i in range(6):
        a = k.r.random() * math.tau; d = 1.6 + k.r.random() * 2.2
        x, y, _ = at(a, d)
        k.tube([(x, y, 0.05), (x + 0.4 * math.cos(a + 1), y + 0.4 * math.sin(a + 1), 0.05)], 0.05, BONE, n=4)
    k.export(OUT)


# ---------------------------------------------------------------- the Highbough Wilds (Feralas)

ELF = Paint('#9aa0a8', top='#c8ccd4', dark=0.45, blotch=0.3, var='#8a8ea0', freq=0.8)
ELF_D = Paint('#6a7080', top='#8e94a4', dark=0.5, blotch=0.3)
ELF_TRIM = Paint('#3a7a7a', top='#5aa0a0', dark=0.45, blotch=0.25)


def column(k, x, y, h, r=0.38, paint=ELF, broken=False, trim=ELF_TRIM):
    k.box((r * 2.6, r * 2.6, 0.35), (x, y, 0), paint=ELF_D, bevel=0.04)
    k.cyl(r, r * 0.92, h, (x, y, 0.35), n=10, paint=paint, rings=2, jitter=0.02 if broken else 0)
    if not broken:
        k.box((r * 2.6, r * 2.6, 0.3), (x, y, h + 0.35), paint=trim, bevel=0.04)
    else:
        k.rock(r * 0.8, (x + 0.6, y - 0.4, 0), scale=(1.4, 0.9, 0.7), paint=paint, rough=0.15)


def great_ruin():
    """Dire Maul's gate in our own design: a broad stair up to a terrace, on it a towering broken gateway of grey-white
    Highborne stone (two great piers and half the arch between, teal-trimmed), columns standing and fallen to either
    side, ivy and moss over all."""
    k = Kit('lm_great_ruin', seed=711)
    # (The terrace and the stair up to it from the front.)
    k.box((14, 7, 0.9), (0, 2.2, 0), paint=ELF_D, jitter=0.05)
    for i in range(3):
        k.box((6.0, 0.7, 0.3 * (i + 1)), (0, -1.6 - (2 - i) * 0.7 + 0.35, 0), paint=ELF, bevel=0.03)
    # (The gate: two piers, a lintel arch broken off on the right.)
    for sx in (-1, 1):
        h = 8.6 if sx < 0 else 7.2
        k.box((1.7, 1.7, h), (sx * 2.8, 2.0, 0.9), paint=ELF, taper=0.92, bevel=0.06)
        k.box((2.1, 2.1, 0.5), (sx * 2.8, 2.0, 0.9), paint=ELF_D, bevel=0.05)
        k.box((2.0, 2.0, 0.4), (sx * 2.8, 2.0, 0.9 + h), paint=ELF_TRIM, bevel=0.05)
        k.box((0.5, 0.2, h * 0.6), (sx * 2.8, 1.12, 2.4), paint=ELF_TRIM)  # (a teal inlay down each pier's face)
    pts = []
    for i in range(9):  # (the arch, from the left pier's top, broken two thirds across)
        t = i / 12; a = math.pi * t
        pts.append((-2.8 * math.cos(a), 2.0, 9.0 + 1.8 * math.sin(a)))
    k.tube(pts, 0.55, ELF, n=6, flat=(1, 1.4))
    k.rock(0.9, (4.6, -0.6, 0.9), scale=(1.3, 0.8, 0.6), paint=ELF, rough=0.12)  # (the fallen half of the arch)
    k.box((2.6, 0.9, 0.9), (5.6, 0.6, 0.9), rot=(0, 10, 40), paint=ELF, bevel=0.05)
    # (Columns along the terrace's front, some broken; one fallen across the stair's foot.)
    for x, h, br in ((-6.2, 5.2, False), (-4.6, 2.6, True), (4.6, 5.0, False), (6.3, 1.8, True)):
        k.group(k.mark(), (0, 0, 0)); column(k, x, 0.0, h, broken=br)
        k.group(len(k.parts) - (4 if not br else 4), (0, 0, 0.9))
    k.cyl(0.36, 0.34, 4.4, (-3.4, -4.4, 0.35), rot=(0, 90, 18), n=10, paint=ELF)
    # (Ivy and moss.)
    for sx, z in ((-1, 6.0), (1, 3.5), (-1, 2.0)):
        k.ball(0.8, (sx * 2.8 + sx * 0.6, 1.2, z), scale=(0.7, 0.6, 1.6), paint=IVY, sub=2, jitter=0.15)
    for x in (-6, -2.5, 3, 6.4):
        k.ball(1.0, (x, 4.8, 0.9), scale=(1.2, 0.8, 0.35), paint=MOSS, sub=2, jitter=0.12)
    k.export(OUT)


def ogre_camp():
    """The Gordunni's camp: one great hide tent on tree-trunk poles (ogre-sized), a cauldron on a fire, a crude banner
    pole with a skull and a red cloth, log seats, a meat rack, a heap of bones."""
    k = Kit('lm_ogre_camp', seed=712)
    st = k.mark()  # (the tent, behind)
    for i in range(7):
        a = math.pi * (0.1 + 0.8 * i / 6)
        k.tube([at(a, 3.4, 0), at(a, 0.6, 4.6)], 0.16, WOOD_D, n=6)
    k.cyl(3.3, 0.4, 4.4, (0, 0, 0.1), n=9, paint=HIDE, rings=3, jitter=0.12, cap=False)
    k.plane((2.2, 3.0), (0, -3.2, 1.3), rot=(-80, 0, 0), paint=Paint('#2a2018', dark=0.6))  # (the dark doorway)
    for i in range(3):
        a = k.r.random() * math.tau
        k.plane((1.2, 1.0), at(a, 2.6, 2.0 + i * 0.5), rot=(60, 0, math.degrees(a) + 90), paint=HIDE_D, sub=1)
    k.group(st, (0, 3.5, 0))
    # (Cauldron on a fire.)
    fire(k, 0, -1.4, 0.9)
    k.cyl(0.85, 0.95, 1.0, (0, -1.4, 0.35), n=12, paint=IRON)
    k.disc(0.8, (0, -1.4, 1.34), n=12, paint=Paint('#6a5a2a', top='#8a7a3a', dark=0.6))
    k.tube([(0.8, -1.4, 1.36), (1.5, -1.7, 2.0)], 0.06, WOOD, n=5)
    # (Log seats.)
    for a in (2.9, 3.9, 5.6):
        k.cyl(0.35, 0.35, 2.0, at(a, 3.0, 0.35), rot=(90, 0, math.degrees(a)), n=8, paint=WOOD)
    # (Banner pole.)
    k.cyl(0.14, 0.11, 5.4, (-3.4, -0.4, 0), n=7, paint=WOOD_D)
    k.ball(0.4, (-3.4, -0.4, 5.5), scale=(1, 1.2, 1), paint=BONE)
    k.tube([(-3.4, -0.4, 4.6), (-2.2, -0.4, 4.7)], 0.06, WOOD_D, n=5)
    k.plane((1.1, 1.9), (-2.75, -0.4, 3.7), rot=(90, 0, 0), paint=RED, sub=3, sag=0.06)
    # (Meat rack.)
    for x in (2.6, 4.2): k.cyl(0.1, 0.09, 2.4, (x, -0.6, 0), n=6, paint=WOOD_D)
    k.tube([(2.5, -0.6, 2.3), (4.3, -0.6, 2.3)], 0.07, WOOD_D, n=5)
    for x in (2.9, 3.4, 3.9): k.ball(0.25, (x, -0.6, 1.8), scale=(0.8, 0.6, 1.5), paint=Paint('#8a3020', top='#b04a30', dark=0.5, blotch=0.4), sub=2)
    for i in range(7):
        a = 4.3 + k.r.random() * 1.2; d = 2.0 + k.r.random() * 1.2
        x, y, _ = at(a, d)
        k.tube([(x, y, 0.06), (x + 0.6 * math.cos(a * 3), y + 0.6 * math.sin(a * 3), 0.06)], 0.07, BONE, n=4)
    k.export(OUT)


# ---------------------------------------------------------------- the Blighted Marches (Plaguelands)

DARK = Paint('#2c2a30', top='#46424c', dark=0.5, blotch=0.35, var='#26242a', freq=0.8)
DARK_T = Paint('#4a4652', top='#6a6474', dark=0.45, blotch=0.3)
PLAGUE = Paint('#7aff50', dark=1.0, glow=('#60e030', 1.6))
PLAGUE_SOFT = Paint('#5ad030', dark=1.0, glow=('#48b020', 0.7))
BLIGHTWOOD = Paint('#3a3226', top='#544834', dark=0.55, blotch=0.4)


def ziggurat_sc():
    """A Scourge ziggurat: three stepped tiers of dark violet-grey stone, bone-white spikes at the corners curving out,
    a ring of plague-green runes round each tier, an arched door at the front glowing green within, a crown of green
    fire on the top tier between four horn-like spires."""
    k = Kit('lm_scourge_ziggurat', seed=721)
    tiers = [(8.6, 2.2), (6.4, 2.0), (4.4, 1.8)]
    z = 0.0
    for i, (w, h) in enumerate(tiers):
        k.box((w, w, h), (0, 0, z), paint=DARK, taper=0.9, bevel=0.08)
        k.box((w * 0.92, w * 0.92, 0.25), (0, 0, z + h), paint=DARK_T, bevel=0.04)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = (sx * w * 0.44, sy * w * 0.44, z + h * 0.6)
                k.tube([c, (c[0] + sx * 0.5, c[1] + sy * 0.5, c[2] + 1.0), (c[0] + sx * 1.0, c[1] + sy * 1.0, c[2] + 1.5)], [0.3, 0.18, 0.01], BONE, n=6)
        for j in range(6):  # (runes on the front and sides)
            t = (j - 2.5) / 6 * w * 0.8
            k.box((0.3, 0.06, 0.5), (t, -w * 0.45 * (0.96 - 0.05), z + h * 0.35), paint=PLAGUE_SOFT)
        z += h + 0.25
    # (Door.)
    k.box((2.0, 0.6, 2.4), (0, -4.15, 0), paint=DARK_T, bevel=0.05)
    k.box((1.3, 0.2, 1.8), (0, -4.42, 0), paint=PLAGUE)
    k.cyl(1.0, 1.0, 0.6, (0, -4.15, 2.4), rot=(90, 0, 0), n=10, paint=DARK_T)
    # (The crown: four spires and green fire.)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 1.6, sy * 1.6, z), (sx * 1.3, sy * 1.3, z + 1.8), (sx * 0.7, sy * 0.7, z + 3.0)], [0.35, 0.22, 0.01], DARK_T, n=6)
    k.cyl(1.2, 1.3, 0.5, (0, 0, z), n=10, paint=DARK_T)
    k.cyl(0.9, 0.0, 2.2, (0, 0, z + 0.5), n=7, paint=PLAGUE, rings=2, jitter=0.1)
    k.cyl(0.5, 0.0, 2.9, (0, 0, z + 0.5), n=6, paint=Paint('#c8ff90', dark=1.0, glow=('#a0ff60', 2.0)))
    k.export(OUT)


def plague_cauldron():
    """A plague cauldron: a great iron cauldron on a ring of stone, brimming with glowing green brew, a timber scaffold
    beside it with a ladder and a platform to tip barrels in from, barrels and a cart of grain sacks waiting."""
    k = Kit('lm_plague_cauldron', seed=722)
    k.cyl(2.5, 2.4, 0.7, (0, 0, 0), n=16, paint=STONE_D, jitter=0.05)
    k.cyl(2.0, 2.4, 2.1, (0, 0, 0.6), n=16, paint=IRON, rings=2, cap=False)
    k.cyl(2.45, 2.45, 0.22, (0, 0, 2.6), n=16, paint=IRON, cap=False)
    k.disc(2.25, (0, 0, 2.76), n=16, paint=PLAGUE)
    for i in range(5):
        a = i * 1.3; d = 0.6 + (i % 3) * 0.5
        k.ball(0.25 + 0.08 * (i % 2), at(a, d, 2.74), scale=(1, 1, 0.7), paint=Paint('#b0ff70', dark=1.0, glow=('#90f040', 1.8)), sub=2)
    for i in range(4):  # (iron feet)
        a = i / 4 * math.tau + 0.4
        k.box((0.6, 0.4, 0.9), at(a, 2.3, 0), rot=(0, 0, math.degrees(a)), paint=IRON, taper=0.7)
    # (Scaffold on the right with a platform level with the rim.)
    st = k.mark()
    for x in (0, 1.8):
        for y in (-0.9, 0.9): k.box((0.2, 0.2, 2.9), (x, y, 0), paint=BLIGHTWOOD)
    k.box((2.2, 2.2, 0.15), (0.9, 0, 2.9), paint=BLIGHTWOOD)
    for x in (0.2, 0.9, 1.6): k.box((0.06, 2.1, 0.17), (x, 0, 2.9), paint=WOOD_D)
    for y in (-0.9, 0.9): k.box((2.0, 0.1, 0.1), (0.9, y, 1.5), rot=(0, 35, 0), paint=BLIGHTWOOD)
    barrel(k, 1.2, 0.4, 3.05)
    k.box((0.6, 0.12, 3.4), (2.3, -0.4, 0), rot=(0, -18, 0), paint=BLIGHTWOOD)  # (the ladder, a plank with rungs)
    k.group(st, (2.6, 0.6, 0))
    for x, y in ((-2.9, -1.6), (-3.4, -0.8), (-3.0, 0.1)): barrel(k, x, y)
    k.cyl(0.36, 0.36, 0.05, (-2.9, -1.6, 0.96), n=10, paint=PLAGUE_SOFT)
    for x, y in ((1.8, -2.8), (2.4, -3.1), (2.1, -2.4)): sack(k, x, y, 0, Paint('#a89a6a', top='#c8b884', dark=0.45, blotch=0.4, var='#6a8a3a'))
    for i in range(4):
        a = 3.6 + i * 0.4
        k.ball(0.2, at(a, 3.4, 0.12), scale=(0.9, 1.2, 0.8), paint=BONE)
    k.export(OUT)


def town_gate():
    """A fallen city's gate (Stratholme's, Andorhal's): a stretch of curtain wall with a gatehouse, two square towers,
    the left one broken off and spilled, the portcullis jammed half up, burnt beams, a torn banner, rubble."""
    k = Kit('lm_town_gate', seed=723)
    W = STONE; WD = STONE_D
    # (Walls either side.)
    for sx in (-1, 1):
        k.box((4.0, 1.4, 4.4 if sx > 0 else 2.6), (sx * 5.8, 0, 0), paint=W, jitter=0.05)
        if sx > 0: crenels(k, 4.2, 7.4, 0, 4.4, W, step=0.8, size=(0.45, 1.3, 0.5))
    # (Towers: the right whole, the left broken.)
    k.box((3.0, 3.0, 7.6), (2.6, 0.2, 0), paint=W, bevel=0.05)
    crenels(k, 1.3, 3.9, -1.2, 7.6, W, step=0.65, size=(0.4, 0.5, 0.55))
    crenels(k, 1.3, 3.9, 1.6, 7.6, W, step=0.65, size=(0.4, 0.5, 0.55))
    k.box((0.5, 0.2, 0.9), (2.6, -1.32, 4.8), paint=Paint('#141214', dark=0.4))
    k.box((3.0, 3.0, 4.2), (-2.6, 0.2, 0), paint=W, bevel=0.05, jitter=0.03)
    for i in range(5):
        k.box((0.8, 0.6, 0.6 + k.r.random() * 1.3), (-2.6 + (i - 2) * 0.6, 0.2 + k.r.random() * 0.6, 4.2), rot=(0, 0, k.r.random() * 20), paint=W, jitter=0.06)
    for i in range(9):
        k.rock(0.4 + k.r.random() * 0.4, (-4.2 + k.r.random() * 2.6, -1.8 - k.r.random() * 2.0, 0), scale=(1.2, 1, 0.6), paint=W, rough=0.12)
    # (The gate passage over the arch.)
    k.box((2.2, 2.6, 1.8), (0, 0.2, 4.2), paint=WD)
    k.cyl(1.1, 1.1, 2.6, (0, 1.5, 4.2), rot=(90, 0, 0), n=12, paint=WD, cap=False)
    crenels(k, -0.8, 0.8, -1.0, 6.0, W, step=0.8, size=(0.45, 0.5, 0.5))
    # (Portcullis half up.)
    for i in range(5): k.box((0.09, 0.09, 2.6), (-0.9 + i * 0.45, -0.95, 2.3), paint=IRON)
    for z in (2.6, 3.4, 4.2): k.box((2.0, 0.1, 0.09), (0, -0.95, z), paint=IRON)
    # (Burnt beams and a torn banner.)
    k.box((0.25, 0.25, 3.4), (1.2, -2.6, 0), rot=(60, 0, 30), paint=CHAR)
    k.box((0.25, 0.25, 2.8), (-0.8, -3.1, 0), rot=(75, 0, -50), paint=CHAR)
    k.plane((0.9, 2.4), (2.6, -1.42, 5.6), rot=(90, 0, 0), paint=Paint('#5a1e34', top='#7a2a44', dark=0.5, blotch=0.3), sub=3, sag=0.05, jitter=0.05)
    k.export(OUT)


# ---------------------------------------------------------------- Thornmaw Jungle (Stranglethorn)

TROLLSTONE = Paint('#7a7058', top='#a09870', dark=0.45, blotch=0.4, var='#5a6a40', freq=0.7)
TROLL_D = Paint('#5a5240', top='#7a7050', dark=0.5, blotch=0.4, var='#4a5a34')
TIER = Paint('#7a7058', top='#a09870', dark=0.45, blotch=0.4, var='#5a6a40', freq=0.7, refine=False)
TIER_D = Paint('#5a5240', top='#7a7050', dark=0.5, blotch=0.4, var='#4a5a34', refine=False)
SAND = Paint('#b89a6a', top='#d0b480', dark=0.35, blotch=0.35)
JADE = Paint('#2a7a5a', top='#3aa070', dark=0.45, blotch=0.3)


def troll_arena():
    """The Gurubashi Arena in our own design: a ring of stepped stone tiers round a sand floor, open at the front where
    a great gate of two troll-carved pillars stands, torches on the tiers, a tiki head over the far side, vines."""
    k = Kit('lm_troll_arena', seed=731)
    k.disc(6.8, (0, 0, 0.03), n=28, paint=Paint('#d8bc88', dark=0.95, blotch=0.25))
    gap = math.radians(34)
    n = 22
    for t in range(3):  # (three tiers, each higher and further out)
        r0 = 7.0 + t * 1.3
        for i in range(n):
            a0 = -math.pi / 2 + gap + (math.tau - 2 * gap) * i / n
            a1 = -math.pi / 2 + gap + (math.tau - 2 * gap) * (i + 1) / n
            am = (a0 + a1) / 2; ln = 2 * r0 * math.sin((a1 - a0) / 2) + 0.12
            k.box((ln, 1.35, 1.0 + t * 1.0), at(am, r0 + 0.6), rot=(0, 0, math.degrees(am) + 90), paint=TIER if (i + t) % 3 else TIER_D)
    # (The gate pillars either side of the opening, troll faces cut in them.)
    for s in (-1, 1):
        a = -math.pi / 2 + s * gap
        x, y, _ = at(a, 8.3)
        k.box((1.6, 1.6, 5.6), (x, y, 0), paint=TROLL_D, taper=0.85, bevel=0.05)
        k.box((1.1, 0.3, 1.2), (x, y - 0.8, 3.2), paint=JADE)
        k.box((0.2, 0.2, 0.3), (x - 0.25, y - 0.95, 3.8), paint=Paint('#e0d040', dark=1.0, glow=('#ffd030', 0.8)))
        k.box((0.2, 0.2, 0.3), (x + 0.25, y - 0.95, 3.8), paint=Paint('#e0d040', dark=1.0, glow=('#ffd030', 0.8)))
        for j in range(2): k.cyl(0.2, 0.0, 1.0, (x + (j - 0.5) * 0.8, y - 0.5, 5.6), rot=(-20, (j - 0.5) * 40, 0), n=5, paint=BONE)
    # (Torches on the top tier.)
    for i in range(6):
        a = -math.pi / 2 + gap + 0.3 + i * (math.tau - 2 * gap - 0.6) / 5
        x, y, _ = at(a, 10.4)
        k.cyl(0.08, 0.07, 1.4, (x, y, 3.0), n=5, paint=WOOD_D)
        k.cyl(0.18, 0.0, 0.5, (x, y, 4.4), n=5, paint=FIRE)
    # (A tiki head over the far side.)
    k.box((2.2, 1.6, 2.6), (0, 10.6, 3.0), paint=TROLLSTONE, taper=0.85, bevel=0.08)
    k.box((1.6, 0.4, 0.4), (0, 9.8, 4.3), paint=TROLL_D)
    k.box((1.4, 0.4, 0.5), (0, 9.8, 3.3), paint=Paint('#e8dcc0', dark=0.4))
    for x in (-0.5, 0.5): k.ball(0.22, (x, 9.85, 4.8), paint=JADE)
    for i in range(8):
        a = k.r.random() * math.tau
        k.ball(0.7, at(a, 10.8, 2.0 + k.r.random() * 1.5), scale=(1.2, 0.6, 1.3), paint=IVY, sub=2, jitter=0.15)
    k.export(OUT)


def hunt_camp():
    """Nesingwary's camp in our own design: two canvas wall-tents with flaps tied back, a trophy rack of pelts and horns,
    a rifle rack, a camp table with a map, crates and a fire, a skull of some great beast on a post."""
    k = Kit('lm_hunt_camp', seed=732)
    for x, rz in ((-3.0, 15), (3.2, -20)):
        st = k.mark()
        k.box((2.8, 3.2, 1.3), (0, 0, 0), paint=CANVAS)
        k.tube([(0, -1.65, 2.6), (0, 1.65, 2.6)], 0.06, WOOD_D, n=5)
        for sx in (-1, 1): k.plane((1.65, 3.3), (sx * 0.72, 0, 1.95), rot=(0, sx * 50, 0), paint=CANVAS, sub=2, sag=0.04)
        k.box((0.9, 0.06, 1.2), (0, -1.62, 0), paint=Paint('#3a2a1a', dark=0.4))
        k.plane((0.6, 1.2), (-0.65, -1.7, 0.9), rot=(90, 0, 25), paint=CANVAS, sub=1)
        for sx in (-1, 1): k.tube([(sx * 1.4, -1.6, 0), (sx * 1.8, -2.2, 0)], 0.02, WOOD_D, n=4)
        k.group(st, (x, 2.0, 0), (0, 0, rz))
    fire(k, 0, -0.6, 0.6)
    # (Trophy rack: a frame with a striped pelt and a black one, horns along the top.)
    st = k.mark()
    for x in (-1.1, 1.1): k.cyl(0.08, 0.07, 2.4, (x, 0, 0), n=6, paint=WOOD_D)
    k.tube([(-1.2, 0, 2.3), (1.2, 0, 2.3)], 0.07, WOOD_D, n=5)
    k.plane((1.0, 1.6), (-0.55, 0.02, 1.45), rot=(90, 0, 0), paint=Paint('#c87a2a', top='#e09a40', dark=0.5, blotch=0.5, var='#2a1a10', freq=3.0), sub=2)
    k.plane((1.0, 1.5), (0.55, 0.02, 1.5), rot=(90, 0, 0), paint=Paint('#1a1a22', top='#2e2e38', dark=0.5, blotch=0.3), sub=2)
    for x in (-0.8, 0.0, 0.8):
        k.tube([(x - 0.3, 0, 2.5), (x - 0.5, 0, 2.9), (x - 0.35, 0, 3.15)], [0.07, 0.05, 0.01], BONE, n=5)
        k.tube([(x + 0.3, 0, 2.5), (x + 0.5, 0, 2.9), (x + 0.35, 0, 3.15)], [0.07, 0.05, 0.01], BONE, n=5)
    k.group(st, (-3.6, -2.4, 0), (0, 0, 40))
    # (Rifle rack and table.)
    st = k.mark()
    k.box((1.3, 0.3, 0.12), (0, 0, 0.9), paint=WOOD)
    for x in (-0.5, 0.5): k.box((0.1, 0.3, 0.9), (x, 0, 0), paint=WOOD_D)
    for i in range(3): k.cyl(0.04, 0.04, 1.3, (-0.4 + i * 0.4, 0.05, 0.1), rot=(-12, 0, 0), n=5, paint=IRON)
    k.group(st, (3.4, -2.0, 0), (0, 0, -30))
    k.box((1.4, 0.8, 0.08), (1.4, -2.6, 0.8), paint=WOOD)
    for x, y in ((0.8, -2.3), (2.0, -2.3), (0.8, -2.9), (2.0, -2.9)): k.box((0.08, 0.08, 0.8), (x, y, 0), paint=WOOD_D)
    k.plane((0.8, 0.5), (1.3, -2.6, 0.89), rot=(0, 0, 8), paint=Paint('#d8c8a0', dark=0.3, blotch=0.3, var='#a08860'))
    for x, y, rz in ((-1.2, 3.8, 10), (-0.4, 4.0, 30)): crate(k, x, y, 0, 0.75, rz)
    # (A great skull on a post.)
    k.cyl(0.1, 0.09, 2.0, (0.2, 4.6, 0), n=6, paint=WOOD_D)
    k.ball(0.5, (0.2, 4.5, 2.2), scale=(0.9, 1.4, 0.8), paint=BONE)
    for s in (-1, 1): k.tube([(0.2 + s * 0.35, 4.3, 2.45), (0.2 + s * 0.9, 4.1, 2.8), (0.2 + s * 1.0, 4.2, 3.2)], [0.1, 0.07, 0.01], BONE, n=5)
    k.export(OUT)


# ---------------------------------------------------------------- the Skyspire Canyons

GOBLIN_Y = Paint('#c89a2a', top='#e8bc40', dark=0.5, blotch=0.35)
METAL = Paint('#6a6a66', top='#8e8c86', dark=0.5, blotch=0.4, var='#7a5a3a', freq=1.4)
LOG = Paint('#7a5232', top='#9a6a40', dark=0.5, blotch=0.4)
LOG_END = Paint('#c8a070', dark=0.3, blotch=0.3)


def logging_camp():
    """Windshear Crag's logging camp in our own design: a goblin sawmill (a great round blade in a riveted iron frame,
    a log fed onto its bench), a lifting derrick of timber with a hook and a log hanging, log stacks with their pale
    cut ends, a tin shack with a smokestack, a yellow-and-black hazard post and oil drums."""
    k = Kit('lm_logging_camp', seed=741)
    # (The saw bench and blade.)
    k.box((5.0, 1.2, 0.9), (0, 0.4, 0), paint=WOOD)
    for x in (-2.2, 2.2): k.box((0.3, 1.3, 0.95), (x, 0.4, 0), paint=METAL)
    k.cyl(0.4, 0.4, 4.0, (-2.6, 0.4, 1.3), rot=(0, 90, 0), n=10, paint=LOG)
    k.disc(0.4, (-2.62, 0.4, 1.3), rot=(0, -90, 0), n=10, paint=LOG_END)
    k.box((1.2, 0.5, 2.6), (0.7, 0.4, 0.9), paint=METAL, bevel=0.04)
    k.cyl(1.25, 1.25, 0.08, (0.7, 0.4, 2.1), rot=(90, 0, 0), n=20, paint=Paint('#b0b0b0', top='#e0e0e0', dark=0.3))
    for i in range(20):
        a = i / 20 * math.tau
        k.box((0.16, 0.08, 0.2), (0.7 + math.cos(a) * 1.3, 0.4, 2.1 + math.sin(a) * 1.3), rot=(0, -math.degrees(a), 0), paint=Paint('#d0d0d0', dark=0.2))
    k.box((1.5, 0.9, 1.1), (1.9, 1.3, 0.9), paint=GOBLIN_Y, bevel=0.05)  # (the engine)
    k.cyl(0.18, 0.2, 1.6, (2.2, 1.5, 2.0), n=8, paint=IRON)
    # (Derrick.)
    st = k.mark()
    for a in (0.5, 2.6, 4.7): k.tube([at(a, 1.6, 0), (0, 0, 6.0)], 0.13, WOOD_D, n=6)
    k.tube([(0, 0, 5.9), (2.4, -0.3, 5.4)], 0.12, WOOD, n=6)
    k.tube([(2.3, -0.3, 5.3), (2.3, -0.3, 3.4)], 0.025, IRON, n=4)
    k.cyl(0.3, 0.3, 3.0, (0.8, -0.3, 2.9), rot=(0, 90, 0), n=8, paint=LOG)
    k.group(st, (-3.8, -2.8, 0))
    # (Log stacks.)
    for (x0, y0, rz) in ((3.4, -2.8, 80), (-1.0, 4.0, 5)):
        st = k.mark()
        for row, cnt in enumerate((4, 3, 2)):
            for i in range(cnt):
                x = (i - (cnt - 1) / 2) * 0.75
                k.cyl(0.36, 0.36, 3.6, (x, -1.8, 0.36 + row * 0.62), rot=(-90, 0, 0), n=9, paint=LOG)
                k.disc(0.36, (x, -1.82, 0.36 + row * 0.62), rot=(90, 0, 0), n=9, paint=LOG_END)
        for x in (-1.6, 1.6): k.box((0.15, 0.15, 1.8), (x, 0, 0), paint=WOOD_D)
        k.group(st, (x0, y0, 0), (0, 0, rz))
    # (Tin shack with a smokestack.)
    st = k.mark()
    k.box((3.0, 2.4, 2.3), (0, 0, 0), paint=METAL, bevel=0.03)
    k.box((3.4, 2.8, 0.12), (0, 0, 2.3), rot=(8, 0, 0), paint=Paint('#7a4a2a', top='#9a6a3a', dark=0.5, blotch=0.5, var='#5a5a5a'))
    k.box((0.9, 0.1, 1.7), (0.6, -1.22, 0), paint=WOOD_D)
    k.cyl(0.18, 0.18, 1.6, (-1.0, 0.6, 2.3), n=8, paint=IRON)
    k.group(st, (3.8, 3.2, 0), (0, 0, -25))
    # (Hazard post and drums.)
    k.cyl(0.1, 0.1, 1.8, (-1.6, -3.4, 0), n=6, paint=GOBLIN_Y)
    for z in (0.4, 1.0, 1.6): k.cyl(0.11, 0.11, 0.25, (-1.6, -3.4, z), n=6, paint=IRON)
    for x, y in ((1.2, -3.0), (1.8, -3.4)):
        k.cyl(0.35, 0.35, 0.9, (x, y, 0), n=10, paint=Paint('#3a5a3a', top='#4a6a4a', dark=0.5, blotch=0.4, var='#6a4a2a'))
    k.export(OUT)


# ---------------------------------------------------------------- Duskpine Forest

KEEP = Paint('#4a4c52', top='#6a6c74', dark=0.5, blotch=0.35, var='#3e4a44', freq=0.7)
KEEP_D = Paint('#32343a', top='#4a4c54', dark=0.5, blotch=0.35)
SLATE = Paint('#2a2e3a', top='#3e4454', dark=0.5, blotch=0.3)
CRAG = Paint('#46443e', top='#62605a', dark=0.5, blotch=0.4, var='#3e4a3a', freq=0.6, refine=False)
LAMP = Paint('#f0c050', dark=1.0, glow=('#ffb030', 0.9))


def turret(k, x, y, z, r, h, roof=2.6):
    k.cyl(r, r, h, (x, y, z), n=10, paint=KEEP, rings=2)
    k.cyl(r + 0.15, r + 0.15, 0.3, (x, y, z + h), n=10, paint=KEEP_D)
    k.cyl(r + 0.25, 0.0, roof, (x, y, z + h + 0.3), n=10, paint=SLATE, rings=2)


def dark_keep():
    """Shadowfang Keep in our own design: a dark keep on a crag. A rocky mound with a stair cut up its face to a gate
    arch; a square keep rising behind, crenellated, two round turrets with steep slate cones, a tall slender tower at
    the back corner, a few windows lit dim gold, a curtain wall stub either side, dead ivy."""
    k = Kit('lm_dark_keep', seed=751)
    # (The crag.)
    for i in range(12):
        a = i / 12 * math.tau; d = 4.6 + (i % 3) * 0.6
        k.rock(2.0 + (i % 2) * 0.6, at(a, d, 0), scale=(1.2, 1.0, 0.9), paint=CRAG, rough=0.25, sink=0.15)
    k.cyl(5.4, 4.8, 2.4, (0, 0.6, 0), n=14, paint=CRAG, jitter=0.25)
    # (Stair up the front.)
    for i in range(6):
        k.box((2.0, 0.6, 0.4 * (i + 1)), (0, -5.6 + i * 0.55, 0), paint=KEEP_D, bevel=0.02)
    # (The keep.)
    k.box((6.0, 5.4, 6.4), (0, 1.2, 2.4), paint=KEEP, bevel=0.05)
    crenels(k, -2.8, 2.8, -1.4, 8.8, KEEP, step=0.7, size=(0.42, 0.45, 0.6))
    crenels(k, -2.8, 2.8, 3.8, 8.8, KEEP, step=0.7, size=(0.42, 0.45, 0.6))
    crenels(k, -1.2, 3.6, -2.8, 8.8, KEEP, step=0.7, size=(0.45, 0.42, 0.6), along='y')
    crenels(k, -1.2, 3.6, 2.8, 8.8, KEEP, step=0.7, size=(0.45, 0.42, 0.6), along='y')
    k.box((2.2, 0.5, 2.6), (0, -1.6, 2.4), paint=KEEP_D, bevel=0.04)  # (gate arch)
    k.cyl(1.1, 1.1, 0.5, (0, -1.35, 5.0), rot=(90, 0, 0), n=10, paint=KEEP_D)
    k.box((1.5, 0.12, 2.3), (0, -1.88, 2.4), paint=WOOD_D)
    for x, z in ((-1.8, 4.6), (1.8, 4.6), (-1.0, 7.0), (1.2, 7.0)):
        k.box((0.35, 0.1, 0.7), (x, -1.46, z), paint=LAMP if (x + z) % 2 < 1.2 else Paint('#121216', dark=0.4))
    turret(k, -3.0, -1.4, 2.4, 1.0, 7.4, 3.0)
    turret(k, 3.0, -1.4, 2.4, 1.0, 6.4, 2.6)
    turret(k, 2.6, 3.8, 2.4, 0.8, 10.2, 3.2)
    k.box((0.25, 0.1, 0.5), (2.6, 2.95, 9.0), paint=LAMP)
    # (Curtain wall stubs, broken.)
    for sx in (-1, 1):
        k.box((3.2, 0.9, 2.2 if sx < 0 else 3.0), (sx * 5.2, 0.2, 2.0), rot=(0, 0, sx * -12), paint=KEEP, jitter=0.06)
    for x, z in ((-3.4, 4.0), (3.4, 5.0), (0.8, 6.2)):
        k.ball(0.7, (x, -1.6, z), scale=(0.8, 0.4, 1.6), paint=Paint('#3a3a2a', top='#4a4a34', dark=0.5, blotch=0.4), sub=2, jitter=0.15)
    k.export(OUT)


# ---------------------------------------------------------------- Mistvale (Ashenvale, Darkshore)

MOON = Paint('#c8ccd8', top='#eceef6', dark=0.4, blotch=0.3, var='#a8b0c8', freq=0.8)
MOON_D = Paint('#8a90a8', top='#a8aec4', dark=0.45, blotch=0.3)
MOON_TRIM = Paint('#5a4a9a', top='#7a6ac0', dark=0.4, blotch=0.25)
RUNE = Paint('#80c0ff', dark=1.0, glow=('#60a0ff', 1.2))


def highborne_ruins():
    """Bashal'Aran in our own design: the ruins of a Highborne hall. A cracked round floor of pale stone with a glowing
    rune at its heart, a broken ring of slender white columns with violet capitals (some whole, some snapped), one
    curved arch still standing at the back, a fallen dome's shell tipped against it, a statue's plinth with only its
    feet left."""
    k = Kit('lm_highborne_ruins', seed=761)
    k.cyl(5.2, 5.4, 0.35, (0, 0, 0), n=24, paint=MOON_D, jitter=0.04)
    k.cyl(4.4, 4.4, 0.06, (0, 0, 0.35), n=24, paint=MOON)
    k.disc(1.4, (0, 0, 0.42), n=16, paint=RUNE)
    k.disc(1.0, (0, 0, 0.44), n=16, paint=MOON_D)
    for i in range(6):
        a = i / 6 * math.tau
        k.box((0.12, 0.6, 0.04), at(a, 1.2, 0.43), rot=(0, 0, math.degrees(a)), paint=RUNE)
    for i in range(10):
        a = i / 10 * math.tau + math.pi / 10
        if abs(math.sin(a) + 1) < 0.15: continue  # (an opening at the front)
        x, y, _ = at(a, 4.6)
        whole = i % 3 != 1
        h = 4.6 if whole else 1.4 + (i % 2) * 0.8
        k.box((0.8, 0.8, 0.3), (x, y, 0.35), paint=MOON_D, bevel=0.04)
        k.cyl(0.27, 0.24, h, (x, y, 0.65), n=10, paint=MOON, rings=2)
        if whole:
            k.cyl(0.45, 0.3, 0.4, (x, y, 0.65 + h), n=10, paint=MOON_TRIM)
            k.box((0.85, 0.85, 0.2), (x, y, 1.05 + h), paint=MOON, bevel=0.03)
        else:
            k.cyl(0.26, 0.26, 2.2, (x + 1.2 * math.cos(a + 1.2), y + 1.2 * math.sin(a + 1.2), 0.62), rot=(0, 90, math.degrees(a + 1.2)), n=10, paint=MOON)
    # (The arch at the back.)
    pts = []
    for i in range(11):
        t = i / 10; a = math.pi * t
        pts.append((-2.0 * math.cos(a), 5.3, 0.35 + 3.8 * math.sin(a) ** 0.7 + (0.6 if 0.4 < t < 0.6 else 0)))
    k.tube(pts, 0.32, MOON, n=6, flat=(1, 1.3))
    k.tube([(p[0], p[1] - 0.25, p[2]) for p in pts[2:9]], 0.12, MOON_TRIM, n=5)
    # (The fallen dome shell.)
    k.ball(2.2, (3.6, 4.2, 0.6), scale=(1, 1, 0.55), rot=(30, -20, 0), paint=MOON, sub=2, jitter=0.08)
    # (A plinth with a statue's feet.)
    k.box((1.4, 1.4, 1.0), (-3.2, 2.2, 0.35), paint=MOON_D, bevel=0.05)
    for x in (-3.45, -2.95): k.box((0.3, 0.55, 0.45), (x, 2.1, 1.35), paint=MOON)
    k.export(OUT)


GLAIVE = Paint('#b8c0d0', top='#e8ecf4', dark=0.35, blotch=0.2, smooth=True)
GLAIVE_D = Paint('#5a5a8a', top='#7a7ab0', dark=0.4, blotch=0.2)


def great_glaive():
    """The Master's Glaive in our own design: a colossal moon glaive (three curved blades round a hub) fallen from the
    sky and driven into the earth at a slant, one blade buried, the ground cracked and thrown up round it in a ring of
    rocks, a soft glow at the hub."""
    k = Kit('lm_great_glaive', seed=762)
    st = k.mark()
    k.cyl(1.1, 1.1, 0.7, (0, -0.35, 0), rot=(90, 0, 0), n=16, paint=GLAIVE_D)
    k.cyl(0.6, 0.6, 0.9, (0, -0.45, 0), rot=(90, 0, 0), n=12, paint=Paint('#a0b8ff', dark=1.0, glow=('#80a0ff', 1.0)))
    for b in range(3):
        a0 = b / 3 * math.tau
        pts, rad = [], []
        for i in range(9):  # (each blade sweeps out and round, thinning to a point)
            t = i / 8
            r = 1.0 + 6.2 * t
            a = a0 + 0.9 * t ** 1.3
            pts.append((math.cos(a) * r, 0, math.sin(a) * r))
            rad.append(1.35 * (1 - t) ** 0.7 + 0.03)
        k.tube(pts, rad, GLAIVE, n=6, flat=(1, 0.22))
        k.tube([(p[0] * 0.98, -0.05, p[2] * 0.98) for p in pts[:6]], [r * 0.35 for r in rad[:6]], GLAIVE_D, n=5, flat=(1, 0.3))
        # (A hooked spur off the blade's back.)
        a = a0 + 0.25
        k.tube([(math.cos(a) * 2.2, 0, math.sin(a) * 2.2), (math.cos(a - 0.35) * 3.4, 0, math.sin(a - 0.35) * 3.4)], [0.35, 0.02], GLAIVE, n=5, flat=(1, 0.25))
    k.group(st, (0, 0, 3.6), (0, 20, 14))
    k.group(st, (0, 0, 0), (12, 0, 0))
    # (The cracked ground round it.)
    k.disc(4.6, (0, 0, 0.03), n=18, paint=Paint('#3a3446', top='#4a4456', dark=0.5, blotch=0.4))
    for i in range(16):
        a = i / 16 * math.tau + k.r.uniform(-0.1, 0.1)
        k.rock(0.55 + k.r.random() * 0.4, at(a, 4.2 + k.r.random() * 0.6), scale=(1.4, 0.9, 0.6), paint=Paint('#5a566a', top='#7a7690', dark=0.45, blotch=0.4), sink=0.3)
    for i in range(6):
        a = i * 1.05 + 0.3
        k.box((2.4, 0.12, 0.05), at(a, 2.2, 0.04), rot=(0, 0, math.degrees(a)), paint=Paint('#8ab0ff', dark=1.0, glow=('#6a90f0', 0.5)))
    k.export(OUT)


# ---------------------------------------------------------------- the Sunscorch Expanse (Silithus)

SANDSTONE = Paint('#b8945a', top='#d8b878', dark=0.45, blotch=0.35, var='#a07a48', freq=0.7)
SANDSTONE_D = Paint('#8a6a3e', top='#a8885a', dark=0.5, blotch=0.35)
CHITIN = Paint('#3a2a4a', top='#5a4a6a', dark=0.45, blotch=0.3, var='#2a3a4a')
BRONZE = Paint('#a8783a', top='#d8a858', dark=0.4, blotch=0.3)


def scarab_gate():
    """The Scarab Wall's gate in our own design: a stretch of huge sandstone wall with a pair of great doors shut
    between two massive buttresses, carved scarabs over them, insect-leg ribs arching from the wall, and the great
    bronze gong on its frame before the gate."""
    k = Kit('lm_scarab_gate', seed=771)
    # (The wall: a long run, stepped back, buttresses.)
    k.box((17.0, 2.6, 6.4), (0, 2.0, 0), paint=SANDSTONE, jitter=0.04)
    k.box((17.4, 3.0, 0.6), (0, 2.0, 6.4), paint=SANDSTONE_D)
    for sx in (-1, 1):
        k.box((2.6, 4.2, 8.4), (sx * 3.6, 1.4, 0), paint=SANDSTONE, taper=0.82, bevel=0.08)
        k.box((2.0, 3.2, 0.6), (sx * 3.6, 1.4, 8.4), paint=SANDSTONE_D)
        k.box((0.4, 0.3, 4.0), (sx * 3.6, -0.75, 1.5), paint=CHITIN)
        for x in (-7.6, -5.8):
            k.box((1.6, 1.6, 6.0), (sx * -x, 0.6, 0), paint=SANDSTONE_D, taper=0.8)
    # (The doors.)
    k.box((4.4, 0.6, 6.0), (0, 0.7, 0), paint=CHITIN, bevel=0.05)
    k.box((0.12, 0.65, 5.8), (0, 0.66, 0), paint=Paint('#140e18', dark=0.3))
    for z in (1.2, 3.0, 4.8):
        k.box((4.5, 0.7, 0.2), (0, 0.7, z), paint=BRONZE)
    # (The scarab over the doors: a domed shell, its legs spread on the wall.)
    k.ball(1.2, (0, 0.6, 7.2), scale=(1.0, 0.5, 0.75), paint=BRONZE, sub=2)
    k.box((0.08, 0.2, 1.5), (0, 0.0, 6.5), paint=SANDSTONE_D)
    for s in (-1, 1):
        for j in range(3):
            z = 6.6 + j * 0.5
            k.tube([(s * 0.9, 0.7, z), (s * 1.9, 0.7, z + 0.4 - j * 0.3), (s * 2.6, 0.7, z - 0.2 - j * 0.3)], [0.14, 0.1, 0.04], BRONZE, n=5)
    # (Insect ribs arching out from the wall.)
    for x in (-6.6, -5.0, 5.0, 6.6):
        k.tube([(x, 0.6, 5.6), (x, -0.8, 6.6), (x, -1.9, 5.0), (x, -2.2, 3.4)], [0.35, 0.3, 0.2, 0.02], CHITIN, n=6)
    # (The gong.)
    for x in (-1.9, 1.9): k.box((0.45, 0.45, 4.2), (x, -4.2, 0), paint=CHITIN, taper=0.85)
    k.box((4.6, 0.5, 0.5), (0, -4.2, 4.2), paint=CHITIN, bevel=0.04)
    for s in (-1, 1): k.tube([(s * 2.3, -4.2, 4.45), (s * 2.7, -4.2, 4.9), (s * 2.5, -4.2, 5.3)], [0.22, 0.14, 0.02], CHITIN, n=5)
    k.cyl(1.4, 1.4, 0.18, (0, -4.1, 2.4), rot=(90, 0, 0), n=20, paint=BRONZE)
    k.cyl(0.45, 0.45, 0.22, (0, -4.12, 2.4), rot=(90, 0, 0), n=14, paint=Paint('#c89848', top='#f0c868', dark=0.3))
    for x in (-0.9, 0.9): k.tube([(x, -4.2, 4.2), (x * 0.9, -4.12, 3.6)], 0.03, BRONZE, n=4)
    k.box((2.8, 1.6, 0.5), (0, -4.2, 0), paint=SANDSTONE_D, bevel=0.05)
    for i in range(6):
        a = math.pi + k.r.uniform(-1.0, 1.0)
        k.rock(0.4 + k.r.random() * 0.4, (k.r.uniform(-8, 8), -1.0 - k.r.random() * 1.6, 0), scale=(1.2, 1, 0.6), paint=SANDSTONE, rough=0.15)
    k.export(OUT)


PIECES = {
    'windmill': windmill, 'village': burnt_village, 'gnolls': gnoll_camp,
    'ruin': great_ruin, 'ogres': ogre_camp,
    'ziggurat': ziggurat_sc, 'cauldron': plague_cauldron, 'towngate': town_gate,
    'arena': troll_arena, 'huntcamp': hunt_camp,
    'logging': logging_camp, 'keep': dark_keep,
    'highborne': highborne_ruins, 'glaive': great_glaive, 'scarab': scarab_gate,
}
if __name__ == '__main__':
    which = ARGS[1:]
    for name, fn in PIECES.items():
        if not which or name in which: fn()
