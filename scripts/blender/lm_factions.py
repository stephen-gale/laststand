# Landmarks the census sweep left for want of their people (2026-12-16, Steve: "add ones that are missing due to mobs
# and add the mobs"). Our own designs; each piece stands on the ground at the origin, its front (where its camp
# stands) toward -Y.
#
#   Dun Khaldar:         the Icetusk den (Frostmane Hold: the ice trolls' cave)
#   Blighted Marches:    the Crimson Oath bastion (the Scarlet Crusade's towers, Hearthglen, Tyr's Hand)
#   Sorrowtide Coast:    the Redwake landing (Lost Rigger Cove, the Bloodsail camps on Stranglethorn's shore)
#
#   python scripts/blender/lm_factions.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from lm_census import STONE, STONE_D, WOOD, WOOD_D, CANVAS, RED, HIDE, HIDE_D, BONE, IRON, FIRE, EMBER, at, crenels, sack, barrel, crate, fire

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

SNOW = Paint('#e8eef4', top='#ffffff', dark=0.75, blotch=0.15, smooth=True)
ICE = Paint('#8fc4e4', top='#d4ecfa', dark=0.8, blotch=0.15, smooth=True)
ROCK_G = Paint('#5e646c', top='#7e8690', dark=0.45, blotch=0.35, var='#4e545c', freq=0.7, refine=False)
DARK = Paint('#08090c', dark=1.0, blotch=0.05)
BLUE = Paint('#2a4aa0', top='#3e62c0', dark=0.5, blotch=0.3)
CRIMSON = Paint('#a01c20', top='#c42a2c', dark=0.5, blotch=0.25)
WHITE = Paint('#e4e0d8', top='#f6f2ea', dark=0.5, blotch=0.2)
GOLD = Paint('#c8a040', top='#f0d070', dark=0.55, blotch=0.25)
SAND = Paint('#d8b878', top='#ecd09a', dark=0.85, blotch=0.25)
BLACK = Paint('#1c1a1c', top='#2e2a2e', dark=0.5, blotch=0.3)
BRASS = Paint('#8a6a34', top='#c09a50', dark=0.5, blotch=0.3)


def tent(k, x, y, r, h, paint, n=8, rz=0):
    k.cyl(r, 0.08, h, (x, y, 0), n=n, rot=(0, 0, rz), paint=paint)
    k.cyl(0.06, 0.06, h + 0.5, (x, y, 0), n=5, paint=WOOD_D)


def banner(k, x, y, h, cloth, trim=None, w=0.9, ln=2.2, rz=0):
    """A pole with a hanging banner (cloth with a band of trim across it)."""
    k.cyl(0.08, 0.07, h, (x, y, 0), n=6, paint=WOOD_D)
    k.box((w + 0.2, 0.1, 0.1), (x, y, h - 0.15), rot=(0, 0, rz), paint=WOOD_D)
    k.box((w, 0.06, ln), (x, y - 0.06, h - 0.2 - ln), rot=(0, 0, rz), paint=cloth)
    if trim: k.box((w * 0.5, 0.08, ln * 0.35), (x, y - 0.1, h - 0.2 - ln * 0.62), rot=(0, 0, rz), paint=trim)


# ---------------------------------------------------------------- Dun Khaldar

def ice_troll_den():
    """The ice trolls' hold: a snow-capped crag with a dark cave mouth, two great tusks set up as an arch before it,
    a hide hut, a totem with a blue-painted troll mask, a hide rack, ice spikes and a fire."""
    k = Kit('lm_ice_troll_den', seed=931)
    # (The crag: a ring of big grey rocks behind, snow on top, open toward the front.)
    for i in range(9):
        a = math.radians(20 + i * 17.5)
        d = 4.6 + (i % 2) * 0.6
        x, y = math.cos(a) * d, math.sin(a) * d * 0.9 + 1.0
        s = 2.4 if 2 <= i <= 6 else 1.9
        k.rock(s, (x, y, 0), scale=(1.1, 1.0, 1.15), paint=ROCK_G, sub=1)
        k.rock(s * 0.75, (x, y, s * 0.95), scale=(1.0, 0.95, 0.4), paint=SNOW, sub=1, sink=0.1)
    k.rock(3.2, (0, 3.6, 0), scale=(1.4, 1.0, 1.25), paint=ROCK_G, sub=1)
    k.rock(2.6, (0, 3.8, 3.4), scale=(1.4, 1.0, 0.45), paint=SNOW, sub=1, sink=0.1)
    # (The cave mouth: a dark hollow in the crag's face, its lip hung with icicles.)
    k.ball(1.5, (0, 1.75, 1.2), scale=(1.0, 0.5, 1.0), paint=DARK, sub=2)
    k.box((2.6, 0.6, 1.2), (0, 1.9, 0), paint=DARK)
    for i in range(7):
        x = -1.2 + i * 0.4
        k.cyl(0.12, 0.0, 0.5 + 0.25 * (i % 3), (x, 1.35, 2.75 - 0.08 * abs(i - 3)), rot=(180, 0, 0), n=5, paint=ICE)
    # (The tusk arch before it.)
    for s in (-1, 1):
        pts = [(s * 1.9, -0.6, 0.0), (s * 2.2, -0.8, 1.4), (s * 1.9, -0.9, 2.8), (s * 1.1, -0.8, 3.7), (s * 0.35, -0.6, 4.0)]
        k.tube(pts, [0.42, 0.38, 0.3, 0.2, 0.06], paint=BONE, n=8)
    k.ball(0.45, (0, -0.65, 4.0), scale=(1, 0.8, 0.8), paint=HIDE_D, sub=1)
    # (A hide hut to the left.)
    k.cyl(1.8, 0.2, 2.6, (-4.6, -1.8, 0), n=7, paint=HIDE)
    for i in range(5):
        a = i / 5 * math.tau
        k.cyl(0.06, 0.04, 3.1, (-4.6 + math.cos(a) * 0.15, -1.8 + math.sin(a) * 0.15, 0), rot=(math.cos(a) * 10, math.sin(a) * 10, 0), n=4, paint=WOOD_D)
    k.box((0.8, 0.2, 1.2), (-4.4, -3.4, 0), rot=(0, 0, 15), paint=DARK)
    # (The totem: a pole, a troll mask painted blue with white tusks, a crest of white feathers.)
    k.cyl(0.22, 0.18, 3.6, (3.4, -2.4, 0), n=6, paint=WOOD)
    k.box((0.8, 0.35, 1.0), (3.4, -2.65, 2.4), paint=BLUE, bevel=0.06)
    for s in (-1, 1):
        k.cyl(0.08, 0.0, 0.5, (3.4 + s * 0.28, -2.86, 2.55), rot=(-30, s * 25, 0), n=5, paint=BONE)
        k.box((0.18, 0.06, 0.1), (3.4 + s * 0.18, -2.84, 3.05), paint=Paint('#ffe060', dark=1.0, glow=('#ffd040', 0.8)))
    for i in range(5):
        k.box((0.1, 0.06, 0.7), (3.4 - 0.3 + i * 0.15, -2.6, 3.5), rot=(0, (i - 2) * 14, 0), paint=SNOW)
    # (A hide rack, a fire, ice spikes about.)
    for x in (4.6, 6.2):
        k.cyl(0.07, 0.07, 2.0, (x, 0.2, 0), n=5, paint=WOOD_D)
    k.box((1.9, 0.08, 0.08), (5.4, 0.2, 1.9), paint=WOOD_D)
    k.box((1.3, 0.06, 1.3), (5.4, 0.2, 0.55), paint=HIDE, jitter=0.05)
    fire(k, 1.0, -3.2, r=0.6)
    for (x, y, h) in ((-6.2, 1.0, 2.6), (-5.4, 2.2, 1.8), (6.4, 2.6, 2.2), (-2.6, -4.6, 1.4), (5.6, -3.6, 1.6)):
        k.cyl(0.45, 0.0, h, (x, y, 0), rot=(8, -6, 0), n=5, paint=ICE)
    k.export(OUT)


# ---------------------------------------------------------------- Blighted Marches

def crusade_bastion():
    """A crusade's forward bastion: a square stone tower, crenellated, crimson banners with white bands hung down its
    face, a low walled yard before it with a gate arch, two crimson-and-white tents, a weapon rack and a brazier."""
    k = Kit('lm_crusade_bastion', seed=932)
    # (The tower, at the back.)
    k.box((3.6, 3.6, 9.0), (0, 3.2, 0), paint=STONE, jitter=0.02)
    k.box((4.2, 4.2, 0.4), (0, 3.2, 9.0), paint=STONE_D)
    for s in (-1, 1):
        crenels(k, -1.8, 1.8, 3.2 + s * 1.85, 9.4, STONE, step=0.9)
    for s in (-1, 1):
        for t in (-1.4, -0.45, 0.45, 1.4): k.box((0.5, 0.5, 0.55), (s * 1.85, 3.2 + t, 9.4), paint=STONE)
    k.box((1.1, 0.2, 2.0), (0, 1.35, 0), paint=WOOD_D)
    for s in (-1, 1):
        k.box((0.9, 0.08, 4.0), (s * 1.0, 1.36, 3.2), paint=CRIMSON)
        k.box((0.9, 0.1, 0.5), (s * 1.0, 1.32, 5.0), paint=WHITE)
        k.box((0.3, 0.12, 0.3), (s * 1.0, 1.3, 5.1), paint=GOLD)
    k.box((0.5, 0.15, 0.6), (0, 1.33, 6.6), paint=Paint('#ffd070', dark=1.0, glow=('#ffb040', 0.8)))
    # (A flag on the top.)
    k.cyl(0.07, 0.06, 2.4, (1.2, 4.2, 9.4), n=5, paint=WOOD_D)
    k.box((1.4, 0.06, 0.8), (1.9, 4.2, 10.9), paint=CRIMSON)
    # (The yard wall: low stone, open at the front through a gate arch.)
    for s in (-1, 1):
        k.box((0.6, 6.0, 1.6), (s * 5.4, 0.8, 0), paint=STONE_D, jitter=0.02)
        k.box((3.0, 0.6, 1.6), (s * 3.6, -2.2, 0), paint=STONE_D, jitter=0.02)
        k.box((0.9, 0.9, 3.2), (s * 1.6, -2.2, 0), paint=STONE)
        banner(k, s * 2.6, -2.6, 3.6, CRIMSON, WHITE, w=0.7, ln=1.8)
    k.box((4.1, 0.9, 0.7), (0, -2.2, 3.2), paint=STONE)
    # (Tents in the yard, a weapon rack, a brazier.)
    tent(k, -3.4, 0.6, 1.4, 2.2, WHITE)
    k.cyl(1.45, 1.45, 0.35, (-3.4, 0.6, 0.0), n=8, paint=CRIMSON)
    tent(k, 3.4, 0.8, 1.4, 2.2, CRIMSON)
    k.box((1.8, 0.25, 0.1), (2.6, -1.2, 1.0), paint=WOOD_D)
    for s in (-0.8, 0.8): k.cyl(0.06, 0.06, 1.3, (2.6 + s, -1.2, 0), n=4, paint=WOOD_D)
    for i in range(4): k.box((0.08, 0.08, 1.3), (2.0 + i * 0.4, -1.1, 0.0), rot=(12, 0, 0), paint=IRON)
    k.cyl(0.4, 0.5, 0.9, (-1.0, -0.6, 0), n=8, paint=IRON)
    k.ball(0.38, (-1.0, -0.6, 0.95), scale=(1, 1, 0.6), paint=FIRE, sub=1)
    crate(k, -4.4, -1.2, s=0.7); barrel(k, -4.6, 2.4)
    k.export(OUT)


# ---------------------------------------------------------------- Sorrowtide Coast

def pirate_landing():
    """A pirates' landing: a crimson-and-white striped tent, a rowboat drawn up on the sand, a cannon on its carriage
    facing the land, a black flag with a crimson band, barrels, crates, a treasure chest and a driftwood fire."""
    k = Kit('lm_pirate_landing', seed=933)
    k.disc(7.0, (0, 0, 0.02), n=20, paint=SAND)
    # (The tent: a long ridge tent of striped canvas.)
    for i in range(6):
        y = 1.2 + i * 0.7
        p = CRIMSON if i % 2 == 0 else WHITE
        for s in (-1, 1):
            k.box((0.1, 0.7, 2.7), (s * 1.0, y, 0), rot=(0, s * -38, 0), paint=p)
    for y in (1.0, 5.2): k.cyl(0.07, 0.07, 2.4, (0, y, 0), n=5, paint=WOOD_D)
    k.box((0.12, 4.4, 0.12), (0, 3.1, 2.25), paint=WOOD_D)
    # (The rowboat, drawn up on its side, oars by it.)
    hull = [(-5.6 + 0.0, -1.2 + t * 0.9, 0.35 + 0.08 * abs(t - 2)) for t in range(5)]
    k.tube(hull, [0.2, 0.55, 0.7, 0.55, 0.15], paint=WOOD, n=8, flat=(1.0, 0.55))
    for s in (-1, 1): k.box((0.12, 2.4, 0.1), (-4.5, 0.4 + s * 0.3, 0.05), rot=(0, 0, 10 * s), paint=WOOD_D)
    # (The cannon on its carriage, facing the land.)
    k.box((0.9, 1.4, 0.45), (3.4, -1.6, 0.25), paint=WOOD_D)
    for s in (-1, 1):
        for y in (-2.1, -1.1): k.cyl(0.3, 0.3, 0.12, (3.4 + s * 0.5, y, 0.3), rot=(0, 90, 0), n=8, paint=WOOD)
    k.tube([(3.4, -0.9, 0.9), (3.4, -1.8, 0.85), (3.4, -2.9, 0.8)], [0.32, 0.26, 0.22], paint=IRON, n=10)
    for i in range(3): k.ball(0.16, (4.4 + i * 0.32, -0.9, 0.16), paint=IRON, sub=1)
    # (The flag.)
    k.cyl(0.08, 0.06, 5.0, (-2.4, 3.6, 0), n=6, paint=WOOD_D)
    k.box((1.6, 0.06, 1.0), (-1.6, 3.6, 3.9), paint=BLACK)
    k.box((1.6, 0.08, 0.25), (-1.6, 3.6, 4.3), paint=CRIMSON)
    # (Barrels, crates, the chest, the fire.)
    for (x, y) in ((2.4, 2.8), (3.1, 3.3), (2.6, 3.7)): barrel(k, x, y)
    crate(k, 4.2, 1.6, s=0.8, rz=20); crate(k, 4.3, 1.6, z=0.8, s=0.6, rz=40); crate(k, -3.8, 2.4, s=0.7, rz=-10)
    k.box((0.9, 0.6, 0.55), (-0.2, -2.2, 0), paint=WOOD, bevel=0.03)
    k.cyl(0.3, 0.3, 0.9, (-0.65, -2.2, 0.55), rot=(0, 90, 0), n=8, paint=WOOD)
    for x in (-0.6, 0.2): k.box((0.08, 0.64, 0.9), (x, -2.2, 0.0), paint=BRASS)
    k.ball(0.32, (-0.2, -2.55, 0.6), scale=(1.2, 0.4, 0.5), paint=Paint('#ffd860', dark=1.0, glow=('#ffc040', 0.6)), sub=1)
    fire(k, 0.6, -0.4, r=0.55)
    for (x, y) in ((-5.0, -3.6), (5.4, 0.4), (1.6, 5.4)): sack(k, x, y)
    k.export(OUT)


PIECES = {'icetrolls': ice_troll_den, 'crusade': crusade_bastion, 'pirates': pirate_landing}

if __name__ == '__main__':
    which = ARGS[1:]
    for name, fn in PIECES.items():
        if not which or name in which: fn()
