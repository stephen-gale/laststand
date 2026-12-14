# Builds the Goblin Bruiser (mobs/goblin_bruiser source GLB), the goblins' heavy, on top of the Goblin Prospector: it
# opens the goblin.blend that scripts/blender/goblin.py writes (so any change to the goblin carries over), sets the
# pickaxe aside, and arms him as the wiki's goblin bruisers are (reference brief: mobs/goblin/reference-brief.md on the
# models branch): great dark-iron pauldrons studded with spikes, a riveted breastplate over a blood-red vest, an iron
# collar, a heavy spiked mace in his right hand and a round iron buckler with a boss spike on his left. The game draws
# him bigger than the diggers, as the crew's hired muscle.
#
#   python scripts/blender/goblin_bruiser.py <dir holding goblin.blend> <out dir>
#
# Writes <out>/goblin_bruiser.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/goblin.blend', 'goblin_bruiser', hide=['Goblin_Pick'], rig_name='Goblin_Rig', base_mat='goblin')
rig = K.rig
handslot_r = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
handslot_l = rig.matrix_world @ rig.data.bones['handslot.l'].matrix_local

# ---- His atlas: the goblin's, the vest blood red and black, the trousers near black, new swatches for his iron ----
blot = lambda a=0.07: K.blotch(K.SH, K.SW, amt=a)
VD, VM, VL, ST = rgb(70, 10, 10), rgb(160, 30, 26), rgb(220, 90, 70), rgb(30, 20, 18)
def vest(u, v):
    col = mix(VD, VM, ss(0.0, 0.55, v)); col = mix(col, VL, ss(0.8, 1.0, v) * 0.4)
    band = ss(0.42, 0.5, np.abs(((v * 3.0) % 1) - 0.5) * 2)
    return mix(col, ST[None, None] * np.ones_like(col), band * 0.85) * blot(0.05)
paint((1, 0), vest); paint((2, 6), vest)
recolour(1, 7, rgb(30, 26, 26), rgb(84, 72, 66), 0.06)
S_PLATE, S_SPIKE, S_RIVET = (3, 0), (3, 1), (3, 2)
IRON_D, IRON, IRON_L = rgb(40, 42, 50), rgb(104, 108, 120), rgb(220, 224, 232)
# Plate: dark iron, a bright bevel round its rim (v near the top of the swatch), soft dents, a little grime below.
paint(S_PLATE, lambda u, v: mix(IRON_D, IRON, ss(0.0, 0.7, v)) * blot(0.08) + (IRON_L - IRON)[None, None] * ss(0.84, 0.95, v) * 0.8
      - 0.1 * (np.hypot((u - 0.3), (v - 0.5) * 2) < 0.08))
paint(S_SPIKE, lambda u, v: mix(IRON_D, IRON_L, ss(0.1, 0.95, v)))
paint(S_RIVET, lambda u, v: mix(rgb(120, 82, 24), rgb(250, 214, 120), ss(0.0, 0.8, v)))
K.finish_atlas('goblin_bruiser_texture', f'{OUT}/goblin_bruiser_texture.png')

HB, CB, SB = {'head': 1.0}, {'chest': 1.0}, {'spine': 1.0}

# Pauldrons: big iron domes over each shoulder, a flared rim below and three spikes along the top.
pa = Part('Goblin_Pauldron_L')
PB = {'upperarm.l': 1.0}
c = V(0.27, 0.0, 1.14)
ball(pa, S_PLATE, tuple(c), (0.17, 0.17, 0.13), PB, rings=5, sides=10, v0=0.2, v1=1.0)
tube(pa, S_PLATE, [tuple(c + V(0.02, 0, -0.05)), tuple(c + V(0.03, 0, -0.09))], [0.19, 0.18], PB, sides=10)
for dy in (-0.08, 0.0, 0.08):
    p = c + V(0.03, dy, 0.1 - abs(dy) * 0.3)
    tube(pa, S_SPIKE, [tuple(p), tuple(p + V(0.04, 0, 0.08)), tuple(p + V(0.06, 0, 0.16))], [0.035, 0.022, 0.0], PB, sides=6)
pa.build(carry=True); pa.build(mirror=True, carry=True)

# The collar: a thick iron band round the base of his neck.
co = Part('Goblin_Collar')
NC = V(0, 0.02, 1.18)
ring = [tuple(NC + V(math.cos(a) * 0.15, math.sin(a) * 0.13, 0)) for a in np.linspace(0, 2 * math.pi, 15)]
tube(co, S_PLATE, ring, [0.045] * 15, CB, sides=6, cap_end=False)
co.build(carry=True)

# A breastplate: a curved iron shell over his chest and belly, riveted in brass round its rim.
bp = Part('Goblin_Breastplate')
rows = []
for j, (z, w, d) in enumerate([(0.72, 0.19, 0.2), (0.85, 0.21, 0.225), (0.98, 0.22, 0.235), (1.1, 0.2, 0.2)]):
    rows.append([V(math.sin(a) * w, -math.cos(a) * d - 0.01, z) for a in np.linspace(-1.35, 1.35, 7)])
vs, fs, uvs = [], [], []
for r in rows: vs += r
inner = [p + V(0, 0.035, 0) * 1 for p in vs]
n = len(vs); vs += inner
for j in range(len(rows) - 1):
    for i in range(6):
        a, b = j * 7 + i, (j + 1) * 7 + i
        fs.append((a, a + 1, b + 1, b)); fs.append((n + a, n + b, n + b + 1, n + a + 1))
        uvs.append([K.swatch_uv(S_PLATE, i / 6, j / 3), K.swatch_uv(S_PLATE, (i + 1) / 6, j / 3), K.swatch_uv(S_PLATE, (i + 1) / 6, (j + 1) / 3), K.swatch_uv(S_PLATE, i / 6, (j + 1) / 3)])
        uvs.append([K.swatch_uv(S_PLATE, 0.5, 0.1)] * 4)
edge = [i for i in range(7)] + [j * 7 + 6 for j in range(1, 4)] + [3 * 7 + i for i in range(5, -1, -1)] + [j * 7 for j in range(2, 0, -1)]
for k in range(len(edge)):
    a, b = edge[k], edge[(k + 1) % len(edge)]
    fs.append((a, b, b + n, a + n)); uvs.append([K.swatch_uv(S_PLATE, 0.5, 0.95)] * 4)
bp.add(vs, fs, uvs, [{'spine': 0.6, 'chest': 0.4}] * len(vs))
for j, r in enumerate(rows):
    for i in (0, 6):
        ball(bp, S_RIVET, tuple(r[i] + V(0, -0.015, 0)), 0.022, SB, rings=3, sides=6)
ball(bp, S_RIVET, (0, -0.25, 0.93), 0.03, SB, rings=3, sides=6)
bp.build(carry=True)

# The mace, in his right hand's weapon slot (+Y along it): a stout iron-banded haft, a heavy flanged iron head studded
# with spikes, a spike on top.
mc = Part('Goblin_Mace')
WB = {'hand.r': 1.0}
def hr(x, y, z): return tuple(handslot_r @ V(x, y, z))
tube(mc, (2, 5), [hr(0, -0.16, 0), hr(0, 0.2, 0), hr(0, 0.5, 0)], [0.034, 0.034, 0.036], WB, sides=6)
tube(mc, (0, 6), [hr(0, -0.1, 0), hr(0, 0.0, 0), hr(0, 0.1, 0)], [0.042, 0.042, 0.042], WB, sides=6)
MH = V(*hr(0, 0.62, 0))
ball(mc, S_PLATE, tuple(MH), 0.13, WB, rings=6, sides=10)
R = handslot_r.to_3x3()
for k in range(8):
    a = 2 * math.pi * k / 8
    d = R @ V(math.cos(a), 0.15 * (k % 2), math.sin(a))
    tube(mc, S_SPIKE, [tuple(MH + d * 0.1), tuple(MH + d * 0.16), tuple(MH + d * 0.23)], [0.04, 0.025, 0.0], WB, sides=5)
d = R @ V(0, 1, 0)
tube(mc, S_SPIKE, [tuple(MH + d * 0.1), tuple(MH + d * 0.18), tuple(MH + d * 0.26)], [0.04, 0.025, 0.0], WB, sides=5)
mc.build()

# The buckler, strapped on his left forearm: a domed iron disc on the back of the arm (designed in the upright T-pose,
# where the back of the forearm faces up, and carried with the hand to where the hunch puts it), a brass rim and a
# boss spike.
cen = V(0.74, 0.0, 1.107 + 0.075); nrm = V(0, 0, 1)
bk = Part('Goblin_Buckler')
LB = {'hand.l': 1.0}
a = V(1, 0, 0); b = V(0, 1, 0)
RAD = 0.22
C0 = cen + nrm * 0.02
verts, faces, uvs = [C0 + nrm * 0.1], [], []
S = 12
for ring_i, (rr, h) in enumerate([(0.55, 0.075), (1.0, 0.0)]):
    for k in range(S):
        t = 2 * math.pi * k / S
        verts.append(C0 + (a * math.cos(t) + b * math.sin(t)) * RAD * rr + nrm * h)
back = len(verts)
for k in range(S):
    t = 2 * math.pi * k / S
    verts.append(C0 + (a * math.cos(t) + b * math.sin(t)) * RAD - nrm * 0.03)
verts.append(C0 - nrm * 0.03); bc = len(verts) - 1
rv = lambda i, k: 1 + i * S + k % S
for k in range(S):
    faces.append((0, rv(0, k), rv(0, k + 1))); uvs.append([K.swatch_uv(S_PLATE, 0.5, 0.9), K.swatch_uv(S_PLATE, k / S, 0.7), K.swatch_uv(S_PLATE, (k + 1) / S, 0.7)])
    faces.append((rv(0, k), rv(1, k), rv(1, k + 1), rv(0, k + 1))); uvs.append([K.swatch_uv(S_PLATE, k / S, 0.7), K.swatch_uv(S_PLATE, k / S, 0.3), K.swatch_uv(S_PLATE, (k + 1) / S, 0.3), K.swatch_uv(S_PLATE, (k + 1) / S, 0.7)])
    faces.append((rv(1, k), back + k, back + (k + 1) % S, rv(1, k + 1))); uvs.append([K.swatch_uv(S_RIVET, 0.5, 0.8)] * 4)
    faces.append((bc, back + (k + 1) % S, back + k)); uvs.append([K.swatch_uv(S_PLATE, 0.5, 0.2)] * 3)
bk.add(verts, faces, uvs, LB)
tube(bk, S_SPIKE, [tuple(C0 + nrm * 0.09), tuple(C0 + nrm * 0.16), tuple(C0 + nrm * 0.24)], [0.05, 0.03, 0.0], LB, sides=6)
for k in range(0, S, 2):
    t = 2 * math.pi * (k + 0.5) / S
    ball(bk, S_RIVET, tuple(C0 + (a * math.cos(t) + b * math.sin(t)) * RAD * 0.8 + nrm * 0.04), 0.022, LB, rings=3, sides=6)
bk.build(carry=True)

K.export('Goblin', OUT, 'goblin_bruiser')
