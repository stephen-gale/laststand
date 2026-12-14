# Builds the Leper Gnome Sparkwright (models/sparkwright source GLB), the leper gnomes' engineer and caster, on the
# Scrapper's build: opens gnome.blend (scripts/blender/gnome.py), so a rebuild of the Scrapper carries over. What
# changes (reference brief: mobs/gnome/reference-brief.md on the models branch, after Classic's Gnomeregan machinesmiths):
#   - his beard back on (set aside on the Scrapper), wild hair, brows, moustache and beard a fiery orange-red;
#   - red lenses in his goggles;
#   - a dark grey work shirt with sleeves, black gloves, and a long rust-red leather apron over it;
#   - in his hand, in place of the spanner, a spark rod: a steel rod wound with a copper coil, three copper prongs
#     round a crackling blue-white ball (the glow), from which he throws his sparks.
#
#   python scripts/blender/gnome_caster.py <dir with gnome.blend> <out dir>
# Writes <out>/sparkwright.glb, <out>/sparkwright.blend and <out>/sparkwright_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f'{SRC}/gnome.blend')
rig = bpy.data.objects['Gnome_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
removed = bpy.data.collections['removed-original-parts']

# The spanner set aside; the beard back on.
sp = bpy.data.objects['Gnome_Spanner']
for c in sp.users_collection: c.objects.unlink(sp)
removed.objects.link(sp); sp.hide_render = sp.hide_viewport = True
beard = bpy.data.objects['Gnome_Beard']
removed.objects.unlink(beard); bpy.context.scene.collection.objects.link(beard)
beard.hide_render = beard.hide_viewport = False
# (bushier, and out over the Scrapper's chin and jaw, which he keeps under it)
NECK = rig.matrix_world @ rig.data.bones['head'].head_local
piv = NECK + V(0, -0.05, 0.22)
for v in beard.data.vertices:
    d = beard.matrix_world @ v.co - piv
    v.co = beard.matrix_world.inverted() @ (piv + V(d.x * 1.2, d.y * 1.2 - 0.02, d.z * 1.1 - 0.05))
beard.data.update()

# A copy of the Scrapper's atlas to repaint, on a material of his own.
base = bpy.data.materials['gnome']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
mat = base.copy(); mat.name = 'sparkwright'
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, sl in enumerate(o.data.materials):
            if sl == base: o.data.materials[i] = mat
px = K.setup(rig, tex, mat)

HAIR_D, HAIR, HAIR_L = rgb(120, 34, 16), rgb(208, 84, 36), rgb(246, 150, 80)
SHIRT_D, SHIRT = rgb(44, 48, 58), rgb(104, 110, 126)
APRON_D, APRON, APRON_L = rgb(86, 26, 18), rgb(160, 58, 36), rgb(206, 104, 70)
GLOVE_D, GLOVE = rgb(22, 20, 22), rgb(70, 66, 70)
LENS_D, LENS = rgb(150, 10, 10), rgb(255, 80, 60)
COPPER_D, COPPER, COPPER_L = rgb(110, 50, 20), rgb(196, 106, 52), rgb(250, 182, 120)
S_HAIR, S_LENS, S_APRON, S_COPPER, S_STEEL = (0, 1), (3, 1), (3, 2), (3, 3), (2, 2)
paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0.0, 0.7, v)) + (HAIR_L - HAIR)[None, None] * ss(0.75, 1.0, v) * 0.6)
paint((1, 0), lambda u, v: mix(SHIRT_D, SHIRT, ss(0.0, 0.7, v)) * K.blotch(K.SH, K.SW, amt=0.06))   # a work shirt
paint((1, 1), lambda u, v: mix(SHIRT_D, SHIRT, ss(0.0, 0.8, v)) * K.blotch(K.SH, K.SW, amt=0.06))   # its sleeves
paint((2, 7), lambda u, v: mix(GLOVE_D, GLOVE, ss(0.0, 0.8, v)))                                     # gloves
recolour(1, 7, rgb(40, 32, 28), rgb(96, 80, 66), 0.05)                                               # trousers
recolour(2, 3, rgb(20, 18, 18), rgb(70, 62, 58), 0.05)                                               # boots
paint(S_LENS, lambda u, v: mix(LENS_D, LENS, ss(0.0, 0.8, v)) + 0.5 * ss(0.15, 0.0, np.hypot(u - 0.35, v - 0.7)))
paint(S_APRON, lambda u, v: mix(APRON * 0.82, APRON, ss(0.0, 1.0, v)) * K.blotch(K.SH, K.SW, amt=0.1) * (1 - 0.3 * ss(0.85, 1, np.abs(u - 0.5) * 2)))
paint(S_COPPER, lambda u, v: mix(COPPER_D, COPPER, ss(0.0, 0.7, v)) + (COPPER_L - COPPER)[None, None] * ss(0.8, 0.95, v) * (1 - ss(0.95, 1, v)))
img = K.save('sparkwright_texture', f'{OUT}/sparkwright_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# The lenses: on the atlas (red glass), not glowing; their faces moved from the brass swatch to the lens swatch.
lenses = bpy.data.objects['Gnome_Lenses']
lenses.data.materials[0] = mat
uv = lenses.data.uv_layers.active.data
for l in uv: l.uv.x += (S_LENS[1] - 1) / 8; l.uv.y -= (S_LENS[0] - 2) / 4

# The apron: a long, thick leather apron from his chest to his knees, hung on the chest, spine and hips.
apron = Part('Gnome_Apron')
ROWS = [(1.12, -0.235, 0.15, {'chest': 1.0}), (0.97, -0.25, 0.19, {'chest': 0.5, 'spine': 0.5}), (0.8, -0.3, 0.23, {'spine': 1.0}),
        (0.62, -0.33, 0.25, {'spine': 0.4, 'hips': 0.6}), (0.4, -0.345, 0.26, {'hips': 1.0})]
T = 0.03
for (z0, y0, w0, b0), (z1, y1, w1, b1) in zip(ROWS, ROWS[1:]):
    slab(apron, S_APRON, [(-w1, y1, z1), (w1, y1, z1), (w1, y1 + T, z1), (-w1, y1 + T, z1),
                          (-w0, y0, z0), (w0, y0, z0), (w0, y0 + T, z0), (-w0, y0 + T, z0)], [b1, b1, b1, b1, b0, b0, b0, b0])
apron.build()
for s in (1, -1):  # its straps, over the shoulders
    st = Part('Gnome_ApronStrap_L' if s > 0 else 'Gnome_ApronStrap_R')
    tube(st, (0, 6), [(s * 0.13, -0.24, 1.12), (s * 0.17, -0.12, 1.24), (s * 0.17, 0.08, 1.22), (s * 0.12, 0.2, 1.0)], [0.03] * 4, {'chest': 1.0}, sides=5, squash=(1, 0.5))
    st.build()

# The spark rod, in his right hand's weapon slot (+Y along it).
GLOW = K.glow('sparkwright_glow', (0.55, 0.8, 1.0), 2.0)
hs = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
def hl(x, y, z): return tuple(hs @ V(x, y, z))
WB = {'hand.r': 1.0}
rod = Part('Gnome_SparkRod')
tube(rod, S_STEEL, [hl(0, -0.16, 0), hl(0, 0.3, 0), hl(0, 0.64, 0)], [0.032, 0.03, 0.028], WB, sides=6)
tube(rod, (2, 7), [hl(0, -0.16, 0), hl(0, 0.0, 0), hl(0, 0.12, 0)], [0.042, 0.042, 0.042], WB, sides=6)
for k in range(5):  # the coil
    y = 0.34 + 0.06 * k
    tube(rod, S_COPPER, [hl(0, y - 0.018, 0), hl(0, y, 0), hl(0, y + 0.018, 0)], [0.05, 0.062, 0.05], WB, sides=8)
M = hs.to_3x3()
for a in (0, 120, 240):  # three copper prongs cupping the ball
    d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
    blade_geo(rod, S_COPPER, hl(d.x * 0.03, 0.62, d.z * 0.03), M @ (V(0, 1, 0) + d * 0.9), M @ V(d.z, 0, -d.x), 0.2, 0.05, t=0.03, bones=WB, bend=M @ (-d * 0.12))
rod.build()
orb = Part('Gnome_SparkOrb', GLOW)
ball(orb, S_COPPER, hl(0, 0.76, 0), 0.085, WB, rings=5, sides=10)
orb.build(smooth=True)

K.export('Gnome', OUT, 'sparkwright')
