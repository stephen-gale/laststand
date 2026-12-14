# Builds the Skeleton Archer (models/skeleton_archer source GLB): the bare skeleton (skeleton.blend, from
# scripts/blender/skeleton.py) in the weathered blue-grey bone of Duskwood's skeletons (the atlas skeleton.py paints
# as skeleton-blue), his rusty sword set aside (the game puts a crossbow in his hand) and a quiver of arrows slung on
# his back. Reference brief: mobs/skeleton/reference-brief.md on the models branch.
#
#   python scripts/blender/skeleton_archer.py <dir with skeleton.blend and skeleton-blue_texture.png> <out dir>
#
# Writes <out>/skeleton_archer.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, tube, ball, blade_geo
import skelkit as S

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
rig, mat, B = S.open_skeleton(f'{SRC}/skeleton.blend', 'skeleton_archer', hide=['Skeleton_Sword'])
blue = bpy.data.images.load(f'{SRC}/skeleton-blue_texture.png')
K.px[:] = np.array(blue.pixels[:], dtype=np.float32).reshape(K.px.shape)
SW, SH = K.SW, K.SH

S_QUIVER, S_FLETCH = (1, 2), (1, 3)
paint(S_QUIVER, lambda u, v: mix(rgb(34, 22, 14), rgb(98, 64, 38), ss(0.0, 0.8, v)) * (0.85 + 0.15 * (np.abs(v - 0.85) < 0.04)) * K.blotch(SH, SW, amt=0.08))
paint(S_FLETCH, lambda u, v: mix(rgb(70, 20, 18), rgb(170, 52, 40), ss(0.0, 0.9, v)))

q = Part('Skeleton_A_Quiver')
W = {'chest': 1.0}
a0, a1 = V(0.10, 0.16, 1.30), V(-0.10, 0.19, 1.78)
tube(q, S_QUIVER, [tuple(a0), tuple(a0 + (a1 - a0) * 0.5), tuple(a1)], [0.055, 0.065, 0.07], W, sides=8)
for k, (dx, dy) in enumerate(((-0.02, -0.02), (0.02, 0.0), (-0.01, 0.025), (0.025, -0.025))):
    base = a1 + V(dx, dy, -0.02)
    tip = base + (a1 - a0).normalized() * 0.17
    tube(q, S_QUIVER, [tuple(base), tuple(tip)], [0.008, 0.008], W, sides=4)
    blade_geo(q, S_FLETCH, tuple(tip - (a1 - a0).normalized() * 0.08), (a1 - a0).normalized(), V(1, 0, 0) if k % 2 else V(0, 1, 0), 0.1, 0.045, t=0.012, bones=W, bend=V(0, 0, 0))
strap = [tuple(V(0.17, -0.17, 1.66) + (V(-0.17, -0.18, 1.26) - V(0.17, -0.17, 1.66)) * t) for t in np.linspace(0, 1, 4)]
tube(q, S_QUIVER, strap, [0.018] * 4, W, sides=5)
q.build()

K.finish_atlas('skeleton_archer_texture', f'{OUT}/skeleton_archer_texture.png')
K.export('Skeleton', OUT, 'skeleton_archer')
