# Builds the Leper Gnome Radguard (models/radguard source GLB), the leper gnomes' armoured melee, on the Scrapper's
# build: opens gnome.blend (scripts/blender/gnome.py), so a rebuild of the Scrapper carries over. After Classic's
# Leprous Defenders and Crazed Leper Gnomes (reference brief: mobs/gnome/reference-brief.md on the models branch):
#   - his whole head (ears, hair, goggles) inside a big round, red diving-bell helmet with a glowing green glass
#     window in front, brass valves on its sides, a tall red fin on top, a little antenna, on a heavy brass collar;
#   - a padded radiation suit, red and orange with yellow flame stripes, red shoulder pads, magenta gloves and
#     brass boots;
#   - a short, broad sword in place of the spanner.
#
#   python scripts/blender/gnome_defender.py <dir with gnome.blend> <out dir>
# Writes <out>/radguard.glb, <out>/radguard.blend and <out>/radguard_texture.png.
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

# The head and all on it go inside the helmet (set aside: nothing shows through); the spanner too.
for n in ['Gnome_Spanner', 'Gnome_Head', 'Gnome_Chin', 'Gnome_Ears_L', 'Gnome_Ears_R', 'Gnome_Hair', 'Gnome_Goggles', 'Gnome_Lenses']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True

# A copy of the Scrapper's atlas to repaint, on a material of his own.
base = bpy.data.materials['gnome']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
mat = base.copy(); mat.name = 'radguard'
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, sl in enumerate(o.data.materials):
            if sl == base: o.data.materials[i] = mat
px = K.setup(rig, tex, mat)
blotch = lambda amt=0.05: K.blotch(K.SH, K.SW, amt=amt)

# The palette (the wiki's Defender sheet): red and orange (main), dark red-brown (supporting), brass, yellow flame
# stripes, magenta gloves and the green glass (accent).
RED_D, RED, RED_L = rgb(110, 20, 14), rgb(196, 48, 28), rgb(240, 110, 70)
ORANGE_D, ORANGE = rgb(160, 60, 12), rgb(240, 132, 34)
FLAME = rgb(255, 214, 70)
BRASS_D, BRASS, BRASS_L = rgb(120, 76, 20), rgb(214, 160, 52), rgb(252, 224, 140)
GLOVE_D, GLOVE = rgb(90, 14, 60), rgb(200, 50, 130)

def suit(u, v, stripes=True):
    col = mix(mix(RED_D, RED, ss(0.0, 0.45, v)), ORANGE, ss(0.45, 0.95, v) * 0.8)
    if stripes:  # licks of yellow flame up the suit
        f = ss(0.6, 0.9, np.sin(u * 2 * math.pi * 3 + v * 5.0) * 0.5 + 0.5) * ss(0.1, 0.6, v) * (1 - ss(0.85, 1.0, v))
        col = mix(col, FLAME[None, None] * np.ones_like(col), f * 0.8)
    return col * blotch(0.05)
S_HELM, S_GLASS, S_BRASS, S_STEEL, S_GRIP = (3, 4), (3, 5), (2, 1), (2, 2), (1, 3)
paint((1, 0), suit)                                                    # the suit's body
paint((1, 1), lambda u, v: suit(u, v, stripes=False))                  # its sleeves
paint((1, 7), suit)                                                    # its legs
recolour(1, 2, BRASS_D, BRASS_L)                                       # the trims: brass bands
recolour(0, 6, RED_D * 0.7, RED * 0.8, 0.04)                           # strap, belt, bracers: dark red
recolour(0, 7, BRASS_D, BRASS, 0.04)                                   # collar
recolour(2, 3, BRASS_D, BRASS_L, 0.04)                                 # boots: brass
paint((2, 7), lambda u, v: mix(GLOVE_D, GLOVE, ss(0.0, 0.8, v)))       # gloves: magenta
recolour(0, 3, BRASS_D, BRASS_L)                                       # studs
paint(S_HELM, lambda u, v: mix(mix(RED_D, RED, ss(0.0, 0.5, v)), RED_L, ss(0.8, 1.0, v) * 0.6) * blotch(0.06))
paint(S_GLASS, lambda u, v: mix(rgb(40, 140, 30), rgb(150, 255, 100), ss(0.0, 1.0, v)))
img = K.save('radguard_texture', f'{OUT}/radguard_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
GLOW = K.glow('radguard_glow', (0.18, 0.85, 0.08), 0.9)

HB = {'head': 1.0}
C = V(0, -0.1, 1.6)  # (the helmet's centre: over the whole head)
helm = Part('Gnome_Helmet')
ball(helm, S_HELM, tuple(C), (0.52, 0.54, 0.5), HB, rings=9, sides=16)
# The window's brass rim, deep, standing out from the front; the valves on the sides, a cap on the crown.
tube(helm, S_BRASS, [tuple(C + V(0, -0.42, 0.02)), tuple(C + V(0, -0.54, 0.02)), tuple(C + V(0, -0.6, 0.02))], [0.27, 0.28, 0.26], HB, sides=16, cap_end=False)
for s in (1, -1):
    tube(helm, S_BRASS, [tuple(C + V(s * 0.44, 0, 0)), tuple(C + V(s * 0.56, 0, 0)), tuple(C + V(s * 0.6, 0, 0))], [0.16, 0.15, 0.1], HB, sides=12)
    tube(helm, S_BRASS, [tuple(C + V(s * 0.58, 0, 0)), tuple(C + V(s * 0.64, 0, 0))], [0.06, 0.05], HB, sides=8)
tube(helm, S_BRASS, [tuple(C + V(0, 0, 0.44)), tuple(C + V(0, 0, 0.52)), tuple(C + V(0, 0, 0.55))], [0.14, 0.12, 0.08], HB, sides=10)
# The fin: tall, thick, red, swept back over the crown.
blade_geo(helm, S_HELM, tuple(C + V(0, -0.12, 0.42)), V(0, 0.35, 1), V(0, 1, 0), 0.42, 0.3, t=0.1, bones=HB, bend=V(0, 0.1, 0), profile=(1.0, 0.95, 0.75, 0.45, 0.0))
# The antenna, with a brass bead at its tip.
tube(helm, S_STEEL, [tuple(C + V(0.25, 0.05, 0.38)), tuple(C + V(0.36, 0.1, 0.62)), tuple(C + V(0.44, 0.13, 0.78))], [0.018, 0.014, 0.012], HB, sides=5)
ball(helm, S_BRASS, tuple(C + V(0.44, 0.13, 0.8)), 0.04, HB, rings=4, sides=8)
helm.build(smooth=True)
glass = Part('Gnome_HelmetGlass', GLOW)
ball(glass, S_GLASS, tuple(C + V(0, -0.56, 0.02)), (0.24, 0.06, 0.24), HB, rings=6, sides=16)
glass.build(smooth=True)

# The collar: a heavy brass ring the helmet sits on, over the shoulders, with a round boss at the front.
collar = Part('Gnome_Collar')
RING = [(math.sin(a) * 0.4, -math.cos(a) * 0.36 - 0.03, 1.17) for a in np.radians(np.arange(0, 361, 30))]
tube(collar, S_BRASS, RING, [0.09] * len(RING), {'chest': 1.0}, sides=8, squash=(1, 0.7))
ball(collar, S_BRASS, (0, -0.42, 1.1), (0.09, 0.05, 0.09), {'chest': 1.0}, rings=4, sides=8)
collar.build(smooth=True)
# Shoulder pads: big, round, red.
for s, side in ((1, 'l'), (-1, 'r')):
    pad = Part(f'Gnome_Pad_{side.upper()}')
    ball(pad, S_HELM, (s * 0.3, 0, 1.13), (0.17, 0.2, 0.16), {f'upperarm.{side}': 0.7, 'chest': 0.3}, rings=6, sides=10)
    pad.build(smooth=True)

# The sword: short and broad, in his right hand's weapon slot (+Y along it).
hs = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
M = hs.to_3x3()
def hl(x, y, z): return tuple(hs @ V(x, y, z))
WB = {'hand.r': 1.0}
sword = Part('Gnome_Sword')
tube(sword, S_GRIP, [hl(0, -0.12, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.035, 0.035, 0.035], WB, sides=6)
ball(sword, S_BRASS, hl(0, -0.15, 0), 0.05, WB, rings=4, sides=8)
slab(sword, S_BRASS, [hl(-0.04, 0.1, -0.15), hl(0.04, 0.1, -0.15), hl(0.04, 0.1, 0.15), hl(-0.04, 0.1, 0.15),
                      hl(-0.04, 0.16, -0.15), hl(0.04, 0.16, -0.15), hl(0.04, 0.16, 0.15), hl(-0.04, 0.16, 0.15)], WB)
blade_geo(sword, S_STEEL, hl(0, 0.16, 0), M @ V(0, 1, 0), M @ V(0, 0, 1), 0.62, 0.16, t=0.045, bones=WB, bend=V(0, 0, 0), profile=(1.0, 1.0, 0.95, 0.8, 0.0))
sword.build()

K.export('Gnome', OUT, 'radguard')
