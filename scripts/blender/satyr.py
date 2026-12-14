# Builds the Shadehorn satyrs (models/satyr, satyrcaster and satyrrogue source GLBs) in Blender, headless, from
# KayKit's Barbarian: his rig, body, arms, head (and its beard) and belt, and every one of the Adventurers'
# animations, kept; his hat, cape, axes, shield, mug and legs set aside. As the Classic satyrs (reference brief:
# mobs/satyr/reference-brief.md on the models branch), every role is the same corrupted elf:
#   - legs a third longer (the bones too, the hips raised to match, so every clip still plants his hooves), built anew
#     as goat legs: shaggy fur thighs, the knee forward, the hock back, thin cannons and big pale cloven hooves under
#     a fringe of fur;
#   - the shared slim body (scripts/blender/body.py) and the shared grounded head (scripts/blender/head.py), its eyes
#     glowing, its beard pulled into a long goatee; two tall ridged ibex horns up and back from the brow, banded pale
#     and dark; long elf ears swept out and back; a mane down the back of the neck;
#   - big clawed hands, fur tufts at the shoulders, elbows and forearms, a hide loincloth on the Barbarian's belt, and
#     a long tail ending in a tuft;
#   - a prowling hunch (spine and chest forward, head back up), made the rest pose.
# The role picks the palette and what he carries:
#   ravager       crimson skin, maroon-brown fur: bare claws                                   -> satyr.glb
#   hellcaller    violet skin, deep purple fur: hellfire in his left hand, glowing eyes          -> satyrcaster.glb
#   nightstalker  slate-blue skin, ochre fur, a dark leather wrap: a curved dagger in each hand -> satyrrogue.glb
# One material plus the glow: the Barbarian's colour atlas, repainted (gnollkit's painter and part builders).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/satyr.py <KayKit Adventurers dir> <out dir> [ravager|hellcaller|nightstalker]
#
# Writes <out>/<name>.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/<name>.blend and
# <out>/<name>_texture.png; the ravager also writes two colour variants' atlases (satyr-variant-a/-b_texture.png).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab
from body import slim_body, BODY as SLIM
from head import ground_head, HEAD

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
ROLE = args[2] if len(args) > 2 else 'ravager'
NAME = {'ravager': 'satyr', 'hellcaller': 'satyrcaster', 'nightstalker': 'satyrrogue'}[ROLE]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Satyr_Rig'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a satyr doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere',
          'Barbarian_LegLeft', 'Barbarian_LegRight']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for a, b in [('Barbarian_Body', 'Satyr_Body'), ('Barbarian_ArmLeft', 'Satyr_ArmLeft'), ('Barbarian_ArmRight', 'Satyr_ArmRight'),
             ('Barbarian_Head', 'Satyr_Head')]:
    bpy.data.objects[a].name = b
BASE = [bpy.data.objects[n] for n in ['Satyr_Body', 'Satyr_ArmLeft', 'Satyr_ArmRight', 'Satyr_Head']]

mat = bpy.data.materials['barbarian_texture']; mat.name = NAME
px = K.setup(rig, bpy.data.images['barbarian_texture'], mat)
SW, SH = K.SW, K.SH
def mot(a=0.06): return K.blotch(SH, SW, amt=a)
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local

# ---- Long legs: the upper and lower leg bones lengthened, the hips (and everything above) raised to match ----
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

LEG = float(os.environ.get('SATYR_LEG', '1.45'))
rise = (bh('upperleg.l').z - bh('foot.l').z) * (LEG - 1)
rig.data.pose_position = 'POSE'
for side in ('l', 'r'):
    rig.pose.bones[f'upperleg.{side}'].scale = (1, LEG, 1)
    rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(0, 0, rise)
apply_pose(BASE)
for side in ('l', 'r'): rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r', 'kneeIK.l', 'kneeIK.r'):
    b = rig.data.edit_bones[n]; dz = rise if 'knee' not in n else rise * 0.5
    b.head.z += dz; b.tail.z += dz
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- The shared slim body and head; big clawed hands and long forearms ----
slim_body(rig, BASE)
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BASE[:3]:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, B[f'wrist.{s}'][0], 1.45)
        K.grow(o, {f'lowerarm.{s}'}, (B[f'lowerarm.{s}'][0] + B[f'lowerarm.{s}'][1]) / 2, 1.12)
ground_head(rig, BASE, dict(HEAD, ear=0.01))  # (his own long ears replace KayKit's)
for o in BASE: o.data.update()

# ---- Palettes ----
PALETTES = {
    'ravager': dict(skin=(rgb(96, 20, 22), rgb(214, 70, 60)), fur=(rgb(40, 20, 16), rgb(112, 58, 40), rgb(170, 104, 70)),
                    hair=(rgb(30, 8, 10), rgb(120, 26, 26)), cloth=(rgb(50, 34, 26), rgb(118, 88, 60)), eye=rgb(255, 196, 60)),
    'hellcaller': dict(skin=(rgb(58, 34, 110), rgb(150, 116, 222)), fur=(rgb(30, 14, 44), rgb(86, 44, 112), rgb(146, 96, 176)),
                       hair=(rgb(20, 10, 30), rgb(84, 40, 110)), cloth=(rgb(60, 20, 14), rgb(150, 50, 30)), eye=rgb(255, 130, 30)),
    'nightstalker': dict(skin=(rgb(34, 60, 110), rgb(104, 156, 214)), fur=(rgb(90, 60, 14), rgb(186, 140, 50), rgb(236, 200, 110)),
                         hair=(rgb(20, 30, 54), rgb(60, 90, 140)), cloth=(rgb(22, 20, 26), rgb(66, 58, 70)), eye=rgb(160, 230, 255)),
}
VARIANTS = {  # (the ravager's colour variants: as the Classic clans, blue and gold, and pink and white)
    'variant-a': dict(skin=(rgb(40, 54, 130), rgb(110, 140, 236)), fur=(rgb(96, 70, 20), rgb(200, 160, 60), rgb(240, 214, 130)),
                      hair=(rgb(60, 40, 10), rgb(170, 130, 50)), cloth=(rgb(50, 34, 26), rgb(118, 88, 60)), eye=rgb(255, 196, 60)),
    'variant-b': dict(skin=(rgb(150, 110, 140), rgb(250, 230, 240)), fur=(rgb(110, 20, 70), rgb(210, 70, 140), rgb(250, 150, 200)),
                      hair=(rgb(110, 20, 70), rgb(220, 90, 160)), cloth=(rgb(50, 34, 26), rgb(118, 88, 60)), eye=rgb(255, 196, 60)),
}
LEATHER_D, LEATHER = rgb(40, 26, 18), rgb(110, 72, 44)
BRASS_D, BRASS, BRASS_L = rgb(100, 66, 22), rgb(200, 150, 60), rgb(255, 226, 140)
HOOF_D, HOOF, HOOF_L = rgb(120, 104, 84), rgb(222, 210, 184), rgb(250, 246, 232)
HORN_D, HORN, HORN_L = rgb(44, 32, 30), rgb(120, 96, 80), rgb(226, 212, 186)
CLAW_D, CLAW = rgb(30, 24, 22), rgb(226, 214, 190)
STEEL_D, STEEL, STEEL_L = rgb(50, 56, 66), rgb(140, 150, 166), rgb(230, 236, 244)

# Swatches: the Barbarian's own (head skin, hair, eyes, buckle, strap, belt, tunic, sleeves, fur trim, gloves), and new
# ones for the new parts.
S_SKIN, S_HAIR, S_EYE, S_BUCKLE, S_STRAP, S_BELT = (0, 0), (0, 1), (0, 2), (0, 3), (0, 6), (0, 7)
S_SHIRT, S_SLEEVE, S_TRIM, S_GLOVE = (1, 0), (1, 1), (1, 2), (2, 7)
S_FUR, S_TUFT, S_HOOF, S_HORN, S_CLAW, S_CLOTH, S_MANE, S_STEEL, S_LEATHER, S_WRAP = (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2), (2, 4)

def paint_atlas(P):
    SD, SL = P['skin']; FD, FM, FL = P['fur']; HD, HL = P['hair']; CD, CL = P['cloth']
    K.recolour(*S_SKIN, SD, SL, 0.05)
    K.recolour(*S_SHIRT, SD, SL, 0.05)       # (the bare chest and belly)
    K.recolour(*S_SLEEVE, SD, SL, 0.05)      # (bare arms)
    K.recolour(*S_GLOVE, SD * 0.9, SL * 0.95, 0.05)  # (bare hands)
    K.recolour(*S_HAIR, HD, HL)
    K.recolour(*S_TRIM, FD, FL, 0.1)
    K.recolour(*S_STRAP, LEATHER_D, LEATHER, 0.06); K.recolour(*S_BELT, LEATHER_D * 0.8, LEATHER * 0.85, 0.06)
    K.recolour(*S_BUCKLE, BRASS_D, BRASS_L)
    K.paint(S_EYE, lambda u, v: mix(P['eye'] * 0.8, rgb(255, 255, 230), ss(0.5, 1, v) * 0.6))
    # fur: shaggy locks running down it, dark between them, lit along their middles
    def fur(u, v):
        strands = 0.5 + 0.5 * np.sin(u * 2 * np.pi * 6 + np.sin(v * 7) * 1.2)
        col = mix(FD, FM, ss(0.0, 0.7, v) * 0.6 + 0.4 * strands)
        return (col + (FL - FM)[None, None] * (strands > 0.8) * ss(0.3, 1.0, v) * 0.6) * mot(0.06)
    K.paint(S_FUR, fur)
    K.paint(S_TUFT, lambda u, v: (mix(FD, FM, ss(0.0, 0.5, v)) + (FL - FM)[None, None] * ss(0.6, 1.0, v) * 0.7) * (1 - 0.3 * ss(0.4, 1, np.abs(u - 0.5) * 2)))
    K.paint(S_MANE, lambda u, v: (mix(HD, HL, ss(0.0, 0.8, v)) + 0.12 * (0.5 + 0.5 * np.sin(u * 2 * np.pi * 5))) * (1 - 0.3 * ss(0.4, 1, np.abs(u - 0.5) * 2)))
    K.paint(S_HOOF, lambda u, v: mix(HOOF_D, HOOF, ss(0.0, 0.7, v)) + (HOOF_L - HOOF)[None, None] * ss(0.8, 0.95, v) * 0.8)
    # the horns: banded ridges (pale crests, dark furrows), dark at the root, pale at the tips
    K.paint(S_HORN, lambda u, v: mix(mix(HORN_D, HORN, ss(0.0, 0.5, v)), HORN_L, ss(0.55, 1.0, v))
            * (0.72 + 0.28 * ss(0.3, 0.7, np.abs(((v * 11) % 1) - 0.5) * 2)))
    K.paint(S_CLAW, lambda u, v: mix(CLAW_D, CLAW, ss(0.1, 0.9, v)))
    K.paint(S_CLOTH, lambda u, v: mix(CD, CL, ss(0.0, 0.8, v)) * mot(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2)))
    K.paint(S_STEEL, lambda u, v: mix(STEEL_D, STEEL, ss(0.0, 0.7, v)) + (STEEL_L - STEEL)[None, None] * ss(0.82, 0.95, v))
    K.paint(S_LEATHER, lambda u, v: mix(LEATHER_D, LEATHER, ss(0, 0.8, v)) * mot(0.06))
    K.paint(S_WRAP, lambda u, v: mix(CD, CL, ss(0, 0.8, v)) * (0.8 + 0.2 * ss(0.3, 0.6, np.abs(((v * 8) % 1) - 0.5) * 2)))
    return K.px

P = PALETTES[ROLE]
if ROLE == 'ravager':
    for vname, VP in VARIANTS.items():
        base = px.copy(); paint_atlas(VP); K.save(f'satyr_{vname}', f'{OUT}/satyr-{vname}_texture.png'); px[:] = base
paint_atlas(P)
img = K.save(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# ---- The eyes glow: the head's eye faces onto a second, glowing material ----
glow = K.glow(f'{NAME}_glow', tuple(float(x) for x in P['eye']), 0.8)
headm = bpy.data.objects['Satyr_Head']
headm.data.materials.append(glow)
uvl = headm.data.uv_layers.active.data
def swatch_of(p):
    u = sum(uvl[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvl[i].uv.y for i in p.loop_indices) / p.loop_total
    return (3 - int(v * 4), int(u * 8))
eyes, hair = [], []
for p in headm.data.polygons:
    s = swatch_of(p)
    if s == S_EYE: p.material_index = 1; eyes.append(headm.matrix_world @ p.center)
    if s == S_HAIR: hair.append(headm.matrix_world @ p.center)

# ---- Measured: the head and its features (after the reshaping) ----
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv); HBOT = min(p.z for p in hv)
HFRONT = min(p.y for p in hv); HBACK = max(p.y for p in hv); HX = max(p.x for p in hv)
EYE_Z = sum(p.z for p in eyes) / len(eyes); EYE_Y = min(p.y for p in eyes); EYE_X = max(abs(p.x) for p in eyes)
CHIN = min((p for p in hair if abs(p.x) < 0.05), key=lambda p: p.z, default=V(0, EYE_Y, HBOT))
print('SATYR head', round(HBOT, 3), round(HTOP, 3), 'front', round(HFRONT, 3), 'back', round(HBACK, 3), 'x', round(HX, 3),
      'eyes', round(EYE_X, 3), round(EYE_Y, 3), round(EYE_Z, 3), 'chin', tuple(round(x, 3) for x in CHIN))
for n in ('hips', 'spine', 'chest', 'head', 'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l'):
    print('  bone', n, tuple(round(x, 3) for x in bh(n)))

HB = {'head': 1.0}
CB = {'chest': 1.0}

# ---- The horns: tall ridged ibex horns, from the brow up and back in a long curve, the tips flaring out ----
horns = Part('Satyr_Horns_L')
hz = HTOP - 0.06; hy = EYE_Y + 0.07
p0 = V(0.07, hy, hz)
pts = [p0, p0 + V(0.02, 0.02, 0.12), p0 + V(0.05, 0.08, 0.26), p0 + V(0.08, 0.18, 0.37), p0 + V(0.12, 0.31, 0.42),
       p0 + V(0.17, 0.43, 0.4), p0 + V(0.22, 0.5, 0.33)]
tube(horns, S_HORN, [tuple(p) for p in pts], [0.06, 0.056, 0.05, 0.043, 0.034, 0.022, 0.0], HB, sides=8)
horns.build(smooth=True); horns.build(mirror=True, smooth=True)

# ---- Ears: long, pointed, swept out and back (an elf's, longer) ----
ears = Part('Satyr_Ears_L')
er = V(HX - 0.03, EYE_Y + 0.16, EYE_Z - 0.01)
blade_geo(ears, S_SKIN, tuple(er), V(1, 0.75, 0.42), V(0, 0.3, 1), 0.36, 0.13, t=0.045, bones=HB,
          bend=V(0, 0.04, 0.04), profile=(0.9, 1.0, 0.75, 0.45, 0.0))
ears.build(); ears.build(mirror=True)

# ---- Hair: a great mane from the crown falling down the back and over the shoulders, a crest swept back from the
# brow, and a long full beard (the Classic satyrs are shaggy: hair to the middle of the back, beard to the chest) ----
mane = Part('Satyr_Mane')
hr = np.random.default_rng(5)
def lock(root, D, L, r, w0, w1, droop=0.5, sw=S_MANE):
    """A thick lock of hair: a tapered tube from root along D, sagging, its weights blended root to tip."""
    D = V(*D).normalized(); root = V(*root)
    pts = [root + D * (L * t) + V(0, 0, -droop) * (L * t * t) for t in (0, 0.33, 0.66, 1.0)]
    ws = [{k: w0.get(k, 0) * (1 - t) + w1.get(k, 0) * t for k in set(w0) | set(w1)} for t in (0, 0.33, 0.66, 1.0)]
    tube(mane, sw, [tuple(p) for p in pts], [r, r * 0.95, r * 0.75, 0.0], ws, sides=5)
BACKW = {'head': 0.3, 'chest': 0.7}
for i in range(11):  # down the back: from the crown and the back of the skull to between the shoulder blades
    a = (i - 5) / 5 + hr.uniform(-0.06, 0.06)
    root = V(a * 0.2, HBACK - 0.12 + 0.04 * (1 - abs(a)), HTOP - 0.12 - 0.12 * abs(a))
    lock(tuple(root), (a * 0.35, 0.55, -1), 0.62 + hr.uniform(-0.06, 0.08) - 0.12 * abs(a), 0.07, HB, BACKW, droop=0.25)
for s_ in (1, -1):  # over the shoulders: locks from behind the ears falling forward onto the chest's sides
    for k in range(3):
        root = V(s_ * (HX - 0.08 - 0.03 * k), EYE_Y + 0.25 + 0.06 * k, EYE_Z - 0.02 + 0.03 * k)
        lock(tuple(root), (s_ * 0.45, -0.15 + 0.15 * k, -1), 0.5 + 0.05 * k, 0.065, HB, {'head': 0.3, 'chest': 0.7}, droop=0.1)
for i in range(6):  # the crest, swept back from the brow over the crown
    for s_ in ((-1, 1) if i % 2 == 0 else (0,)):
        f = i / 5
        root = V(s_ * 0.07, HFRONT + 0.2 + f * (HBACK - HFRONT - 0.25), HTOP - 0.02 - 0.06 * f * f)
        blade_geo(mane, S_MANE, tuple(root), V(s_ * 0.35, 1.0, 0.25 - 0.8 * f), V(1, 0, 0), 0.38 + 0.12 * f, 0.22, t=0.08,
                  bones=HB, bend=V(0, 0.0, -0.24), profile=(1.0, 1.0, 0.9, 0.6, 0.0))
# a cap of hair over the crown and the back of the skull, under the locks
ball(mane, S_MANE, (0, (HFRONT + HBACK) / 2 + 0.1, HTOP - 0.09), (HX * 0.92, (HBACK - HFRONT) * 0.47, 0.14), HB, rings=5, sides=12)
# the beard: a full mass along the jaw from ear to ear, sideburns, and a long point down onto the chest
BW = {'head': 0.8, 'chest': 0.2}
for s_ in (1, -1):
    lock((s_ * (HX - 0.1), EYE_Y + 0.12, EYE_Z - 0.06), (s_ * 0.1, -0.35, -1), 0.3, 0.06, HB, HB, droop=0.0)
    for k in range(3):
        lock((s_ * (0.05 + 0.06 * k), CHIN.y + 0.04 + 0.05 * k, CHIN.z + 0.07 + 0.02 * k), (s_ * 0.12, -0.3, -1), 0.4 - 0.06 * k, 0.06, HB, BW, droop=0.05)
lock((0, CHIN.y + 0.02, CHIN.z + 0.06), (0, -0.3, -1), 0.55, 0.075, HB, BW, droop=0.05)
mane.build()

# ---- Fur: tufts over the shoulders, at the elbows and down the forearms; claws on the hands ----
arm = Part('Satyr_ArmFur_L')
sh, el, wr, hd = bh('upperarm.l'), bh('lowerarm.l'), bh('wrist.l'), bh('hand.l')
for k, dy in enumerate((-0.09, -0.03, 0.03, 0.09)):  # the shoulder: a cap of shaggy fur lying out over it
    blade_geo(arm, S_TUFT, tuple(sh + V(0.02, dy, 0.08)), V(1, dy * 2, -0.25), V(0, 1, 0), 0.26, 0.14, t=0.05,
              bones={'upperarm.l': 0.8, 'chest': 0.2}, bend=V(0, 0, -0.06))
for t in (0.0, 0.3, 0.6, 0.9):  # the forearm: shaggy fur all down it, lying back along the arm and hanging below
    c = el.lerp(wr, t)
    for ang in (-1.6, -0.6, 0.4, 1.4, 2.4):
        rad = V(0, math.cos(ang), math.sin(ang))
        blade_geo(arm, S_TUFT, tuple(c + rad * 0.06), V(-0.75, 0, 0) + rad * 0.45 + V(0, 0, -0.35), V(-1, 0, 0).cross(rad), 0.19, 0.1, t=0.04,
                  bones={'lowerarm.l': 1.0}, bend=V(0, 0, -0.04), profile=(0.9, 1.0, 0.9, 0.5, 0.0))
for dz in (-0.05, 0.02):  # the elbow: long tufts out behind it
    blade_geo(arm, S_TUFT, tuple(el + V(-0.01, 0.05, dz)), V(-0.4, 1, -0.3), V(0, 0, 1), 0.24, 0.12, t=0.045,
              bones={'lowerarm.l': 1.0}, bend=V(0, 0, -0.06))
for k, dy in enumerate((-0.075, -0.025, 0.025, 0.075)):  # claws: four long, hooked, out of the big fist
    c0 = hd + V(0.17, dy * 1.1, 0.0)
    L = 1.0 if k in (1, 2) else 0.85
    tube(arm, S_CLAW, [tuple(c0), tuple(c0 + V(0.09 * L, dy * 0.3, -0.02)), tuple(c0 + V(0.16 * L, dy * 0.5, -0.09)), tuple(c0 + V(0.17 * L, dy * 0.5, -0.17 * L))],
         [0.036, 0.03, 0.018, 0.0], {'hand.l': 1.0}, sides=6)
arm.build(); arm.build(mirror=True)

# ---- Goat legs: fur thighs, the knee forward, the hock back, a thin cannon and a big pale cloven hoof ----
leg = Part('Satyr_Leg_L')
HIP, KNEE, ANK, TOE = bh('upperleg.l'), bh('lowerleg.l'), bh('foot.l'), bh('toes.l')
x = HIP.x
UL, LL, FT, TS = {'upperleg.l': 1.0}, {'lowerleg.l': 1.0}, {'foot.l': 1.0}, {'toes.l': 1.0}
kn = V(x, KNEE.y - 0.13, KNEE.z + 0.05)
hock = V(x, ANK.y + 0.15, ANK.z + 0.1)
fet = V(x, ANK.y - 0.07, 0.075)
# the thigh: a big haunch of shaggy fur, tapering to the knee
tube(leg, S_FUR, [tuple(HIP + V(0, 0.01, 0.07)), tuple(HIP + V(0, -0.01, -0.06)), tuple(HIP.lerp(kn, 0.55) + V(0, 0.01, 0)), tuple(kn + V(0, 0.01, 0.05))],
     [0.1, 0.145, 0.125, 0.085], [{'upperleg.l': 0.6, 'hips': 0.4}, UL, UL, {'upperleg.l': 0.5, 'lowerleg.l': 0.5}], sides=10)
# the shin: from the knee back and down to the hock, still furred
tube(leg, S_FUR, [tuple(kn + V(0, 0.005, 0.02)), tuple(kn.lerp(hock, 0.5)), tuple(hock)], [0.08, 0.068, 0.055], [{'upperleg.l': 0.3, 'lowerleg.l': 0.7}, LL, LL], sides=8)
# the cannon: thin, bare-ish, from the hock forward and down to the fetlock
tube(leg, S_FUR, [tuple(hock), tuple(hock.lerp(fet, 0.5)), tuple(fet)], [0.05, 0.042, 0.046], [LL, {'lowerleg.l': 0.4, 'foot.l': 0.6}, FT], sides=7, v0=0.4, v1=0.7)
# fur: the legs are shaggy all over: rings of long tufts lying down the thigh (as shaggy trousers), round the shin, a
# fringe at the hock and over the hoof
for ring, (t, L, w, n) in enumerate(((0.0, 0.3, 0.15, 9), (0.35, 0.28, 0.14, 9), (0.7, 0.24, 0.13, 8))):
    c = HIP.lerp(kn, t) + V(0, 0, 0.04)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5 * ring) / n; rad = V(math.sin(a), -math.cos(a), 0)
        if ring == 0 and rad.x < -0.6: continue  # (none on the inside of the top of the thigh)
        rr = 0.12 - 0.02 * ring
        wgt = {'upperleg.l': 1.0} if ring else {'upperleg.l': 0.7, 'hips': 0.3}
        blade_geo(leg, S_TUFT, tuple(c + rad * rr), rad * 0.3 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, w, t=0.045,
                  bones=wgt, bend=rad * 0.04, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
for t in (0.2, 0.65):  # the shin
    c = kn.lerp(hock, t)
    for k in range(7):
        a = 2 * math.pi * (k + 0.5 * t) / 7; rad = V(math.sin(a), -math.cos(a), 0)
        blade_geo(leg, S_TUFT, tuple(c + rad * 0.06), rad * 0.3 + V(0, 0.2, -1), rad.cross(V(0, 0, 1)), 0.18, 0.1, t=0.04,
                  bones={'lowerleg.l': 1.0}, bend=rad * 0.03, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
for dx in (-0.04, 0.04):  # the hock: a long fringe hanging behind
    blade_geo(leg, S_TUFT, tuple(hock + V(dx, 0.03, 0.05)), V(dx, 0.5, -1), V(1, 0, 0), 0.2, 0.1, t=0.04, bones=LL, bend=V(0, 0.02, -0.02))
for k in range(9):  # over the hoof
    a = 2 * math.pi * k / 9; rad = V(math.sin(a), -math.cos(a), 0)
    blade_geo(leg, S_TUFT, tuple(fet + V(0, 0, 0.07) + rad * 0.05), rad * 0.45 + V(0, 0, -1), rad.cross(V(0, 0, 1)), 0.13, 0.075, t=0.03,
              bones=FT, bend=rad * 0.02, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
# the hoof: two big pale toes, split down the middle, a little splayed
for dx in (-0.034, 0.034):
    hb = V(x + dx, fet.y - 0.05, 0.045)
    ball(leg, S_HOOF, tuple(hb), (0.04, 0.075, 0.048), {'foot.l': 0.6, 'toes.l': 0.4}, rings=5, sides=8)
    tube(leg, S_HOOF, [tuple(hb + V(0, -0.04, 0)), tuple(hb + V(dx * 0.3, -0.1, -0.02)), tuple(hb + V(dx * 0.5, -0.135, -0.04))],
         [0.04, 0.03, 0.0], TS, sides=6, v0=0.6, v1=1.0)
leg.build(smooth=True); leg.build(mirror=True, smooth=True)

# ---- The loincloth on the belt, and the tail ----
HIPS = bh('hips')
loin = Part('Satyr_Loincloth')
for ang, w, L in ((0, 0.24, 0.34), (math.pi, 0.26, 0.3), (0.55, 0.12, 0.24), (-0.55, 0.12, 0.24)):
    rad = V(math.sin(ang), -math.cos(ang), 0)
    blade_geo(loin, S_CLOTH, tuple(V(0, 0, HIPS.z + 0.13) + V(rad.x * 0.2, rad.y * 0.16, 0)), rad * 0.2 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, w,
              t=0.035, bones={'hips': 1.0}, bend=rad * 0.05, profile=(1.0, 1.0, 0.95, 0.8, 0.35))
loin.build()
tail = Part('Satyr_Tail')
T0 = V(0, 0.13, HIPS.z + 0.08)
TP = [T0, T0 + V(0, 0.12, -0.03), T0 + V(0, 0.24, -0.12), T0 + V(0, 0.3, -0.26), T0 + V(0, 0.33, -0.38)]
tube(tail, S_SKIN, [tuple(p) for p in TP], [0.035, 0.03, 0.026, 0.022, 0.018], {'hips': 1.0}, sides=6)
for k in range(5):
    a = 2 * math.pi * k / 5; o = V(math.cos(a) * 0.3, math.sin(a) * 0.3, -1)
    blade_geo(tail, S_TUFT, tuple(TP[-1] + V(0, 0, 0.05)), o, V(math.cos(a + 1.5), math.sin(a + 1.5), 0), 0.16, 0.07, t=0.035,
              bones={'hips': 1.0}, bend=V(0, 0.02, 0))
tail.build(smooth=True)

# ---- The role's kit ----
def slot(side):
    M = rig.matrix_world @ rig.data.bones[f'handslot.{side}'].matrix_local
    return M, (lambda x, y, z: tuple(M @ V(x, y, z)))
if ROLE == 'hellcaller':
    # hellfire cupped over the left palm (a glowing ball and licks of flame), on the glow material; a bone-and-hide
    # bracer on each wrist
    fire = Part('Satyr_Fire', material=glow)
    M, hl = slot('l')
    c = V(*hl(0, 0.05, 0.2))
    ball(fire, S_EYE, tuple(c), 0.13, {'hand.l': 1.0}, rings=5, sides=8)
    for k in range(6):
        a = 2 * math.pi * k / 6; rad = V(math.cos(a), math.sin(a), 0)
        blade_geo(fire, S_EYE, tuple(c + rad * 0.08), rad * 0.35 + V(0, 0, 1), rad.cross(V(0, 0, 1)), 0.26, 0.1, t=0.04,
                  bones={'hand.l': 1.0}, bend=V(0, 0, 0))
    fire.build()
    kit = Part('Satyr_Bracers_L')
    tube(kit, S_LEATHER, [tuple(bh('lowerarm.l').lerp(bh('wrist.l'), t)) for t in (0.55, 0.78, 1.0)], [0.075, 0.08, 0.075], {'lowerarm.l': 1.0}, sides=8)
    kit.build(); kit.build(mirror=True)
if ROLE == 'nightstalker':
    # a curved dagger in each hand (in the slot frame, +Y along the blade), and a dark leather wrap across the chest
    kit = Part('Satyr_Daggers')
    for side in ('l', 'r'):
        M, hl = slot(side)
        WB = {f'hand.{side}': 1.0}
        tube(kit, S_LEATHER, [hl(0, -0.08, 0), hl(0, 0.0, 0), hl(0, 0.08, 0)], [0.028, 0.03, 0.028], WB, sides=6)
        tube(kit, S_BUCKLE, [hl(-0.07, 0.09, 0), hl(0, 0.1, 0), hl(0.07, 0.09, 0)], [0.022, 0.026, 0.022], WB, sides=6)
        T = 0.02
        slab(kit, S_STEEL, [V(*hl(-T, 0.1, 0.05)), V(*hl(T, 0.1, 0.05)), V(*hl(T, 0.1, -0.05)), V(*hl(-T, 0.1, -0.05)),
                            V(*hl(-T * 0.6, 0.5, 0.08)), V(*hl(T * 0.6, 0.5, 0.08)), V(*hl(T * 0.4, 0.58, -0.02)), V(*hl(-T * 0.4, 0.58, -0.02))], WB)
        blade_geo(kit, S_STEEL, hl(0, 0.55, 0.03), M.to_3x3() @ V(0, 1, 0.6), M.to_3x3() @ V(0, 0, 1), 0.16, 0.07, t=0.02, bones=WB, bend=V(0, 0, 0))
    CH = bh('chest')
    band = [(-0.2, -0.02, CH.z + 0.2), (-0.13, -0.2, CH.z + 0.1), (0.02, -0.23, CH.z - 0.04), (0.16, -0.2, CH.z - 0.18), (0.24, -0.02, CH.z - 0.26),
            (0.16, 0.18, CH.z - 0.18), (0.0, 0.2, CH.z - 0.02), (-0.14, 0.17, CH.z + 0.12), (-0.2, -0.02, CH.z + 0.2)]
    tube(kit, S_WRAP, band, [0.05] * len(band), [{'chest': 1.0}] * 3 + [{'chest': 0.5, 'spine': 0.5}] * 3 + [{'chest': 1.0}] * 3, sides=6, squash=None)
    kit.build()

# ---- Hunched, prowling: spine and chest forward, the head tipped back up to look ahead; made the rest pose ----
K.rest_pose_apply('Satyr', {'spine': 10, 'chest': 12, 'head': -20})

K.export('Satyr', OUT, NAME)
