# The Wizard's Sanctum: the city's mage tower, where the Mage learns her talents (Steve, 2026-12-15). An original design
# in the spirit of a WoW mage quarter: a pale stone drum hall with buttresses round a tall octagonal tower, slate roofs
# in the city's colour (blue, green, red or yellow, sampled from the Medieval Hexagon buildings' roofs, as Steve asked),
# gold trim, lit windows, and a spire crowned by a glowing crystal with three smaller ones floating round it. Its door
# faces Blender's -Y (the game's +Z, the way the town turns a building to its street). One GLB per colour,
# t_sanctum_<colour>.glb; ship with `node scripts/landmarks.mjs <out dir>`.
#
#   python3.11 scripts/blender/sanctum.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0] if ARGS else 'public/models/props'

STONE = Paint('#b8ae9c', top='#e2d9c6', dark=0.5, blotch=0.3, var='#a8a4a0', freq=0.9)
STONE_D = Paint('#7e766a', top='#a09888', dark=0.5, blotch=0.3)
# The roofs, by the city's colour: (base, top) from the pack's roofs (its 50th and 80th percentile).
ROOFS = {'blue': ('#2368aa', '#2790cc'), 'green': ('#007951', '#008f57'), 'red': ('#c6202b', '#da3539'), 'yellow': ('#f89f48', '#fab555')}
GOLD = Paint('#c8a040', top='#f0d27a', dark=0.7, blotch=0.15, smooth=True)
DOOR = Paint('#2a1a3a', dark=0.8, blotch=0.1)
WINDOW = Paint('#ffe0a0', dark=1.0, glow=('#ffc870', 1.6))
CRYSTAL = Paint('#e8f4ff', dark=1.0, glow=('#cfe8ff', 2.4))


def ring_of(n, r, fn, phase=0.0):
    for i in range(n):
        a = phase + i / n * math.tau
        fn(a, math.cos(a) * r, math.sin(a) * r)


def sanctum(colour):
    base, top = ROOFS[colour]
    SLATE = Paint(base, top=top, dark=0.6, blotch=0.25, freq=1.1)
    k = Kit(f't_sanctum_{colour}', seed=77)
    # The plinth, two steps of it, and stairs up to the door.
    k.cyl(4.4, 4.3, 0.35, (0, 0, 0), n=16, paint=STONE_D)
    k.cyl(4.0, 3.95, 0.3, (0, 0, 0.35), n=16, paint=STONE)
    for s in range(3): k.box((2.2, 0.5, 0.22 * (s + 1)), (0, -4.6 + s * 0.45, 0), paint=STONE_D)
    # The drum hall, its buttresses and its violet roof.
    k.cyl(3.4, 3.3, 3.6, (0, 0, 0.65), n=16, paint=STONE)
    k.cyl(3.48, 3.48, 0.25, (0, 0, 4.0), n=16, paint=GOLD)
    ring_of(8, 3.45, lambda a, x, y: k.box((0.55, 0.7, 3.4), (x, y, 0.65), rot=(0, 0, math.degrees(a) + 90), paint=STONE_D, taper=0.75), phase=math.pi / 8)
    k.cyl(3.9, 2.4, 1.6, (0, 0, 4.25), n=16, paint=SLATE)
    # Its windows (lit), but not over the door.
    def window(a, x, y):
        if abs(math.sin(a) + 1) < 0.2: return
        k.box((0.6, 0.12, 1.4), (x, y, 1.9), rot=(0, 0, math.degrees(a) + 90), paint=WINDOW)
    ring_of(8, 3.36, window)
    # The door: an arch of gold round a dark door, a lamp either side.
    k.box((1.5, 0.3, 2.3), (0, -3.32, 0.65), paint=DOOR)
    k.box((1.9, 0.34, 0.22), (0, -3.36, 2.95), paint=GOLD)
    for s in (-1, 1):
        k.box((0.22, 0.34, 2.3), (s * 0.86, -3.36, 0.65), paint=GOLD)
        k.ball(0.18, (s * 1.35, -3.55, 2.5), paint=WINDOW)
    # The tower: eight sided, pale, with gold bands and lit slits.
    k.cyl(2.3, 2.05, 8.2, (0, 0, 4.0), n=8, paint=STONE)
    for z in (6.6, 9.6): k.cyl(2.28, 2.24, 0.2, (0, 0, z), n=8, paint=GOLD)
    ring_of(4, 2.2, lambda a, x, y: k.box((0.35, 0.12, 1.2), (x, y, 7.4), rot=(0, 0, math.degrees(a) + 90), paint=WINDOW), phase=math.pi / 8)
    ring_of(4, 2.12, lambda a, x, y: k.box((0.35, 0.12, 1.2), (x, y, 10.2), rot=(0, 0, math.degrees(a) + 90), paint=WINDOW), phase=math.pi / 8 + math.pi / 4)
    # The balcony and the chamber at the top, windows all round it.
    k.cyl(2.9, 2.9, 0.35, (0, 0, 12.2), n=16, paint=STONE_D)
    ring_of(16, 2.75, lambda a, x, y: k.box((0.14, 0.14, 0.6), (x, y, 12.55), paint=STONE))
    k.cyl(2.85, 2.85, 0.14, (0, 0, 13.15), n=16, paint=GOLD, cap=False)
    k.cyl(2.2, 2.2, 2.4, (0, 0, 12.55), n=8, paint=STONE)
    ring_of(8, 2.12, lambda a, x, y: k.box((0.5, 0.14, 1.4), (x, y, 13.0), rot=(0, 0, math.degrees(a) + 90), paint=WINDOW), phase=math.pi / 8)
    # The spire, flared at the eaves, gold at the tip.
    k.cyl(3.1, 2.0, 0.8, (0, 0, 14.95), n=8, paint=SLATE)
    k.cyl(2.0, 0.08, 5.6, (0, 0, 15.75), n=8, paint=SLATE)
    k.cyl(0.18, 0.05, 1.0, (0, 0, 21.2), n=6, paint=GOLD)
    # The crystal over it, and three small ones floating round.
    k.cyl(0.55, 0.0, 1.1, (0, 0, 22.8), n=6, paint=CRYSTAL)
    k.cyl(0.55, 0.0, 1.0, (0, 0, 22.8), rot=(180, 0, 0), n=6, paint=CRYSTAL)
    def shard(a, x, y):
        z = 19.0 + 0.8 * math.sin(a * 3)
        k.cyl(0.22, 0.0, 0.5, (x, y, z), n=5, paint=CRYSTAL)
        k.cyl(0.22, 0.0, 0.45, (x, y, z), rot=(180, 0, 0), n=5, paint=CRYSTAL)
    ring_of(3, 2.6, shard, phase=0.4)
    # Two small turrets on the drum, either side of the door's side.
    for s in (-1, 1):
        x, y = s * 2.6, 1.6
        k.cyl(0.75, 0.7, 4.6, (x, y, 0.65), n=8, paint=STONE)
        k.cyl(0.95, 0.0, 2.0, (x, y, 5.25), n=8, paint=SLATE)
        k.ball(0.14, (x, y, 7.35), paint=GOLD)
    k.export(OUT)


for c in ROOFS: sanctum(c)
