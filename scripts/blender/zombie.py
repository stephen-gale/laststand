# Builds the Zombie (mobs/zombie source GLB) in Blender, headless: KayKit's Barbarian (his rig, body, arms and legs,
# chest strap and belt, and every one of the Adventurers' animations) with the Knight's bare head in place of his own
# (the two share one rig), the Barbarian's head, bear hat, cape, axes, shield and mug set aside; and the Skeletons
# pack's own clips added (its shambling walk, its lying-on-the-floor pose and its clawing up off the floor: the game
# plays them as the crypt's dead rise). Slimmed with the shared body (scripts/blender/body.py), lankier, and given
# what makes a risen corpse at phone distance (reference brief: mobs/zombie/reference-brief.md on the models branch):
#   - a human head (the shared ground_head, as every human face) gone to rot: pale teal skin, lank black hair to the
#     shoulders, glowing white eyes, and a slack, gaping mouth full of teeth;
#   - a slumped stance (spine, chest and head sagging forward), made the rest pose;
#   - bare, starved teal skin, the ribs showing, the bone of the left forearm laid bare;
#   - a dark violet sash, torn dark trousers, bare feet;
#   - arrows still stuck in his back and shoulder.
#
# Two materials: the Barbarian's colour atlas, repainted, and the eyes' glow (`zombie_glow`).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/zombie.py <KayKit Adventurers dir> <KayKit Skeletons dir> <out dir>
#
# Writes <out>/zombie.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/zombie.blend,
# <out>/zombie_texture.png and two colour variants' atlases (zombie-variant-a/-b_texture.png).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab
from body import slim_body, BODY
from head import ground_head, components

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, SKEL, OUT = args[0], args[1], args[2]
os.makedirs(OUT, exist_ok=True)
CHARS = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{CHARS}/Barbarian.glb')
rig = bpy.data.objects['Rig']
rig.name = 'Zombie_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
mat = bpy.data.materials['barbarian_texture']; mat.name = 'zombie'
src_img = bpy.data.images['barbarian_texture']
own_actions = set(bpy.data.actions)

# ---- The Knight's head, onto the Barbarian's rig (the Knight's rig, helmet, body and the rest thrown away) ----
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=f'{CHARS}/Knight.glb')
kh = bpy.data.objects['Knight_Head']
kh.parent = rig
for m in kh.modifiers:
    if m.type == 'ARMATURE': m.object = rig
kh.data.materials[0] = mat
kh.name = 'Zombie_Head'
for o in set(bpy.data.objects) - before - {kh}: bpy.data.objects.remove(o)
for a in set(bpy.data.actions) - own_actions: bpy.data.actions.remove(a)

# ---- The Skeletons pack's own clips (the same rig): the shamble, lying on the floor, and getting up off it ----
SKEL_CLIPS = ['Walking_D_Skeletons', 'Skeletons_Inactive_Floor_Pose', 'Skeletons_Awaken_Floor', 'Skeletons_Awaken_Floor_Long', 'Death_C_Skeletons', 'Skeletons_Awaken_Standing']
before, had = set(bpy.data.objects), set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=f'{SKEL}/addons/kaykit_character_pack_skeletons/Characters/gltf/Skeleton_Minion.glb')
for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o)
for a in set(bpy.data.actions) - had:
    if a.name in SKEL_CLIPS: a.use_fake_user = True
    else: bpy.data.actions.remove(a)
for a in bpy.data.actions:
    if a.name.split('.')[0] in SKEL_CLIPS and a.name not in SKEL_CLIPS: print('ZOMBIE clip clash', a.name)
bpy.context.view_layer.update()

# ---- Set aside what a zombie doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere', 'Cube']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Zombie_Body'), ('Barbarian_ArmLeft', 'Zombie_ArmLeft'), ('Barbarian_ArmRight', 'Zombie_ArmRight'),
             ('Barbarian_LegLeft', 'Zombie_LegLeft'), ('Barbarian_LegRight', 'Zombie_LegRight')]:
    bpy.data.objects[a].name = b
BODY_OBS = [bpy.data.objects[n] for n in ['Zombie_Body', 'Zombie_ArmLeft', 'Zombie_ArmRight', 'Zombie_LegLeft', 'Zombie_LegRight']]

px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# ---- The shared slim body, a little gaunter, then lankier: longer arms and legs (the hips raised to match) ----
slim_body(rig, BODY_OBS, dict(BODY, torso=(0.64, 0.7), limbs=0.66, hands=0.9))


def apply_pose(objs):
    """Bake the rig's current pose into the meshes and make it the rest pose (clearing the pose after)."""
    bpy.context.view_layer.update()
    for ob in objs:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objs: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


rig.data.pose_position = 'POSE'
STRETCH = {'upperarm': (1, 1.14, 1), 'lowerarm': (1, 1.18, 1), 'wrist': (1, 1, 1), 'hand': (1, 1, 1), 'handslot': (1, 1, 1),
           'upperleg': (1, 1.22, 1), 'lowerleg': (1, 1.25, 1), 'foot': (0.92, 0.92, 0.92), 'toes': (0.9, 0.9, 0.9)}
TOP = {'upperarm', 'upperleg'}
leg0 = {n: (rig.data.bones[n].head_local - rig.data.bones[n].tail_local).length for n in ('upperleg.l', 'lowerleg.l')}
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b not in TOP: rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
rig.pose.bones['hips'].location = (0, leg0['upperleg.l'] * 0.22 + leg0['lowerleg.l'] * 0.25, 0)  # (its local Y is the world's Z)
apply_pose(BODY_OBS + [kh])
for side in ('l', 'r'):
    for b in STRETCH: rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}

# The palette: pale teal dead skin (main), dark violet and charcoal cloth, black hair (supporting), the glowing eyes,
# raw red flesh and bare bone (accent).
SKIN_D, SKIN, SKIN_L, ROT = rgb(52, 98, 98), rgb(118, 178, 168), rgb(178, 224, 210), rgb(84, 120, 80)
HAIR_D, HAIR = rgb(12, 12, 18), rgb(46, 44, 58)
SASH_D, SASH = rgb(52, 16, 58), rgb(132, 48, 128)
PANTS_D, PANTS, PANTS_L = rgb(26, 26, 40), rgb(56, 56, 82), rgb(96, 96, 124)
HEM_D, HEM = rgb(70, 66, 72), rgb(130, 124, 128)
BONE_D, BONE = rgb(150, 138, 110), rgb(236, 228, 204)
FLESH_D, FLESH = rgb(70, 12, 16), rgb(160, 48, 46)
WOOD_D, WOOD = rgb(70, 44, 24), rgb(150, 104, 60)
FEATHER_D, FEATHER = rgb(60, 60, 64), rgb(200, 200, 196)
MOUTH_D, MOUTH = rgb(20, 4, 8), rgb(80, 20, 26)
TOOTH_D, TOOTH = rgb(150, 136, 96), rgb(236, 228, 196)


def skin_fn(d, m, l, rot, amt=0.07):
    def f(u, v):
        col = mix(d, m, ss(0.0, 0.6, v)); col = mix(col, l, ss(0.8, 1.0, v) * 0.35)
        col = mix(col, rot[None, None] * np.ones_like(col), K.spots(14, (0.06, 0.12), seed=11) * 0.35)
        return col * blotch(amt)
    return f


def torso_fn(d, m, l, rot):
    base = skin_fn(d, m, l, rot)
    def f(u, v):
        col = base(u, v)
        # Ribs: dark creases between pale ridges, across the upper half.
        r = ss(0.55, 0.95, v) * (np.abs(((v * 9) % 1) - 0.5) < 0.12)
        return mix(col, d * 0.7, r * 0.55)
    return f


# The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
paint((1, 0), torso_fn(SKIN_D, SKIN, SKIN_L, ROT))             # the shirt: bare, starved chest
paint((1, 1), skin_fn(SKIN_D, SKIN, SKIN_L, ROT))              # sleeves: bare arms
paint((0, 7), skin_fn(SKIN_D * 0.9, SKIN * 0.92, SKIN_L * 0.9, ROT))
paint((1, 2), lambda u, v: mix(HEM_D, HEM, ss(0, 0.8, v)) * blotch(0.08))  # fur trims: torn grey hems
paint((1, 7), lambda u, v: mix(PANTS_D, PANTS, ss(0, 0.7, v)) * blotch(0.08) + (PANTS_L - PANTS)[None, None] * ss(0.85, 1, v) * 0.4)  # trousers
paint((0, 6), lambda u, v: mix(SASH_D, SASH, ss(0, 0.8, v)) * blotch(0.06))  # strap and belt: a violet sash
recolour(0, 3, rgb(60, 60, 66), rgb(170, 170, 176))            # the buckle: tarnished iron
paint((2, 7), skin_fn(SKIN_D, SKIN, SKIN_L, ROT))              # hands
# The Knight's head: skin, hair, and the eyes, brows and mouth.
S_FACE, S_HAIR, S_DARK = (0, 0), (0, 1), (0, 2)
paint(S_FACE, skin_fn(SKIN_D * 1.05, SKIN, SKIN_L, ROT, amt=0.05))
paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0, 0.9, v)))
paint(S_DARK, lambda u, v: mix(rgb(10, 14, 16), rgb(30, 40, 44), ss(0, 1, v)))
# New swatches.
S_FEET, S_BONE, S_FLESH, S_WOOD, S_FEATHER, S_MOUTH, S_TOOTH, S_WRAP = (2, 3), (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (1, 6), (2, 0)
paint(S_FEET, lambda u, v: mix(SKIN_D * 0.75, SKIN * 0.95, ss(0, 0.9, v)) * blotch(0.06))  # (the boots: bare feet)
paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0.0, 0.7, v)) * blotch(0.03))
paint(S_FLESH, lambda u, v: mix(FLESH_D, FLESH, ss(0.0, 0.9, v)) * blotch(0.08))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, ss(0.0, 0.8, u)))
paint(S_FEATHER, lambda u, v: mix(FEATHER_D, FEATHER, ss(0.0, 0.7, v)) * (1 - 0.3 * (np.abs(u - 0.5) < 0.05)))
paint(S_MOUTH, lambda u, v: mix(MOUTH_D, MOUTH, ss(0.2, 1.0, v)))
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.6, v)))
paint(S_WRAP, lambda u, v: mix(HEM_D, HEM, ss(0, 0.8, v)) * blotch(0.08))

# Colour variants (material only): a sickly plague-green corpse and a grey-violet drowned one.
VARIANTS = {'variant-a': (rgb(56, 96, 40), rgb(120, 168, 86), rgb(176, 214, 136), rgb(90, 110, 40)),
            'variant-b': (rgb(72, 70, 96), rgb(140, 138, 168), rgb(196, 194, 216), rgb(96, 84, 110))}
base_px = px.copy()
for vname, (d, m, l, r) in VARIANTS.items():
    paint((1, 0), torso_fn(d, m, l, r))
    for sw in ((1, 1), (2, 7)): paint(sw, skin_fn(d, m, l, r))
    paint((0, 7), skin_fn(d * 0.9, m * 0.92, l * 0.9, r)); paint(S_FACE, skin_fn(d * 1.05, m, l, r, amt=0.05))
    paint(S_FEET, lambda u, v: mix(d * 0.75, m * 0.95, ss(0, 0.9, v)))
    K.save(f'zombie_{vname}', f'{OUT}/zombie-{vname}_texture.png')
    px[:] = base_px
img = K.save('zombie_texture', f'{OUT}/zombie_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- Bracers to torn wraps; boots to bare feet (their swatch repainted) ----
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Zombie_Arm{side}'], lambda b, rc: S_WRAP if rc == (0, 6) else None)

# ---- The head: lank black hair, glowing eyes, a gaping mouth ----
HB = {'head': 1.0}
neck0 = bones['head'][0]
glow = K.glow('zombie_glow', (0.85, 1.0, 0.95), 3.0)
kh.data.materials.append(glow)
# The eyes (found where they sit on the face, as head.py finds them): onto the glow.
bm = bmesh.new(); bm.from_mesh(kh.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
mw = kh.matrix_world
eye_v = set()
for comp in components(bm):
    ps = [mw @ v.co - neck0 for v in comp]
    c = sum(ps, Vector()) / len(ps)
    if 0.12 < abs(c.x) < 0.28 and 0.28 < c.z < 0.46 and c.y < -0.3 and len(comp) == 40: eye_v |= {v.index for v in comp}
for f in bm.faces:
    if all(v.index in eye_v for v in f.verts): f.material_index = 1
bm.to_mesh(kh.data); bm.free()
print('ZOMBIE eye verts', len(eye_v))

face = Part('Zombie_Mouth')
# A slack, gaping mouth: a dark hole, wider than tall, ragged teeth top and bottom.
mc = neck0 + V(0, -0.43, 0.115)
ball(face, S_MOUTH, tuple(mc), (0.13, 0.05, 0.085), HB, rings=5, sides=12, front=(0, -1, 0))
for k, x in enumerate(np.linspace(-0.09, 0.09, 6)):
    p = mc + V(x, -0.035, 0.07 - 0.02 * abs(x) / 0.09)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -0.03)), tuple(p + V(0, -0.003, -0.045 - 0.01 * (k % 2)))], [0.02, 0.016, 0.0], HB, sides=5)
    p = mc + V(x * 0.85, -0.035, -0.07 + 0.02 * abs(x) / 0.09)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, 0.025)), tuple(p + V(0, -0.003, 0.04))], [0.018, 0.014, 0.0], HB, sides=5)
face.build()

hair = Part('Zombie_Hair')
for k in range(15):
    a = math.radians(-100 + 200 * k / 14)  # (round the back and sides of the head)
    root = neck0 + V(math.sin(a) * 0.4, math.cos(a) * 0.36 + 0.02, 0.62 - 0.1 * abs(math.sin(a)))
    out = V(math.sin(a), math.cos(a) * 1.1, 0)
    L = 0.62 + 0.1 * ((k * 5) % 3)
    blade_geo(hair, S_HAIR, tuple(root), out * 0.25 + V(0, 0, -1), V(math.cos(a), -math.sin(a), 0), L, 0.16, t=0.06, bones=HB,
              bend=out * 0.12, profile=(0.9, 1.0, 0.85, 0.6, 0.0))
hair.build()

# ---- The body: the left forearm's bone laid bare, a raw gash in his belly, arrows in his back ----
parts = Part('Zombie_Wounds')
a0, a1 = bones['lowerarm.l']
fw = {'lowerarm.l': 1.0}
ball(parts, S_FLESH, tuple(a0.lerp(a1, 0.55) + V(0, -0.045, 0)), (0.11, 0.035, 0.06), fw, rings=4, sides=8)
tube(parts, S_BONE, [tuple(a0.lerp(a1, 0.2) + V(0, -0.06, 0.01)), tuple(a0.lerp(a1, 0.55) + V(0, -0.075, 0.0)), tuple(a0.lerp(a1, 0.9) + V(0, -0.06, -0.01))],
     [0.024, 0.02, 0.026], fw, sides=6)
c0 = bones['chest'][0]
ball(parts, S_FLESH, tuple(bones['spine'][0] + V(-0.06, -0.13, 0.22)), (0.07, 0.03, 0.08), {'spine': 1.0}, rings=4, sides=8)


def arrow(p, d, L=0.55, w=None):
    """An arrow, its head buried at p, its shaft out along d: grey fletching at the end."""
    d = d.normalized(); w = w or {'chest': 1.0}
    q = p + d * L
    tube(parts, S_WOOD, [tuple(p - d * 0.05), tuple(p.lerp(q, 0.5)), tuple(q)], [0.013, 0.013, 0.013], w, sides=5)
    side = d.cross(V(0, 0, 1)).normalized()
    for n in (side, d.cross(side).normalized()):
        blade_geo(parts, S_FEATHER, tuple(q - d * 0.02), -d, n, 0.13, 0.07, t=0.012, bones=w, bend=V(0, 0, 0), profile=(0.6, 1.0, 1.0, 0.8, 0.0))


arrow(c0 + V(0.08, 0.13, 0.12), V(0.25, 1, 0.55))
arrow(c0 + V(-0.1, 0.13, 0.0), V(-0.4, 1, 0.3), L=0.5)
arrow(bones['upperarm.r'][0].lerp(bones['upperarm.r'][1], 0.3) + V(0, 0.04, 0.06), V(-0.2, 0.7, 1), L=0.45, w={'upperarm.r': 1.0})
parts.build()

# The shared head (every human face on the rig), on the upright rest pose: all the head's parts warped together.
ground_head(rig, [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Zombie') and not o.hide_render])

# ---- Slumped: the spine and chest sagging forward, the head hanging out in front; made the rest pose ----
K.rest_pose_apply('Zombie', {'spine': 10, 'chest': 14, 'head': -6})

K.export('Zombie', OUT, 'zombie')
