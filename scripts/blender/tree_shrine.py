# The Tree Shrine, where the Druid learns her talents in the city (Steve, 2026-12-16: in place of the Moonwell Grove's
# pool): a great old oak on spreading roots, a ring of pale stones round its foot, and under its boughs, facing the
# street, a small stone altar with a leaf carved on a standing slab, lit soft green.
#
#   python scripts/blender/tree_shrine.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
BARK = Paint('#4a3624', top='#6e5236', dark=0.55, blotch=0.35, var='#3e3428', freq=1.6)
MOSS = Paint('#4a6a2e', top='#6a8a3a', dark=0.6, blotch=0.4, smooth=True)
LEAF = Paint('#3e6a26', top='#7aa83a', dark=0.55, blotch=0.4, var='#557a2a', freq=1.1, smooth=True)
LEAF_D = Paint('#2e5220', top='#5a8a30', dark=0.55, blotch=0.4, var='#40662a', freq=1.1, smooth=True)
STONE = Paint('#8a8a80', top='#c4c2b4', dark=0.45, blotch=0.3, var='#7a8270', freq=0.8)
STONE_D = Paint('#6a6a62', top='#9a988c', dark=0.45, blotch=0.3, freq=0.8)
RUNE = Paint('#9af07a', dark=1.0, glow=('#7ae060', 1.6))
GRASS = Paint('#5a8030', top='#7aa040', dark=0.55, blotch=0.35, smooth=True)
FLOWER_W = Paint('#f0ecd8', dark=0.8)
FLOWER_Y = Paint('#f0c840', dark=0.8)

at = lambda a, d, z: (math.cos(a) * d, math.sin(a) * d, z)

k = Kit('lm_tree_shrine', seed=1601)
# The oak: a thick, leaning trunk splitting into boughs, buttress roots spread over the ground.
k.tube([(0, 0.6, -0.3), (0.1, 0.6, 2.0), (-0.1, 0.7, 3.8), (0, 0.7, 5.0)], [1.15, 0.95, 0.85, 0.7], BARK, n=12)
for i in range(7):
    a = i / 7 * math.tau + 0.1
    if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.6: continue  # (none across the altar)
    c = (math.cos(a) * 0.5, 0.6 + math.sin(a) * 0.5)
    k.tube([(c[0], c[1], 1.6), (c[0] + math.cos(a) * 1.2, c[1] + math.sin(a) * 1.2, 0.5), (c[0] + math.cos(a) * 2.1, c[1] + math.sin(a) * 2.1, -0.1)], [0.5, 0.32, 0.12], BARK, n=6)
for i in range(6):
    a = k.r.random() * math.tau; z = 0.6 + k.r.random() * 3.5
    k.tube([(math.cos(a) * 0.95, 0.6 + math.sin(a) * 0.95, z), (math.cos(a) * 0.9, 0.6 + math.sin(a) * 0.9, z + 1.2)], 0.12, MOSS, n=4)
boughs = ((0.3, 4.6, 3.6), (1.9, 5.0, 3.2), (3.3, 4.7, 3.8), (4.6, 5.3, 3.0), (5.6, 4.4, 2.8))
for a, z, L in boughs:
    o = (math.cos(a), math.sin(a))
    k.tube([(o[0] * 0.4, 0.6 + o[1] * 0.4, z - 0.6), (o[0] * L * 0.5, 0.6 + o[1] * L * 0.5, z + 0.7), (o[0] * L, 0.6 + o[1] * L, z + 1.3)], [0.42, 0.26, 0.1], BARK, n=6)
    k.ball(L * 0.62, (o[0] * L * 0.85, 0.6 + o[1] * L * 0.85, z + 2.0), scale=(1.2, 1.2, 0.62), paint=LEAF, sub=2, jitter=0.35)
k.ball(3.4, (0, 0.6, 7.6), scale=(1.15, 1.15, 0.62), paint=LEAF_D, sub=2, jitter=0.4)
k.ball(2.4, (0.4, 0.9, 9.0), scale=(1.1, 1.1, 0.6), paint=LEAF, sub=2, jitter=0.3)
# The ground under it: a mossy grass mound, a ring of pale standing stones round the roots.
k.ball(3.3, (0, 0.3, 0.0), scale=(1.0, 1.0, 0.08), paint=GRASS, sub=2)
for i in range(9):
    a = i / 9 * math.tau + 0.2
    if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.5: continue  # (the way in, at the front)
    h = 0.5 + k.r.random() * 0.45
    k.box((0.38, 0.32, h), (math.cos(a) * 3.1, 0.3 + math.sin(a) * 3.1, -0.05), rot=(k.r.uniform(-6, 6), k.r.uniform(-6, 6), math.degrees(a)), paint=STONE, taper=0.75, jitter=0.03)
# The shrine at the trunk's foot, facing out (toward -Y, the game's front): a step, an altar block, a slab behind it with a leaf in green light.
k.box((2.0, 1.2, 0.18), (0, -1.1, 0), paint=STONE_D, bevel=0.04)
k.box((1.3, 0.7, 0.75), (0, -1.0, 0.18), paint=STONE, bevel=0.05)
k.box((1.5, 0.85, 0.12), (0, -1.0, 0.93), paint=STONE_D, bevel=0.03)
k.box((1.0, 0.3, 1.9), (0, -0.45, 0.18), paint=STONE, taper=0.8, bevel=0.05)
k.tube([(0, -0.62, 0.7), (0, -0.62, 1.95)], [0.03, 0.03], RUNE, n=4)  # (the leaf's stem and midrib)
for s in (-1, 1):
    k.tube([(0, -0.62, 0.95), (s * 0.28, -0.62, 1.3), (s * 0.2, -0.62, 1.75), (0, -0.62, 1.98)], [0.035, 0.035, 0.035, 0.03], RUNE, n=4)
    for z in (1.15, 1.45, 1.7): k.tube([(0, -0.62, z), (s * 0.2, -0.62, z + 0.12)], 0.025, RUNE, n=4)
# Offerings on the altar: a small bowl, an acorn or two; flowers in the grass.
k.cyl(0.18, 0.24, 0.12, (-0.35, -1.05, 1.05), n=10, paint=STONE_D)
k.ball(0.12, (-0.35, -1.05, 1.17), scale=(1, 1, 0.5), paint=RUNE)
for x in (0.25, 0.42): k.ball(0.07, (x, -1.1, 1.1), scale=(1, 1, 1.2), paint=BARK)
for i in range(22):
    a = k.r.random() * math.tau; d = 1.6 + k.r.random() * 1.4
    k.ball(0.07, (math.cos(a) * d, 0.3 + math.sin(a) * d, 0.12), paint=FLOWER_W if i % 3 else FLOWER_Y)
k.export(OUT)
