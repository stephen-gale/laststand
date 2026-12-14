# Builds the Goblin Prospector (mobs/goblin source GLB) in Blender, headless, from KayKit's Barbarian: his rig, body,
# arms and legs, his chest strap, belt and bracers, and every one of the Adventurers' animations, kept; his head, bear
# hat, cape, axes, shield and mug set aside. Slimmed past the shared S3 body (scripts/blender/body.py) to a goblin's
# wiry frame, then given what makes a goblin at phone distance (reference brief: mobs/goblin/reference-brief.md on the
# models branch):
#   - a big head of his own (not head.py: his isn't a human face): a broad, round skull, a long, hooked, pointed nose,
#     a wide toothy grin under it, a small pointed chin, a heavy brow over small amber eyes;
#   - huge pointed ears, swept out sideways and a little up, far wider than his shoulders;
#   - a black topknot tied up on his crown, the tail of it falling back;
#   - lime-green skin, bare arms, long arms with big hands, big boots, a hunch;
#   - a mining company's mustard work vest striped in brown, brown trousers, and a pickaxe.
#
# Two materials at most: the Barbarian's colour atlas, repainted, the new parts on its unused swatches. Role variants
# (goblin_caster.py, goblin_bruiser.py) open the goblin.blend this writes, so a change here carries to them.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/goblin.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/goblin.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/goblin.blend,
# <out>/goblin_texture.png and two colour variants' atlases (goblin-variant-a/-b_texture.png).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, loft
from body import slim_body, BODY as SLIM

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Goblin_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a goblin doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Goblin_Body'), ('Barbarian_ArmLeft', 'Goblin_ArmLeft'), ('Barbarian_ArmRight', 'Goblin_ArmRight'),
             ('Barbarian_LegLeft', 'Goblin_LegLeft'), ('Barbarian_LegRight', 'Goblin_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Goblin_Body', 'Goblin_ArmLeft', 'Goblin_ArmRight', 'Goblin_LegLeft', 'Goblin_LegRight']]

# ---- A goblin's frame: slimmer than S3 (a narrow chest, skinny limbs), long arms, big hands and big boots ----
slim_body(rig, BODY, dict(SLIM, torso=(0.6, 0.68), limbs=0.6, hands=0.95))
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
STRETCH = {'upperarm': (1, 1.16, 1), 'lowerarm': (1, 1.2, 1), 'wrist': (1, 1, 1), 'hand': (1, 1, 1), 'handslot': (1, 1, 1)}
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b != 'upperarm': rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
apply_pose(BODY)
for side in ('l', 'r'):
    for b in STRETCH: rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.25)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.3)
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the pick is built in its frame)
print('GOBLIN hand.r', tuple(round(x, 3) for x in bones['hand.r'][0]), 'handslot', tuple(round(x, 3) for x in handslot_mw.translation))

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'goblin'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette: lime-green skin (main), a mustard work vest with brown stripes and brown leather (supporting), a black
# topknot, amber eyes, white teeth and a brass buckle (accent).
SKIN_D, SKIN, SKIN_L = rgb(58, 92, 26), rgb(122, 170, 52), rgb(196, 226, 120)
VEST_D, VEST, VEST_L, STRIPE = rgb(130, 82, 16), rgb(218, 160, 38), rgb(250, 214, 110), rgb(92, 50, 22)
TROUSER_D, TROUSER = rgb(54, 36, 24), rgb(122, 86, 54)
LEATHER_D, LEATHER = rgb(36, 22, 14), rgb(104, 64, 36)
BRASS_D, BRASS = rgb(120, 82, 24), rgb(244, 210, 110)
HAIR_D, HAIR, HAIR_L = rgb(14, 10, 14), rgb(46, 30, 36), rgb(110, 80, 84)
IRON_D, IRON, IRON_L, RUST = rgb(52, 52, 58), rgb(130, 132, 140), rgb(226, 228, 234), rgb(140, 74, 34)
WOOD_D, WOOD = rgb(70, 42, 20), rgb(150, 100, 56)
EYE, EYE_D = rgb(255, 200, 50), rgb(200, 70, 10)
TOOTH_D, TOOTH = rgb(176, 162, 120), rgb(252, 248, 228)

def skin_fn(d, m, l):
    return lambda u, v: (mix(d, m, ss(0.0, 0.6, v)) + (l - m)[None, None] * ss(0.72, 1.0, v) * 0.6) * blotch(0.05)
def vest_fn(d, m, l, st):
    """The work vest: mustard, broad brown stripes round it (as the miners' company colours), a darker hem."""
    def f(u, v):
        col = mix(d, m, ss(0.0, 0.55, v)); col = mix(col, l, ss(0.8, 1.0, v) * 0.5)
        band = ss(0.42, 0.5, np.abs(((v * 3.0) % 1) - 0.5) * 2)
        col = mix(col, st[None, None] * np.ones_like(col), band * 0.85)
        return col * blotch(0.05)
    return f

# The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
def paint_body(T):
    paint((1, 0), vest_fn(*T['vest']))                     # the tunic: the work vest
    recolour(1, 1, T['skin'][0], T['skin'][2], 0.05)        # sleeves: bare green arms
    recolour(1, 2, LEATHER_D, LEATHER, 0.05)                # fur trims: leather cuffs and boot tops
    recolour(1, 7, *T['trouser'], 0.07)                     # trousers
    recolour(0, 6, LEATHER_D, LEATHER, 0.05)                # strap, belt and bracers: dark leather
    recolour(0, 7, LEATHER_D * 0.9, LEATHER * 0.9, 0.05)
    recolour(0, 3, BRASS_D, BRASS)                          # the buckle: brass
    recolour(2, 7, T['skin'][0], T['skin'][1] * 1.05, 0.05)  # the hands: bare green
    recolour(2, 3, LEATHER_D, LEATHER * 0.9, 0.05)          # the boots

# New swatches for the new parts.
S_HEAD, S_SKIN, S_HAIR, S_EARIN, S_TOOTH, S_EYE = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_GUM, S_NOSE, S_NAIL, S_BAND, S_IRON, S_WOOD = (1, 4), (1, 5), (1, 6), (2, 0), (2, 4), (2, 5)
S_VEST2 = (2, 6)

def paint_head(T):
    SD, SM, SL = T['skin']
    # The head: u from the back of the skull (0) to the face (1), v from under the chin (0) to the crown (1). Skin, a
    # touch darker round the back and under the jaw, a lighter crown and cheeks.
    def head_fn(u, v):
        col = mix(SD, SM, ss(0.0, 0.45, v)); col = mix(col, SL, ss(0.6, 0.95, v) * 0.35 + ss(0.75, 1.0, u) * 0.15)
        return col * (0.85 + 0.15 * ss(0.1, 0.6, u)) * blotch(0.05)
    paint(S_HEAD, head_fn)
    paint(S_SKIN, skin_fn(SD, SM, SL))
    paint(S_NOSE, lambda u, v: (mix(SD, SM, ss(0.0, 0.6, v)) + (SL - SM)[None, None] * ss(0.8, 1.0, v) * 0.5) * blotch(0.04))
    paint(S_EARIN, lambda u, v: mix(mix(SD * 0.8, rgb(150, 86, 60), 0.45), rgb(196, 124, 92), ss(0.1, 0.8, v) * (1 - ss(0.3, 0.5, np.abs(u - 0.5)))))
    paint(S_VEST2, vest_fn(*T['vest']))

paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0.05, 0.85, v)) * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2))
      + (HAIR_L - HAIR)[None, None] * (np.abs(u - 0.42) < 0.05) * ss(0.3, 0.9, v))
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.55, v)) + 0.06 * (np.abs(u - 0.3) < 0.06))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.3, 0.85, d)); col = mix(col, rgb(16, 6, 2), 1 - ss(0.16, 0.25, d))
    return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.4, v - 0.62) * 2))
paint(S_EYE, eye_fn)
paint(S_GUM, lambda u, v: mix(rgb(40, 10, 14), rgb(130, 42, 50), ss(0, 0.9, v)))
paint(S_NAIL, lambda u, v: mix(rgb(60, 50, 30), rgb(220, 210, 170), ss(0.1, 0.9, v)))
paint(S_BAND, lambda u, v: mix(BRASS_D, BRASS, ss(0, 0.7, v)) + 0.1 * ss(0.85, 1, v))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.75, v)) * blotch(0.06)
      + (IRON_L - IRON)[None, None] * (ss(0.82, 0.92, v) * (1 - ss(0.95, 1, v))) + 0.3 * (RUST - IRON)[None, None] * ss(0.5, 1, 1 - v))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))

PAL = dict(skin=(SKIN_D, SKIN, SKIN_L), vest=(VEST_D, VEST, VEST_L, STRIPE), trouser=(TROUSER_D, TROUSER))
# Colour variants (material only): an olive-skinned goblin in a rust-red company vest, and a yellow-green one in a
# blue-grey one (the wiki's goblins run from lime to olive, their crews from mustard to red and brown).
VARIANTS = {'variant-a': dict(skin=(rgb(54, 70, 24), rgb(112, 136, 52), rgb(176, 196, 110)), vest=(rgb(90, 22, 14), rgb(176, 52, 30), rgb(230, 120, 80), rgb(56, 30, 18)), trouser=(rgb(40, 32, 26), rgb(96, 82, 64))),
            'variant-b': dict(skin=(rgb(80, 104, 20), rgb(160, 190, 60), rgb(220, 236, 140)), vest=(rgb(40, 52, 70), rgb(86, 110, 140), rgb(160, 186, 210), rgb(30, 30, 36)), trouser=(rgb(56, 44, 30), rgb(130, 104, 70)))}
base_px = px.copy()
for vname, T in VARIANTS.items():
    paint_body(T); paint_head(T)
    K.save(f'goblin_{vname}', f'{OUT}/goblin-{vname}_texture.png')
    px[:] = base_px
paint_body(PAL); paint_head(PAL)
img = K.save('goblin_texture', f'{OUT}/goblin_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB, CB = {'head': 1.0}, {'chest': 1.0}
# The head: a loft along his facing, from the back of the skull to the face; a broad, round skull narrowing to a small
# chin. Rings (forward f, height z, half-width, top half-height, bottom half-height), about H0.
H0 = V(0, -0.03, 1.44)
HR = [(-0.19, 0.06, 0.07, 0.07, 0.06), (-0.15, 0.06, 0.15, 0.16, 0.12), (-0.07, 0.05, 0.2, 0.2, 0.17), (0.03, 0.04, 0.2, 0.19, 0.19),
      (0.1, 0.03, 0.17, 0.16, 0.2), (0.15, 0.02, 0.12, 0.13, 0.19), (0.18, 0.02, 0.07, 0.09, 0.13)]
TIP = 0.19
def ring_at(f):
    for a, b in zip(HR, HR[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); return [x + (y - x) * t for x, y in zip(a, b)]
    return list(HR[-1]) if f > HR[-1][0] else list(HR[0])
head = Part('Goblin_Head')
loft(head, S_HEAD, HR, H0, HB, ns=16, back=(0, 0.21, 0.06), tip=(0, -TIP, 0.0),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.21) / (TIP + 0.21))), min(1, max(0, (p.z - (H0.z - 0.2)) / 0.46))))
# The neck: thin, from the top of the chest up into the back of the skull.
tube(head, S_SKIN, [(0, 0.03, 1.17), (0, 0.0, 1.26), (0, -0.02, 1.34)], [0.085, 0.075, 0.08], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=8)
head.build(smooth=True)

face = Part('Goblin_Face')
def hp(x, f, z): return tuple(H0 + V(x, -f, z))
# The nose: long, out from between the brows and down to a sharp hooked point, the bridge high.
tube(face, S_NOSE, [hp(0, 0.15, 0.07), hp(0, 0.22, 0.05), hp(0, 0.3, 0.02), hp(0, 0.36, -0.015), hp(0, 0.38, -0.045), hp(0, 0.365, -0.065)],
     [0.042, 0.047, 0.04, 0.03, 0.017, 0.0], HB, sides=8)
for s in (1, -1): ball(face, S_NOSE, hp(s * 0.035, 0.2, 0.0), (0.04, 0.04, 0.035), HB, rings=4, sides=6)  # (nostril wings)
# A heavy brow, pinched down in the middle; small amber eyes deep under it, either side of the nose.
for s in (1, -1):
    tube(face, S_SKIN, [hp(s * 0.02, 0.165, 0.08), hp(s * 0.08, 0.16, 0.11), hp(s * 0.15, 0.115, 0.12)], [0.03, 0.035, 0.022], HB, sides=6)
    ball(face, S_EYE, hp(s * 0.075, 0.155, 0.055), (0.034, 0.022, 0.028), HB, rings=4, sides=8, front=(s * 0.4, -1, 0))
# The grin: a wide mouth across the lower face, corners pulled up into the cheeks, a row of square white teeth
# top and bottom, the lips dark round them.
for k in range(9):
    t = (k - 4) / 4
    x = t * 0.135
    f = 0.185 - 0.05 * t * t
    z = -0.105 + 0.045 * t * t
    if k in (0, 8): continue
    ball(face, S_GUM, hp(x, f - 0.008, z), (0.026, 0.02, 0.034), HB, rings=3, sides=6)
    tube(face, S_TOOTH, [hp(x, f + 0.006, z + 0.026), hp(x, f + 0.01, z + 0.003)], [0.016, 0.014], HB, sides=4)
    tube(face, S_TOOTH, [hp(x, f + 0.006, z - 0.025), hp(x, f + 0.01, z - 0.007)], [0.014, 0.012], HB, sides=4)
for s in (1, -1):  # (the cheeks bunched up over the grin's corners)
    ball(face, S_SKIN, hp(s * 0.12, 0.1, -0.02), (0.05, 0.045, 0.04), HB, rings=4, sides=8)
# A small, pointed chin under the grin.
ball(face, S_SKIN, hp(0, 0.15, -0.17), (0.055, 0.05, 0.045), HB, rings=4, sides=8)
face.build(smooth=True)

# Ears: huge, long and pointed, swept out sideways and a little up and back, thick; the inside a darker pinkish skin.
ears = Part('Goblin_Ears_L')
ER = H0 + V(0.17, 0.02, 0.05)
blade_geo(ears, S_SKIN, tuple(ER), V(1, 0.35, 0.62), V(0, -0.45, 1), 0.5, 0.24, t=0.05, bones=HB, bend=V(0.0, 0.03, 0.06),
          profile=(1.0, 1.0, 0.7, 0.35, 0.0))
blade_geo(ears, S_EARIN, tuple(ER + V(0.01, -0.024, 0.0)), V(1, 0.35, 0.62), V(0, -0.45, 1), 0.4, 0.16, t=0.03, bones=HB, bend=V(0.0, 0.02, 0.05),
          profile=(1.0, 1.0, 0.65, 0.3, 0.0))
ears.build(); ears.build(mirror=True)

# The topknot: black hair gathered on the crown, bound in a brass ring, standing up and falling back in a plume.
hair = Part('Goblin_Topknot')
KC = H0 + V(0, 0.04, 0.24)
tube(hair, S_HAIR, [tuple(KC + V(0, 0, -0.05)), tuple(KC + V(0, 0, 0.02)), tuple(KC + V(0, 0.01, 0.08))], [0.06, 0.045, 0.04], HB, sides=8)
tube(hair, S_BAND, [tuple(KC + V(0, 0.005, 0.04)), tuple(KC + V(0, 0.008, 0.07))], [0.05, 0.05], HB, sides=8)
for k, (dx, dy, L) in enumerate([(0, 0.25, 0.3), (0.3, 0.45, 0.26), (-0.3, 0.45, 0.26), (0.0, 0.8, 0.32), (0.15, 1.0, 0.24), (-0.15, 1.0, 0.24)]):
    blade_geo(hair, S_HAIR, tuple(KC + V(dx * 0.05, 0.01, 0.07)), V(dx, dy, 1.0), V(1, 0, 0), L, 0.1, t=0.05, bones=HB,
              bend=V(dx * 0.1, 0.12 + 0.05 * k, -0.12), profile=(0.8, 1.0, 0.9, 0.6, 0.0))
hair.build()

# Fingernails: a thick, dirty nail on each big hand's fingertips (the KayKit mitt kept, grown), so they read as hands.
nails = Part('Goblin_Nails_L')
wl = bones['hand.l']
for dz in (-0.05, 0.0, 0.05):
    p0 = wl[1] + V(0.06, -0.04, dz - 0.01)
    tube(nails, S_NAIL, [tuple(p0), tuple(p0 + V(0.03, -0.02, -0.01)), tuple(p0 + V(0.035, -0.05, -0.03))], [0.02, 0.014, 0.0], {'hand.l': 1.0}, sides=5)
nails.build(); nails.build(mirror=True)

# Shoulder rolls: the vest's padded shoulders, striped, so his shoulders read square under the big head.
rolls = Part('Goblin_Rolls_L')
SP = bones['upperarm.l'][0]
tube(rolls, S_VEST2, [tuple(SP + V(-0.04, 0, 0.03)), tuple(SP + V(0.05, 0, 0.03)), tuple(SP + V(0.12, 0, 0.0))], [0.09, 0.1, 0.085],
     [{'chest': 0.6, 'upperarm.l': 0.4}, {'upperarm.l': 1.0}, {'upperarm.l': 1.0}], sides=8, squash=(1.0, 0.9))
rolls.build(smooth=True); rolls.build(mirror=True, smooth=True)

# The pickaxe, in his right hand's weapon slot (+Y along the haft, as the Barbarian's axe): a wooden haft bound in
# leather at the grip, a long iron head curving down to a point at the front and a flat chisel behind, a brass collar.
pick = Part('Goblin_Pick')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(pick, S_WOOD, [hl(0, -0.18, 0), hl(0, 0.2, 0), hl(0, 0.68, 0)], [0.032, 0.034, 0.036], WB, sides=6)
tube(pick, (0, 6), [hl(0, -0.1, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.04, 0.04, 0.04], WB, sides=6)
tube(pick, S_BAND, [hl(0, 0.56, 0), hl(0, 0.66, 0)], [0.05, 0.05], WB, sides=8)
tube(pick, S_IRON, [hl(0, 0.62, 0.09), hl(0, 0.64, -0.08), hl(0, 0.6, -0.24), hl(0, 0.5, -0.38), hl(0, 0.4, -0.45)],
     [0.05, 0.05, 0.042, 0.03, 0.0], WB, sides=6)
tube(pick, S_IRON, [hl(0, 0.62, 0.05), hl(0, 0.63, 0.17), hl(0, 0.58, 0.27)], [0.05, 0.045, 0.035], WB, sides=6, squash=(1.0, 0.45))
pick.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])  # (so the role variants can build in the upright frame)
K.rest_pose_apply('Goblin', {'spine': 16, 'chest': 14, 'head': -26})

K.export('Goblin', OUT, 'goblin')
