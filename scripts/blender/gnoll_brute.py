# Builds the Gnoll Mauler (mobs/gnoll_brute source GLB), the gnolls' brute, on top of the Gnoll: it opens the
# gnoll.blend that scripts/blender/gnoll.py writes (so any change to the gnoll carries over), sets the cleaver aside,
# and arms him as the wiki's gnoll brutes and bashers are (reference brief: mobs/gnoll/reference-brief.md on the
# models branch): great dented iron pauldrons with spikes, a spiked iron collar round his neck, an iron plate on his
# belly, and a huge two-handed maul of a stone-and-iron block on a bound haft. Darker, browner fur and blood-red rags,
# so he stands out from the pack. The game draws him bigger.
#
#   python scripts/blender/gnoll_brute.py <dir holding gnoll.blend> <out dir>
#
# Writes <out>/gnoll_brute.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/gnoll.blend', 'gnoll_brute', hide=['Gnoll_Cleaver'])
rig = K.rig
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# ---- His atlas: the gnoll's, the fur a darker brown, the rags blood red, new swatches for his iron ----
blot = lambda a=0.07: K.blotch(K.SH, K.SW, amt=a)
SPOT = rgb(40, 22, 12)
def fur(d, m, l, sp):
    return lambda u, v: mix(mix(mix(d, m, ss(0.0, 0.55, v)), l, ss(0.75, 1.0, v) * 0.6), SPOT[None, None] * np.ones((K.SH, K.SW, 3)), sp * 0.85) * blot(0.06)
D, M, L = rgb(70, 40, 20), rgb(140, 90, 46), rgb(190, 140, 86)
paint((0, 1), fur(D, M, L, K.spots(18, (0.07, 0.12), seed=5))); paint((1, 1), fur(D, M, L, K.spots(26, (0.05, 0.09), seed=9)))
paint((0, 7), fur(D * 0.8, M * 0.9, L * 0.9, K.spots(18, (0.07, 0.12), seed=5)))
REDD, RED = rgb(70, 14, 12), rgb(160, 40, 30)
recolour(1, 7, REDD, RED, 0.08); recolour(1, 2, REDD * 1.2, RED * 1.2, 0.08)
paint((2, 6), lambda u, v: mix(REDD, RED, ss(0.0, 0.8, v)) * blot(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2)))
S_PLATE, S_SPIKE, S_STONE, S_GRIP = (3, 1), (3, 2), (3, 3), (0, 6)
IRON_D, IRON, IRON_L, RUST = rgb(46, 46, 54), rgb(118, 120, 130), rgb(226, 228, 234), rgb(130, 66, 30)
# Plate: dark iron, a bright bevel round its rim, rust creeping up from below, a few dents.
paint(S_PLATE, lambda u, v: mix(IRON_D, IRON, ss(0.0, 0.7, v)) * blot(0.08) + (IRON_L - IRON)[None, None] * ss(0.86, 0.95, v) * 0.8
      + 0.35 * (RUST - IRON)[None, None] * ss(0.45, 0.0, v) - 0.12 * (np.hypot((u - 0.3) * 1, (v - 0.5) * 2) < 0.08))
paint(S_SPIKE, lambda u, v: mix(IRON_D, IRON_L, ss(0.1, 0.95, v)))
paint(S_STONE, lambda u, v: mix(rgb(70, 66, 60), rgb(160, 152, 138), ss(0.0, 0.8, v)) * blot(0.1))
K.finish_atlas('gnoll_brute_texture', f'{OUT}/gnoll_brute_texture.png')

HB, CB = {'head': 1.0}, {'chest': 1.0}

# Pauldrons: big iron domes over each shoulder, a rim below and three spikes along the top.
pa = Part('Gnoll_Pauldron_L')
PB = {'upperarm.l': 1.0}
c = V(0.3, 0.01, 1.18)
ball(pa, S_PLATE, tuple(c), (0.2, 0.2, 0.16), PB, rings=5, sides=10, v0=0.2, v1=1.0)
tube(pa, S_PLATE, [tuple(c + V(0.02, 0, -0.07)), tuple(c + V(0.03, 0, -0.1))], [0.22, 0.2], PB, sides=10)
for k, dy in enumerate((-0.1, 0.0, 0.1)):
    p = c + V(0.03, dy, 0.13 - 0.03 * abs(dy) * 10)
    tube(pa, S_SPIKE, [tuple(p), tuple(p + V(0.04, 0, 0.09)), tuple(p + V(0.07, 0, 0.17))], [0.04, 0.025, 0.0], PB, sides=6)
pa.build(carry=True); pa.build(mirror=True, carry=True)

# The collar: a thick iron band round the base of his neck, spikes all round.
co = Part('Gnoll_Collar')
NC = V(0, 0.03, 1.2)
ring = [tuple(NC + V(math.cos(a) * 0.19, math.sin(a) * 0.17, 0)) for a in np.linspace(0, 2 * math.pi, 15)]
tube(co, S_PLATE, ring, [0.05] * 15, CB, sides=6, cap_end=False)
for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
    d = V(math.cos(a), math.sin(a), 0.15)
    p = NC + V(math.cos(a) * 0.22, math.sin(a) * 0.2, 0)
    tube(co, S_SPIKE, [tuple(p), tuple(p + d * 0.06), tuple(p + d * 0.12)], [0.03, 0.02, 0.0], CB, sides=5)
co.build(carry=True)

# A belly plate: a dented iron slab strapped over his gut.
bp = Part('Gnoll_Bellyplate')
slab(bp, S_PLATE, [V(-0.17, -0.2, 0.72), V(0.17, -0.2, 0.72), V(0.17, -0.16, 0.72), V(-0.17, -0.16, 0.72),
                   V(-0.19, -0.22, 0.98), V(0.19, -0.22, 0.98), V(0.19, -0.17, 0.98), V(-0.19, -0.17, 0.98)], {'spine': 1.0})
bp.build(carry=True)

# The maul, in his right hand's weapon slot (+Y along it, as the Barbarian's two-handed axe): a long haft bound in
# leather, a great block of stone in an iron cage at its head, spiked at the corners.
mu = Part('Gnoll_Maul')
WB = {'hand.r': 1.0}
def hl(x, y, z): return handslot_mw @ V(x, y, z)
tube(mu, (2, 5), [tuple(hl(0, -0.3, 0)), tuple(hl(0, 0.3, 0)), tuple(hl(0, 0.85, 0))], [0.04, 0.04, 0.038], WB, sides=6)
tube(mu, S_GRIP, [tuple(hl(0, -0.12, 0)), tuple(hl(0, 0.0, 0)), tuple(hl(0, 0.14, 0))], [0.05, 0.05, 0.05], WB, sides=6)
hx, hy, hz = 0.14, 0.16, 0.22
C = lambda x, y, z: hl(x, 0.92 + y, z)
slab(mu, S_STONE, [C(-hx, -hy, -hz), C(hx, -hy, -hz), C(hx, -hy, hz), C(-hx, -hy, hz), C(-hx, hy, -hz), C(hx, hy, -hz), C(hx, hy, hz), C(-hx, hy, hz)], WB)
for sz in (-1, 1):  # iron bands round each end of the block, and a spike out of each end
    z = sz * (hz - 0.04)
    slab(mu, S_PLATE, [C(-hx - 0.02, -hy - 0.02, z - 0.035), C(hx + 0.02, -hy - 0.02, z - 0.035), C(hx + 0.02, -hy - 0.02, z + 0.035), C(-hx - 0.02, -hy - 0.02, z + 0.035),
                       C(-hx - 0.02, hy + 0.02, z - 0.035), C(hx + 0.02, hy + 0.02, z - 0.035), C(hx + 0.02, hy + 0.02, z + 0.035), C(-hx - 0.02, hy + 0.02, z + 0.035)], WB)
    tube(mu, S_SPIKE, [tuple(C(0, 0, sz * hz)), tuple(C(0, 0, sz * (hz + 0.07))), tuple(C(0, 0, sz * (hz + 0.14)))], [0.05, 0.03, 0.0], WB, sides=6)
tube(mu, S_SPIKE, [tuple(C(0, hy, 0)), tuple(C(0, hy + 0.08, 0)), tuple(C(0, hy + 0.15, 0))], [0.05, 0.03, 0.0], WB, sides=6)
mu.build()

K.export('Gnoll', OUT, 'gnoll_brute')
