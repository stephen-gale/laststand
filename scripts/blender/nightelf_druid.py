# Builds the Nightwood Fangcaller (the night elves' caster, a druid of a serpent cult; models/nightelfdruid source
# GLB) in Blender, headless, from KayKit's Knight: his rig, head, body, arms and legs, and every one of the Adventurers'
# animations, kept; his helmet, cape, swords and shields set aside. (A man's build, so the Knight and not the
# Sentinel's Rogue: the night elves' druids in the references are men. The ears and part builders are shared with
# the Sentinel through scripts/blender/nelfkit.py.) The shared slim body and head, then: violet skin, bare arms, green
# hair swept back in long spikes, glowing silver eyes, long ears; serpent-scale leather (ochre with violet diamonds)
# for the vest and trousers, a flared cobra-hood mantle behind his head, scaled pauldrons, a fang necklace, a hanging
# loincloth, and a crackling orb of lightning in his right hand (a glow material, nightelfdruid_glow).
#
#   python scripts/blender/nightelf_druid.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/nightelfdruid.glb, <out>/nightelfdruid.blend and <out>/nightelfdruid_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head
from body import slim_body
from nelfkit import V, rgb, ss, load, set_aside, Atlas, Part, blade, tube, shell, ear, glow_material, export

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Knight.glb'
P = 'Fangcaller'

rig = load(SRC, f'{P}_Rig')
set_aside(['Knight_Helmet', 'Knight_Cape', '1H_Sword', '1H_Sword_Offhand', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield',
           'Round_Shield', 'Spike_Shield', 'Icosphere'])
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight', 'LegLeft', 'LegRight']:
    bpy.data.objects[f'Knight_{a}'].name = f'{P}_{a}'

def remap(obj, frm, to):
    """Move an object's faces from one atlas swatch to another (their UVs shifted by whole swatches)."""
    uvl = obj.data.uv_layers.active
    du, dv = (to[1] - frm[1]) / 8, (frm[0] - to[0]) / 4
    for p in obj.data.polygons:
        us = [uvl.data[i].uv for i in p.loop_indices]
        cu, cv = sum(x[0] for x in us) / len(us), sum(x[1] for x in us) / len(us)
        if int(cu * 8) == frm[1] and 3 - int(cv * 4) == frm[0]:
            for i in p.loop_indices: uvl.data[i].uv = (uvl.data[i].uv[0] + du, uvl.data[i].uv[1] + dv)

# ---- The texture: the Knight's atlas, repainted ----
A = Atlas('knight_texture')
SKIN_D, SKIN_L = rgb(78, 62, 146), rgb(178, 160, 232)       # violet skin, a little bluer than the Sentinel's
HAIR_D, HAIR_L = rgb(20, 78, 34), rgb(120, 214, 96)         # green hair
OCHRE_D, OCHRE_L = rgb(120, 78, 18), rgb(236, 192, 76)      # serpent leather: ochre...
SCALE = rgb(86, 40, 130)                                     # ...with violet diamonds
LEATHER_D, LEATHER_L = rgb(34, 18, 50), rgb(104, 70, 136)
BONE_D, BONE_L = rgb(150, 136, 110), rgb(250, 244, 222)
A.recolour((0, 0), SKIN_D, SKIN_L)
A.recolour((0, 1), HAIR_D, HAIR_L)
A.recolour((0, 2), rgb(16, 20, 30), rgb(50, 60, 70))
def serpent(rc, diamonds=5, dark=1.0, across=1):
    """Snakeskin leather: ochre, a row of violet diamonds down the middle, small scales banded across."""
    v, u = A.grid()
    col = OCHRE_D[None, None] * (1 - ss(0, 0.9, v)[..., None]) + OCHRE_L[None, None] * ss(0, 0.9, v)[..., None]
    dy = np.abs(((v * diamonds) % 1) - 0.5) * 2; dx = np.abs(((u * across) % 1) - 0.5) * 2
    dia = 1 - ss(0.62, 0.72, dx + dy * 0.6)
    col = col * (1 - dia[..., None]) + SCALE[None, None] * (0.8 + 0.4 * v)[..., None] * dia[..., None]
    sc = ss(0.75, 0.95, np.abs(((v * diamonds * 4) % 1) - 0.5) * 2)
    col = col * (1 - 0.18 * sc[..., None]) * (1 - 0.3 * ss(0.8, 1, dx))[..., None]
    A.put(rc, col * dark * A.blotch(amt=0.04)[..., None])
serpent((0, 3), diamonds=12, across=3)                                              # the Knight's plate: vest and trousers of serpent leather
for rc in [(0, 4), (0, 6), (0, 7), (1, 0), (1, 1)]: A.recolour(rc, LEATHER_D, LEATHER_L)  # trims, cuffs, belt: dark leather
A.recolour((1, 7), LEATHER_D * 0.8, LEATHER_L * 0.8)         # boots
A.metal((1, 2), rgb(120, 76, 22), rgb(246, 206, 110))        # buckle: gold
S_ARMSKIN, S_HOOD, S_HOODIN, S_FANG, S_SPIKE, S_TRIMGOLD = (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5)
A.recolour(S_ARMSKIN, SKIN_D, SKIN_L)                        # (the arms' plate swatch moved here: bare arms)
serpent(S_HOOD, diamonds=3)
A.recolour(S_HOODIN, LEATHER_D, SCALE * 1.2)
v, u = A.grid()
A.put(S_FANG, BONE_D[None, None] * (1 - ss(0, 0.8, v)[..., None]) + BONE_L[None, None] * ss(0, 0.8, v)[..., None])
A.put(S_SPIKE, (HAIR_D[None, None] * (1 - ss(0, 0.8, v)[..., None]) + HAIR_L[None, None] * ss(0, 0.8, v)[..., None]) * (1 - 0.3 * ss(0.6, 1, np.abs(u - 0.5) * 2))[..., None])
A.metal(S_TRIMGOLD, rgb(120, 76, 22), rgb(246, 206, 110))
mat = bpy.data.materials['knight_texture']; mat.name = 'nightelfdruid'
for side in ('ArmLeft', 'ArmRight'): remap(bpy.data.objects[f'{P}_{side}'], (0, 3), S_ARMSKIN)
A.save('nightelfdruid_texture', f'{OUT}/nightelfdruid_texture.png', mat)

glow = glow_material('nightelfdruid_glow', (0.72, 0.85, 1.0), 4.0)
head = bpy.data.objects[f'{P}_Head']
head.data.materials.append(glow)
uvl = head.data.uv_layers.active
for p in head.data.polygons:
    us = [uvl.data[i].uv for i in p.loop_indices]
    if 2 / 8 <= sum(x[0] for x in us) / len(us) < 3 / 8 and sum(x[1] for x in us) / len(us) >= 0.75: p.material_index = 1

# ---- New parts (rest pose) ----
ears = Part(f'{P}_Ear_L', rig, mat)
ear(ears, (0, 0), (0.42, 0.06, 1.7), 1, length=0.85, width=0.28, up=0.6, back=0.55)
ears.build(); ears.build(mirror=True)

# Hair: long green spikes swept back off the crown and down the nape.
hr = Part(f'{P}_Hair', rig, mat)
for i, (x, z, L, up) in enumerate([(0, 2.2, 0.8, 0.5), (0.2, 2.12, 0.7, 0.3), (-0.2, 2.12, 0.7, 0.3), (0.32, 1.95, 0.6, 0.0),
                                   (-0.32, 1.95, 0.6, 0.0), (0.1, 1.8, 0.7, -0.4), (-0.1, 1.8, 0.7, -0.4)]):
    D = V(x * 0.6, 1, up)
    blade(hr, S_SPIKE, (x, 0.2, z), D, V(1, 0, 0), L, 0.3, t=0.12, bones={'head': 1.0}, bend=V(0, 0.05, -0.2),
          profile=(1.0, 1.0, 0.8, 0.45, 0.0))
hr.build()

# The cobra hood: a flared mantle of serpent leather rising behind the head from the shoulders (patterned outside,
# dark violet inside), the cult's mark.
hd = Part(f'{P}_Hood', rig, mat)
shell(hd, S_HOOD, (0, 0.3, 1.3), (0.8, 0.2, 0.85), {'chest': 1.0}, lat=(0, 80), lon=(0, 180), seg=(5, 10), thick=0.04)
hd.build()

# Scaled pauldrons: a dome of serpent leather on each shoulder, a fang jutting from it.
pd = Part(f'{P}_Pauldron_L', rig, mat)
UA = {'upperarm.l': 1.0}
shell(pd, S_HOOD, (0.34, 0, 1.15), (0.22, 0.22, 0.15), UA, lat=(-20, 90), lon=(0, 360), seg=(4, 10), thick=0.03)
tube(pd, S_TRIMGOLD, [(0.34 + 0.23 * math.cos(math.radians(a)), 0.23 * math.sin(math.radians(a)), 1.1) for a in range(0, 361, 36)], [0.03] * 11, UA, sides=5)
blade(pd, S_FANG, (0.42, 0, 1.28), V(0.6, 0, 1), V(0, 1, 0), 0.3, 0.14, t=0.08, bones=UA, bend=V(0.1, 0, -0.06))
pd.build(); pd.build(mirror=True)

# A necklace of serpent fangs.
nk = Part(f'{P}_Necklace', rig, mat)
tube(nk, S_TRIMGOLD, [(0.3 * math.cos(math.radians(a)), 0.27 * math.sin(math.radians(a)), 1.25 - 0.06 * max(0, -math.sin(math.radians(a)))) for a in range(0, 361, 30)],
     [0.025] * 13, {'chest': 1.0}, sides=5)
for a in range(220, 330, 22):
    r = math.radians(a)
    blade(nk, S_FANG, (0.31 * math.cos(r), 0.29 * math.sin(r), 1.2), V(0, -0.2, -1), V(1, 0, 0), 0.16, 0.06, t=0.05,
          bones={'chest': 1.0}, bend=V(0, 0.04, 0))
nk.build()

# A loincloth, front and back, hanging from the belt.
lc = Part(f'{P}_Loincloth', rig, mat)
for y in (-1, 1):
    blade(lc, S_HOOD, (0, y * 0.36, 0.64), V(0, y * 0.15, -1), V(1, 0, 0), 0.42, 0.34, t=0.03, bones={'hips': 1.0},
          bend=V(0, y * 0.05, 0), profile=(1.0, 1.0, 0.95, 0.8, 0.0))
lc.build()

# The lightning orb in his right hand (forward of the fist, as the KayKit weapons sit), with jagged sparks off it.
HX, HZ = -0.883, 1.049
orb = Part(f'{P}_Orb', rig, glow)
shell(orb, (3, 0), (HX, -0.16, HZ), (0.13, 0.13, 0.13), {'hand.r': 1.0}, lat=(-90, 90), lon=(0, 360), seg=(5, 8), thick=0.0)
for k in range(6):
    a = 2 * math.pi * k / 6; d = V(math.cos(a), 0.3 * math.sin(2 * a), math.sin(a))
    blade(orb, (3, 0), tuple(V(HX, -0.16, HZ) + d * 0.1), d, V(0, 1, 0), 0.2, 0.06, t=0.03, bones={'hand.r': 1.0},
          bend=d.cross(V(0, 1, 0)) * 0.3)
orb.build()

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(P) and not o.hide_render]
slim_body(rig, meshes)
ground_head(rig, meshes)
export(rig, P, OUT, 'nightelfdruid')
