# Builds the Redmask Firebrand (mobs/human_caster source GLB), the outlaw brotherhood's renegade fire mage, on top of
# the Redmask Cutthroat: it opens the human.blend that scripts/blender/human.py writes (so any change to the cutthroat,
# his face and his mask carries over), sets the sword and the pauldrons aside, and dresses him as the wiki's renegade
# mages, evokers and pillagers (reference brief: mobs/human/reference-brief.md on the models branch): a long crimson
# robe to the ground with a black panel down its front and a gold hem, black sleeves and a black sash, a black
# mantle with a gold edge round his shoulders, the same red mask, and a tall dark staff whose brass claws hold a
# glowing ember. He keeps back and throws fire.
#
#   python scripts/blender/human_caster.py <dir holding human.blend> <out dir>
#
# Writes <out>/human_caster.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/human.blend', 'human_caster', hide=['Human_Sword', 'Human_Pauldron_L', 'Human_Pauldron_R'],
                    rig_name='Human_Rig', base_mat='human')
rig = K.rig
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# ---- His atlas: the cutthroat's, the jerkin dyed crimson, black and gold; new swatches for the robe and the staff ----
CRIM_D, CRIM, CRIM_L = rgb(84, 10, 16), rgb(170, 24, 30), rgb(226, 70, 60)
BLK_D, BLK = rgb(14, 12, 14), rgb(58, 52, 58)
GOLD_D, GOLD = rgb(130, 90, 26), rgb(240, 200, 96)
blot = lambda a=0.06: K.blotch(K.SH, K.SW, amt=a)
recolour(1, 0, CRIM_D, CRIM_L, 0.06)        # the jerkin: the robe's body and upper sleeves
recolour(0, 4, GOLD_D, GOLD)                # its hems and cuffs: gold
recolour(0, 3, GOLD_D, GOLD)                # buttons and buckle
recolour(0, 5, BLK_D, BLK, 0.04)            # a black sash
recolour(2, 2, BLK_D, BLK, 0.04)            # the pouch
paint((3, 1), lambda u, v: mix(BLK_D, BLK, ss(0.0, 0.9, v)) * blot(0.05))  # (the forearms: black sleeves)
S_ROBE, S_MANTLE, S_WOOD, S_EMBER = (3, 6), (3, 7), (1, 4), (1, 5)
# The skirt: u runs round it from the front (0 and 1) to the back (0.5), v up it. A black panel down the front, a
# gold band at the hem.
def robe(u, v):
    col = mix(CRIM_D, CRIM, ss(0.0, 0.85, v)) * blot(0.06)
    front = 1 - ss(0.07, 0.1, np.minimum(u, 1 - u))
    col = mix(col, mix(BLK_D, BLK, ss(0.0, 0.9, v)), front)
    col = mix(col, GOLD[None, None] * np.ones_like(col), (np.abs(np.minimum(u, 1 - u) - 0.085) < 0.012) * 1.0)
    return mix(col, mix(GOLD_D, GOLD, ss(0.0, 0.1, v)), 1 - ss(0.1, 0.13, v))
paint(S_ROBE, robe)
paint(S_MANTLE, lambda u, v: mix(mix(BLK_D, BLK, ss(0.2, 1.0, v)), GOLD[None, None] * np.ones((1, 1, 3)), 1 - ss(0.1, 0.16, v)) * blot(0.04))
paint(S_WOOD, lambda u, v: mix(rgb(40, 24, 16), rgb(104, 66, 40), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_EMBER, lambda u, v: mix(rgb(255, 120, 20), rgb(255, 230, 140), ss(0.2, 1.0, v)))
K.finish_atlas('human_caster_texture', f'{OUT}/human_caster_texture.png')
ember = K.glow('firebrand_glow', (1.0, 0.45, 0.1), 4.0)

# ---- The robe's skirt: from the sash to the ground, flaring; its lower rings follow the legs, so it swings ----
skirt = Part('Human_Robe')
NS_, ZS = 16, [0.84, 0.62, 0.42, 0.22, 0.03]
RX = [0.24, 0.33, 0.38, 0.42, 0.45]  # (its top tucked in under the jerkin, then out over the jerkin's hem)
verts, faces, fuv, ws = [], [], [], []
for i, z in enumerate(ZS):
    t = i / (len(ZS) - 1)
    for k in range(NS_ + 1):
        a = 2 * math.pi * k / NS_
        rx = RX[i]; ry = rx - 0.02
        x = math.sin(a) * rx; verts.append((x, -math.cos(a) * ry, z))
        wl = min(1, max(0, 0.5 + x / 0.3)); leg = 0.55 * t
        ws.append({'hips': 1 - leg, 'upperleg.l': leg * wl, 'upperleg.r': leg * (1 - wl)})
vv = lambda j: 1 - j / (len(ZS) - 1)
for i in range(len(ZS) - 1):
    for k in range(NS_):
        a, b2 = i * (NS_ + 1) + k, (i + 1) * (NS_ + 1) + k
        faces.append((a, a + 1, b2 + 1, b2))
        fuv.append([swatch_uv(S_ROBE, k / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i + 1)), swatch_uv(S_ROBE, k / NS_, vv(i + 1))])
n0 = len(verts)  # (an inner wall, facing in: thickness, and no see-through back faces)
for i, z in enumerate(ZS):
    for k in range(NS_ + 1):
        x, y, zz = verts[i * (NS_ + 1) + k]; verts.append((x * 0.94, y * 0.94, zz)); ws.append(ws[i * (NS_ + 1) + k])
for i in range(len(ZS) - 1):
    for k in range(NS_):
        a, b2 = n0 + i * (NS_ + 1) + k, n0 + (i + 1) * (NS_ + 1) + k
        faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.3, 0.5)] * 4)
for k in range(NS_):  # the hem joining the walls
    a, b2 = (len(ZS) - 1) * (NS_ + 1) + k, n0 + (len(ZS) - 1) * (NS_ + 1) + k
    faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.3, 0.03)] * 4)
skirt.add(verts, faces, fuv, {}); skirt.weights = ws
ob = skirt.build(smooth=True)

# ---- The mantle: a black shoulder cape with a gold edge, round his neck and over both shoulders ----
man = Part('Human_Mantle')
CB = {'chest': 1.0}
ball(man, S_MANTLE, (0, 0.02, 1.19), (0.4, 0.3, 0.12), CB, rings=5, sides=12, v0=0.0, v1=1.0)
for s, side in ((1, 'l'), (-1, 'r')):
    ball(man, S_MANTLE, (s * 0.3, 0.0, 1.17), (0.16, 0.2, 0.09), {'chest': 0.4, f'upperarm.{side}': 0.6}, rings=4, sides=8)
man.build(smooth=True)

# ---- The staff, in his right hand's weapon slot (+Y along it, as the Mage's own staff): a tall dark stave,
# a brass collar, four brass claws holding the ember ----
st = Part('Human_Staff')
WB = {'hand.r': 1.0}
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
tube(st, S_WOOD, [hl(0, -0.75, 0), hl(0.01, -0.3, 0), hl(-0.01, 0.3, 0), hl(0.01, 0.85, 0), hl(0, 1.08, 0)], [0.032, 0.036, 0.034, 0.036, 0.045], WB, sides=6)
tube(st, (3, 4), [hl(0, 1.02, 0), hl(0, 1.1, 0)], [0.06, 0.06], WB, sides=6)
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.4; o = V(math.cos(a), 0, math.sin(a))
    tube(st, (3, 4), [hl(*(V(0, 1.08, 0) + o * 0.03)), hl(*(V(0, 1.18, 0) + o * 0.12)), hl(*(V(0, 1.32, 0) + o * 0.1)), hl(*(V(0, 1.4, 0) + o * 0.02))],
         [0.024, 0.02, 0.016, 0.0], WB, sides=5)
st.build()
orb = Part('Human_Ember', ember)
ball(orb, S_EMBER, hl(0, 1.26, 0), (0.1, 0.13, 0.1), WB, rings=5, sides=8)
orb.build(smooth=True)

K.export('Human', OUT, 'human_caster')
