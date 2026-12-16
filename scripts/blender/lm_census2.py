# The census's second batch of landmarks (2026-12-16): polish for zones already well furnished, and set pieces standing
# in for the WoW zones Steve folded into ours (Redridge and Loch Modan into the Goldmeadows, the Wetlands into the Weeping
# Fen, Alterac into Dun Khaldar). Our own designs; each piece's front (where its camp stands) toward -Y.
#
#   watchpost (the Barrens' Far Watch), hotsprings (Un'Goro's Golakka), burntinn (Dustwallow's Shady Rest),
#   mountaingate (the Gates of Ironforge), slagpit (Searing Gorge's Cauldron), searuins (Azshara's Eldarath),
#   shadowhold (Felwood's Jaedenar), lakekeep (Redridge's Lakeshire and Stonewatch), dam (Loch Modan's Stonewrought),
#   dragoncave (Grim Batol, Onyxia's lair), alterac (the Ruins of Alterac)
#
#   python scripts/blender/lm_census2.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from lm_census import (STONE, STONE_D, WOOD, WOOD_D, CHAR, ASH, CANVAS, RED, HIDE, BONE, IRON, FIRE, EMBER, MOSS, IVY,
                       at, crenels, sack, barrel, crate, fire, MOON, MOON_D, MOON_TRIM, column)

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
WATER = Paint('#3a7a9a', dark=1.0, blotch=0.15, glow=('#2a6a8a', 0.25))
SNOW = Paint('#e8eef4', top='#ffffff', dark=0.75, blotch=0.15, smooth=True)


def watch_post():
    """The Barrens' Far Watch in our own design: a tall timber watchtower on a stone footing, a thatched lookout at its
    top with a red banner, a ladder up, a palisade of sharpened logs round half of it, a signal brazier."""
    k = Kit('lm_watch_post', seed=801)
    k.cyl(2.2, 2.0, 0.8, (0, 0, 0), n=10, paint=STONE, jitter=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.3, 0.3, 7.0), (sx * 1.2, sy * 1.2, 0.8), rot=(sy * -3, sx * 3, 0), paint=WOOD_D)
    for z in (2.6, 4.6):
        for s in (-1, 1):
            k.box((2.7, 0.14, 0.14), (0, s * 1.2, z), rot=(0, 30 * s, 0), paint=WOOD)
            k.box((0.14, 2.7, 0.14), (s * 1.2, 0, z), rot=(30 * s, 0, 0), paint=WOOD)
    k.box((3.4, 3.4, 0.25), (0, 0, 7.6), paint=WOOD)
    for s in (-1, 1):
        k.box((3.4, 0.12, 0.9), (0, s * 1.65, 7.85), paint=WOOD_D)
        k.box((0.12, 3.4, 0.9), (s * 1.65, 0, 7.85), paint=WOOD_D)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((0.14, 0.14, 1.6), (sx * 1.6, sy * 1.6, 7.85), paint=WOOD_D)
    k.cyl(2.6, 0.1, 1.6, (0, 0, 9.4), n=8, paint=Paint('#a08a50', top='#c8b070', dark=0.55, blotch=0.45, var='#7a6a3a', freq=2.0))
    k.cyl(0.06, 0.05, 2.0, (0, 0, 10.6), n=5, paint=WOOD_D)
    k.plane((0.8, 1.2), (0.45, 0, 11.9), rot=(90, 0, 0), paint=RED, sub=2, sag=0.05)
    k.box((0.6, 0.12, 7.6), (0, -1.75, 0), rot=(-8, 0, 0), paint=WOOD)  # (ladder)
    k.cyl(0.4, 0.55, 0.5, (1.0, 1.0, 7.85), n=8, paint=IRON)
    k.cyl(0.35, 0.0, 0.7, (1.0, 1.0, 8.35), n=6, paint=FIRE)
    for i in range(12):
        a = math.pi * (0.05 + 0.9 * i / 11)
        k.cyl(0.2, 0.02, 2.2 + 0.3 * math.sin(i * 2.1), at(a, 4.0), n=6, paint=WOOD)
    crate(k, -2.4, -2.2, 0, 0.8, 20); barrel(k, 2.5, -1.8)
    k.export(OUT)


def hot_springs():
    """Un'Goro's hot springs in our own design: terraces of pale travertine stepping down, each rim brimming turquoise,
    steaming cones and a bubbling vent among them, green crystals poking through, ferns at the edge."""
    k = Kit('lm_hot_springs', seed=802)
    TRAV = Paint('#d8c8a8', top='#f0e4cc', dark=0.55, blotch=0.3, var='#c8a878', smooth=True)
    SPRING = Paint('#40c8c0', dark=1.0, glow=('#30a8b0', 0.55))
    for (x, y, r, z) in ((-0.8, 1.8, 2.2, 0.9), (1.6, 0.0, 1.7, 0.55), (-1.4, -1.6, 1.5, 0.25), (1.4, -2.6, 1.0, 0.1)):
        k.cyl(r + 0.25, r + 0.05, z + 0.12, (x, y, 0), n=16, paint=TRAV, jitter=0.05)
        k.disc(r - 0.05, (x, y, z + 0.13), n=16, paint=SPRING)
    for x, y, h in ((-2.8, 2.9, 1.6), (2.8, 1.6, 1.1), (-3.0, -0.4, 0.9)):
        k.cyl(0.6, 0.12, h, (x, y, 0), n=8, paint=TRAV, jitter=0.05)
        k.ball(0.3, (x, y, h + 0.2), scale=(1, 1, 1.6), paint=Paint('#ffffff', dark=1.0, glow=('#e0f0f0', 0.25)), sub=2)
    for x, y, a in ((0.6, 2.9, 10), (-0.2, 3.3, -15), (3.1, -0.8, 25)):
        k.cyl(0.22, 0.0, 1.4, (x, y, 0), rot=(a, a * 0.5, 0), n=5, paint=Paint('#60e080', dark=1.0, glow=('#40c060', 0.7)))
    for i in range(8):
        a = i / 8 * math.tau
        k.rock(0.35, at(a, 4.0), paint=Paint('#7a6a54', top='#9a8a6a', dark=0.5, blotch=0.4))
    k.export(OUT)


def burnt_inn():
    """Dustwallow's Shady Rest in our own design: a two-storey timber inn burnt to its frame, a stone chimney standing
    whole at one end, its upper floor half fallen, the sign still hanging from its bracket, a scorched wagon, a well."""
    k = Kit('lm_burnt_inn', seed=803)
    W, D = 7.0, 4.6
    k.box((W, D, 0.5), (0, 1.0, 0), paint=STONE_D, jitter=0.04)
    k.box((W - 0.2, D - 0.2, 0.08), (0, 1.0, 0.5), paint=ASH)
    for i in range(5):
        x = -W / 2 + 0.3 + i * (W - 0.6) / 4
        for y in (1.0 - D / 2 + 0.25, 1.0 + D / 2 - 0.25):
            h = 5.4 if (i + (y > 1)) % 3 else 2.6 + (i % 2)
            k.box((0.28, 0.28, h), (x, y, 0.5), paint=CHAR)
    k.box((W, 0.25, 0.25), (0, 1.0 - D / 2 + 0.25, 3.0), paint=CHAR)
    k.box((W * 0.6, 0.25, 0.25), (-W * 0.2, 1.0 + D / 2 - 0.25, 3.0), paint=CHAR)
    k.box((W * 0.55, D - 0.4, 0.18), (-1.4, 1.0, 3.0), rot=(0, 9, 0), paint=Paint('#3a2a1c', top='#54402a', dark=0.6, blotch=0.5))
    for i in range(5):
        k.box((0.2, D * 0.9, 0.2), (0.6 + i * 0.6, 1.0, 1.0), rot=(30 + i * 7, 0, 12 * (i - 2)), paint=CHAR)
    k.box((1.3, 1.3, 7.4), (W / 2 + 0.4, 1.4, 0), paint=STONE, taper=0.82, jitter=0.03)
    k.box((0.9, 0.9, 0.6), (W / 2 + 0.4, 1.4, 7.4), paint=STONE_D)
    # (The sign.)
    k.box((1.2, 0.12, 0.12), (-W / 2 - 0.3, 1.0 - D / 2 + 0.25, 3.4), paint=IRON)
    k.box((0.9, 0.08, 0.6), (-W / 2 - 0.5, 1.0 - D / 2 + 0.25, 2.6), rot=(0, 0, 0), paint=WOOD)
    for x in (-W / 2 - 0.85, -W / 2 - 0.15): k.tube([(x, 1.0 - D / 2 + 0.25, 3.4), (x, 1.0 - D / 2 + 0.25, 3.2)], 0.02, IRON, n=4)
    # (Wagon and well.)
    k.box((2.2, 1.2, 0.15), (-2.4, -3.2, 0.5), rot=(0, 6, 15), paint=CHAR)
    for x, y in ((-3.3, -2.8), (-1.6, -3.9)): k.cyl(0.5, 0.5, 0.1, (x, y, 0.0), rot=(90 - 30 * (x < -2), 0, 15), n=10, paint=CHAR)
    k.cyl(0.8, 0.8, 0.8, (2.6, -3.0, 0), n=12, paint=STONE)
    k.disc(0.62, (2.6, -3.0, 0.78), n=12, paint=Paint('#1a2420', dark=0.9))
    k.export(OUT)


def mountain_gate():
    """The Gates of Ironforge in our own design: a mountain face of grey rock with snow on its shoulders, a great arched
    doorway cut into it, brass-bound doors, a broad stair up to it between two squared buttresses with braziers burning,
    a carved dwarven face over the arch, blue and gold banners down either side."""
    k = Kit('lm_mountain_gate', seed=804)
    RK = Paint('#6a6c70', top='#8a8c90', dark=0.5, blotch=0.4, var='#5a5c64', freq=0.5, refine=False)
    for i in range(9):  # (the mountain behind)
        x = -8 + i * 2.0
        h = 7.5 + 3 * math.sin(i * 1.1) + (3.5 if 3 <= i <= 5 else 0)
        k.rock(3.2, (x, 4.0 + (i % 2) * 0.8, 0), scale=(0.9, 0.8, h / 3.2), paint=RK, rough=0.22, sink=0.05)
        k.ball(1.8, (x, 4.2, h * 0.92), scale=(1.4, 1.2, 0.4), paint=SNOW, sub=2, jitter=0.2)
    k.box((9.0, 2.6, 9.0), (0, 2.2, 0), paint=Paint('#7a7470', top='#9a948e', dark=0.5, blotch=0.3, refine=False), bevel=0.1)
    k.box((4.4, 0.6, 5.8), (0, 0.9, 0), paint=Paint('#2a2622', dark=0.4))
    k.cyl(2.2, 2.2, 0.6, (0, 0.9, 5.8), rot=(90, 0, 0), n=14, paint=Paint('#2a2622', dark=0.4))
    k.box((3.8, 0.3, 5.4), (0, 0.65, 0), paint=Paint('#5a4030', top='#6a4c38', dark=0.5))
    for z in (1.0, 2.6, 4.2): k.box((3.9, 0.35, 0.25), (0, 0.62, z), paint=Paint('#b8883a', top='#e0b050', dark=0.4))
    # (A dwarven face over the arch: brow, beard.)
    k.box((2.4, 0.6, 1.6), (0, 0.6, 8.2), paint=Paint('#8a8480', top='#aaa49e', dark=0.4), bevel=0.1)
    k.box((2.6, 0.4, 0.3), (0, 0.4, 9.2), paint=Paint('#b8883a', top='#e0b050', dark=0.4))
    k.box((1.6, 0.5, 1.2), (0, 0.4, 7.2), paint=Paint('#8a8480', dark=0.4), taper=0.5)
    # (Buttresses, braziers, banners.)
    for s in (-1, 1):
        k.box((2.0, 3.4, 4.2), (s * 4.0, -0.6, 0), paint=STONE, bevel=0.06)
        k.cyl(0.55, 0.8, 0.6, (s * 4.0, -1.6, 4.2), n=10, paint=IRON)
        k.cyl(0.55, 0.0, 1.0, (s * 4.0, -1.6, 4.7), n=7, paint=FIRE)
        k.plane((1.0, 4.2), (s * 3.0, 0.82, 5.6), rot=(90, 0, 0), paint=Paint('#2a4a8a', top='#3a5aa0', dark=0.5, blotch=0.2), sub=3)
        k.box((1.1, 0.1, 0.25), (s * 3.0, 0.8, 7.7), paint=Paint('#b8883a', dark=0.4))
    for i in range(5):
        k.box((5.0 + i * 0.6, 0.7, 0.3 * (5 - i)), (0, -0.2 - i * 0.7, 0), paint=STONE_D, bevel=0.03)
    k.export(OUT)


def slag_pit():
    """Searing Gorge's Cauldron in our own design: a round pit of glowing slag ringed by black rock, a timber gantry
    across it on stone piers, platforms hung by chains, a bucket tipping slag, cart rails running up to the edge."""
    k = Kit('lm_slag_pit', seed=805)
    BASALT = Paint('#2a2624', top='#4a4440', dark=0.5, blotch=0.4, var='#3a2a22', freq=0.8)
    SLAG = Paint('#ff6a10', dark=1.0, glow=('#ff4a00', 1.6))
    SLAG_D = Paint('#8a2a08', top='#c04010', dark=0.7, blotch=0.6)
    k.disc(4.2, (0, 0, 0.05), n=20, paint=SLAG)
    for i in range(7):
        a = i * 0.9; d = 1.0 + (i % 3) * 1.0
        k.ball(0.7, at(a, d, 0.0), scale=(1.4, 1.0, 0.25), paint=SLAG_D, sub=2)
    for i in range(20):
        a = i / 20 * math.tau
        k.rock(0.9 + (i % 3) * 0.25, at(a, 4.6), scale=(1.3, 0.9, 0.8 + (i % 4) * 0.2), paint=BASALT, sink=0.2)
    for s in (-1, 1):
        k.box((1.4, 1.4, 3.2), (s * 5.0, 0, 0), paint=BASALT, taper=0.85, bevel=0.05)
    k.box((11.0, 0.6, 0.5), (0, 0, 3.2), paint=WOOD_D)
    k.box((11.0, 0.6, 0.5), (0, 1.2, 3.2), paint=WOOD_D)
    for x in (-2.0, 1.6):
        k.box((1.6, 1.4, 0.15), (x, 0.6, 1.4), paint=WOOD)
        for dx in (-0.7, 0.7):
            k.tube([(x + dx, 0.6, 1.55), (x + dx, 0.6, 3.2)], 0.04, IRON, n=4)
    k.cyl(0.55, 0.7, 0.8, (0.0, 0.6, 2.1), rot=(0, 35, 0), n=10, paint=IRON)
    k.tube([(0.0, 0.6, 2.9), (0.0, 0.6, 3.2)], 0.05, IRON, n=4)
    k.tube([(0.4, 0.6, 2.3), (0.9, 0.6, 1.4), (1.0, 0.6, 0.2)], [0.18, 0.14, 0.1], SLAG, n=5)
    for s in (-1, 1): k.box((0.12, 5.0, 0.1), (s * 0.5, -6.4, 0.02), paint=IRON)
    for i in range(8): k.box((1.4, 0.2, 0.08), (0, -4.2 - i * 0.6, 0), paint=WOOD_D)
    k.box((1.0, 1.4, 0.8), (0, -7.4, 0.3), paint=IRON, taper=1.15)
    k.ball(0.45, (0, -7.4, 1.0), scale=(1.0, 1.3, 0.5), paint=SLAG_D)
    k.export(OUT)


def sea_ruins():
    """Azshara's drowned Highborne ruins in our own design: white columns standing in the shallows, a broken arch, a
    stair running down into the sea, a toppled statue's head, seaweed and shells about their feet."""
    k = Kit('lm_sea_ruins', seed=806)
    k.box((10.0, 7.0, 0.35), (0, 1.0, -0.1), paint=MOON_D, jitter=0.06)
    for i in range(5):
        k.box((4.0, 0.8, 0.3 * (5 - i)), (0, -2.6 - i * 0.8 + 0.4, -0.1), paint=MOON, bevel=0.03)
    for x, y, h, br in ((-3.8, 0.0, 4.8, False), (-1.8, 3.2, 2.0, True), (1.8, 3.2, 5.2, False), (3.8, 0.0, 1.4, True), (3.8, 3.4, 4.2, False)):
        column(k, x, y, h, paint=MOON, broken=br, trim=MOON_TRIM)
    pts = [(1.8 * math.cos(math.pi * t / 10), 3.2, 5.9 + 1.4 * math.sin(math.pi * t / 10)) for t in range(7)]
    k.tube(pts, 0.3, MOON, n=6, flat=(1, 1.3))
    k.ball(1.1, (-3.0, -2.2, 0.3), scale=(1, 1.1, 1.2), rot=(20, 70, 0), paint=MOON, sub=2)
    k.box((0.9, 0.4, 0.4), (-3.0, -3.1, 0.6), rot=(20, 0, 30), paint=MOON_D)
    for i in range(10):
        a = k.r.random() * math.tau; d = 3.0 + k.r.random() * 3.0
        x, y, _ = at(a, d)
        k.cyl(0.12, 0.02, 0.8 + k.r.random() * 0.6, (x, y, 0), rot=(k.r.uniform(-20, 20), k.r.uniform(-20, 20), 0), n=4, paint=Paint('#3a6a2a', top='#5a8a3a', dark=0.5))
    k.export(OUT)


def shadow_hold():
    """Felwood's Jaedenar in our own design: the Shadow Council's hold, a squat hall of black stone with a steep roof,
    purple banners on its face, a doorway lit violet, braziers burning shadow-purple either side, a summoning circle
    in front with candles."""
    k = Kit('lm_shadow_hold', seed=807)
    BLK = Paint('#26222a', top='#3e3846', dark=0.5, blotch=0.35, var='#2a2632')
    PURP = Paint('#4a2a6a', top='#6a3a8a', dark=0.5, blotch=0.25)
    VIOLET = Paint('#b070ff', dark=1.0, glow=('#9050f0', 1.4))
    k.box((8.0, 6.0, 4.4), (0, 2.2, 0), paint=BLK, bevel=0.06)
    k.box((8.6, 6.6, 0.4), (0, 2.2, 4.4), paint=Paint('#3a3440', dark=0.5))
    k.box((8.6, 6.6, 2.6), (0, 2.2, 4.8), taper=0.12, paint=Paint('#1a1820', top='#2a2830', dark=0.5))
    for sx in (-1, 1):
        k.box((1.8, 1.8, 7.0), (sx * 4.2, -0.6, 0), paint=BLK, taper=0.85, bevel=0.05)
        k.cyl(1.0, 0.0, 2.2, (sx * 4.2, -0.6, 7.0), n=4, rot=(0, 0, 45), paint=Paint('#1a1820', dark=0.5))
        k.plane((1.2, 3.0), (sx * 1.9, -0.82, 2.4), rot=(90, 0, 0), paint=PURP, sub=3, sag=0.03)
        k.cyl(0.4, 0.6, 1.2, (sx * 2.6, -2.6, 0), n=8, paint=IRON)
        k.cyl(0.4, 0.0, 0.9, (sx * 2.6, -2.6, 1.2), n=6, paint=VIOLET)
    k.box((2.0, 0.4, 3.0), (0, -0.8, 0), paint=Paint('#140e1a', dark=0.3))
    k.box((1.5, 0.1, 2.5), (0, -1.0, 0), paint=Paint('#6a3aa0', dark=1.0, glow=('#5a30a0', 0.6)))
    k.disc(2.6, (0, -5.0, 0.04), n=24, paint=Paint('#1a1420', dark=0.9))
    for i in range(8):
        a = i / 8 * math.tau
        k.box((1.2, 0.1, 0.03), at(a, 2.0, 0.06), rot=(0, 0, math.degrees(a) + 90), paint=VIOLET)
        x, y, _ = at(a, 2.7)
        k.cyl(0.07, 0.07, 0.35, (x, y - 5.0, 0), n=5, paint=Paint('#d8d0c0', dark=0.6))
        k.ball(0.06, (x, y - 5.0, 0.42), paint=Paint('#d070ff', dark=1.0, glow=('#c060ff', 1.5)))
    k.export(OUT)


def lake_keep():
    """Redridge's Lakeshire and Stonewatch in our own design: a stout round keep tower of red-brown stone by a pond, a
    humped stone bridge over the water to its door, reeds at the edge, a blue-and-gold banner on the tower."""
    k = Kit('lm_lake_keep', seed=808)
    RED_ST = Paint('#8a5a44', top='#a87a5c', dark=0.45, blotch=0.35, var='#7a6a5a', freq=0.7)
    POND = Paint('#3a6a7a', dark=1.0, blotch=0.15, glow=('#2a5a6a', 0.2))
    k.disc(3.8, (0, -1.0, 0.06), n=20, paint=POND)
    for i in range(14):
        a = i / 14 * math.tau
        k.rock(0.35, at(a, 3.9, 0), scale=(1.2, 1, 0.6), paint=STONE_D)
    # (The keep, behind the pond.)
    k.cyl(2.4, 2.2, 7.4, (0, 4.2, 0), n=14, paint=RED_ST, rings=3)
    k.cyl(2.7, 2.7, 0.7, (0, 4.2, 7.4), n=14, paint=RED_ST)
    for i in range(12):
        a = i / 12 * math.tau
        if i % 2: k.box((0.6, 0.5, 0.6), at(a, 2.5, 8.1), rot=(0, 0, math.degrees(a)), paint=RED_ST)
        else: pass
    k.cyl(0.07, 0.06, 2.4, (0, 4.2, 8.1), n=5, paint=WOOD_D)
    k.plane((1.0, 0.7), (0.55, 4.2, 10.0), rot=(90, 0, 0), paint=Paint('#2a4a8a', top='#3a5aa0', dark=0.5), sub=2, sag=0.04)
    k.box((1.2, 0.4, 2.0), (0, 1.9, 0.0), paint=WOOD_D)
    for z in (3.4, 5.6): k.box((0.4, 0.2, 0.8), (0, 1.9, z), paint=Paint('#141214', dark=0.4))
    # (The bridge over the pond, humped.)
    pts = [(0, -4.8 + t * 6.6 / 8, 0.2 + 1.3 * math.sin(math.pi * t / 8)) for t in range(9)]
    for i in range(8):
        p0, p1 = pts[i], pts[i + 1]
        ang = math.degrees(math.atan2(p1[2] - p0[2], p1[1] - p0[1]))
        k.box((1.8, 0.9, 0.35), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - 0.2), rot=(ang, 0, 0), paint=STONE)
        for s in (-1, 1): k.box((0.25, 0.9, 0.45), (s * 0.9, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 + 0.1), rot=(ang, 0, 0), paint=STONE_D)
    k.cyl(0.7, 0.7, 1.8, (0, -1.4, -0.7), rot=(0, 90, 0), n=10, paint=Paint('#1a2a30', dark=0.6), cap=True)
    for i in range(10):
        a = k.r.random() * math.tau; d = 3.2 + k.r.random() * 0.6
        x, y, _ = at(a, d)
        if y > 1.5: continue
        k.cyl(0.05, 0.02, 1.2, (x, y - 1.0, 0), rot=(k.r.uniform(-12, 12), k.r.uniform(-12, 12), 0), n=4, paint=Paint('#6a8a3a', top='#a8b060', dark=0.5))
    k.export(OUT)


def dam():
    """Loch Modan's Stonewrought Dam in our own design: a broad curved wall of dressed dwarven stone, a walkway along
    its top with a rail, water brimming behind it, two sluice gates letting falls of water spill down its face into a
    pool at its foot, a squat tower at one end."""
    k = Kit('lm_dam', seed=809)
    DW = Paint('#8a847a', top='#a8a296', dark=0.45, blotch=0.3, var='#7a746a', freq=0.6, refine=False)
    LOCH = Paint('#3a7a9a', dark=1.0, blotch=0.15, glow=('#2a6a8a', 0.25))
    FALL = Paint('#c0e8f0', dark=1.0, glow=('#a0d8e8', 0.5))
    n = 9
    for i in range(n):
        t = (i - (n - 1) / 2) / n
        x = t * 16; y = 2.0 + 2.2 * t * t * 4
        k.box((1.95, 2.6, 6.0), (x, y, 0), rot=(0, 0, -t * 40), paint=DW, taper=0.92)
        k.box((2.0, 2.8, 0.4), (x, y, 6.0), rot=(0, 0, -t * 40), paint=STONE_D)
        k.box((2.0, 0.15, 0.7), (x, y - 1.3, 6.4), rot=(0, 0, -t * 40), paint=IRON)
    k.box((14.0, 5.0, 0.1), (0, 6.2, 5.6), paint=LOCH)
    for x in (-2.4, 2.4):
        k.box((1.4, 0.5, 1.6), (x, 0.5, 3.6), paint=IRON)
        k.box((1.1, 0.3, 3.6), (x, 0.4, 0.0), paint=FALL)
    k.disc(3.6, (0, -1.6, 0.06), n=20, paint=LOCH)
    for i in range(10):
        a = math.pi + i / 9 * math.pi
        k.rock(0.4, at(a, 3.7, 0) if False else (math.cos(a) * 3.7, -1.6 + math.sin(a) * 3.7, 0), scale=(1.2, 1, 0.6), paint=STONE_D)
    k.cyl(1.6, 1.5, 8.0, (8.4, 4.0, 0), n=10, paint=DW)
    crenels(k, 7.2, 9.6, 4.0, 8.0, STONE, step=0.8, size=(0.5, 0.5, 0.5))
    k.export(OUT)


def dragon_cave():
    """Grim Batol and Onyxia's lair in our own design: a great crag of dark rock with a wide cave mouth gaping black, the
    rock round it scorched and slagged, huge claw scores by the mouth, bones and a broken shield strewn before it, a
    torn red banner on a pole."""
    k = Kit('lm_dragon_cave', seed=810)
    RK = Paint('#3a3a34', top='#56564c', dark=0.5, blotch=0.4, var='#2a3a2a', freq=0.6, refine=False)
    for i in range(11):
        a = math.radians(-20 + i * 22)
        x, y = math.cos(a) * 5.0, 2.5 + math.sin(a) * 3.5
        k.rock(2.6 + (i % 3) * 0.5, (x, y, 0), scale=(1.0, 0.9, 1.3 + 0.4 * math.sin(i)), paint=RK, sink=0.1)
    k.rock(4.0, (0, 4.5, 0), scale=(1.4, 1.0, 1.6), paint=RK, sink=0.05)
    k.ball(2.4, (0, 1.2, 0.6), scale=(1.15, 0.6, 1.0), paint=Paint('#050506', dark=1.0), sub=2)
    k.disc(2.6, (0, -0.6, 0.05), n=16, paint=Paint('#1a1612', top='#2a2218', dark=0.8))
    for s in (-1, 1):
        for j in range(3):
            k.box((0.18, 0.2, 2.2), (s * (3.0 + j * 0.35), -0.4, 1.4), rot=(0, s * 20, 0), paint=Paint('#141210', dark=0.6))
    for i in range(6):
        a = k.r.random() * math.pi + math.pi; d = 2.6 + k.r.random() * 2.4
        x, y = math.cos(a) * d, math.sin(a) * d
        k.tube([(x, y, 0.08), (x + 0.9, y + 0.3, 0.3), (x + 1.6, y + 0.1, 0.08)], [0.08, 0.1, 0.06], BONE, n=5)
    k.ball(0.55, (-1.8, -3.4, 0.35), scale=(1, 1.3, 0.8), paint=BONE)
    k.cyl(0.6, 0.6, 0.12, (1.8, -2.8, 0.0), rot=(70, 0, 20), n=10, paint=Paint('#6a2a1e', dark=0.5))
    k.cyl(0.07, 0.06, 3.4, (3.4, -2.0, 0), rot=(0, 10, 0), n=5, paint=WOOD_D)
    k.plane((0.9, 1.4), (3.95, -2.0, 2.4), rot=(90, 0, 0), paint=RED, sub=2, sag=0.06, jitter=0.05)
    k.export(OUT)


def alterac_ruins():
    """The Ruins of Alterac in our own design: a ruined hill town under snow. A broken round tower, the gable end of a
    great hall standing alone with its window, stretches of town wall, tumbled stones and snow drifted over all."""
    k = Kit('lm_alterac_ruins', seed=811)
    RS = Paint('#8a8680', top='#a8a49c', dark=0.45, blotch=0.35, var='#7a7a78', freq=0.7)
    k.cyl(2.0, 1.9, 6.4, (-3.2, 2.4, 0), n=12, paint=RS, rings=3, jitter=0.05)
    for i in range(6):
        a = i / 6 * math.tau
        k.box((1.0, 0.6, 0.4 + (i % 3) * 0.8), at(a, 1.85, 6.4) if True else None, rot=(0, 0, math.degrees(a) + 90), paint=RS)
        k.transform(k.parts[-1][0], (-3.2, 2.4, 0))
    k.ball(1.9, (-3.2, 2.4, 6.5), scale=(1, 1, 0.25), paint=SNOW, sub=2)
    # (The hall's gable end, alone, a tall arched window.)
    k.box((5.6, 0.8, 4.6), (2.4, 3.0, 0), paint=RS, jitter=0.04)
    for i in range(6):
        w = 5.6 * (1 - i / 6)
        k.box((w, 0.8, 0.45), (2.4, 3.0, 4.6 + i * 0.45), paint=RS)
    k.box((1.0, 0.9, 2.4), (2.4, 3.0, 2.2), paint=Paint('#1e2026', dark=0.5))
    k.cyl(0.5, 0.5, 0.9, (2.4, 3.45, 4.6), rot=(90, 0, 0), n=10, paint=Paint('#1e2026', dark=0.5))
    k.box((5.8, 1.1, 0.3), (2.4, 3.0, 4.6), paint=SNOW)
    for x0, y0, L, rz, h in ((-6.4, -1.0, 4.4, 70, 2.0), (5.8, 0.6, 3.6, -60, 1.6), (0.0, 5.6, 4.0, 0, 1.2)):
        k.box((L, 0.8, h), (x0, y0, 0), rot=(0, 0, rz), paint=RS, jitter=0.06)
        k.box((L, 1.0, 0.25), (x0, y0, h), rot=(0, 0, rz), paint=SNOW)
    for i in range(10):
        k.rock(0.4 + k.r.random() * 0.4, (k.r.uniform(-6, 6), k.r.uniform(-3, 1), 0), scale=(1.2, 1, 0.6), paint=RS, rough=0.12)
    for i in range(6):
        k.ball(1.2, (k.r.uniform(-6, 6), k.r.uniform(-2, 5), 0), scale=(1.6, 1.1, 0.3), paint=SNOW, sub=2, jitter=0.15)
    k.export(OUT)


PIECES = {'watchpost': watch_post, 'hotsprings': hot_springs, 'burntinn': burnt_inn, 'mountaingate': mountain_gate,
          'slagpit': slag_pit, 'searuins': sea_ruins, 'shadowhold': shadow_hold, 'lakekeep': lake_keep, 'dam': dam,
          'dragoncave': dragon_cave, 'alterac': alterac_ruins}
which = ARGS[1:]
for name, fn in PIECES.items():
    if not which or name in which: fn()
