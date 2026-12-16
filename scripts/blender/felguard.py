# Builds the Felsworn Legionnaire (mobs/felguard source GLB), the felguard of the demon family, in Blender, headless,
# from KayKit's Barbarian: his rig, his body, arms, legs and hands, and every one of the Adventurers' animations, kept;
# his head, hat, cape, axes, shield and mug set aside. Not slimmed: a felguard is all bulk. Then given what makes a
# Classic felguard at phone distance (reference brief: mobs/felguard/reference-brief.md on the models branch):
#   - a small horned demon's head of his own (not head.py), sunk low between huge shoulders: a heavy V-shaped brow
#     over glowing fel-green eyes, a jutting jaw in an open snarl full of fangs, a crest of three horns up from the brow;
#   - two great curved spines rising from the back behind the head, and a third, shorter, between them;
#   - bare blue skin on a great chest and arms: a slab of trapezius, pecs, biceps, and the forearms in armour;
#   - the Legion's plate in dark blood-red with gold-cream jagged trim: a huge spiked pauldron on the right shoulder,
#     a smaller one on the left, spiked vambraces, a broad belt with a demon-face buckle and hanging plates, armoured
#     thighs, spiked knee guards, flared greaves with jagged tops, and pointed sabatons;
#   - a great two-handed glaive: a long dark haft, a broad crescent axe blade with barbs, a fel rune glowing in it.
#
# Two materials: the Barbarian's colour atlas repainted (felguard), and felguard_glow (the eyes and the rune). Two
# colour variants' atlases are written too: felguard-variant-a (amber skin) and -variant-b (fel green skin).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/felguard.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/felguard.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/felguard.blend,
# <out>/felguard_texture.png and the variants' atlases.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, loft
from body import slim_body

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Felguard_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- Set aside what a felguard doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Felguard_Body'), ('Barbarian_ArmLeft', 'Felguard_ArmLeft'), ('Barbarian_ArmRight', 'Felguard_ArmRight'),
             ('Barbarian_LegLeft', 'Felguard_LegLeft'), ('Barbarian_LegRight', 'Felguard_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Felguard_Body', 'Felguard_ArmLeft', 'Felguard_ArmRight', 'Felguard_LegLeft', 'Felguard_LegRight']]

# ---- A felguard's build: long legs (bones and meshes, as dwarf.py shortens a dwarf's), the hips raised to match so
# every clip still plants his feet; a narrower waist under a broad chest ----
def apply_pose(objs):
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
LEG = 1.4  # (the upper and lower leg's length, as a share of the Barbarian's)
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
lift = (bh('upperleg.l').z - bh('foot.l').z) * (LEG - 1)
rig.data.pose_position = 'POSE'
for side in ('l', 'r'):
    rig.pose.bones[f'upperleg.{side}'].scale = (1, LEG, 1)
    rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(0, 0, lift)
apply_pose(BODY)
for side in ('l', 'r'): rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r', 'kneeIK.l', 'kneeIK.r'):
    b = rig.data.edit_bones[n]; dz = lift if 'knee' not in n else lift * 0.5
    b.head.z += dz; b.tail.z += dz
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
print('FELGUARD legs', LEG, 'lift', round(lift, 3), 'hips', tuple(round(x, 3) for x in bh('hips')), 'foot', tuple(round(x, 3) for x in bh('foot.l')))

# Slim and athletic (Steve, 2026-12-16): the shared body, slimmed a little less than a man's (S3), then muscle put
# back where an athlete has it (shoulders, arms, chest), the waist kept narrow.
slim_body(rig, BODY, dict(torso=(0.78, 0.8), limbs=0.8, hands=0.9))
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
def mid(n): return (bones[n][0] + bones[n][1]) / 2
# Bulk: big arms (biceps and forearms), a broad chest, heavy fists and feet.
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'upperarm.{s}'}, mid(f'upperarm.{s}'), 1.15)
        K.grow(o, {f'lowerarm.{s}'}, mid(f'lowerarm.{s}'), 1.12)
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.08)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.05)
    # the waist drawn in (the Barbarian's belly), the chest kept broad
    for bn, k in (('hips', 0.92), ('spine', 0.85)):
        c = bones[bn][0]; names = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            w = sum(g.weight for g in v.groups if names[g.group] == bn)
            if w <= 0: continue
            p = o.matrix_world @ v.co
            q = V(c.x + (p.x - c.x) * (1 + (k - 1) * w), c.y + (p.y - c.y) * (1 + (k - 1) * w), p.z)
            v.co = o.matrix_world.inverted() @ q
        o.data.update()
    K.grow(o, {'chest'}, bones['chest'][0] + V(0, 0.02, 0.0), 1.12)
    # the legs drawn in toward their bones (the Barbarian's baggy trousers), so the plate over them isn't a barrel
    names = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        p = o.matrix_world @ v.co; out = V(*p)
        for g in v.groups:
            bn = names[g.group]
            if bn.split('.')[0] not in ('upperleg', 'lowerleg') or g.weight <= 0: continue
            a, t = bones[bn]; d = t - a
            c = a + d * max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
            out += ((c + (p - c) * 0.75) - p) * g.weight
        v.co = o.matrix_world.inverted() @ out
    o.data.update()
# The Barbarian's great mound of neck and upper back (his mantle's bulk) brought down and in, so the shoulders slope
# from the neck as an athlete's do and the head isn't sunk in a hump (Steve 2026-12-16).
body = BODY[0]
mw, mi = body.matrix_world, body.matrix_world.inverted()
Z0 = bones['chest'][0].z + 0.17
for v in body.data.vertices:
    p = mw @ v.co
    if p.z <= Z0: continue
    t = min(1.0, (p.z - Z0) / 0.2)
    v.co = mi @ V(p.x * (1 - 0.15 * t), p.y * (1 - (0.35 if p.y > 0 else 0.2) * t), Z0 + (p.z - Z0) * 0.65)
body.data.update()
handslot_r = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

# The body's half-width and half-depth round a height (for fitting the armour round it).
def extent(z, names, dz=0.09, objs=None):
    xs, ys = [], []
    for o in objs or BODY:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if abs(p.z - z) < dz and (names is None or any(gi[g.group] in names and g.weight > 0.5 for g in v.groups)): xs.append(abs(p.x)); ys.append(p.y)
    return (max(xs), min(ys), max(ys)) if xs else (0.2, -0.15, 0.15)

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'felguard'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blot = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette, from the reference sheet: blue skin (main); the Legion's dark blood-red plate and black under-armour
# (supporting); gold-cream trim, fel-green eyes and rune (accent); dark red horns.
SKIN = dict(d=rgb(30, 44, 98), m=rgb(72, 100, 186), l=rgb(150, 180, 240))
PL_D, PL, PL_L = rgb(52, 10, 12), rgb(122, 26, 24), rgb(196, 70, 54)
BLK_D, BLK = rgb(18, 14, 16), rgb(58, 46, 48)
GOLD_D, GOLD, GOLD_L = rgb(120, 84, 34), rgb(214, 180, 104), rgb(255, 244, 200)
HORN_D, HORN, HORN_L = rgb(40, 8, 10), rgb(120, 28, 24), rgb(230, 170, 140)
STEEL_D, STEEL, STEEL_L = rgb(46, 46, 56), rgb(120, 124, 138), rgb(236, 238, 246)
TOOTH_D, TOOTH, TOOTH_L = rgb(150, 136, 100), rgb(232, 222, 190), rgb(255, 252, 238)
LEATH_D, LEATH = rgb(24, 16, 14), rgb(78, 52, 40)
FEL = (0.35, 1.0, 0.18)

S_TORSO, S_SLEEVE, S_HAND, S_FOOT = (1, 0), (1, 1), (2, 7), (2, 3)
S_STRAP, S_STRAP2, S_TROUSER, S_TRIM, S_BUCKLE = (0, 6), (0, 7), (1, 7), (1, 2), (0, 3)
S_HEAD, S_HORN, S_TOOTH, S_SKIN, S_MOUTH = (0, 0), (0, 1), (0, 2), (0, 5), (2, 0)
S_PLATE, S_GOLD, S_STEEL, S_PLATE2, S_LEATH = (1, 3), (1, 4), (1, 5), (1, 6), (2, 1)
S_BUCKLEFACE, S_GAUNT = (2, 2), (2, 4)

def paint_skin(T):
    SD, SM, SL = T['d'], T['m'], T['l']
    # (the torso painted afresh, not recoloured: the Barbarian's belt edge is drawn in his torso's swatch)
    paint(S_TORSO, lambda u, v: mix(SD * 1.1, SM, ss(0.0, 0.8, v)) * blot(0.06)); recolour(*S_SLEEVE, SD, SL * 0.95, 0.06)
    paint(S_SKIN, lambda u, v: (mix(SD, SM, ss(0.0, 0.65, v)) + (SL - SM)[None, None] * ss(0.7, 1.0, v) * 0.6) * blot(0.06))
    # The head: u from the back of the skull (0) to the face (1), v from under the jaw (0) to the crown (1); a dark
    # band under the brow (painted occlusion), a lit crown and cheekbones.
    def head_fn(u, v):
        col = mix(SD, SM, ss(0.05, 0.5, v)); col = mix(col, SL, ss(0.6, 0.95, v) * 0.35)
        col = col * (1 - 0.35 * ss(0.7, 0.85, u) * ss(0.45, 0.55, v) * (1 - ss(0.62, 0.7, v)))
        return col * blot(0.05)
    paint(S_HEAD, head_fn)
paint_skin(SKIN)
recolour(*S_STRAP, PL_D, PL, 0.06)           # the belt and harness: dark red leather
recolour(*S_STRAP2, BLK_D, BLK, 0.05)        # their darker parts: black
recolour(*S_TROUSER, BLK_D, BLK * 1.2, 0.08)  # under-armour: black
recolour(*S_TRIM, PL_D, PL, 0.08)             # the fur cuffs: red
recolour(*S_BUCKLE, GOLD_D, GOLD_L)
recolour(*S_FOOT, BLK_D, BLK, 0.05)
# The fists: armoured (dark steel gauntlets with a red sheen).
recolour(*S_HAND, BLK_D * 1.2, mix(STEEL, PL, 0.4), 0.05)
# Plate: dark blood red, lit toward the top of each piece (v), a bright worn edge at the very top, painted occlusion
# at the bottom; a faint hammered mottle.
paint(S_PLATE, lambda u, v: (mix(PL_D, PL, ss(0.0, 0.7, v)) + (PL_L - PL)[None, None] * ss(0.82, 1.0, v) * 0.7) * blot(0.08))
paint(S_PLATE2, lambda u, v: (mix(BLK_D, BLK, ss(0.0, 0.8, v)) + (PL - BLK)[None, None] * ss(0.75, 1.0, v) * 0.5) * blot(0.05))
paint(S_GOLD, lambda u, v: mix(GOLD_D, GOLD, ss(0.0, 0.6, v)) + (GOLD_L - GOLD)[None, None] * ss(0.8, 1.0, v) * 0.8)
paint(S_HORN, lambda u, v: mix(mix(HORN_D, HORN, ss(0.0, 0.55, v)), HORN_L, ss(0.78, 1.0, v)) * (1 - 0.18 * (np.abs(((v * 9) % 1) - 0.5) < 0.08) * (1 - ss(0.6, 0.8, v))))
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0, 0.5, v)) + (TOOTH_L - TOOTH)[None, None] * ss(0.75, 1, v))
paint(S_MOUTH, lambda u, v: mix(rgb(30, 4, 8), rgb(110, 24, 30), ss(0, 0.9, v)))
paint(S_STEEL, lambda u, v: mix(STEEL_D, STEEL, ss(0, 0.75, v)) * blot(0.05) + (STEEL_L - STEEL)[None, None] * ss(0.84, 0.94, v))
paint(S_LEATH, lambda u, v: mix(LEATH_D, LEATH, 0.5 + 0.5 * (np.abs(((v * 7 + u) % 1) - 0.5) < 0.3)) * blot(0.05))
paint(S_GAUNT, lambda u, v: (mix(PL_D, PL, ss(0.0, 0.6, v)) + (GOLD - PL)[None, None] * (ss(0.86, 0.9, v) + (1 - ss(0.1, 0.14, v)))) * blot(0.06))
# The buckle: a gold demon face (laid flat from the front): a gold disc, a dark red V brow and two dark eyes.
def buckle_fn(u, v):
    x, y = u - 0.5, v - 0.5
    col = mix(GOLD_D, GOLD_L, ss(-0.4, 0.5, y - x * 0.3)) * 1.0
    brow = (np.abs(y - 0.1 - np.abs(x) * 0.6) < 0.06) * (np.abs(x) < 0.32)
    eyes = (np.hypot(np.abs(x) - 0.14, y + 0.02) < 0.06)
    fang = (np.abs(np.abs(x) - 0.08) < 0.03) * (y < -0.12) * (y > -0.3)
    col = mix(col, PL_D, brow * 0.95); col = mix(col, rgb(20, 60, 10), eyes * 1.0)
    return mix(col, GOLD_L, fang * 0.9)
paint(S_BUCKLEFACE, buckle_fn)

VARIANTS = {'variant-a': dict(d=rgb(120, 60, 10), m=rgb(214, 138, 34), l=rgb(255, 214, 110)),   # amber, as the forge camps'
            'variant-b': dict(d=rgb(22, 70, 40), m=rgb(64, 156, 100), l=rgb(160, 232, 180))}   # fel green, as the anger guards'
base_px = px.copy()
for vname, T in VARIANTS.items():
    paint_skin(T)
    K.save(f'felguard_{vname}', f'{OUT}/felguard-{vname}_texture.png')
    px[:] = base_px
img = K.save('felguard_texture', f'{OUT}/felguard_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()
GLOW = K.glow('felguard_glow', FEL, 2.0)

# The chest harness strap: bare skin above the belt (a felguard's torso is bare); the boots' fur tops plate-red.
K.move_faces(bpy.data.objects['Felguard_Body'], lambda b, sw: S_TORSO if (sw in (S_STRAP, S_STRAP2, S_TRIM) and b in ('chest', 'spine')) else S_TROUSER if b in ('hips', 'upperleg.l', 'upperleg.r') else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB = {'head': 1.0}
CB = {'chest': 1.0}
NECK = bones['head'][0]
CH = bones['chest'][0]

# Muscle (Steve 2026-12-16: the pecs and shoulders looked odd): trapezius sloping from the neck down to each shoulder
# (not a hump the head sinks into), and two broad, flat pecs high on the chest, a groove between them, their outer
# edges sweeping up into the armpits.
mus = Part('Felguard_Muscle')
cx, cy0, cy1 = extent(1.1, None, 0.06, BODY[:1])
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    tube(mus, S_SKIN, [tuple(NECK + V(s * 0.05, 0.03, -0.02)), tuple(NECK + V(s * 0.13, 0.03, -0.07)), tuple(NECK + V(s * 0.21, 0.02, -0.12))],
         [0.065, 0.06, 0.05], [CB, CB, {'chest': 0.6, f'upperarm.{side}': 0.4}], sides=8, squash=(1.0, 0.7))
    ball(mus, S_SKIN, (s * 0.105, cy0 + 0.04, 1.13), (0.115, 0.05, 0.085), CB, rings=5, sides=10)
    tube(mus, S_SKIN, [(s * 0.15, cy0 + 0.05, 1.1), (s * 0.21, cy0 + 0.09, 1.15), (s * 0.24, cy0 + 0.13, 1.17)], [0.06, 0.05, 0.035], CB, sides=7)
mus.build(smooth=True)

# The head: a small demon's skull sunk low between the shoulders, a loft from the back of the skull to the face.
H0 = NECK + V(0, -0.06, 0.09)
HR = [(-0.11, 0.03, 0.06, 0.05, 0.05), (-0.08, 0.035, 0.1, 0.095, 0.09), (-0.02, 0.035, 0.12, 0.105, 0.11),
      (0.05, 0.025, 0.12, 0.09, 0.125), (0.1, 0.0, 0.1, 0.07, 0.125), (0.14, -0.03, 0.075, 0.045, 0.1)]
TIP = 0.16
head = Part('Felguard_Head')
loft(head, S_HEAD, HR, H0, HB, ns=14, back=(0, 0.15, 0.03), tip=(0, -TIP, -0.06),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.15) / (TIP + 0.15))), min(1, max(0, (p.z - (H0.z - 0.16)) / 0.3))))
tube(head, S_SKIN, [tuple(NECK + V(0, 0.04, -0.12)), tuple(NECK + V(0, 0.01, 0.0)), tuple(H0 + V(0, 0.03, -0.06))],
     [0.15, 0.13, 0.11], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
head.build(smooth=True)

face = Part('Felguard_Face')
def hp(x, fw, z): return tuple(H0 + V(x, -fw, z))
# A heavy brow in a V, the inner ends low over the eyes; high cheekbones; a jutting jaw in an open snarl.
for s in (1, -1):
    tube(face, S_SKIN, [hp(s * 0.012, 0.15, 0.025), hp(s * 0.06, 0.145, 0.06), hp(s * 0.11, 0.11, 0.08)], [0.03, 0.034, 0.022], HB, sides=7)
    ball(face, S_SKIN, hp(s * 0.085, 0.11, -0.01), (0.04, 0.04, 0.03), HB, rings=4, sides=7)
tube(face, S_SKIN, [hp(0, 0.145, 0.0), hp(0, 0.17, -0.03), hp(0, 0.18, -0.05)], [0.025, 0.028, 0.022], HB, sides=7, squash=(1.3, 0.8))
# the open maw (dark), the upper lip over it, the lower jaw below it
ball(face, S_MOUTH, hp(0, 0.15, -0.1), (0.07, 0.05, 0.04), HB, rings=4, sides=10)
tube(face, S_SKIN, [hp(0, 0.02, -0.15), hp(0, 0.1, -0.165), hp(0, 0.17, -0.15), hp(0, 0.195, -0.135)], [0.1, 0.095, 0.07, 0.0], HB, sides=10, squash=(1.15, 0.6))
# fangs: two long ones down from the upper jaw, two up from the lower, small ones between
for s in (1, -1):
    tube(face, S_TOOTH, [hp(s * 0.05, 0.165, -0.065), hp(s * 0.052, 0.175, -0.1), hp(s * 0.05, 0.175, -0.13)], [0.016, 0.011, 0.0], HB, sides=5)
    tube(face, S_TOOTH, [hp(s * 0.065, 0.165, -0.14), hp(s * 0.07, 0.18, -0.1), hp(s * 0.075, 0.18, -0.06)], [0.017, 0.012, 0.0], HB, sides=5)
    for x in (0.015, 0.032):
        tube(face, S_TOOTH, [hp(s * x, 0.18, -0.072), hp(s * x, 0.185, -0.09)], [0.008, 0.0], HB, sides=4)
# the crest: three horns up and back from the brow, the middle one the tallest, and a cheek spike each side
for x, L, w in ((0.0, 0.36, 0.05), (0.06, 0.24, 0.04), (-0.06, 0.24, 0.04)):
    p0 = V(*hp(x, 0.11, 0.08))
    tube(face, S_HORN, [tuple(p0), tuple(p0 + V(x * 0.3, 0.05, L * 0.45)), tuple(p0 + V(x * 0.6, 0.13, L * 0.8)), tuple(p0 + V(x * 0.7, 0.2, L))],
         [w, w * 0.75, w * 0.45, 0.0], HB, sides=7, v0=0.0, v1=1.0)
face.build()

# The eyes: slanted glowing fel-green slits under the brow.
eyes = Part('Felguard_Eyes', GLOW)
for s in (1, -1):
    ball(eyes, S_SKIN, hp(s * 0.052, 0.145, 0.018), (0.032, 0.014, 0.014), HB, rings=3, sides=6)
eyes.build()

# The back spines: two great curved spines up from the shoulder blades behind the head, and a shorter one between
# them, rising out of a red plate on the upper back.
spines = Part('Felguard_Spines')
BP = V(0, cy1 - 0.02, 1.16)
ball(spines, S_PLATE, tuple(BP + V(0, 0.02, 0.0)), (0.24, 0.07, 0.16), CB, rings=5, sides=10)
for x, L, w in ((0.12, 0.85, 0.075), (-0.12, 0.85, 0.075), (0.0, 0.55, 0.06)):
    p0 = BP + V(x, 0.03, 0.06)
    tube(spines, S_HORN, [tuple(p0), tuple(p0 + V(x * 0.15, 0.1, L * 0.35)), tuple(p0 + V(x * 0.3, 0.1, L * 0.7)), tuple(p0 + V(x * 0.35, 0.02, L))],
         [w, w * 0.8, w * 0.45, 0.0], CB, sides=7)
spines.build(smooth=True)

# ---- The Legion's plate ----
arm = Part('Felguard_Armour')
def spikes(part, sw, pts_dirs, L, w, bones_):
    for p, d in pts_dirs:
        d = V(*d).normalized()
        tube(part, sw, [tuple(p), tuple(p + d * L * 0.5), tuple(p + d * L)], [w, w * 0.55, 0.0], bones_, sides=5)

# Pauldrons: a huge one on the right shoulder, a smaller one on the left: each a deep dome that wraps over the
# shoulder and the top of the arm, a lower lame below it, gold bands round both, spikes out to the side and jagged
# gold teeth hanging from the lame.
def band_round(part, c, rx, ry, w, bones_, n=14):
    pts = [tuple(c + V(math.cos(2 * math.pi * i / n) * rx, math.sin(2 * math.pi * i / n) * ry, 0)) for i in range(n + 1)]
    tube(part, S_GOLD, pts, [w] * (n + 1), bones_, sides=5)
for s, k in ((-1, 1.0), (1, 0.75)):
    side = 'l' if s > 0 else 'r'
    SHL = bones[f'upperarm.{side}'][0]
    PB = {f'upperarm.{side}': 0.8, 'chest': 0.2}
    PC = SHL + V(s * 0.08 * k, 0.0, 0.03)
    ball(arm, S_PLATE, tuple(PC), (0.19 * k, 0.19 * k, 0.17 * k), PB, rings=6, sides=12)
    band_round(arm, PC + V(0, 0, -0.03 * k), 0.185 * k, 0.185 * k, 0.018, PB)
    LC = PC + V(s * 0.09 * k, 0, -0.1 * k)
    ball(arm, S_PLATE, tuple(LC), (0.15 * k, 0.17 * k, 0.1 * k), PB, rings=5, sides=12)
    band_round(arm, LC + V(0, 0, -0.04 * k), 0.14 * k, 0.16 * k, 0.016, PB)
    n_sp = 3 if k == 1.0 else 2
    for i in range(n_sp):
        a = (i - (n_sp - 1) / 2) * 0.6
        p0 = PC + V(s * 0.08 * k, math.sin(a) * 0.1 * k, 0.1 * k)
        tube(arm, S_HORN, [tuple(p0), tuple(p0 + V(s * 0.1, math.sin(a) * 0.05, 0.1 * k)), tuple(p0 + V(s * 0.26, math.sin(a) * 0.08, 0.16 * k))],
             [0.045 * k, 0.028 * k, 0.0], PB, sides=6)
    for i in range(5):
        a = math.pi * (0.2 + 0.6 * i / 4)
        p0 = LC + V(s * math.sin(a) * 0.12 * k, math.cos(a) * 0.16 * k, -0.07 * k)
        tube(arm, S_GOLD, [tuple(p0), tuple(p0 + V(s * 0.02, 0, -0.06 * k))], [0.025 * k, 0.0], PB, sides=4)

# Vambraces: red plate round each forearm, flared at the elbow with a spike back, a gold cuff at the wrist.
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    a0, a1 = bones[f'lowerarm.{side}']
    LB = {f'lowerarm.{side}': 1.0}
    d = (a1 - a0)
    tube(arm, S_GAUNT, [tuple(a0 + d * 0.08), tuple(a0 + d * 0.35), tuple(a0 + d * 0.98)], [0.13, 0.12, 0.105], LB, sides=10)
    tube(arm, S_GOLD, [tuple(a0 + d * 0.9), tuple(a0 + d * 1.02)], [0.115, 0.115], LB, sides=10)
    for ang in (-0.5, 0.0, 0.5):
        p0 = a0 + d * 0.2 + V(0, math.cos(ang) * 0.11, math.sin(ang) * 0.11)
        tube(arm, S_GOLD, [tuple(p0), tuple(p0 + V(-s * 0.04, 0.08, math.sin(ang) * 0.06))], [0.03, 0.0], LB, sides=4)
    tube(arm, S_HORN, [tuple(a0 + V(0, 0.08, 0)), tuple(a0 + V(-s * 0.06, 0.16, 0)), tuple(a0 + V(-s * 0.12, 0.22, 0.02))], [0.04, 0.025, 0.0], LB, sides=6)

# The waist plate (Steve, 2026-12-16: "a belt or something so only their pecs show"): a tall band of red plate from the
# hips up to just under the pecs, fitted ring by ring round the body, gold-rimmed top and bottom with jagged gold points
# up along its top edge, a gold chevron up the front, a gold demon-face buckle; hanging plates (a fauld) in front and
# behind and over each hip.
BZ = 0.6 + lift * 0.3    # (the plate's lower edge, over the hips)
TOPZ = 1.0               # (its top edge, under the pecs)
ZS = list(np.linspace(BZ, TOPZ, 6))
# The Barbarian's belly drawn in under it to an athlete's taper (narrow at the waist, widening to the chest), so the
# plate fitted over it makes a V, not a barrel.
EX0 = [extent(z, None, 0.07, BODY[:1]) for z in ZS]
def taper(z):
    t = min(1.0, max(0.0, (z - BZ) / (TOPZ - BZ)))
    w = 0.25 - 0.06 * ss(0.0, 0.4, t) + 0.05 * ss(0.4, 1.0, t)   # (hips, a narrow waist, the chest)
    return (w, -(0.165 + 0.035 * t), 0.155 + 0.035 * t)
body = BODY[0]
mw, mi = body.matrix_world, body.matrix_world.inverted()
for v in body.data.vertices:
    p = mw @ v.co
    if p.z < BZ - 0.06 or p.z > TOPZ + 0.03: continue
    zc = min(TOPZ, max(BZ, p.z))
    k = min(len(ZS) - 2, int((zc - BZ) / (TOPZ - BZ) * (len(ZS) - 1))); f = (zc - ZS[k]) / (ZS[k + 1] - ZS[k])
    ex = [EX0[k][j] * (1 - f) + EX0[k + 1][j] * f for j in range(3)]
    tx_, ty0_, ty1_ = taper(zc)
    edge = 1.0 if BZ <= p.z <= TOPZ else 0.5  # (eased just past the plate's edges)
    sx = 1 + (min(1.0, tx_ / ex[0]) - 1) * edge
    sy = 1 + (min(1.0, (ty0_ / ex[1]) if p.y < 0 else (ty1_ / ex[2])) - 1) * edge
    v.co = mi @ V(p.x * sx, p.y * sy, p.z)
body.data.update()
EX = [taper(z) for z in ZS]
hx, hy0, hy1 = EX[0]
print('FELGUARD waist', [tuple(round(x, 3) for x in e) for e in EX], 'chest', round(cx, 3), round(cy0, 3), round(cy1, 3))
def ring(z, rx, ry0, ry1, n=16):
    return [V(math.cos(2 * math.pi * i / n) * rx, (ry0 if math.sin(2 * math.pi * i / n) < 0 else ry1) * abs(math.sin(2 * math.pi * i / n)), z) for i in range(n)]
def wbones(z):
    t = (z - BZ) / (TOPZ - BZ)
    return {'hips': max(0.0, 0.6 - 0.6 * t), 'spine': 0.4 + 0.2 * t, 'chest': max(0.0, 0.4 * t - 0.0)}
def band(zs, exs, sw, g):
    n = 16
    rings = [ring(z, e[0] + g, e[1] - g, e[2] + g, n) for z, e in zip(zs, exs)]
    verts, faces, uvs, ws = [], [], [], []
    for k, r in enumerate(rings): verts += r; ws += [wbones(zs[k])] * n
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
            v0, v1 = k / (len(rings) - 1), (k + 1) / (len(rings) - 1)
            uvs.append([K.swatch_uv(sw, i / n, v0), K.swatch_uv(sw, (i + 1) / n, v0), K.swatch_uv(sw, (i + 1) / n, v1), K.swatch_uv(sw, i / n, v1)])
    arm.add(verts, faces, uvs, ws)
band(ZS, EX, S_PLATE, 0.03)
band([TOPZ - 0.015, TOPZ + 0.015], [EX[-1], EX[-1]], S_GOLD, 0.04)
band([BZ - 0.015, BZ + 0.02], [EX[0], EX[0]], S_GOLD, 0.04)
band([ZS[2] - 0.012, ZS[2] + 0.012], [EX[2], EX[2]], S_GOLD, 0.035)
tx, ty0, ty1 = EX[-1]
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16
    p0 = V(math.cos(a) * (tx + 0.035), (ty0 - 0.035 if math.sin(a) < 0 else ty1 + 0.035) * abs(math.sin(a)), TOPZ + 0.01)
    tube(arm, S_GOLD, [tuple(p0), tuple(p0 + V(math.cos(a) * 0.03, math.sin(a) * 0.03, 0.06))], [0.026, 0.0], wbones(TOPZ), sides=4)
# the chevron up the front: two gold bars meeting in a point under the breastbone
my = EX[3][1] - 0.04
for sgn in (1, -1):
    tube(arm, S_GOLD, [(sgn * 0.17, EX[1][1] - 0.035, ZS[1]), (sgn * 0.08, EX[3][1] - 0.04, ZS[3]), (0, EX[4][1] - 0.042, ZS[4] + 0.02)],
         [0.022, 0.022, 0.022], [wbones(ZS[1]), wbones(ZS[3]), wbones(ZS[4])], sides=5)
ball(arm, S_BUCKLEFACE, (0, hy0 - 0.05, BZ + 0.03), (0.09, 0.04, 0.09), wbones(BZ), rings=4, sides=10, front=(0, -1, 0))
for x, y, L, w, D in ((0, hy0 - 0.03, 0.3, 0.26, (0, -0.15, -1)), (0, hy1 + 0.03, 0.26, 0.28, (0, 0.2, -1))):
    blade_geo(arm, S_PLATE, (x, y, BZ - 0.01), V(*D), V(1, 0, 0), L, w, t=0.05, bones={'hips': 1.0}, bend=V(0, -0.03 if y < 0 else 0.03, 0),
              profile=(1.0, 1.0, 0.95, 0.8, 0.0))

# Thighs: red plate cuisses, a gold band and jagged gold edge at the knee; knee guards with a forward spike; flared
# greaves with jagged tops; pointed sabatons over the feet.
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    u0, u1 = bones[f'upperleg.{side}']
    l0, l1 = bones[f'lowerleg.{side}']
    lx, ly0, ly1 = extent((u0.z + u1.z) / 2, {f'upperleg.{side}'})
    rr = max(0.08, (ly1 - ly0) / 2) + 0.035
    UB = {f'upperleg.{side}': 1.0}
    LB = {f'lowerleg.{side}': 1.0}
    tube(arm, S_PLATE, [tuple(u0 + V(s * 0.02, 0, 0.0)), tuple(u0 + (u1 - u0) * 0.5 + V(s * 0.01, 0, 0)), tuple(u1 + V(0, 0, 0.03))], [rr * 1.1, rr * 1.0, rr * 0.9], UB, sides=10)
    # the tasset over the hip, gold-edged
    blade_geo(arm, S_PLATE, tuple(V(s * (hx - 0.01), -0.02, BZ + 0.02)), V(s * 0.35, -0.1, -1), V(0, 1, 0), 0.24, 0.26, t=0.05,
              bones={'hips': 0.4, f'upperleg.{side}': 0.6}, bend=V(s * 0.04, 0, 0), profile=(1.0, 1.0, 0.95, 0.8, 0.0))
    # the knee: a gold band, a spiked guard, jagged gold teeth hanging over the shin
    K0 = u1 + V(0, -rr * 0.7, 0.01)
    tube(arm, S_GOLD, [tuple(u1 + V(0, 0, 0.04)), tuple(u1 + V(0, 0, 0.065))], [rr * 1.02, rr * 1.02], UB, sides=10)
    ball(arm, S_PLATE, tuple(K0), (rr * 0.75, rr * 0.45, rr * 0.7), {f'lowerleg.{side}': 0.5, f'upperleg.{side}': 0.5}, rings=4, sides=8)
    tube(arm, S_HORN, [tuple(K0 + V(0, -rr * 0.3, 0.02)), tuple(K0 + V(0, -rr * 0.8, 0.07)), tuple(K0 + V(0, -rr * 1.1, 0.16))], [0.035, 0.022, 0.0],
         {f'lowerleg.{side}': 0.5, f'upperleg.{side}': 0.5}, sides=5)
    # the greave: flared at the top with gold jagged points standing out and up, down over the ankle
    gr = rr * 0.88
    tube(arm, S_PLATE, [tuple(l0 + V(0, 0, -0.01)), tuple((l0 + l1) / 2), tuple(l1 + V(0, 0, -0.04))], [gr * 1.15, gr * 1.0, gr * 1.02], LB, sides=10)
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        if math.sin(a) > 0.6: continue  # (none at the back of the calf)
        p0 = l0 + V(math.cos(a) * gr * 1.1, math.sin(a) * gr * 1.1, -0.02)
        tube(arm, S_GOLD, [tuple(p0), tuple(p0 + V(math.cos(a) * 0.06, math.sin(a) * 0.06, 0.08))], [0.035, 0.0], LB, sides=4)
    tube(arm, S_GOLD, [tuple(l1 + V(0, 0, -0.06)), tuple(l1 + V(0, 0, -0.035))], [gr * 1.06, gr * 1.06], LB, sides=10)
    # the sabaton: a broad, pointed plate shoe
    f0, f1 = bones[f'foot.{side}']; t1 = bones[f'toes.{side}'][1]
    FB = {f'foot.{side}': 0.6, f'toes.{side}': 0.4}
    tube(arm, S_PLATE2, [tuple(V(f0.x, f0.y + 0.07, 0.07)), tuple(V(f0.x, f1.y, 0.07)), tuple(V(f0.x, (f1.y + t1.y) / 2, 0.06)), tuple(V(f0.x, t1.y - 0.06, 0.03))],
         [gr * 0.9, gr * 0.95, gr * 0.75, 0.0], [{f'foot.{side}': 1.0}, FB, {f'toes.{side}': 1.0}, {f'toes.{side}': 1.0}], sides=8, squash=(1.0, 0.65))
arm.build()

# ---- The great glaive, in the frame of his right hand's weapon slot (+Y up the haft) ----
gl = Part('Felguard_Glaive')
rune = Part('Felguard_Rune', GLOW)
def hl(x, y, z, M=handslot_r): return tuple(M @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(gl, S_PLATE2, [hl(0, -0.55, 0), hl(0, 0.2, 0), hl(0, 1.05, 0)], [0.035, 0.035, 0.034], WB, sides=6)
tube(gl, S_LEATH, [hl(0, -0.2, 0), hl(0, 0.0, 0), hl(0, 0.2, 0)], [0.043, 0.043, 0.043], WB, sides=6)
for y in (-0.25, 0.25, 0.72):
    tube(gl, S_GOLD, [hl(0, y - 0.025, 0), hl(0, y + 0.025, 0)], [0.05, 0.05], WB, sides=6)
tube(gl, S_HORN, [hl(0, -0.55, 0), hl(0, -0.66, 0), hl(0, -0.78, 0)], [0.04, 0.028, 0.0], WB, sides=5)  # (the butt spike)
# the blade: a broad crescent out along -Z of the slot, its edge barbed (three hooks), thick at the spine
R = handslot_r.to_3x3()
c = V(*hl(0, 0.86, 0))
edge = []
for i, a in enumerate(np.linspace(-1.25, 1.3, 9)):
    r = 0.34 + (0.06 if i in (2, 5) else 0.0)
    edge.append(V(0, r * math.sin(a) * 0.9, -0.12 - r * math.cos(a) * 0.8))
outline = [V(0, -0.2, -0.02)] + edge + [V(0, 0.26, -0.02)]
verts, faces, fuv = [], [], []
for th in (0.032, -0.032):
    for i, p in enumerate(outline):
        e = 0.2 if 0 < i < len(outline) - 1 else 1.0
        verts.append(c + R @ (p + V(th * e, 0, 0)))
n = len(outline)
for side in (0, 1):
    o = side * n
    for i in range(1, n - 1):
        f = (o, o + i, o + i + 1) if side == 0 else (o, o + i + 1, o + i)
        faces.append(f); fuv.append([K.swatch_uv(S_STEEL, 0.5, 0.2), K.swatch_uv(S_STEEL, 0.2, 0.92), K.swatch_uv(S_STEEL, 0.8, 0.92)])
for i in range(n):
    a, b = i, (i + 1) % n
    faces.append((a, b, b + n, a + n)); fuv.append([K.swatch_uv(S_STEEL, 0.5, 0.9)] * 4)
gl.add(verts, faces, fuv, WB)
# the back: a curved red spike opposite the blade, and a long spear point on top
tube(gl, S_HORN, [hl(0, 0.82, 0.03), hl(0, 0.9, 0.14), hl(0, 1.02, 0.24)], [0.04, 0.026, 0.0], WB, sides=5)
tube(gl, S_STEEL, [hl(0, 1.03, 0), hl(0, 1.16, 0), hl(0, 1.32, 0)], [0.045, 0.03, 0.0], WB, sides=4)
# the fel rune: a glowing bar set in each face of the blade
for th in (0.036, -0.036):
    tube(rune, S_SKIN, [tuple(c + R @ V(th * 0.8, -0.09, -0.26)), tuple(c + R @ V(th * 0.8, 0.0, -0.3)), tuple(c + R @ V(th * 0.8, 0.12, -0.26))], [0.018, 0.02, 0.018], WB, sides=6)
gl.build(); rune.build()

K.export('Felguard', OUT, 'felguard')
