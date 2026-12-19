# The roadside fence (Steve, 2026-12-19: each zone like its WoW zone; Elwynn's and Westfall's roads run between rough
# post-and-rail fences, Duskwood's too): split posts with two rails, a little crooked, 4 m along X, 1.2 m high, laid
# along a road's edge by world.ts (ROADSIDE), recoloured per zone by the view.
#
#   python scripts/blender/lm_fence_rail.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
POST = Paint('#6a4a2e', top='#8a6844', dark=0.5, blotch=0.4, var='#584030')
RAIL = Paint('#7c5a38', top='#9a7650', dark=0.55, blotch=0.35, var='#664a2e')

k = Kit('lm_fence_rail', seed=11)
for i, x in enumerate((-1.95, 0.0, 1.95)):
    k.box((0.16, 0.16, 1.25), loc=(x, 0.02 * math.sin(i * 2.1), 0.55), rot=(3 * math.sin(i * 1.7), 4 * math.sin(i * 2.9), 10 * i), paint=POST, taper=0.85)
for j, h in enumerate((0.5, 0.95)):
    for s in (-1, 1):
        k.box((2.05, 0.09, 0.12), loc=(s * 0.98, 0.07, h + 0.04 * math.sin(s * 1.3 + j)), rot=(0, 2.5 * math.sin(s + j * 2.0), 1.5 * s), paint=RAIL)
k.export(OUT)
