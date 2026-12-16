# Builds the Blightsworn Necromancer (the game's own take on Classic WoW's Cult of the Damned necromancers: the living
# cultists of the plague who raise the dead, in Scholomance, Stratholme and the Plaguelands) in Blender, headless, on
# KayKit's rig, every Adventurers animation kept. (Reference brief: mobs/necromancer/reference-brief.md on the models
# branch.)
#
# The Mage, her cape, wand and books set aside, the Knight's head in place of hers. What the census of Classic's
# necromancers shares, drawn big enough to read from the game's camera:
#   - a tall pointed hat (the Mage's, its brim cut narrow and its crown drawn up taller and bent at the tip), black
#     with a crimson band and a bone buckle;
#   - a long black robe let down to the ground, its hems ivory, a crimson sash, deep violet cuffs;
#   - a high flared collar standing up behind the head, black outside, violet within;
#   - spiked pauldrons of blackened iron, bone spikes curving up off them;
#   - a small bone skull on the belt;
#   - ashen skin, black hair, a pointed black goatee, eyes glowing a sickly green;
#   - a tall dark staff with a glowing green crystal at its head (the Mage's, longer, its wood stained black).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/necromancer.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/necromancer.glb (every clip), necromancer.blend and necromancer_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body
from head import ground_head
import gnollkit as K
from gnollkit import V, rgb, ss, mix, tube, ball, Part

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
NAME, P = 'necromancer', 'Necro'
os.makedirs(OUT, exist_ok=True)
GLTF = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{GLTF}/Mage.glb')
rig = bpy.data.objects['Rig']; rig.name = 'Necro_Rig'
# The Knight's head (clean shaven, short dark hair) on the Mage's body: the two share the rig, and the head's swatches
# (skin, hair, eyes) sit at the same places in both atlases.
acts = set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=f'{GLTF}/Knight.glb')
for a in list(bpy.data.actions):
    if a not in acts: bpy.data.actions.remove(a)  # (the Knight's copies of the same clips)
kn = bpy.data.objects['Knight_Head']; krig = kn.parent
mw = kn.matrix_world.copy(); kn.parent = rig; kn.matrix_world = mw
for m in kn.modifiers:
    if m.type == 'ARMATURE': m.object = rig
kn.data.materials[0] = bpy.data.materials['mage_texture']
for o in list(bpy.data.objects):
    if o is not kn and (o is krig or o.parent is krig): bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type == 'ARMATURE' and o is not rig: bpy.data.objects.remove(o)
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what he doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Mage_Head', 'Mage_Cape', '1H_Wand', 'Spellbook', 'Spellbook_open', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
BASE = []
for a, b in [('Mage_Body', 'Necro_Body'), ('Mage_ArmLeft', 'Necro_ArmLeft'), ('Mage_ArmRight', 'Necro_ArmRight'),
             ('Mage_LegLeft', 'Necro_LegLeft'), ('Mage_LegRight', 'Necro_LegRight'), ('Knight_Head', 'Necro_Head')]:
    bpy.data.objects[a].name = b; BASE.append(bpy.data.objects[b])
HEADOB = bpy.data.objects['Necro_Head']
HAT = bpy.data.objects['Mage_Hat']; HAT.name = 'Necro_Hat'
STAFF = bpy.data.objects['2H_Staff']; STAFF.name = 'Necro_Staff'

def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bone_tail(n): return rig.matrix_world @ rig.data.bones[n].tail_local
NECK = bone_head('head')

# ---- The hat: brim cut narrow, crown drawn up taller (about the head bone's line) ----
hm = HAT.matrix_world; hinv = hm.inverted()
pts = [hm @ v.co for v in HAT.data.vertices]
zs = sorted(p.z for p in pts)
z_brim = min(p.z for p in pts if math.hypot(p.x - NECK.x, p.y - NECK.y) > 0.55)  # (the brim's underside)
print('HAT z', round(zs[0], 3), round(zs[-1], 3), 'brim', round(z_brim, 3))
R_CROWN = 0.36
for v, p in zip(HAT.data.vertices, pts):
    dx, dy = p.x - NECK.x, p.y - NECK.y; r = math.hypot(dx, dy)
    if r > R_CROWN:  # (the brim: drawn in toward the crown)
        k = (R_CROWN + (r - R_CROWN) * 0.5) / r; dx *= k; dy *= k
    h = p.z - (z_brim + 0.12)
    z = p.z + max(0.0, h) * 0.45  # (the crown taller)
    lean = max(0.0, h) ** 2 * 0.25  # (and its tip bent back)
    v.co = hinv @ V(NECK.x + dx, NECK.y + dy + lean, z)

# ---- The staff: skinned to the right hand slot, drawn longer ----
mw = STAFF.matrix_world.copy(); STAFF.parent = rig; STAFF.parent_type = 'OBJECT'; STAFF.matrix_world = mw
hs = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
# Stood upright: turned in the hand so that its length points straight up at Idle's frame 10 (the Mage holds hers
# pointing down and forward), like the necromancers' staves in the census.
rig.data.pose_position = 'POSE'
rig.animation_data_create(); rig.animation_data.action = bpy.data.actions['Idle']
bpy.context.scene.frame_set(10); bpy.context.view_layer.update()
posed = rig.matrix_world @ rig.pose.bones['handslot.r'].matrix
up = (posed.to_3x3().inverted() @ V(0, 0, 1)).normalized()  # (straight up, in the slot's own frame)
turn = V(0, 1, 0).rotation_difference(up).to_matrix()
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
inv = STAFF.matrix_world.inverted()
for v in STAFF.data.vertices:
    w = STAFF.matrix_world @ v.co; loc = hs.inverted() @ w  # (in the hand slot's frame: its length runs along Y)
    loc.y *= 1.3
    loc.y += 0.15  # (held a little below the middle: more of it above the hand)
    v.co = inv @ (hs @ (turn @ loc))
g = STAFF.vertex_groups.new(name='handslot.r'); g.add(list(range(len(STAFF.data.vertices))), 1.0, 'REPLACE')
STAFF.modifiers.new('Armature', 'ARMATURE').object = rig

# ---- The atlas (8 x 4 swatches), repainted ----
mat = bpy.data.materials['mage_texture']; mat.name = 'necromancer'
src = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
K.setup(rig, src, mat)
GLOW = K.glow('necromancer_glow', (0.2, 0.9, 0.08), 0.5)  # the eyes and the staff's crystal: sickly green

S_SKIN, S_HAIR, S_EYES = (0, 0), (0, 1), (0, 2)
S_SKIRT, S_COLLAR, S_IRON, S_BONE, S_DARK, S_COLLIN = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5)
BLK_D, BLK, BLK_L = rgb(10, 8, 14), rgb(44, 36, 58), rgb(100, 86, 124)
VIO_D, VIO = rgb(34, 14, 52), rgb(112, 58, 156)
CRIM_D, CRIM = rgb(80, 8, 16), rgb(184, 30, 36)
IVO_D, IVO = rgb(150, 140, 120), rgb(236, 230, 210)
BONE_D, BONE, BONE_L = rgb(132, 118, 92), rgb(220, 208, 176), rgb(250, 244, 222)
IRON_D, IRON, IRON_L = rgb(26, 24, 30), rgb(84, 82, 94), rgb(196, 196, 208)
SKIN_D, SKIN, SKIN_L = rgb(100, 92, 104), rgb(178, 170, 176), rgb(226, 220, 222)
def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)

# Ashen skin, a little lighter up the swatch; black hair; the eye swatch dark (the eyes themselves glow).
K.paint(S_SKIN, lambda u, v: (mix(SKIN_D, SKIN, ss(0.0, 0.55, v)) + (SKIN_L - SKIN)[None, None] * ss(0.7, 1.0, v) * 0.6) * mot(0.05))
K.recolour(2, 7, SKIN_D, SKIN_L * 0.95, 0.05)                     # bare hands
K.paint(S_HAIR, lambda u, v: mix(rgb(8, 6, 10), rgb(52, 46, 56), ss(0, 1, v)) * mot(0.06))
K.paint(S_EYES, lambda u, v: mix(rgb(10, 8, 12), rgb(40, 30, 40), ss(0, 1, v)))
# The robe and hat black, a cold violet sheen up their light side; ivory hems; a crimson sash and hat band.
K.paint((1, 0), lambda u, v: mix(BLK_D, BLK_L, ss(0.0, 1.0, v)) * mot(0.05))
K.paint((1, 1), lambda u, v: mix(BLK_D, BLK_L, ss(0.0, 1.0, v)) * mot(0.05))
K.recolour(0, 3, IVO_D, IVO, 0.03)                               # hems, buttons, the hat's buckle
K.recolour(0, 5, CRIM_D, CRIM, 0.05)                             # the sash and the hat's band
K.recolour(0, 4, VIO_D, VIO, 0.05)                               # cuffs
K.recolour(1, 7, VIO_D, VIO * 0.8, 0.05)                         # the undershirt
K.recolour(2, 3, rgb(14, 12, 16), rgb(64, 58, 66), 0.04)          # boots
K.recolour(2, 2, rgb(30, 22, 20), rgb(98, 76, 60), 0.04)          # belt pouches, the staff's bindings
K.recolour(1, 5, rgb(16, 10, 10), rgb(72, 50, 44), 0.05)          # the staff's wood: stained near black
K.recolour(1, 3, IRON_D, IRON_L, 0.03)                           # its fittings: blackened iron
K.paint((2, 6), lambda u, v: mix(rgb(40, 160, 40), rgb(210, 255, 150), ss(0, 1, v)))  # (the crystal, under its glow)
# New swatches. The skirt: u round it from the front, v up it; black, an ivory band then a violet one at the hem.
def skirt(u, v):
    col = mix(BLK_D, BLK, ss(0.0, 0.9, v)) * (0.86 + 0.14 * np.cos(u * 2 * math.pi * 7) ** 2) * mot(0.05)
    col = mix(col, mix(VIO_D, VIO, ss(0.0, 0.08, v)), 1 - ss(0.08, 0.1, v))
    return mix(col, IVO[None, None] * np.ones_like(col), (np.abs(v - 0.12) < 0.022) * 1.0)
K.paint(S_SKIRT, skirt)
K.paint(S_COLLAR, lambda u, v: mix(BLK_D, BLK_L, ss(0.0, 1.0, v)) * mot(0.04) + (IVO - BLK_L)[None, None] * (v > 0.93) * 0.9)
K.paint(S_COLLIN, lambda u, v: mix(VIO_D, VIO, ss(0.0, 1.0, v)) * mot(0.04))
K.paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * mot(0.05) + (IRON_L - IRON)[None, None] * ss(0.82, 0.96, v))
K.paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0, 0.6, v)) + (BONE_L - BONE)[None, None] * ss(0.85, 1, v) * 0.8)
K.paint(S_DARK, lambda u, v: mix(rgb(6, 4, 6), rgb(30, 20, 24), ss(0, 1, v)))
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')

def to_glow(ob, sw):
    ob.data.materials.append(GLOW)
    uv = ob.data.uv_layers.active.data
    for p in ob.data.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        if (3 - int(v * 4), int(u * 8)) == sw: p.material_index = len(ob.data.materials) - 1
to_glow(HEADOB, S_EYES)
to_glow(STAFF, (2, 6))

# ---- Slim, the shared body ----
slim_body(rig, BASE)

HB = {'head': 1.0}
def hp(x, y, z): return tuple(NECK + V(x, y, z))  # (a point on the head, KayKit's head units: the face looks down -Y)
PARTS = []

def solid(ob, t):
    m = ob.modifiers.new('Solid', 'SOLIDIFY'); m.thickness = t; m.offset = 1.0
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier='Solid', index=0)
        bpy.ops.object.modifier_apply(modifier='Solid')

def sheet(part, sw, rows, bones_fn):
    nr, nc = len(rows), len(rows[0])
    verts = [p for r in rows for p in r]
    faces, fuv = [], []
    for j in range(nr - 1):
        for i in range(nc - 1):
            a = j * nc + i
            faces.append((a, a + 1, a + nc + 1, a + nc))
            fuv.append([K.swatch_uv(sw, i / (nc - 1), 1 - j / (nr - 1)), K.swatch_uv(sw, (i + 1) / (nc - 1), 1 - j / (nr - 1)),
                        K.swatch_uv(sw, (i + 1) / (nc - 1), 1 - (j + 1) / (nr - 1)), K.swatch_uv(sw, i / (nc - 1), 1 - (j + 1) / (nr - 1))])
    part.add(verts, faces, fuv, [bones_fn(p) for p in verts])

# ---- The goatee: a pointed black beard off the chin ----
face = Part('Necro_Goatee')
tube(face, S_HAIR, [hp(0, -0.44, 0.1), hp(0, -0.47, 0.0), hp(0, -0.44, -0.1), hp(0, -0.38, -0.2)], [0.08, 0.07, 0.045, 0.0], HB, sides=8,
     squash=(1.0, 0.7))
face.build(smooth=True); PARTS.append(face)

# ---- The robe let down to the ground: a long skirt from the belt, flaring, its hem banded ----
sk = Part('Necro_Skirt')
rows = []
for z, r in [(0.6, 0.26), (0.42, 0.31), (0.22, 0.36), (0.02, 0.42)]:
    rows.append([(math.sin(math.radians(i * 15)) * r, math.cos(math.radians(i * 15)) * r * 0.82, z) for i in range(25)])
def skirt_w(p):
    p = V(*p); t = max(0.0, min(1.0, (0.6 - p.z) / 0.58))
    side = 'l' if p.x > 0 else 'r'
    return {'hips': 1 - 0.6 * t, f'upperleg.{side}': 0.6 * t} if abs(p.x) > 0.06 else {'hips': 1.0}
sheet(sk, S_SKIRT, rows, skirt_w)
ob = sk.build(smooth=True); solid(ob, 0.03); PARTS.append(ob)

# ---- The high collar: a stiff flared ring standing up behind the head, from shoulder to shoulder ----
C0 = bone_head('chest'); NZ = NECK.z
col = Part('Necro_Collar')
rows = []
for j, (dz, r, rx) in enumerate([(-0.02, 0.22, 1.0), (0.17, 0.32, 1.15), (0.38, 0.46, 1.3)]):
    row = []
    for i in range(13):
        a = math.radians(-100 + i * (200 / 12))  # (round the back: a from one shoulder, through the back, to the other)
        row.append((math.sin(a) * r * rx, math.cos(a) * r + 0.06 + 0.06 * j, NZ + dz - 0.06))
    rows.append(row)
sheet(col, S_COLLAR, rows, lambda p: {'chest': 1.0})
ob = col.build(); solid(ob, -0.035); PARTS.append(ob)

# ---- Spiked pauldrons: a blackened-iron dome, three bone spikes curving up and out ----
pd = Part('Necro_Pauldron_L')
S0 = bone_head('upperarm.l'); PA = {'upperarm.l': 1.0}
ball(pd, S_IRON, tuple(S0 + V(0.1, 0.0, 0.06)), (0.19, 0.17, 0.11), PA, rings=6, sides=12)
for dy, ang in ((-0.08, 0.35), (0.0, 0.55), (0.08, 0.35)):
    b = S0 + V(0.12, dy, 0.13)
    d = V(math.sin(ang), dy * 0.8, math.cos(ang)).normalized()
    tube(pd, S_BONE, [tuple(b), tuple(b + d * 0.1), tuple(b + d * 0.18 + V(0.04, 0, 0))], [0.04, 0.026, 0.0], PA, sides=6)
PARTS.append(pd.build(smooth=True)); PARTS.append(pd.build(mirror=True, smooth=True))

# ---- A bone skull on the belt, at the front ----
sk2 = Part('Necro_Skull')
HP = {'hips': 1.0}
c = V(0.0, -0.3, 0.66)
ball(sk2, S_BONE, tuple(c), (0.075, 0.065, 0.075), HP, rings=6, sides=10)
ball(sk2, S_BONE, tuple(c + V(0, -0.01, -0.07)), (0.05, 0.05, 0.035), HP, rings=4, sides=8)
for s in (1, -1):
    ball(sk2, S_DARK, tuple(c + V(s * 0.03, -0.055, -0.005)), (0.022, 0.015, 0.024), HP, rings=4, sides=6)
PARTS.append(sk2.build(smooth=True))

bpy.context.view_layer.update()
# ---- The shared head, last ----
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(P) and not o.hide_render]
ground_head(rig, MESHES)
K.export(P, OUT, NAME)
