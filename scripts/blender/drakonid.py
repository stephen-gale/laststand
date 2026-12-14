# Builds the Drakonid (models/drakonid source GLB) in Blender, headless, from KayKit's Barbarian: his rig, his broad
# body, arms and legs, and every one of the Adventurers' animations, kept; his head, bear hat, cape, axes, shield and
# mug set aside. A dragonkin brute: a dragon's head on a thick neck (a short snout, a toothy jaw, glowing eyes under
# heavy brows, a crest of horns fanned back off the skull and a horn on the nose), huge round gold pauldrons banded in
# purple with a spike on each, gold bracers, a purple loincloth front and back, clawed hands and three great claws on
# each foot, a row of spikes down the back, a thick tail to the ground (on new tail bones, swaying in the clips the
# game plays), and a long glaive in both hands. Hunched: spine and chest bent forward and the head tipped back up to
# look ahead, made the rig's rest pose, so every clip plays hunched.
#
# Painted with scripts/blender/dragonkit.py's bake: the Barbarian's own meshes sorted into skin, leather and trim by
# the swatch of his colour atlas each face was on (his shirt becomes the scaled chest and pot belly with banded plates
# down the front, his boots scaled feet, his fur trim gold), then everything joined, baked and painted texel by texel.
# One material, and the eyes' glow. No shared head: a drakonid's is a dragon's.
#
#   python scripts/blender/drakonid.py <KayKit Adventurers dir> <out dir> [variant] [caster]
#                                                       (variant: black, blue; red default)
#
# With `caster`, the role variant: the Drakonid Flamecaller (drakonidcaster.glb), the same body and head under a deep
# red hood, a long tabard to the knees, small gold shoulder caps instead of the great pauldrons, an ember set glowing
# in the chest, and a staff in his right hand, a burning orb held in gold claws at its head (the glows a material of
# their own, <name>_fire_glow). He keeps back and casts fireballs (Spellcast_Shoot).
#
# Writes <out>/drakonid.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/drakonid.blend and
# <out>/Drakonid_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragonkit as K
from dragonkit import V, Part, loft, cone, build_part, join, bake_maps, paint, finish_material, glow_material, rgb

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
CASTER = 'caster' in args[2:]  # the role variant: the Flamecaller (a hood, a tabard, a staff with a burning orb)
rest = [a for a in args[2:] if a != 'caster']
VARIANT = rest[0] if rest else 'red'
NAME = ('Drakonidcaster' if CASTER else 'Drakonid') + ('' if VARIANT == 'red' else f'_{VARIANT}')
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = f'{NAME}_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
hand_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# ---- Set aside what a drakonid doesn't have ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None

# ---- The tail's bones, off the hips ----
TAIL = [(0, 0.22, 0.55), (0, 0.6, 0.4), (0, 0.95, 0.24), (0, 1.3, 0.12), (0, 1.62, 0.08)]
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
prev = 'hips'
for i in range(len(TAIL) - 1):
    b = rig.data.edit_bones.new(f'tail_{i}'); b.head = TAIL[i]; b.tail = TAIL[i + 1]; b.parent = rig.data.edit_bones[prev]; prev = b.name
bpy.ops.object.mode_set(mode='OBJECT')
segs = K.bone_segs(rig)

# ---- The Barbarian's own meshes: each face's region from the swatch of the atlas it was painted with ----
SKIN, TRIM, LEATHER = K.R_LIMB, K.R_GOLD, K.R_LEATHER
SWATCH = {(0, 0): SKIN, (1, 0): 'chest', (1, 1): 'chest', (2, 2): 'chest', (0, 1): SKIN, (0, 3): TRIM, (0, 4): TRIM,
          (1, 2): TRIM, (1, 3): TRIM, (1, 7): TRIM, (2, 0): TRIM, (2, 4): TRIM, (2, 7): TRIM, (2, 1): TRIM,
          (0, 2): LEATHER, (0, 5): LEATHER, (0, 6): LEATHER, (0, 7): LEATHER, (1, 4): LEATHER, (1, 5): LEATHER,
          (1, 6): LEATHER, (2, 3): LEATHER, (2, 5): LEATHER, (2, 6): LEATHER}
kept = []
for n in ['Barbarian_Body', 'Barbarian_ArmLeft', 'Barbarian_ArmRight', 'Barbarian_LegLeft', 'Barbarian_LegRight']:
    ob = bpy.data.objects[n]; me = ob.data
    orig = me.uv_layers[0]; orig.name = 'orig'
    par = me.uv_layers.new(name='par'); reg = me.uv_layers.new(name='reg')
    arm = 'Arm' in n
    for p in me.polygons:
        uc = sum((orig.data[li].uv for li in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        col, row = min(7, int(uc.x * 8)), min(3, int((1 - uc.y) * 4))
        r = SWATCH.get((row, col), SKIN)
        if r == 'chest': r = K.R_TRUNK if n == 'Barbarian_Body' else SKIN
        if arm:  # (his gloves: bare clawed hands)
            gw = {}
            for vi in p.vertices:
                for g in me.vertices[vi].groups: gw[ob.vertex_groups[g.group].name] = gw.get(ob.vertex_groups[g.group].name, 0) + g.weight
            if max(gw, key=gw.get).split('.')[0] in ('hand', 'wrist', 'handslot'): r = SKIN
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if arm: t = (math.atan2(co.y, co.z - 1.11) / K.TAU) % 1.0; s_ = abs(co.x) / 1.4
            else: t = (math.atan2(co.x, co.y) / K.TAU) % 1.0; s_ = co.z / 1.4
            par.data[li].uv = (s_, t); reg.data[li].uv = (r / 16 + 1 / 32, 0)
    me.uv_layers.remove(me.uv_layers['orig'])
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    ob.parent = None
    kept.append(ob)

# ---- New parts ----
X_ = Vector((1, 0, 0))
head = Part('Head', smooth=True, subdiv=True)
loft(head, [(0, 0.05, 1.12), (0, 0.04, 1.3), (0, 0.03, 1.42)], [(0.21, 0.2), (0.2, 0.19), (0.17, 0.17)], K.R_LIMB,
     ['chest', 'head'], sides=10, cap0=False, cap1=False)
# the skull and upper jaw (back of the skull to the nose), the lower jaw beneath
loft(head, [(0, 0.13, 1.5), (0, 0.0, 1.55), (0, -0.14, 1.52), (0, -0.3, 1.45), (0, -0.44, 1.41), (0, -0.52, 1.39)],
     [(0.17, 0.17), (0.21, 0.19), (0.2, 0.17), (0.14, 0.12), (0.11, 0.09), (0.05, 0.04)], K.R_HEAD, ['head'], sides=12, up=(0, 0, 1))
loft(head, [(0, -0.02, 1.38), (0, -0.2, 1.35), (0, -0.38, 1.31), (0, -0.48, 1.3)],
     [(0.15, 0.08), (0.13, 0.07), (0.1, 0.055), (0.04, 0.03)], K.R_JAW, ['head'], sides=10, up=(0, 0, 1))
sharp = Part('Spikes')
for X in (1, -1):
    # the crest: horns fanned back off the skull, longest at the top
    for (rx, ry, rz), (tx, ty, tz), r in [((0.07, -0.02, 1.64), (0.12, 0.35, 1.95), 0.05), ((0.13, 0.04, 1.6), (0.3, 0.42, 1.82), 0.045),
                                          ((0.17, 0.08, 1.53), (0.38, 0.42, 1.6), 0.04), ((0.17, 0.08, 1.44), (0.36, 0.36, 1.4), 0.035),
                                          ((0.13, 0.06, 1.36), (0.28, 0.3, 1.22), 0.03)]:
        cone(sharp, (rx * X, ry, rz), (tx * X, ty, tz), r, ['head'], region=K.R_HORN, sides=6, n=5, bend=(0, 0, 0.04))
    # heavy brows
    cone(sharp, (0.1 * X, -0.17, 1.6), (0.2 * X, -0.02, 1.68), 0.035, ['head'], region=K.R_HORN, sides=5, n=4)
    # teeth
    for f in (0.3, 0.42):
        y = -0.12 - f * 0.6
        cone(sharp, (0.1 * X, y, 1.38), (0.1 * X, y - 0.01, 1.31), 0.018, ['head'], region=K.R_TOOTH, sides=4, n=3)
        cone(sharp, (0.085 * X, y + 0.04, 1.35), (0.085 * X, y + 0.03, 1.41), 0.016, ['head'], region=K.R_TOOTH, sides=4, n=3)
    cone(sharp, (0.07 * X, -0.44, 1.37), (0.075 * X, -0.45, 1.27), 0.025, ['head'], region=K.R_TOOTH, sides=4, n=3)
cone(sharp, (0, 0.0, 1.7), (0, 0.3, 2.02), 0.06, ['head'], region=K.R_HORN, sides=6, n=5, bend=(0, 0, 0.05))
cone(sharp, (0, -0.42, 1.47), (0, -0.4, 1.6), 0.035, ['head'], region=K.R_HORN, sides=5, n=4, bend=(0, 0.03, 0))
sharp.fixed = [{'head': 1.0} for _ in sharp.cand]
# spikes down the back, and along the tail
back = Part('BackSpikes')
for y, z, h in [(0.3, 1.18, 0.2), (0.33, 1.02, 0.22), (0.33, 0.86, 0.2), (0.3, 0.7, 0.16)]:
    cone(back, (0, y, z), (0, y + h * 0.8, z + h * 0.6), 0.07, ['chest', 'spine', 'hips'], region=K.R_SPIKE, sides=4, n=4, flat=0.35, up=(0, 0, 1))
# the tail
tail = Part('Tail', smooth=True, subdiv=True)
tp, _ = K.resample([(0, 0.05, 0.62)] + TAIL, 12)
loft(tail, tp, [(0.22 * (1 - i / 11) ** 0.8 + 0.0, 0.24 * (1 - i / 11) ** 0.8) if i < 11 else 0 for i in range(12)], K.R_TRUNK,
     ['hips', 'tail_0', 'tail_1', 'tail_2', 'tail_3'], sides=10, cap0=True, cap1=False)
for i, f in enumerate((0.25, 0.42, 0.58, 0.74)):
    k = int(f * 11); c = tp[k]; d = (tp[k + 1] - tp[k - 1]).normalized(); r = 0.24 * (1 - k / 11) ** 0.8
    root = c + Vector((0, 0, 1)) * r * 0.8
    cone(back, root, root + Vector((0, 0, 1)) * (0.14 - i * 0.02) + d * 0.08, 0.05 - i * 0.006, ['tail_0', 'tail_1', 'tail_2', 'tail_3'],
         region=K.R_SPIKE, sides=4, n=3, flat=0.35, up=tuple(d))
# pauldrons (each a great gold dome with a purple band and a spike), bracers, and the loincloth
gear = Part('Gear', smooth=True, subdiv=True)
cloth = Part('Cloth', smooth=True)
pspikes = Part('PauldronSpikes')
PS = 0.68 if CASTER else 1.0  # (the caster's shoulder caps are smaller)
loft(gear, [(0.17, 0, 1.22), (0.24, 0, 1.25), (0.38, 0, 1.27), (0.5, 0, 1.23), (0.55, 0, 1.18)],
     [0, (0.25 * PS, 0.22 * PS), (0.3 * PS, 0.27 * PS), (0.26 * PS, 0.22 * PS), 0], K.R_GOLD, ['upperarm.l', 'chest'], sides=12, up=(0, 0, 1))
loft(gear, [(0.44, 0, 1.24), (0.5, 0, 1.22)], [(0.29 * PS, 0.26 * PS), (0.27 * PS, 0.24 * PS)], K.R_CLOTH, ['upperarm.l'], sides=12, up=(0, 0, 1))
if not CASTER:
    cone(pspikes, (0.36, 0, 1.5), (0.5, 0.05, 1.78), 0.06, ['upperarm.l'], region=K.R_HORN, sides=5, n=4, bend=(0.04, 0, 0))
else:
    cone(pspikes, (0.38, 0, 1.4), (0.46, 0.02, 1.55), 0.04, ['upperarm.l'], region=K.R_HORN, sides=5, n=3)
loft(gear, [(0.5, 0, 1.11), (0.6, 0, 1.11), (0.7, 0, 1.11)], [(0.13, 0.13), (0.14, 0.14), (0.125, 0.125)], K.R_GOLD,
     ['lowerarm.l'], sides=8, up=(0, 0, 1))
pspikes.fixed = [{'upperarm.l': 1.0} for _ in pspikes.cand]
for yy in (-1, 1):
    if CASTER:  # a tabard: wider, from the chest to the knees, front and back
        loft(cloth, [(0, 0.3 * yy, 1.0), (0, 0.33 * yy, 0.7), (0, 0.38 * yy, 0.45), (0, 0.38 * yy, 0.2)],
             [(0.2, 0.03), (0.22, 0.03), (0.23, 0.03), (0.22, 0.025)], K.R_CLOTH, ['chest', 'hips'] if yy < 0 else ['hips'], sides=6, up=(0, -yy, 0))
    else:
        loft(cloth, [(0, 0.32 * yy, 0.6), (0, 0.38 * yy, 0.4), (0, 0.36 * yy, 0.16)], [(0.2, 0.03), (0.19, 0.03), (0.17, 0.025)],
             K.R_CLOTH, ['hips'], sides=6, up=(0, -yy, 0))
if CASTER:
    # the hood: an arch of cloth over the skull from cheek to cheek, deep front to back, and its drape down the neck
    arch = [(0.19, 0.06, 1.33), (0.24, 0.06, 1.52), (0.19, 0.05, 1.7), (0.0, 0.04, 1.79), (-0.19, 0.05, 1.7), (-0.24, 0.06, 1.52), (-0.19, 0.06, 1.33)]
    loft(cloth, arch, [(0.035, 0.18), (0.045, 0.23), (0.05, 0.25), (0.05, 0.26), (0.05, 0.25), (0.045, 0.23), (0.035, 0.18)],
         K.R_CLOTH, ['head'], sides=8, up=(0, 1, 0))
    loft(cloth, [(0, 0.2, 1.7), (0, 0.3, 1.45), (0, 0.3, 1.2), (0, 0.27, 1.02)], [(0.2, 0.1), (0.24, 0.09), (0.26, 0.06), (0.2, 0.03)],
         K.R_CLOTH, ['head', 'chest'], sides=8, up=(0, 1, 0))
cloth.fixed = [({'hips': 1.0} if c == ['hips'] else None) for c in cloth.cand]
# claws: three on each foot and a spur at the heel, three on each hand
claws = Part('Claws')
for dx in (-0.07, 0, 0.07):
    cone(claws, (0.17 + dx, -0.22, 0.09), (0.17 + dx * 1.3, -0.4, 0.0), 0.04, ['toes.l'], region=K.R_HORN, sides=5, n=4, bend=(0, 0, 0.04))
    cone(claws, (0.9, -0.04 + dx * 0.7, 1.11), (1.02, -0.06 + dx, 1.06), 0.022, ['hand.l'], region=K.R_HORN, sides=4, n=3)
cone(claws, (0.17, 0.1, 0.12), (0.17, 0.26, 0.02), 0.035, ['foot.l'], region=K.R_HORN, sides=5, n=3)
claws.fixed = [{c[0]: 1.0} for c in claws.cand]
# the glaive, built in the frame of the right hand's weapon slot (its +Y along the haft)
def hl(x, y, z): return tuple(hand_mw @ Vector((x, y, z)))
HZ = tuple((hand_mw.to_3x3() @ Vector((0, 0, 1))).normalized())
glaive = Part('Glaive')
fire = Part('Fire')
if CASTER:
    # the staff: a dark haft banded in gold, three gold claws at its head round a burning orb (the head along the
    # slot's +Y: held out ahead, levelled at his foe, as the Rage Talon's fire-tongues hold theirs)
    loft(glaive, [hl(0, -0.7, 0), hl(0, 0.1, 0), hl(0, 0.95, 0)], [0.03, 0.035, 0.04], K.R_WOOD, ['hand.r'], sides=6, up=HZ)
    loft(glaive, [hl(0, -0.75, 0), hl(0, -0.69, 0)], [0.045, 0.045], K.R_GOLD, ['hand.r'], sides=6, up=HZ)
    loft(glaive, [hl(0, 0.92, 0), hl(0, 1.0, 0), hl(0, 1.06, 0)], [0.05, 0.065, 0.055], K.R_GOLD, ['hand.r'], sides=6, up=HZ)
    for a in (0, 120, 240):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cone(glaive, hl(0.05 * ca, 1.04, 0.05 * sa), hl(0.06 * ca, 1.38, 0.06 * sa), 0.035, ['hand.r'], region=K.R_GOLD, sides=5, n=5,
             bend=tuple(hand_mw.to_3x3() @ Vector((0.09 * ca, 0, 0.09 * sa))))
    orb = Vector(hl(0, 1.22, 0)); ax = Vector(hl(0, 1.0, 0)) - Vector(hl(0, 0, 0))
    ax.normalize()
    loft(fire, [orb + ax * 0.11, orb + ax * 0.07, orb, orb - ax * 0.07, orb - ax * 0.11],
         [0, (0.075, 0.075), (0.11, 0.11), (0.075, 0.075), 0], K.R_GOLD, ['hand.r'], sides=10, up=HZ)
    cone(fire, orb + ax * 0.06, orb + ax * 0.26, 0.07, ['hand.r'], region=K.R_GOLD, sides=6, n=4, up=HZ)
    # the ember in his chest
    loft(fire, [(0, -0.33, 1.12), (0, -0.37, 1.12), (0, -0.39, 1.12)], [(0.07, 0.09), (0.06, 0.08), 0], K.R_GOLD, ['chest'], sides=8, up=(0, 0, 1))
    fire.fixed = [{c[0]: 1.0} for c in fire.cand]
if not CASTER:
  loft(glaive, [hl(0, -0.75, 0), hl(0, 0.2, 0), hl(0, 1.05, 0)], [0.035, 0.035, 0.035], K.R_WOOD, ['hand.r'], sides=6, up=HZ)
  loft(glaive, [hl(0, 1.0, 0), hl(0, 1.08, 0), hl(0, 1.12, 0)], [0.06, 0.07, 0.05], K.R_GOLD, ['hand.r'], sides=6, up=HZ)
  loft(glaive, [hl(0, -0.8, 0), hl(0, -0.74, 0)], [0.05, 0.05], K.R_GOLD, ['hand.r'], sides=6, up=HZ)
  cone(glaive, hl(0, 1.08, 0.02), hl(0, 1.75, 0.14), 0.17, ['hand.r'], region=K.R_STEEL, sides=6, n=6, flat=0.18, up=HZ,
       bend=tuple(hand_mw.to_3x3() @ Vector((0, 0, 0.16))))
  cone(glaive, hl(0, 1.12, -0.03), hl(0, 1.32, -0.2), 0.05, ['hand.r'], region=K.R_STEEL, sides=4, n=3, flat=0.3, up=HZ)
glaive.fixed = [{'hand.r': 1.0} for _ in glaive.cand]

tmp = bpy.data.materials.new('tmp')
obs = []
for part, both in [(head, False), (sharp, False), (back, False), (tail, False), (gear, True), (cloth, False), (pspikes, True), (claws, True), (glaive, False)]:
    obs.append(build_part(part, rig, segs, tmp, False))
    if both: obs.append(build_part(part, rig, segs, tmp, True))
body = join(kept + obs, f'{NAME}_Body')
body.parent = rig
for m in list(body.modifiers): body.modifiers.remove(m)
body.modifiers.new('Armature', 'ARMATURE').object = rig
P = dict(eye=((0.15, -0.21, 1.55), (0.04, 0.055, 0.032), 0.55, Matrix.Rotation(-0.55, 3, 'Z')))  # (the matrix: slit pupils)
EYES = {'red': (1.0, 0.8, 0.15), 'black': (1.0, 0.45, 0.1), 'blue': (0.5, 0.95, 1.0)}
eye = K.eyes(NAME, P, rig, glow_material(NAME, EYES[VARIANT], 1.6), segs)
eye.parent = rig; eye.modifiers.new('Armature', 'ARMATURE').object = rig
glows = [eye]
if CASTER:
    fm = bpy.data.materials.new(f'{NAME}_fire_glow'); fm.use_nodes = True
    b_ = fm.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = (1.0, 0.55, 0.12, 1)
    b_.inputs['Emission Color'].default_value = (1.0, 0.5, 0.1, 1); b_.inputs['Emission Strength'].default_value = 2.5
    flame = build_part(fire, rig, segs, fm); flame.name = f'{NAME}_Fire'
    for m in list(flame.modifiers): flame.modifiers.remove(m)
    for n_ in ('par', 'reg'): flame.data.uv_layers.remove(flame.data.uv_layers[n_])
    flame.parent = rig; flame.modifiers.new('Armature', 'ARMATURE').object = rig
    glows.append(flame)

# ---- Hunched, made the rest pose ----
rig.data.pose_position = 'POSE'
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3()
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(deg), 3, 'X') @ M).to_quaternion()
bend('spine', 9); bend('chest', 10); bend('head', -17)
bpy.context.view_layer.update()
for ob in [body] + glows:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')

# ---- The texture ----
PALETTES = {
    'red': dict(main=rgb(178, 40, 30), light=rgb(220, 86, 52), dark=rgb(84, 16, 16), belly=rgb(238, 176, 102),
                belly_d=rgb(170, 96, 52), horn=rgb(232, 214, 172), horn_d=rgb(66, 34, 24), horn_l=rgb(255, 248, 222),
                tooth=rgb(252, 246, 224), tooth_d=rgb(200, 180, 130), spike=rgb(240, 150, 70), spike_d=rgb(96, 18, 16),
                mouth=rgb(84, 12, 16), mem=rgb(0, 0, 0), mem_l=rgb(0, 0, 0), mem_d=rgb(0, 0, 0),
                gold=rgb(248, 196, 74), gold_d=rgb(120, 70, 22), cloth=rgb(128, 34, 96), cloth_d=rgb(56, 14, 46),
                leather=rgb(110, 66, 40), leather_d=rgb(46, 26, 18), wood=rgb(96, 60, 34), wood_d=rgb(44, 26, 16),
                steel=rgb(226, 232, 240), steel_d=rgb(104, 112, 126)),
    # The black (the Death Talon of Blackwing Lair): charcoal scales, a dull tan belly, red cloth.
    'black': dict(main=rgb(58, 46, 44), light=rgb(100, 82, 74), dark=rgb(24, 18, 18), belly=rgb(196, 150, 100),
                  belly_d=rgb(120, 82, 50), horn=rgb(226, 208, 166), horn_d=rgb(40, 26, 22), horn_l=rgb(255, 244, 216),
                  tooth=rgb(250, 244, 220), tooth_d=rgb(190, 170, 120), spike=rgb(200, 110, 60), spike_d=rgb(40, 22, 20),
                  mouth=rgb(90, 16, 12), mem=rgb(0, 0, 0), mem_l=rgb(0, 0, 0), mem_d=rgb(0, 0, 0),
                  gold=rgb(240, 186, 70), gold_d=rgb(110, 62, 20), cloth=rgb(150, 30, 26), cloth_d=rgb(66, 12, 12),
                  leather=rgb(100, 60, 38), leather_d=rgb(40, 24, 16), wood=rgb(90, 56, 32), wood_d=rgb(40, 24, 14),
                  steel=rgb(220, 226, 236), steel_d=rgb(96, 104, 118)),
    # The blue (the Azure enforcers): cobalt, pale belly, orange cloth.
    'blue': dict(main=rgb(52, 104, 200), light=rgb(110, 160, 236), dark=rgb(22, 40, 104), belly=rgb(226, 236, 250),
                 belly_d=rgb(140, 166, 206), horn=rgb(240, 236, 220), horn_d=rgb(40, 50, 90), horn_l=rgb(255, 255, 244),
                 tooth=rgb(252, 252, 244), tooth_d=rgb(190, 190, 170), spike=rgb(170, 214, 255), spike_d=rgb(30, 46, 120),
                 mouth=rgb(60, 14, 30), mem=rgb(0, 0, 0), mem_l=rgb(0, 0, 0), mem_d=rgb(0, 0, 0),
                 gold=rgb(236, 230, 240), gold_d=rgb(90, 100, 130), cloth=rgb(214, 108, 40), cloth_d=rgb(110, 44, 16),
                 leather=rgb(110, 66, 40), leather_d=rgb(46, 26, 18), wood=rgb(96, 60, 34), wood_d=rgb(44, 26, 16),
                 steel=rgb(226, 232, 240), steel_d=rgb(104, 112, 126)),
}
PAL = dict(PALETTES[VARIANT])
if CASTER:  # the Flamecaller's hood and tabard: deep red (the red), black (the black's), violet (the blue's)
    PAL['cloth'], PAL['cloth_d'] = {'red': (rgb(176, 26, 28), rgb(74, 8, 12)), 'black': (rgb(40, 32, 34), rgb(14, 10, 12)),
                                    'blue': (rgb(110, 60, 170), rgb(46, 20, 80))}[VARIANT]
maps = bake_maps(body, 1024)
col = paint(maps, PAL, dict(plates=14, belly_from=0.3, belly_to=0.86, scale_rows=26, scale_cols=14))
mat = finish_material(NAME, col, 1024, OUT)
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
for ob in [body] + glows: ob.modifiers.new('Armature', 'ARMATURE').object = rig
print('DRAKONID UV', [l.name for l in body.data.uv_layers], 'triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in [body] + glows))

# ---- The tail's sway, keyed into the clips the game plays ----
poser = K.Poser(rig)
rig.animation_data_create()
Z_, X_ax = (0, 0, 1), (1, 0, 0)
def key_tail(clip, fn):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(4, int(round((f1 - f0) / 2)))
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n; t = k / n
        for i in range(len(TAIL) - 1):
            pb = rig.pose.bones[f'tail_{i}']; side, lift = fn(i, t)
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = poser.q(f'tail_{i}', [(Z_, side), (X_ax, lift)])
            pb.keyframe_insert('rotation_quaternion', frame=fr)
sway = lambda amp, cyc=1: (lambda i, t: (amp * (0.5 + 0.2 * i) * math.sin(K.TAU * t * cyc - i * 0.8), 0))
for c in ('Idle', '2H_Melee_Idle'): key_tail(c, sway(0.07))
key_tail('Running_A', sway(0.14))
key_tail('2H_Melee_Attack_Chop', lambda i, t: (0.18 * (0.4 + 0.15 * i) * math.sin(math.pi * t) * math.sin(K.TAU * t - i * 0.6), -0.05 * math.sin(math.pi * t)))
key_tail('Spellcast_Shoot', lambda i, t: (0.1 * (0.4 + 0.15 * i) * math.sin(math.pi * t), -0.04 * math.sin(math.pi * t)))
key_tail('Hit_A', lambda i, t: (0.2 * math.sin(math.pi * t) * (0.4 + 0.1 * i), 0.04 * math.sin(math.pi * t)))
key_tail('Death_A', lambda i, t: (0.15 * (0.3 + 0.1 * i) * min(1.0, t * 1.6), -0.1 * min(1.0, t * 1.5)))
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
rig.data.pose_position = 'POSE'

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME.lower()}.blend')
K.export(rig, [body] + glows, f'{OUT}/{NAME.lower()}.glb')
