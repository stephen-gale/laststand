# Kingsreach's grand north gate and the statues lining the road out of it (Steve, 2026-12-17: "Like stormwind, have a
# grander exit also"): our own design, in the spirit of a great capital's gate, not a copy of any.
#
#   lm_city_gate    twin round towers under blue cones and gold finials, a deep arched gate passage between them with
#                   the portcullis drawn up, the city's blue lion banners hung front and back, braziers either side,
#                   and stubs of curtain wall out to meet the city's own
#   lm_hero_statue  a hero of the city in pale stone on a tall plinth: helmed, caped, both hands on a greatsword planted
#                   point down, a gilded plaque on the plinth
#
# Each piece is built in metres, standing on the ground at the origin, its front toward -Y (the game's +Z).
#
#   python scripts/blender/city_gate.py <out dir>  then  node scripts/landmarks.mjs <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

STONE = Paint('#b4ae a2'.replace(' ', ''), top='#d4cec0', dark=0.4, blotch=0.3, var='#a09a8c', freq=0.8)
STONE_D = Paint('#8a8478', top='#a8a294', dark=0.5, blotch=0.3, freq=0.8)
DARK = Paint('#2a2622', top='#3a342e', dark=0.6, blotch=0.2)
ROOF = Paint('#2e4f94', top='#4a6cb4', dark=0.45, blotch=0.25, var='#264080')
BLUE = Paint('#24438a', top='#34589e', dark=0.4, blotch=0.2)
GOLD = Paint('#c8962e', top='#f0c860', dark=0.35, blotch=0.2, smooth=True)
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
BLACK = Paint('#161412', top='#2c2926', dark=0.5, blotch=0.2)  # (the portcullis' iron)
WOOD = Paint('#5a3e26', top='#7a5a3a', dark=0.5, blotch=0.35)
FIRE = Paint('#ff8a20', dark=1.0, glow=('#ff7010', 2.0))
MARBLE = Paint('#d8d4ca', top='#f0ece2', dark=0.35, blotch=0.22, var='#c4beb0', freq=0.9, smooth=True)
MARBLE_D = Paint('#a8a296', top='#c8c2b4', dark=0.45, blotch=0.25, freq=0.9)


def crenel_ring(k, x, y, z, r, n, paint):
    for i in range(n):
        a = i / n * math.tau
        k.box((0.55, 0.55, 0.6), (x + math.cos(a) * r, y + math.sin(a) * r, z), rot=(0, 0, math.degrees(a)), paint=paint, bevel=0.03)


def crenel_row(k, x0, x1, y, z, paint, step=0.9):
    n = max(1, int(abs(x1 - x0) / step))
    for i in range(n + 1):
        k.box((0.5, 0.6, 0.55), (x0 + (x1 - x0) * i / n, y, z), paint=paint, bevel=0.03)


def banner(k, x, y, z, face, L=3.0):
    """A long blue banner hung on the wall at (x, y, z top), on the side `face` (-1 front, 1 back): a gold rod, the
    cloth, a gold shield with a lion's head (a gold boss with a mane of points) on it, a forked foot."""
    k.cyl(0.07, 0.07, 2.2, (x - 1.1, y + face * 0.12, z), rot=(0, 90, 0), n=6, paint=GOLD)
    k.box((1.8, 0.08, L), (x, y + face * 0.1, z - L), paint=BLUE)
    for sx in (-1, 1): k.box((0.75, 0.08, 0.7), (x + sx * 0.5, y + face * 0.1, z - L - 0.6), rot=(0, sx * 22, 0), paint=BLUE)
    k.box((0.12, 0.1, L), (x - 0.84, y + face * 0.14, z - L), paint=GOLD)
    k.box((0.12, 0.1, L), (x + 0.84, y + face * 0.14, z - L), paint=GOLD)
    # (The shield.)
    k.box((1.1, 0.1, 1.0), (x, y + face * 0.17, z - 2.4), paint=GOLD, bevel=0.04)
    k.cyl(0.55, 0.0, 0.7, (x, y + face * 0.17, z - 2.4), rot=(180, 0, 0), n=4, paint=GOLD)
    k.cyl(0.36, 0.36, 0.08, (x, y + face * 0.24, z - 2.2), rot=(90, 0, 0), n=12, paint=BLUE)
    for i in range(8):
        a = i / 8 * math.tau
        k.box((0.1, 0.06, 0.26), (x + math.cos(a) * 0.26, y + face * 0.3, z - 2.2 + math.sin(a) * 0.26 - 0.13), rot=(0, -math.degrees(a) + 90, 0), paint=GOLD)
    k.ball(0.16, (x, y + face * 0.3, z - 2.1), scale=(1, 0.6, 1.1), paint=GOLD)


def brazier(k, x, y):
    k.cyl(0.35, 0.28, 1.1, (x, y, 0), n=8, paint=STONE_D)
    k.cyl(0.62, 0.42, 0.4, (x, y, 1.1), n=10, paint=IRON)
    k.cyl(0.5, 0.0, 0.9, (x, y, 1.45), n=7, paint=FIRE)


def city_gate():
    k = Kit('lm_city_gate', seed=1207)
    D = 4.4  # (how deep the gatehouse is, front to back)
    # (The towers.)
    for sx in (-1, 1):
        x = sx * 5.4
        k.cyl(2.6, 2.75, 0.9, (x, 0, 0), n=16, paint=STONE_D)
        k.cyl(2.45, 2.3, 10.0, (x, 0, 0.9), n=16, paint=STONE, rings=4)
        k.cyl(2.65, 2.65, 0.35, (x, 0, 5.2), n=16, paint=STONE_D)
        k.cyl(2.75, 2.6, 0.6, (x, 0, 10.6), n=16, paint=STONE_D)
        crenel_ring(k, x, 0, 11.2, 2.45, 14, STONE)
        k.cyl(2.9, 0.15, 5.4, (x, 0, 11.4), n=16, paint=ROOF)
        k.cyl(0.07, 0.07, 1.2, (x, 0, 16.6), n=6, paint=GOLD)
        k.ball(0.22, (x, 0, 16.9), paint=GOLD)
        # (Arrow slits, front and back, and a gold band.)
        for face in (-1, 1):
            for z in (3.2, 7.4):
                k.box((0.22, 0.3, 1.1), (x + sx * 0.2, face * 2.3, z), paint=DARK)
        k.cyl(2.5, 2.5, 0.15, (x, 0, 9.6), n=16, paint=GOLD)
        # (The curtain wall's stub on out to meet the city's.)
        k.box((3.2, 2.2, 6.4), (sx * 9.2, 0, 0), paint=STONE)
        crenel_row(k, sx * 7.9, sx * 10.6, -0.85, 6.4, STONE)
        crenel_row(k, sx * 7.9, sx * 10.6, 0.85, 6.4, STONE)
    # (The gatehouse between them: two piers, the arch, the block over it.)
    for sx in (-1, 1):
        k.box((1.6, D, 5.0), (sx * 2.4, 0, 0), paint=STONE, bevel=0.04)
        k.box((1.9, D + 0.3, 0.5), (sx * 2.4, 0, 0), paint=STONE_D)
    # (No vault tube through the passage: a whole one curved up out of the road (Steve, 2026-12-17: "like a half bowl in a
    # skate park"); the block over it is the passage's flat ceiling.)
    k.box((6.4, D, 5.2), (0, 0, 5.0), paint=STONE, bevel=0.04)
    for face in (-1, 1):
        # (The arch's ring of wedge stones and its gold keystone.)
        for i in range(9):
            a = math.pi * i / 8
            k.box((0.5, 0.3, 0.42), (math.cos(a) * 1.75, face * (D / 2 + 0.05), 4.0 + math.sin(a) * 1.75 - 0.21), rot=(0, 90 - math.degrees(a), 0), paint=STONE_D, bevel=0.02)
        k.box((0.55, 0.36, 0.6), (0, face * (D / 2 + 0.1), 5.55), paint=GOLD, bevel=0.03)
        crenel_row(k, -2.9, 2.9, face * (D / 2 - 0.3), 10.2, STONE, step=0.95)
        banner(k, 0, face * (D / 2), 9.8, face)
    # (The portcullis, drawn up just inside the front of the arch (Steve, 2026-12-17: open, but a bit of it showing at the
    # top, black spikes pointing down as if it could drop if the city were attacked): a black iron lattice at each end, its bars'
    # spiked feet hanging below the crossbars, the rest hidden up in the masonry.)
    for PY in (-D / 2 + 0.45, D / 2 - 0.45):  # (one at each end of the passage: seen from the city and from the road)
        for i in range(9):
            x = -1.4 + i * 0.35
            k.box((0.13, 0.13, 2.2), (x, PY, 4.3), paint=BLACK)
            k.cyl(0.01, 0.085, 0.42, (x, PY, 3.88), n=6, paint=BLACK)
        for z in (4.45, 4.95, 5.45): k.box((3.1, 0.15, 0.13), (0, PY, z), paint=BLACK)
    # (The road's flags through the passage, and braziers either side out front and in.)
    k.box((3.2, D + 1.6, 0.06), (0, 0, 0), paint=STONE_D)
    for sx in (-1, 1):
        for face in (-1, 1): brazier(k, sx * 3.6, face * 3.4)
    k.export(OUT)


def hero_statue():
    k = Kit('lm_hero_statue', seed=1208)
    # (The plinth: a step, the block, a cornice, a gilded plaque on its front.)
    k.box((2.6, 2.6, 0.5), (0, 0, 0), paint=STONE_D, bevel=0.04)
    k.box((2.0, 2.0, 1.6), (0, 0, 0.5), paint=STONE, bevel=0.04)
    k.box((2.3, 2.3, 0.3), (0, 0, 2.1), paint=STONE_D, bevel=0.04)
    k.box((1.1, 0.08, 0.55), (0, -1.02, 1.0), paint=GOLD, bevel=0.02)
    Z = 2.4; M, MD = MARBLE, MARBLE_D
    # (Legs in greaves, a little apart, feet on the plinth.)
    for sx in (-1, 1):
        k.box((0.42, 0.62, 0.28), (sx * 0.32, -0.08, Z), paint=MD, bevel=0.04)
        k.tube([(sx * 0.32, 0, Z + 0.2), (sx * 0.3, 0, Z + 1.0), (sx * 0.24, 0, Z + 1.75)], [0.2, 0.22, 0.26], M, n=8)
        k.ball(0.2, (sx * 0.31, -0.12, Z + 1.0), scale=(1, 0.8, 1), paint=MD)
    # (Tassets, the body in plate, a belt.)
    k.box((1.0, 0.6, 0.55), (0, 0, Z + 1.55), paint=MD, taper=1.15, bevel=0.04)
    k.box((0.96, 0.6, 1.1), (0, 0, Z + 2.05), paint=M, taper=1.25, bevel=0.06)
    k.box((1.02, 0.66, 0.14), (0, 0, Z + 2.02), paint=MD)
    # (Pauldrons, arms bent down to the hilt held before him.)
    for sx in (-1, 1):
        k.ball(0.34, (sx * 0.66, 0, Z + 3.05), scale=(1.1, 1, 0.8), paint=MD, sub=2)
        k.tube([(sx * 0.66, 0, Z + 2.95), (sx * 0.62, -0.25, Z + 2.45), (sx * 0.14, -0.55, Z + 2.3)], [0.17, 0.16, 0.15], M, n=8)
        k.ball(0.15, (sx * 0.1, -0.56, Z + 2.3), paint=MD)
    # (The helmed head, a plume crest.)
    k.tube([(0, 0, Z + 3.1), (0, 0, Z + 3.3)], [0.16, 0.16], M, n=8)
    k.ball(0.3, (0, -0.02, Z + 3.55), scale=(0.9, 1.0, 1.1), paint=M, sub=2)
    k.box((0.42, 0.06, 0.06), (0, -0.3, Z + 3.52), paint=MD)
    k.tube([(0, -0.15, Z + 3.85), (0, 0.15, Z + 3.95), (0, 0.42, Z + 3.7)], [0.07, 0.1, 0.05], MD, n=6, flat=(0.4, 1))
    # (The cape, falling behind.)
    k.tube([(0, 0.3, Z + 3.0), (0, 0.42, Z + 2.0), (0, 0.48, Z + 0.4)], [0.62, 0.66, 0.74], M, n=10, flat=(1, 0.18))
    # (The greatsword planted point down: blade, crossguard, grip, pommel.)
    k.box((0.2, 0.06, 2.0), (0, -0.62, Z + 0.15), paint=MD, taper=0.9)
    k.box((0.9, 0.14, 0.12), (0, -0.6, Z + 2.15), paint=MD)
    k.tube([(0, -0.58, Z + 2.25), (0, -0.58, Z + 2.55)], 0.06, M, n=6)
    k.ball(0.09, (0, -0.58, Z + 2.62), paint=MD)
    k.export(OUT)


PIECES = {'gate': city_gate, 'statue': hero_statue}
if __name__ == '__main__':
    which = ARGS[1:]
    for name, fn in PIECES.items():
        if not which or name in which: fn()
