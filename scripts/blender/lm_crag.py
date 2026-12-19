# The crags round a wild zone's edge (Steve, 2026-12-19: match each zone to its WoW zone; WoW frames every view with
# great rock rising behind the trees, where the old hex-tile mountains stood in toy terraces of cone pines): three
# rugged peaks of plain grey stone, lighter up their faces, drawn in each zone's own rock colour by the view
# (`<zone>N_mountain` in src/ui/world.ts). The hex mountain's footprint (1.9 across, 2.2 high), so the collision round
# the edge (world.ts edgeMountains) holds.
#
#   python scripts/blender/lm_crag.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
STONE = Paint('#8d8780', top='#c4beb4', dark=0.5, blotch=0.32, freq=1.1, up=0.3, edge=0.25, var='#7a776f')

def crag(name, seed, peaks):
    k = Kit(name, seed=seed)
    for (x, y, r, h) in peaks:
        k.rock(r, loc=(x, y, 0), scale=(1, 1, 1.25 * h / (2 * r)), paint=STONE, rough=0.38, sink=0.12, sub=3)
    k.export(OUT)

# A tall peak with shoulders; a broad ridge; two peaks with a saddle.
crag('lm_crag_a', 3, [(0, 0, 0.78, 2.4), (0.5, 0.3, 0.5, 1.3), (-0.45, -0.25, 0.48, 1.1), (0.1, -0.55, 0.42, 0.8)])
crag('lm_crag_b', 5, [(-0.45, 0, 0.62, 1.7), (0.4, 0.1, 0.6, 1.9), (0, -0.4, 0.55, 1.2), (0.05, 0.45, 0.5, 1.0)])
crag('lm_crag_c', 9, [(-0.4, -0.1, 0.6, 2.2), (0.45, 0.15, 0.58, 2.0), (0, 0.1, 0.45, 1.2), (0.1, -0.5, 0.4, 0.7)])
