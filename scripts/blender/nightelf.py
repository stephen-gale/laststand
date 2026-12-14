# Builds the Nightwood Sentinel (the night elves' warrior; models/nightelf source GLB) in Blender, headless, from
# KayKit's Rogue: her rig, head, body, arms and legs, and every one of the Adventurers' animations, kept; her cape,
# crossbows, knives and throwable set aside. The shared slim body and head (scripts/blender/body.py, head.py), then:
# violet skin, teal hair, glowing silver eyes, long swept ears; a silver breastplate and great swept pauldrons with
# upturned fins, violet striped leggings, silver gauntlets and greaves, a plated belt; and a crescent glaive in her
# right hand. One atlas (the Rogue's, repainted) plus a small glow material for the eyes (nightelf_glow).
# (Reference brief: mobs/nightelf/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/nightelf.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/nightelf.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/nightelf.blend and
# <out>/nightelf_texture.png. scripts/blender/render.py renders it for checking.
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
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'
P = 'Sentinel'

rig = load(SRC, f'{P}_Rig')
set_aside(['Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere'])
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight', 'LegLeft', 'LegRight']:
    bpy.data.objects[f'Rogue_{a}'].name = f'{P}_{a}'
# Taller and leaner than a human (night elves stand 7 to 8 feet): the game sets her height (HEIGHT in models.ts).

# ---- The texture: the Rogue's atlas, repainted ----
A = Atlas('rogue_texture')
SKIN_D, SKIN_L = rgb(92, 66, 150), rgb(196, 168, 236)       # lavender-violet skin
HAIR_D, HAIR_L = rgb(14, 66, 104), rgb(84, 206, 206)        # teal hair
VIOLET_D, VIOLET, VIOLET_L = rgb(34, 18, 62), rgb(88, 46, 140), rgb(160, 110, 214)
SILVER_D, SILVER_L = rgb(58, 60, 98), rgb(200, 206, 230)
GOLD_D, GOLD_L = rgb(120, 76, 22), rgb(246, 206, 110)
A.recolour((0, 0), SKIN_D, SKIN_L)                           # face and skin
A.recolour((0, 1), HAIR_D, HAIR_L)                           # hair
A.recolour((0, 2), rgb(20, 14, 40), rgb(60, 40, 90))         # brows, lashes (the eyes get the glow material)
A.metal((0, 3), SILVER_D, SILVER_L)                          # buckles and studs: silver
A.recolour((0, 5), rgb(26, 16, 40), rgb(84, 60, 110))        # straps: dark violet leather
A.recolour((0, 6), rgb(26, 16, 40), rgb(84, 60, 110))
A.recolour((1, 0), VIOLET_D, VIOLET)                          # tunic: a deep violet bodysuit
A.recolour((1, 1), VIOLET_D * 1.2, VIOLET_L * 0.9)            # sleeves
A.metal((2, 3), VIOLET_D, VIOLET_L, bands=4)                 # boots: violet-lacquered greaves
A.metal((2, 5), VIOLET_D, VIOLET_L, bands=3)                 # gloves: violet-lacquered gauntlets (silver kept for the chest and shoulders)
# leggings: violet with the Sentinels' bold lilac stripes running down them
v, u = A.grid()
stripe = ss(0.35, 0.42, np.abs(((u * 2.0) % 1) - 0.5) * 2)
col = VIOLET_D[None, None] * (1 - ss(0, 1, v)[..., None]) + VIOLET[None, None] * ss(0, 1, v)[..., None]
col = col * (1 - stripe[..., None]) + (VIOLET_L * (0.75 + 0.25 * v[..., None]))[...] * stripe[..., None]
A.put((1, 7), col * A.blotch(amt=0.04)[..., None])  # (the trousers, and the pouches on the belt)
# New swatches for the new parts.
S_PLATE, S_TRIM, S_EAR, S_BLADE, S_GRIP, S_GOLD = (2, 0), (2, 1), (2, 2), (2, 4), (2, 6), (2, 7)
A.metal(S_PLATE, SILVER_D, SILVER_L)
# plate with a violet inlay down its middle (pauldron fins, belt plates)
v, u = A.grid()
d = np.abs(u - 0.5) * 2
col = SILVER_D[None, None] * (1 - ss(0, 0.9, v)[..., None]) + SILVER_L[None, None] * ss(0, 0.9, v)[..., None]
inlay = 1 - ss(0.3, 0.38, d)
col = col * (1 - inlay[..., None]) + (VIOLET * 1.2)[None, None] * inlay[..., None]
col = col * (1 - 0.3 * ss(0.75, 1, d))[..., None]
A.put(S_TRIM, col)
# the ear: skin, darker down the cupped middle, a light rim
col = SKIN_D[None, None] * (1 - ss(0, 0.6, v)[..., None]) + SKIN_L[None, None] * ss(0, 0.6, v)[..., None]
col = col * (1 - 0.35 * (1 - ss(0.1, 0.5, d)))[..., None] + 0.08 * ss(0.8, 0.95, d)[..., None]
A.put(S_EAR, col * A.blotch(amt=0.03)[..., None])
# the glaive's blade: bright steel, a pale moonlit edge
col = SILVER_D[None, None] * (1 - ss(0.0, 0.7, u)[..., None]) + rgb(236, 244, 255)[None, None] * ss(0.0, 0.7, u)[..., None]
col = col + 0.25 * (1 - ss(0.0, 0.08, np.abs(u - 0.85)))[..., None]
A.put(S_BLADE, col)
A.recolour(S_GRIP, rgb(30, 16, 46), rgb(110, 70, 150))       # (swatch shading reused) wrapped grip
A.metal(S_GOLD, GOLD_D, GOLD_L)
mat = bpy.data.materials['rogue_texture']; mat.name = 'nightelf'
A.save('nightelf_texture', f'{OUT}/nightelf_texture.png', mat)

# Glowing silver eyes: the head's eye faces (the dark swatch, row 0 col 2, below the brow) moved to a glow material.
glow = glow_material('nightelf_glow', (0.82, 0.9, 1.0), 2.0)
head = bpy.data.objects[f'{P}_Head']
head.data.materials.append(glow)
uvl = head.data.uv_layers.active
eye_faces = 0
for p in head.data.polygons:
    us = [uvl.data[i].uv for i in p.loop_indices]
    cu, cv = sum(x[0] for x in us) / len(us), sum(x[1] for x in us) / len(us)
    if 2 / 8 <= cu < 3 / 8 and cv >= 0.75 and p.center.y < -0.2 and p.center.z < 1.78:
        p.material_index = 1; eye_faces += 1
print('SENTINEL eye faces', eye_faces)

# ---- New parts (rest pose: T-pose, Z up, facing -Y) ----
W_HEAD, W_CHEST = {'head': 1.0}, {'chest': 1.0}

ears = Part(f'{P}_Ear_L', rig, mat)
ear(ears, S_EAR, (0.42, 0.06, 1.66), 1, length=0.85, width=0.28, up=0.75, back=0.5)
ears.build(); ears.build(mirror=True)

# Pauldrons: a broad silver dome on each shoulder, a violet-inlaid rim, and three fins swept up and back off it.
pd = Part(f'{P}_Pauldron_L', rig, mat)
UA = {'upperarm.l': 1.0}
shell(pd, S_PLATE, (0.33, 0.0, 1.13), (0.24, 0.24, 0.17), UA, lat=(-25, 90), lon=(0, 360), seg=(4, 12), thick=0.03)
tube(pd, S_TRIM, [(0.33 + 0.25 * math.cos(math.radians(a)), 0.25 * math.sin(math.radians(a)), 1.065) for a in range(0, 361, 30)],
     [0.035] * 13, UA, sides=5)
for i, (y, L, tilt) in enumerate([(-0.08, 0.4, 0.9), (0.08, 0.52, 1.1)]):
    blade(pd, S_TRIM, (0.38, y, 1.25), V(0.5, 0.3 + 0.2 * i, tilt), V(0, 1, 0), L, 0.3, t=0.06, bones=UA,
          bend=V(0.12, 0.1, -0.05), profile=(0.9, 1.0, 0.8, 0.5, 0.0))
pd.build(); pd.build(mirror=True)

# Breastplate: a curved silver plate over the chest and back, a gold crescent moon on the front.
bp = Part(f'{P}_Breastplate', rig, mat)
shell(bp, S_PLATE, (0, 0.0, 1.0), (0.42, 0.39, 0.3), W_CHEST, lat=(-30, 55), lon=(190, 350), seg=(5, 8), thick=0.03)
shell(bp, S_PLATE, (0, 0.0, 1.0), (0.42, 0.37, 0.3), W_CHEST, lat=(-30, 45), lon=(15, 165), seg=(4, 7), thick=0.03)
moon = [(0.14 * math.cos(math.radians(a)), -0.42, 1.1 + 0.14 * math.sin(math.radians(a))) for a in range(200, 341, 28)]
tube(bp, S_GOLD, moon, [0.012, 0.025, 0.035, 0.035, 0.025, 0.012], W_CHEST, sides=5)
bp.build()

# A plated belt: a band round the waist and a skirt of short pointed plates over the hips.
bt = Part(f'{P}_Belt', rig, mat)
tube(bt, S_TRIM, [(0.4 * math.cos(math.radians(a)), 0.36 * math.sin(math.radians(a)), 0.66) for a in range(0, 361, 30)],
     [0.045] * 13, {'spine': 1.0}, sides=5)
for a in range(0, 360, 60):
    if a == 90: continue  # (open behind, under nothing: kept from the legs' stride)
    r = math.radians(a); rad = V(math.cos(r), math.sin(r), 0)
    bone = {'upperleg.l': 0.6, 'hips': 0.4} if math.cos(r) > 0.3 else {'upperleg.r': 0.6, 'hips': 0.4} if math.cos(r) < -0.3 else {'hips': 1.0}
    blade(bt, S_TRIM, tuple(V(0, 0, 0.64) + V(rad.x * 0.41, rad.y * 0.37, 0)), rad * 0.3 + V(0, 0, -1), rad.cross(V(0, 0, 1)),
          0.34, 0.3, t=0.03, bones=bone, bend=rad * 0.06, profile=(1.0, 1.0, 0.9, 0.6, 0.0))
bt.build()

# Long hair: a thick teal tail down her back from under the crown, as the Sentinels wear it.
hr = Part(f'{P}_Hair', rig, mat)
tube(hr, (0, 1), [(0, 0.38, 1.9), (0, 0.5, 1.6), (0, 0.5, 1.3), (0, 0.42, 1.05), (0, 0.4, 0.92)], [0.2, 0.17, 0.13, 0.08, 0.0],
     [{'head': 1.0}] * 8 + [{'head': 0.6, 'chest': 0.4}] * 8 + [{'chest': 1.0}] * 17, sides=8, flat=0.6, up=V(0, 1, 0))
hr.build()

# Bracers: silver cuffs on the forearms.
br = Part(f'{P}_Bracer_L', rig, mat)
tube(br, S_PLATE, [(0.56, 0, 1.107), (0.7, 0, 1.107)], [0.085, 0.075], {'lowerarm.l': 1.0}, sides=8)
br.build(); br.build(mirror=True)

# The glaive (right hand; a KayKit weapon points forward, down -Y from the hand): a wrapped grip, a gold guard, a long
# crescent blade curving up, and a short hooked spur behind the hand.
HX, HZ = -0.883, 1.049
RH = {'hand.r': 1.0}
gl = Part(f'{P}_Glaive', rig, mat)
tube(gl, S_GRIP, [(HX, 0.14, HZ), (HX, -0.12, HZ)], [0.03, 0.03], RH, sides=6)
tube(gl, S_GOLD, [(HX, -0.1, HZ - 0.09), (HX, -0.13, HZ), (HX, -0.1, HZ + 0.09)], [0.02, 0.035, 0.02], RH, sides=5)
blade(gl, S_BLADE, (HX, -0.12, HZ + 0.01), V(0, -1, 0.15), V(0, 0, 1), 0.95, 0.2, t=0.035, bones=RH, bend=V(0, 0.02, 0.32),
      profile=(0.6, 1.0, 1.0, 0.7, 0.0))
blade(gl, S_BLADE, (HX, 0.13, HZ), V(0, 1, -0.4), V(0, 0, 1), 0.26, 0.1, t=0.03, bones=RH, bend=V(0, 0, 0.15))
gl.build()

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(P) and not o.hide_render]
slim_body(rig, meshes)
ground_head(rig, meshes)
export(rig, P, OUT, 'nightelf')
