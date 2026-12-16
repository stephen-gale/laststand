# Builds the Gravelback Geomancer (mobs/troggcaster source GLB), the troggs' earth-caster, on top of the Trogg: it opens
# the trogg.blend that scripts/blender/trogg.py writes (so any change to the trogg carries over), sets the club aside,
# and gives him what the wiki's trogg geomancers, shamans, seers and oracles share (reference brief:
# mobs/trogg/reference-brief.md on the models branch): the same hunched body, in the slate-blue hide and white stone
# of the wiki's Stonesplinter Geomancer, a ragged hide mantle over his shoulders, a necklace of rough stones and
# bones, and the earth answering him: a glowing amber rock in his fist and two more hanging in the air over his
# shoulders. He keeps back and hurls rocks.
#
#   python scripts/blender/trogg_caster.py <dir holding trogg.blend and trogg-variant-a_texture.png> <out dir>
#
# Writes <out>/troggcaster.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, blade_geo, tube, ball

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/trogg.blend', 'troggcaster', hide=['Trogg_Club'], rig_name='Trogg_Rig', base_mat='trogg')
rig = K.rig
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# ---- His atlas: the trogg's slate-blue clan (trogg.py's variant a), new swatches for the mantle, stones and bone ----
va = bpy.data.images.load(f'{SRC}/trogg-variant-a_texture.png')
K.px[:] = np.array(va.pixels[:], dtype=np.float32).reshape(K.px.shape)
S_MANTLE, S_BONE, S_PEBBLE, S_ROCK = (3, 1), (3, 2), (3, 3), (3, 4)
blot = lambda a=0.07: K.blotch(K.SH, K.SW, amt=a)
MANTLE_D, MANTLE, MANTLE_L = rgb(60, 36, 22), rgb(132, 88, 52), rgb(196, 156, 104)
paint(S_MANTLE, lambda u, v: mix(MANTLE_D, MANTLE, ss(0.0, 0.8, v)) * blot(0.09) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2))
      + (MANTLE_L - MANTLE)[None, None] * 0.7 * (np.abs(v - 0.15) < 0.03))  # (a pale stitched band near the hem)
paint(S_BONE, lambda u, v: mix(rgb(150, 136, 104), rgb(240, 230, 204), ss(0.0, 0.8, v)) * blot(0.05))
paint(S_PEBBLE, lambda u, v: mix(rgb(70, 60, 56), rgb(150, 136, 120), ss(0.0, 0.9, v)) * blot(0.12))
paint(S_ROCK, lambda u, v: mix(rgb(120, 60, 20), rgb(255, 200, 110), ss(0.0, 0.9, v)) * blot(0.1))
K.finish_atlas('troggcaster_texture', f'{OUT}/troggcaster_texture.png')
glow = K.glow('troggcaster_glow', (1.0, 0.5, 0.12), 0.7)

CB = {'chest': 1.0}
# The mantle: a thick roll of hide round his neck and shoulders, and ragged flaps hanging from it over his back and
# upper arms (designed upright, carried into the hunch).
mt = Part('Trogg_Mantle')
ball(mt, S_MANTLE, (0, 0.04, 1.14), (0.32, 0.24, 0.12), CB, rings=5, sides=12)
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12; rad = V(math.sin(a), -math.cos(a), 0)
    if math.cos(a) > 0.6 and abs(math.sin(a)) < 0.45: continue  # (none down his chest, where the necklace hangs)
    bone = {'upperarm.l': 1.0} if math.sin(a) > 0.75 else {'upperarm.r': 1.0} if math.sin(a) < -0.75 else CB
    blade_geo(mt, S_MANTLE, tuple(V(rad.x * 0.3, 0.04 + rad.y * 0.22, 1.12)), rad * 0.45 + V(0, 0, -1), rad.cross(V(0, 0, 1)), 0.26 + 0.05 * (i % 2), 0.2, t=0.04,
              bones=bone, bend=rad * 0.05, profile=(0.9, 1.0, 1.0, 0.85, 0.3))
mt.build(smooth=True, carry=True)

# The necklace: rough stones and fangs on a cord, hanging over his chest.
nk = Part('Trogg_Necklace')
for k, a in enumerate(np.linspace(-1.0, 1.0, 7)):
    p = V(math.sin(a) * 0.2, -0.17 - 0.04 * math.cos(a), 1.06 - 0.12 * math.cos(a))
    if k % 2: tube(nk, S_BONE, [tuple(p), tuple(p + V(0, -0.01, -0.06)), tuple(p + V(0, 0, -0.1))], [0.022, 0.016, 0.0], CB, sides=5)
    else: ball(nk, S_PEBBLE, tuple(p + V(0, -0.01, -0.03)), (0.04, 0.03, 0.045), CB, rings=3, sides=6)
nk.build(carry=True)

# The earth answering him: a glowing amber rock in his right fist, two more hanging over his shoulders.
rk = Part('Trogg_Rocks', glow)
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
ball(rk, S_ROCK, hl(0, 0.06, 0.0), (0.14, 0.12, 0.12), {'hand.r': 1.0}, rings=4, sides=7)
rk.build()
fl = Part('Trogg_Floaters', glow)
for s in (1, -1):
    ball(fl, S_ROCK, (s * 0.44, 0.1, 1.5), (0.12, 0.1, 0.095), CB, rings=4, sides=7)
    ball(fl, S_ROCK, (s * 0.32, 0.2, 1.7), (0.07, 0.06, 0.06), CB, rings=3, sides=6)
fl.build(carry=True)

K.export('Trogg', OUT, 'troggcaster')
