# Builds the Nightwood Druid (the night elves' caster, as the druids of Classic WoW; models/nightelfdruid source GLB) in
# Blender, headless, from KayKit's hooded Rogue: her rig, hooded head, body, arms, legs and cloak, and every one of the
# Adventurers' animations, kept; her crossbows, knives and throwable set aside. (Steve, 2026-12-14: the casters look
# like WoW druids: long green hair and a brown hooded robe. The ears and part builders are shared with the Sentinel
# through scripts/blender/nelfkit.py.) The shared slim body and head, then: violet skin, glowing silver eyes, long ears
# out through the hood, long green hair falling from the hood over the chest, a brown hooded robe with a long skirt
# of panels to the ankles and a leaf-green sash, and a gnarled wooden staff crowned with leaves round a glowing green
# seed (a glow material, nightelfdruid_glow).
#
#   python scripts/blender/nightelf_druid.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/nightelfdruid.glb, <out>/nightelfdruid.blend and <out>/nightelfdruid_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head
from body import slim_body
from nelfkit import V, rgb, ss, load, set_aside, Atlas, Part, blade, tube, shell, ear, glow_material, export

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue_Hooded.glb'
P = 'Druid'

rig = load(SRC, f'{P}_Rig')
set_aside(['1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere'])
for a, b in [('Rogue_Head_Hooded', 'Head'), ('Rogue_Body', 'Body'), ('Rogue_ArmLeft', 'ArmLeft'), ('Rogue_ArmRight', 'ArmRight'),
             ('Rogue_LegLeft', 'LegLeft'), ('Rogue_LegRight', 'LegRight'), ('Rogue_Cape', 'Cloak')]:
    bpy.data.objects[a].name = f'{P}_{b}'

# ---- The texture: the Rogue's atlas, repainted ----
A = Atlas('rogue_texture', seed=5)
SKIN_D, SKIN_L = rgb(86, 64, 148), rgb(188, 166, 234)       # violet skin
HAIR_D, HAIR_L = rgb(18, 84, 36), rgb(120, 220, 96)         # long green hair
BROWN_D, BROWN, BROWN_L = rgb(46, 28, 16), rgb(104, 66, 36), rgb(160, 112, 66)
LEAF_D, LEAF_L = rgb(30, 74, 24), rgb(116, 170, 60)
A.recolour((0, 0), SKIN_D, SKIN_L)
A.recolour((0, 1), HAIR_D, HAIR_L)
A.recolour((0, 2), rgb(14, 20, 14), rgb(50, 60, 50))
A.metal((0, 3), rgb(96, 62, 20), rgb(220, 176, 96))          # buckles: bronze
A.recolour((0, 5), LEAF_D, LEAF_L)                           # straps: a leaf-green sash
A.recolour((0, 6), LEAF_D, LEAF_L)
A.recolour((1, 0), BROWN_D, BROWN_L)                         # tunic: the robe
A.recolour((1, 1), BROWN_D * 0.8, BROWN * 1.05)              # hood and cloak: darker brown
A.recolour((1, 7), BROWN_D * 0.7, BROWN * 0.8)               # trousers (under the robe)
A.recolour((2, 3), rgb(30, 20, 14), rgb(92, 62, 40))         # boots: dark leather
A.recolour((2, 5), SKIN_D, SKIN_L)                           # gloves: bare violet hands
S_ROBE, S_HAIRS, S_WOOD, S_LEAF, S_EAR = (2, 0), (2, 1), (2, 2), (2, 4), (2, 6)
v, u = A.grid()
d = np.abs(u - 0.5) * 2
# the robe's panels: brown, darker at the edges and the hem, a leaf-green band near the hem
col = BROWN_D[None, None] * (1 - ss(0, 0.8, v)[..., None]) + BROWN_L[None, None] * ss(0, 0.8, v)[..., None]
band = ss(0.08, 0.12, v) * (1 - ss(0.18, 0.22, v))
col = col * (1 - band[..., None]) + (LEAF_L * 0.9)[None, None] * band[..., None]
col = col * (1 - 0.35 * ss(0.7, 1, d))[..., None]
A.put(S_ROBE, col * A.blotch(amt=0.05)[..., None])
# hair strands: green, darker at the roots and the edges, a sheen down the middle
col = HAIR_D[None, None] * (1 - ss(0, 0.7, v)[..., None]) + HAIR_L[None, None] * ss(0, 0.7, v)[..., None]
col = col * (1 - 0.3 * ss(0.5, 1, d))[..., None] + 0.12 * (1 - ss(0, 0.15, np.abs(u - 0.4)))[..., None]
A.put(S_HAIRS, col)
# gnarled wood, banded
col = rgb(48, 30, 18)[None, None] * (1 - ss(0, 1, u)[..., None]) + rgb(124, 86, 50)[None, None] * ss(0, 1, u)[..., None]
col = col * (0.8 + 0.2 * np.sin(v * 40 + u * 6))[..., None]
A.put(S_WOOD, col)
col = LEAF_D[None, None] * (1 - ss(0, 0.8, v)[..., None]) + LEAF_L[None, None] * ss(0, 0.8, v)[..., None]
A.put(S_LEAF, col * (1 - 0.3 * ss(0.6, 1, d))[..., None])
col = SKIN_D[None, None] * (1 - ss(0, 0.6, v)[..., None]) + SKIN_L[None, None] * ss(0, 0.6, v)[..., None]
A.put(S_EAR, col * (1 - 0.35 * (1 - ss(0.1, 0.5, d)))[..., None])
mat = bpy.data.materials['rogue_texture']; mat.name = 'nightelfdruid'
A.save('nightelfdruid_texture', f'{OUT}/nightelfdruid_texture.png', mat)

# Glowing silver eyes (the head's eye swatch moved to a glow material of their own), and a green glow for the seed.
eyes = glow_material('nightelfdruid_eye_glow', (0.82, 0.9, 1.0), 2.0)
glow = glow_material('nightelfdruid_glow', (0.55, 1.0, 0.45), 4.0)
head = bpy.data.objects[f'{P}_Head']
head.data.materials.append(eyes)
uvl = head.data.uv_layers.active
for p in head.data.polygons:
    us = [uvl.data[i].uv for i in p.loop_indices]
    if 2 / 8 <= sum(x[0] for x in us) / len(us) < 3 / 8 and sum(x[1] for x in us) / len(us) >= 0.75: p.material_index = 1

# ---- New parts (rest pose: T-pose, Z up, facing -Y) ----
ears = Part(f'{P}_Ear_L', rig, mat)
ear(ears, S_EAR, (0.44, 0.04, 1.66), 1, length=0.85, width=0.27, up=0.6, back=0.45)
ears.build(); ears.build(mirror=True)

# Long hair: two thick locks from inside the hood's opening down over the chest to the waist.
hr = Part(f'{P}_Hair_L', rig, mat)
W = [{'head': 1.0}] * 6 + [{'head': 0.5, 'chest': 0.5}] * 6 + [{'chest': 1.0}] * 6 + [{'chest': 0.6, 'spine': 0.4}] * 6 + [{'spine': 1.0}]
tube(hr, S_HAIRS, [(0.36, -0.2, 1.72), (0.38, -0.3, 1.45), (0.3, -0.38, 1.2), (0.24, -0.4, 1.0), (0.2, -0.38, 0.86)],
     [0.12, 0.13, 0.11, 0.08, 0.0], W, sides=6, flat=0.5, up=V(0, 1, 0))
hr.build(); hr.build(mirror=True)

# The robe's skirt: overlapping panels from the waist to the ankles, each swinging with the leg on its side.
sk = Part(f'{P}_Robe', rig, mat)
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12; rad = V(math.sin(a), -math.cos(a), 0)
    side = rad.x
    bone = {'upperleg.l': 0.7, 'hips': 0.3} if side > 0.35 else {'upperleg.r': 0.7, 'hips': 0.3} if side < -0.35 else {'hips': 1.0}
    blade(sk, S_ROBE, tuple(V(0, 0, 0.72) + V(rad.x * 0.36, rad.y * 0.32, 0)), rad * 0.28 + V(0, 0, -1), rad.cross(V(0, 0, 1)),
          0.66, 0.34, t=0.04, bones=bone, bend=rad * 0.06, profile=(1.0, 1.0, 1.0, 1.0, 0.0), stations=(0, 0.3, 0.6, 0.97))
sk.build()

# The staff (right hand): gnarled wood, the crook twisting into a cage
# of leaves round a glowing green seed.
HS = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
SM = HS  # (along the hand slot, as KayKit's own staves lie: the head forward of the fist in the rest pose, so the clips hold it as the Mage holds hers)
def sp(y, x=0.0, z=0.0): return tuple(SM @ Vector((x, y, z)))
RH = {'hand.r': 1.0}
st = Part(f'{P}_Staff', rig, mat)
tube(st, S_WOOD, [sp(-0.8), sp(-0.3, 0.02), sp(0.2, -0.02), sp(0.7, 0.03), sp(1.0, -0.02), sp(1.15, 0.08), sp(1.28, 0.02), sp(1.32, -0.08)],
     [0.035, 0.038, 0.036, 0.038, 0.042, 0.036, 0.028, 0.0], RH, sides=6)
AX = SM.to_3x3() @ V(0, 1, 0)
for k in range(6):
    a = 2 * math.pi * k / 6; o = SM.to_3x3() @ V(math.cos(a), 0, math.sin(a))
    blade(st, S_LEAF, sp(1.02), AX * 0.6 + o, o.cross(AX), 0.28, 0.13, t=0.03, bones=RH, bend=AX * 0.08)
st.build()
seed = Part(f'{P}_Seed', rig, glow)
shell(seed, (3, 0), sp(1.14), (0.09, 0.09, 0.09), RH, lat=(-90, 90), lon=(0, 360), seg=(5, 8), thick=0.0)
seed.build()

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(P) and not o.hide_render]
slim_body(rig, meshes)
ground_head(rig, meshes)
export(rig, P, OUT, 'nightelfdruid')
