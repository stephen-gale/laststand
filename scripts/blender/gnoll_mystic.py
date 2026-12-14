# Builds the Gnoll Spirithowler (mobs/gnoll_mystic source GLB), the gnolls' shaman, on top of the Gnoll: it opens the
# gnoll.blend that scripts/blender/gnoll.py writes (so any change to the gnoll carries over), sets the cleaver and the
# short rags aside, and gives him what the wiki's gnoll mystics and shamans share (reference brief:
# mobs/gnoll/reference-brief.md on the models branch): a deep cloth hood over his skull with his mane still bristling
# through it, a bunch of long feathers jutting from each side of it, a shawl round his shoulders with an animal skull on
# each, a long ragged robe to his shins, and a tall, crooked staff topped with a crackling storm-blue orb held in a
# fork of wood and bound with feathers. Robes in faded storm blue. He keeps back and calls lightning.
#
#   python scripts/blender/gnoll_mystic.py <dir holding gnoll.blend> <out dir>
#
# Writes <out>/gnoll_mystic.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, loft

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/gnoll.blend', 'gnoll_mystic', hide=['Gnoll_Cleaver', 'Gnoll_Rags'])
rig = K.rig
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# ---- His atlas: the gnoll's, the rags dyed a faded storm blue, new swatches for the robe, bone, feathers and staff ----
ROBE_D, ROBE, ROBE_L = rgb(22, 40, 70), rgb(58, 98, 150), rgb(130, 170, 210)
recolour(1, 7, ROBE_D, ROBE, 0.08); recolour(1, 2, ROBE_D * 1.2, ROBE_L, 0.08)
S_ROBE, S_BONE, S_FEATHER, S_BARK, S_SOCKET = (3, 1), (3, 2), (3, 3), (3, 4), (1, 4)
blot = lambda a=0.07: K.blotch(K.SH, K.SW, amt=a)
paint(S_ROBE, lambda u, v: mix(ROBE_D, ROBE, ss(0.0, 0.8, v)) * blot(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2))
      + (ROBE_L - ROBE)[None, None] * 0.5 * (np.abs(v - 0.12) < 0.03))  # (a pale band near the hem)
paint(S_BONE, lambda u, v: mix(rgb(150, 136, 104), rgb(238, 228, 200), ss(0.0, 0.8, v)) * blot(0.05))
# Feathers: white with a blue band and a dark tip, a quill down the middle.
paint(S_FEATHER, lambda u, v: mix(mix(rgb(240, 236, 226), rgb(60, 120, 190), ss(0.55, 0.62, v) * (1 - ss(0.75, 0.8, v))), rgb(30, 30, 40), ss(0.85, 0.92, v))
      * (1 - 0.3 * ss(0.6, 1, np.abs(u - 0.5) * 2)) - 0.15 * (np.abs(u - 0.5) < 0.04))
paint(S_BARK, lambda u, v: mix(rgb(52, 34, 20), rgb(128, 90, 54), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.7 + 0.3 * ss(0, 0.6, v)))
K.finish_atlas('gnoll_mystic_texture', f'{OUT}/gnoll_mystic_texture.png')
orb_mat = K.glow('gnoll_mystic_glow', (0.45, 0.8, 1.0), 4.0)

HB, CB = {'head': 1.0}, {'chest': 1.0}
H0 = V(0, -0.05, 1.33)  # (the gnoll's head, in the upright frame: gnoll.py's H0)

# The hood: a cloth shell over the skull, open at the front, hanging a little below the jaw at the sides.
hood = Part('Gnoll_Hood')
HR = [(-0.25, 0.04, 0.1, 0.1, 0.1), (-0.19, 0.04, 0.23, 0.23, 0.2), (-0.07, 0.04, 0.29, 0.27, 0.22), (0.06, 0.04, 0.29, 0.26, 0.22), (0.12, 0.05, 0.28, 0.25, 0.21)]
loft(hood, S_ROBE, HR, H0, HB, ns=14, back=(0, 0.27, 0.04), uv_fn=lambda p: (0.5 + 0.5 * math.atan2(p.x - H0.x, p.z - H0.z) / math.pi, min(1, max(0, (p.z - (H0.z - 0.2)) / 0.5))))
hood.build(smooth=True, carry=True)

# Feathers: a bunch jutting out and back from each side of the hood.
fe = Part('Gnoll_Feathers_L')
for k, (d, L) in enumerate([(V(1, 0.5, 0.25), 0.36), (V(1, 0.7, -0.05), 0.4), (V(0.9, 0.9, -0.35), 0.34)]):
    blade_geo(fe, S_FEATHER, tuple(H0 + V(0.25, 0.04 + 0.03 * k, 0.12 - 0.04 * k)), d, V(0, 0, 1), L, 0.09, t=0.03, bones=HB, bend=V(0, 0.04, -0.06),
              profile=(0.5, 0.9, 1.0, 0.8, 0.0))
fe.build(carry=True); fe.build(mirror=True, carry=True)

# The shawl: a thick roll of cloth round his neck and shoulders; an animal skull on each shoulder.
sh = Part('Gnoll_Shawl')
ball(sh, S_ROBE, (0, 0.05, 1.1), (0.34, 0.27, 0.13), CB, rings=5, sides=12)
sh.build(smooth=True, carry=True)
sk = Part('Gnoll_Skulls_L')
SB = {'upperarm.l': 1.0}
c = V(0.3, 0.02, 1.2)
ball(sk, S_BONE, tuple(c), (0.09, 0.1, 0.085), SB, rings=5, sides=8)
ball(sk, S_BONE, tuple(c + V(0.0, -0.1, -0.03)), (0.05, 0.08, 0.045), SB, rings=4, sides=8)  # (its snout)
for s in (1, -1): ball(sk, S_SOCKET, tuple(c + V(s * 0.04, -0.08, 0.02)), 0.025, SB, rings=3, sides=6)
for s in (1, -1): tube(sk, S_BONE, [tuple(c + V(s * 0.05, 0.02, 0.06)), tuple(c + V(s * 0.1, 0.06, 0.14)), tuple(c + V(s * 0.08, 0.1, 0.2))], [0.022, 0.016, 0.0], SB, sides=5)
sk.build(carry=True); sk.build(mirror=True, carry=True)

# The robe: long ragged flaps of cloth from the belt to his shins, all round but for the hips' sides.
robe = Part('Gnoll_Robe')
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.85: continue
    L = 0.4 + 0.06 * ((i * 5) % 3) / 2
    blade_geo(robe, S_ROBE, tuple(V(rad.x * 0.21, rad.y * 0.18, 0.6)), rad * 0.3 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.2, t=0.035,
              bones={'hips': 1.0}, bend=rad * 0.05, profile=(0.9, 1.0, 1.05, 0.9, 0.3))
robe.build(carry=True)

# The staff, in his right hand's weapon slot (+Y along it): a tall crooked stave, a fork at its head holding the orb,
# bound with feathers.
st = Part('Gnoll_Staff')
WB = {'hand.r': 1.0}
def hl(x, y, z): return tuple(handslot_mw @ V(x, -y, z))  # (its -Y: up out of his fist as his arm hangs)
tube(st, S_BARK, [hl(0, -0.7, 0), hl(0.02, -0.3, 0.01), hl(-0.01, 0.2, -0.01), hl(0.02, 0.6, 0.01), hl(0, 0.95, 0)], [0.03, 0.034, 0.032, 0.034, 0.04], WB, sides=6)
for s in (1, -1):
    tube(st, S_BARK, [hl(0, 0.92, 0), hl(s * 0.07, 1.04, 0), hl(s * 0.06, 1.18, 0), hl(s * 0.02, 1.26, 0)], [0.03, 0.026, 0.02, 0.0], WB, sides=5)
    blade_geo(st, S_FEATHER, hl(s * 0.03, 0.9, 0), handslot_mw.to_3x3() @ V(s * 0.6, 1, 0), handslot_mw.to_3x3() @ V(0, 0, 1), 0.26, 0.07, t=0.025, bones=WB, bend=V(0, 0, -0.02))
tube(st, (0, 6), [hl(0, 0.84, 0), hl(0, 0.9, 0)], [0.045, 0.045], WB, sides=6)
st.build()
orb = Part('Gnoll_Orb', orb_mat)
ball(orb, S_BONE, hl(0, 1.12, 0), 0.085, WB, rings=6, sides=10)
orb.build(smooth=True)

K.export('Gnoll', OUT, 'gnoll_mystic')
