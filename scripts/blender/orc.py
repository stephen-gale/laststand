# Builds the Orc Grunt (mobs/orc source GLB) in Blender, headless, from KayKit's Barbarian: his rig, body, arms and
# legs, his chest strap, big buckled belt and bracers (an orc's harness), and every one of the Adventurers' animations,
# kept; his head, bear hat, cape, axes, shield and mug set aside. Slimmed with the shared body (scripts/blender/body.py)
# but much less than a man (bulk is an orc's look), then given what makes a Classic orc at phone distance (reference
# brief: mobs/orc/reference-brief.md on the models branch):
#   - a head of his own (not head.py: an orc's face is a brute's, not a man's): small for his body and set low and
#     forward between his shoulders, a low sloping forehead under a heavy scowling brow ridge, small amber eyes, a broad
#     flat nose, a great jutting underbite with two ivory tusks curving up from it past the upper lip, small pointed
#     ears swept back, and black hair, a short mohawk ending in a topknot with a tail down his back;
#   - a great slab of trapezius from his neck out to his shoulders, so his head sits down in it;
#   - huge forearms and fists, bare green skin, bare clawed feet; a hunch (spine and chest forward, the head tipped back
#     up to look ahead), made the rest pose;
#   - the Horde's red: the harness, the belt and bracers in red and black leather, a red war-cloth hung from the belt
#     front and back, a red-lacquered pauldron with iron spikes on his left shoulder, dark trousers;
#   - a big bearded war axe in his right fist and a round red shield with an iron rim and boss on his left arm.
#
# One material: the Barbarian's colour atlas, repainted (green skin, black hair, Horde red, dark leather, iron, wood),
# the new parts on its unused swatches. Two colour variants' atlases are written too (grey-skinned, as the Classic
# Blackrock-style clans; and slate-violet, as the dragon-riding clan): orc-variant-a/-b_texture.png.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/orc.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/orc.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/orc.blend, <out>/orc_texture.png
# and the variants' atlases. scripts/blender/orc_caster.py builds the Orc Doomcaller on orc.blend.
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
rig.name = 'Orc_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- Set aside what an orc doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Orc_Body'), ('Barbarian_ArmLeft', 'Orc_ArmLeft'), ('Barbarian_ArmRight', 'Orc_ArmRight'),
             ('Barbarian_LegLeft', 'Orc_LegLeft'), ('Barbarian_LegRight', 'Orc_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Orc_Body', 'Orc_ArmLeft', 'Orc_ArmRight', 'Orc_LegLeft', 'Orc_LegRight']]

# ---- The shared body, slimmed far less than a man's; then an orc's huge forearms and fists, and broad feet ----
slim_body(rig, BODY, dict(SLIM, torso=(0.92, 0.86), limbs=0.9, hands=1.0))
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.4)
        K.grow(o, {f'lowerarm.{s}'}, (bones[f'lowerarm.{s}'][0] + bones[f'lowerarm.{s}'][1]) / 2, 1.3)
        K.grow(o, {f'upperarm.{s}'}, (bones[f'upperarm.{s}'][0] + bones[f'upperarm.{s}'][1]) / 2, 1.12)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.25)
handslot_r = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
handslot_l = rig.matrix_world @ rig.data.bones['handslot.l'].matrix_local

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'orc'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blot = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette, from the reference sheet: green skin (main); black hair, dark leather and dark trousers (supporting);
# the Horde's red, amber eyes and ivory tusks (accent).
SKIN = dict(d=rgb(52, 80, 34), m=rgb(108, 146, 60), l=rgb(176, 206, 116))
HAIR_D, HAIR, HAIR_L = rgb(14, 12, 14), rgb(40, 36, 40), rgb(104, 98, 108)
RED_D, RED, RED_L = rgb(86, 14, 12), rgb(164, 36, 28), rgb(226, 90, 64)
BLK_D, BLK = rgb(20, 16, 16), rgb(70, 58, 54)
TROU_D, TROU = rgb(40, 32, 28), rgb(98, 80, 64)
IRON_D, IRON, IRON_L = rgb(50, 50, 56), rgb(128, 130, 138), rgb(226, 228, 234)
WOOD_D, WOOD = rgb(60, 36, 18), rgb(140, 92, 50)
TUSK_D, TUSK, TUSK_L = rgb(150, 130, 92), rgb(230, 218, 184), rgb(255, 250, 234)
EYE, EYE_D = rgb(255, 196, 60), rgb(200, 60, 10)
NAIL_D, NAIL = rgb(34, 28, 24), rgb(150, 136, 118)

S_TORSO, S_SLEEVE, S_HAND, S_FOOT = (1, 0), (1, 1), (2, 7), (2, 3)
S_STRAP, S_STRAP2, S_TROUSER, S_TRIM, S_BUCKLE = (0, 6), (0, 7), (1, 7), (1, 2), (0, 3)
S_HEAD, S_HAIR, S_TUSK, S_EYE, S_SKIN = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5)
S_CLOTH, S_WOOD, S_IRON, S_LACQ, S_GUM = (1, 3), (1, 4), (1, 5), (1, 6), (2, 0)
S_NAIL, S_SHIELD, S_WRAP, S_EARIN = (2, 1), (2, 2), (2, 4), (2, 5)

def paint_skin(T):
    SD, SM, SL = T['d'], T['m'], T['l']
    # Bare skin: the torso and sleeves keep the Barbarian's shading (a lit front, a highlight strip), in skin colours.
    recolour(*S_TORSO, SD, SL * 0.95, 0.06); recolour(*S_SLEEVE, SD, SL * 0.95, 0.06)
    recolour(*S_HAND, SD * 0.9, SM * 1.05, 0.05); recolour(*S_FOOT, SD * 0.9, SM, 0.05)
    paint(S_SKIN, lambda u, v: (mix(SD, SM, ss(0.0, 0.65, v)) + (SL - SM)[None, None] * ss(0.7, 1.0, v) * 0.6) * blot(0.06))
    # The head: u from the back of the skull (0) to the face (1), v from under the jaw (0) to the crown (1). A darker
    # jaw and brow band (painted occlusion under the brow), a lit forehead and cheekbones.
    def head_fn(u, v):
        col = mix(SD, SM, ss(0.05, 0.5, v)); col = mix(col, SL, ss(0.6, 0.95, v) * 0.35)
        col = col * (1 - 0.25 * ss(0.7, 0.85, u) * ss(0.45, 0.55, v) * (1 - ss(0.62, 0.7, v)))
        return col * blot(0.05)
    paint(S_HEAD, head_fn)
    paint(S_EARIN, lambda u, v: mix(SD * 0.7, SM * 0.85, ss(0, 0.8, v)))
paint_skin(SKIN)
recolour(*S_STRAP, RED_D, RED_L * 0.9, 0.06)           # the chest strap, belt and bracers: Horde-red leather
recolour(*S_STRAP2, BLK_D, BLK, 0.05)                  # their darker parts: black leather
recolour(*S_TROUSER, TROU_D, TROU, 0.08)               # dark trousers
recolour(*S_TRIM, BLK_D * 1.5, BLK * 1.3, 0.08)        # the fur cuffs: black fur
recolour(*S_BUCKLE, IRON_D, IRON_L)                    # buckles: iron
paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0.05, 0.8, v)) * (1 - 0.35 * ss(0.4, 1, np.abs(u - 0.5) * 2))
      + (HAIR_L - HAIR)[None, None] * 0.6 * (np.abs(u - 0.42) < 0.05) * ss(0.3, 1, v))
paint(S_TUSK, lambda u, v: mix(TUSK_D, TUSK, ss(0, 0.5, v)) + (TUSK_L - TUSK)[None, None] * ss(0.75, 1, v) + 0.08 * (np.abs(u - 0.3) < 0.06))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.3, 0.85, d)); col = mix(col, rgb(20, 6, 2), 1 - ss(0.12, 0.2, d))
    return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.62) * 2))
paint(S_EYE, eye_fn)
paint(S_GUM, lambda u, v: mix(rgb(40, 10, 12), rgb(110, 40, 40), ss(0, 0.9, v)))
paint(S_NAIL, lambda u, v: mix(NAIL_D, NAIL, ss(0.1, 0.9, v)))
# The war-cloth: Horde red, darker down its sides, a black band at the hem and a black spearhead sign up the middle.
def cloth_fn(u, v):
    col = mix(RED_D, RED, ss(0.0, 0.85, v)) * blot(0.07) * (1 - 0.3 * ss(0.55, 1, np.abs(u - 0.5) * 2))
    col = mix(col, BLK_D, (1 - ss(0.1, 0.13, v)) * ss(0.02, 0.04, v))
    sign = (np.abs(u - 0.5) < 0.16 * ss(0.75, 0.35, v)) * ss(0.33, 0.36, v) * (1 - ss(0.74, 0.77, v))
    return mix(col, BLK_D * 1.4, sign * 0.95)
paint(S_CLOTH, cloth_fn)
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
# Iron: dark, a bright edge highlight near the top of the swatch (the blades' edges sit there).
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.75, v)) * blot(0.05) + (IRON_L - IRON)[None, None] * ss(0.84, 0.94, v))
# Red lacquer (the pauldron): deep red, worn to a lighter red on the high spots, a black rim band.
paint(S_LACQ, lambda u, v: mix(mix(RED_D, RED, ss(0.0, 0.7, v)), RED_L, ss(0.85, 1.0, v) * 0.6) * blot(0.08))
# The shield's face: u round the rim (0..1), v from the boss (1) out to the rim (0). Red, a black ring, a lighter
# middle round the boss, and three black claw slashes across it.
def shield_fn(u, v):
    col = mix(RED_D, RED, ss(0.0, 0.8, v)) * blot(0.07)
    col = mix(col, BLK_D, (np.abs(v - 0.3) < 0.04) * 1.0)
    slash = (np.abs(((u * 3) % 1) - 0.5) < 0.05) * ss(0.4, 0.45, v) * (1 - ss(0.85, 0.9, v))
    return mix(col, BLK_D * 1.3, slash * 0.9)
paint(S_SHIELD, shield_fn)
paint(S_WRAP, lambda u, v: mix(BLK_D, BLK, 0.5 + 0.5 * (np.abs(((v * 6 + u) % 1) - 0.5) < 0.3)) * blot(0.05))

# Colour variants (material only, same mesh and rig): grey-green skin (the Classic Blackrock-style clans) and
# slate-violet (the dragon-riding clan), their straps and cloth as they are.
VARIANTS = {'variant-a': dict(d=rgb(62, 70, 60), m=rgb(126, 138, 118), l=rgb(190, 200, 180)),
            'variant-b': dict(d=rgb(60, 52, 78), m=rgb(126, 114, 150), l=rgb(194, 184, 214))}
base_px = px.copy()
for vname, T in VARIANTS.items():
    paint_skin(T)
    K.save(f'orc_{vname}', f'{OUT}/orc-{vname}_texture.png')
    px[:] = base_px
img = K.save('orc_texture', f'{OUT}/orc_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# The boots' fur tops are bare shins now (skin), the boots bare feet.
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Orc_Leg{side}'], lambda b, sw: S_SLEEVE if (sw == S_TRIM and b.startswith('lowerleg')) else None)
# The dark mantle over his shoulders becomes bare muscle (the trapezius), so his shoulders read as an orc's, not a cloak.
K.move_faces(bpy.data.objects['Orc_Body'], lambda b, sw: S_SKIN if sw == S_STRAP2 else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB = {'head': 1.0}
CB = {'chest': 1.0}
NECK = bones['head'][0]
H0 = NECK + V(0, -0.02, 0.17)
# The head: a loft along his facing, from the back of the skull to the face. Rings (forward f, height z, half-width,
# top half-height, bottom half-height) about H0: a low, flat-topped skull, wide at the cheeks, the jaw broad and deep.
HR = [(-0.15, 0.02, 0.07, 0.06, 0.06), (-0.12, 0.03, 0.13, 0.12, 0.12), (-0.05, 0.03, 0.165, 0.135, 0.15),
      (0.03, 0.02, 0.17, 0.12, 0.17), (0.1, 0.0, 0.155, 0.1, 0.175), (0.15, -0.02, 0.125, 0.075, 0.16)]
TIP = 0.165
head = Part('Orc_Head')
loft(head, S_HEAD, HR, H0, HB, ns=14, back=(0, 0.16, 0.02), tip=(0, -TIP, -0.04),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.16) / (TIP + 0.16))), min(1, max(0, (p.z - (H0.z - 0.2)) / 0.36))))
# The neck: thick, down into the shoulders, so the head never floats when it tips.
tube(head, S_SKIN, [tuple(NECK + V(0, 0.04, -0.12)), tuple(NECK + V(0, 0.02, 0.0)), tuple(H0 + V(0, 0.03, -0.08))], [0.14, 0.13, 0.12],
     [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
head.build(smooth=True)

face = Part('Orc_Face')
def hp(x, f, z): return tuple(H0 + V(x, -f, z))
# A heavy brow ridge in a scowl, the inner ends lower, overhanging small amber eyes.
for s in (1, -1):
    tube(face, S_SKIN, [hp(s * 0.015, 0.165, 0.045), hp(s * 0.07, 0.165, 0.07), hp(s * 0.13, 0.13, 0.08)], [0.035, 0.04, 0.025], HB, sides=7)
    ball(face, S_EYE, hp(s * 0.065, 0.145, 0.035), (0.028, 0.02, 0.02), HB, rings=4, sides=8, front=(s * 0.4, -1, 0))
# A broad, flat nose: short, wide, the nostrils flared.
tube(face, S_SKIN, [hp(0, 0.16, 0.04), hp(0, 0.19, 0.0), hp(0, 0.205, -0.035)], [0.03, 0.036, 0.03], HB, sides=8, squash=(1.3, 0.8))
for s in (1, -1): ball(face, S_SKIN, hp(s * 0.035, 0.19, -0.035), (0.026, 0.026, 0.022), HB, rings=4, sides=6)
# The jaw: a great underbite, broad and square, jutting past the upper lip; a dark mouth line above it.
tube(face, S_SKIN, [hp(0, 0.0, -0.13), hp(0, 0.1, -0.15), hp(0, 0.19, -0.13), hp(0, 0.225, -0.105)], [0.13, 0.12, 0.1, 0.0], HB, sides=10, squash=(1.15, 0.75))
ball(face, S_GUM, hp(0, 0.17, -0.075), (0.08, 0.045, 0.018), HB, rings=3, sides=8)
# The tusks: ivory, up from the corners of the jaw, out and up past the upper lip toward the cheeks.
for s in (1, -1):
    tube(face, S_TUSK, [hp(s * 0.075, 0.18, -0.12), hp(s * 0.09, 0.205, -0.07), hp(s * 0.11, 0.205, -0.02), hp(s * 0.13, 0.18, 0.02)],
         [0.028, 0.024, 0.016, 0.0], HB, sides=7)
# A few lower teeth along the jaw's lip.
for k in range(4):
    x = (k - 1.5) * 0.028
    tube(face, S_TUSK, [hp(x, 0.205, -0.1), hp(x, 0.21, -0.08)], [0.011, 0.0], HB, sides=4)
face.build()

# Ears: small, pointed, swept back from the sides of the head; thick, the inside darker.
ears = Part('Orc_Ears_L')
ER = H0 + V(0.155, 0.0, 0.02)
blade_geo(ears, S_SKIN, tuple(ER), V(0.55, 0.8, 0.3), V(0, -0.3, 1), 0.16, 0.085, t=0.04, bones=HB, bend=V(0.01, 0.02, 0.02),
          profile=(1.0, 1.0, 0.75, 0.42, 0.0))
blade_geo(ears, S_EARIN, tuple(ER + V(0.006, -0.012, 0.0)), V(0.55, 0.8, 0.3), V(0, -0.3, 1), 0.12, 0.05, t=0.025, bones=HB,
          bend=V(0.01, 0.02, 0.02), profile=(1.0, 1.0, 0.7, 0.35, 0.0))
ears.build(); ears.build(mirror=True)

# Hair: a short black mohawk from the brow back over the crown, ending in a topknot bound with red, its tail down his
# back.
hair = Part('Orc_Hair')
for k in range(7):
    t = k / 6
    f = 0.11 - 0.2 * t
    z = 0.12 + 0.02 * math.sin(math.pi * t)
    blade_geo(hair, S_HAIR, hp(0, f, z), V(0, 0.4 + 0.6 * t, 1.0 - 0.3 * t), V(0, 1, 0), 0.1 + 0.03 * math.sin(math.pi * t), 0.1, t=0.07,
              bones=HB, bend=V(0, 0.04, -0.01), profile=(0.9, 1.0, 0.9, 0.6, 0.0))
TK = H0 + V(0, 0.13, 0.15)
ball(hair, S_HAIR, tuple(TK), (0.05, 0.055, 0.05), HB, rings=4, sides=8)
tube(hair, S_STRAP, [tuple(TK + V(0, -0.01, 0.03)), tuple(TK + V(0, 0.01, 0.07))], [0.035, 0.035], HB, sides=7)
tube(hair, S_HAIR, [tuple(TK + V(0, 0.01, 0.07)), tuple(TK + V(0, 0.08, 0.1)), tuple(TK + V(0, 0.15, 0.0)), tuple(TK + V(0, 0.16, -0.14)), tuple(TK + V(0, 0.14, -0.26))],
     [0.035, 0.04, 0.035, 0.025, 0.0], [HB, HB, HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.3, 'chest': 0.7}], sides=7)
hair.build(smooth=True)

# The trapezius: a great slab of muscle from his neck out to his shoulders, so his head sits down in it.
traps = Part('Orc_Traps')
CH = bones['chest'][0]
ball(traps, S_SKIN, tuple(NECK + V(0, 0.04, -0.07)), (0.26, 0.15, 0.1), CB, rings=5, sides=12)
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ball(traps, S_SKIN, tuple(NECK + V(s * 0.2, 0.02, -0.12)), (0.13, 0.14, 0.11), {'chest': 0.6, f'upperarm.{side}': 0.4}, rings=5, sides=8)
traps.build(smooth=True)

# Fists: KayKit's round mitts cut away (every face that follows the hand bone, so they don't read as balls) and an
# orc's fist built in their place round the weapon slot's grip: a broad, square palm, four thick fingers curled under
# it with the knuckles standing out on top, and a thumb across the front. Built on the left, mirrored to the right.
import bmesh as _bm
for side in ('Left', 'Right'):
    ob = bpy.data.objects[f'Orc_Arm{side}']; me = ob.data
    names = {g.index: g.name for g in ob.vertex_groups}
    bm = _bm.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active
    cut = []
    for f in bm.faces:
        tot = {}
        for v in f.verts:
            for gi, w in v[dl].items(): tot[names[gi]] = tot.get(names[gi], 0) + w
        if tot and max(tot, key=tot.get).startswith('hand'): cut.append(f)
    _bm.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(me); bm.free()
fist = Part('Orc_Fist_L')
FB = {'hand.l': 1.0}
W0 = bones['hand.l'][0] + V(-0.03, 0, 0.0)  # (the wrist, inside the bracer's cuff)
tube(fist, S_SKIN, [tuple(W0), tuple(W0 + V(0.06, 0, 0.005)), tuple(W0 + V(0.12, 0, 0.0)), tuple(W0 + V(0.155, 0, -0.01))],
     [0.06, 0.075, 0.08, 0.07], FB, sides=8, squash=(1.0, 0.62))
for k, dy in enumerate((-0.06, -0.02, 0.02, 0.06)):
    k0 = W0 + V(0.15, dy, 0.0)
    L = 0.92 if k in (0, 3) else 1.0
    pts = [k0, k0 + V(0.045 * L, 0, -0.01), k0 + V(0.055 * L, 0, -0.065), k0 + V(0.02 * L, 0, -0.1), k0 + V(-0.025, 0, -0.1)]
    tube(fist, S_SKIN, [tuple(p) for p in pts], [0.026, 0.027, 0.025, 0.023, 0.02], FB, sides=6)
    ball(fist, S_SKIN, tuple(k0 + V(0.035, 0, 0.01)), (0.03, 0.024, 0.025), FB, rings=3, sides=6)  # (the knuckle)
t0 = W0 + V(0.06, -0.07, -0.015)
tube(fist, S_SKIN, [tuple(t0), tuple(t0 + V(0.05, -0.02, -0.04)), tuple(t0 + V(0.1, 0.0, -0.075)), tuple(t0 + V(0.12, 0.03, -0.085))],
     [0.032, 0.029, 0.025, 0.02], FB, sides=6)
fist.verts = [W0 + (p - W0) * 1.3 for p in fist.verts]
fist.build(smooth=True); fist.build(mirror=True, smooth=True)

# Clawed feet: three thick, dark toenails on each.
nails = Part('Orc_Nails_L')
TOE = bones['toes.l'][1]
for dx in (-0.06, 0.0, 0.06):
    p0 = V(TOE.x + dx, TOE.y - 0.02, 0.04)
    tube(nails, S_NAIL, [tuple(p0), tuple(p0 + V(dx * 0.2, -0.04, -0.005)), tuple(p0 + V(dx * 0.3, -0.07, -0.03))], [0.028, 0.02, 0.0], {'toes.l': 1.0}, sides=5)
nails.build(); nails.build(mirror=True)

# ---- The grunt's kit ----
# The war-cloth: Horde-red flaps hung from the belt, a long one in front and a shorter one behind.
cloth = Part('Orc_WarCloth')
blade_geo(cloth, S_CLOTH, (0, -0.21, 0.6), V(0, -0.08, -1), V(1, 0, 0), 0.4, 0.3, t=0.04, bones={'hips': 1.0}, bend=V(0, -0.04, 0),
          profile=(1.0, 1.0, 0.95, 0.85, 0.7))
blade_geo(cloth, S_CLOTH, (0, 0.19, 0.6), V(0, 0.08, -1), V(1, 0, 0), 0.34, 0.3, t=0.04, bones={'hips': 1.0}, bend=V(0, 0.04, 0),
          profile=(1.0, 1.0, 0.95, 0.85, 0.7))
cloth.build()

# A red-lacquered pauldron on his left shoulder: a broad dome, an iron rim, three iron spikes; strapped on.
pad = Part('Orc_Pauldron_L')
SHL = bones['upperarm.l'][0]
PB = {'upperarm.l': 0.8, 'chest': 0.2}
PC = SHL + V(0.09, 0.0, 0.1)
ball(pad, S_LACQ, tuple(PC), (0.2, 0.2, 0.1), PB, rings=5, sides=12)
tube(pad, S_IRON, [tuple(PC + V(0, 0, -0.02)), tuple(PC + V(0, 0, 0.0))], [0.205, 0.205], PB, sides=12)
for k, (dx, dy) in enumerate([(0.0, 0.0), (0.09, -0.07), (0.09, 0.07)]):
    p0 = PC + V(dx, dy, 0.07 - 0.02 * (k > 0))
    tube(pad, S_IRON, [tuple(p0), tuple(p0 + V(0.03 + 0.03 * (k > 0), dy * 0.3, 0.1)), tuple(p0 + V(0.07 + 0.04 * (k > 0), dy * 0.5, 0.2 - 0.04 * (k > 0)))],
         [0.04, 0.025, 0.0], PB, sides=6)
pad.build(smooth=False)

# The war axe, in the frame of his right hand's weapon slot (+Y up the haft): a long wooden haft wrapped in black
# leather, a broad crescent blade with a bearded lower horn, a spike at its back and a spike on top.
axe = Part('Orc_Axe')
def hl(x, y, z, M=handslot_r): return tuple(M @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(axe, S_WOOD, [hl(0, -0.22, 0), hl(0, 0.2, 0), hl(0, 0.72, 0)], [0.035, 0.035, 0.032], WB, sides=6)
tube(axe, S_WRAP, [hl(0, -0.1, 0), hl(0, 0.0, 0), hl(0, 0.12, 0)], [0.043, 0.043, 0.043], WB, sides=6)
ball(axe, S_IRON, hl(0, -0.24, 0), 0.045, WB, rings=3, sides=6)
# the blade: a thick fan out along -Z of the slot (the way the Barbarian's axe faces), its edge a broad crescent
R = handslot_r.to_3x3()
c = V(*hl(0, 0.56, 0))
edge = [V(0, 0.27 * math.sin(a), -0.15 - 0.13 * math.cos(a)) for a in np.linspace(-1.35, 1.25, 7)]
root = [V(0, -0.08, -0.02), V(0, 0.1, -0.02)]
outline = [root[0]] + edge + [root[1]]
verts, faces, fuv = [], [], []
for th in (0.028, -0.028):
    for i, p in enumerate(outline):
        e = 0.25 if 0 < i < len(outline) - 1 else 1.0
        verts.append(c + R @ (p + V(th * e, 0, 0)))
n = len(outline)
for side in (0, 1):
    o = side * n
    for i in range(1, n - 1):
        f = (o, o + i, o + i + 1) if side == 0 else (o, o + i + 1, o + i)
        faces.append(f); fuv.append([K.swatch_uv(S_IRON, 0.5, 0.2), K.swatch_uv(S_IRON, 0.2, 0.92), K.swatch_uv(S_IRON, 0.8, 0.92)])
for i in range(n):
    a, b = i, (i + 1) % n
    faces.append((a, b, b + n, a + n)); fuv.append([K.swatch_uv(S_IRON, 0.5, 0.9)] * 4)
axe.add(verts, faces, fuv, WB)
tube(axe, S_IRON, [hl(0, 0.52, 0.02), hl(0, 0.54, 0.12), hl(0, 0.5, 0.22)], [0.035, 0.025, 0.0], WB, sides=5)  # the back spike
tube(axe, S_IRON, [hl(0, 0.7, 0), hl(0, 0.78, 0), hl(0, 0.86, 0)], [0.03, 0.022, 0.0], WB, sides=5)  # the top spike
axe.build()

# The round shield on his left arm (where the Barbarian's sat: its face out over the back of the hand): planks painted
# red with three black claw slashes, an iron rim and a spiked boss.
shield = Part('Orc_Shield')
SB = {'hand.l': 1.0}
SC = V(*hl(0, 0, 0, handslot_l)) + V(-0.02, 0.0, 0.13)
RS = 0.3
NSEG = 16
sv, sf, suv = [], [], []
sv.append(SC + V(0, 0, 0.06)); sv.append(SC + V(0, 0, -0.0))
for k in range(NSEG):
    a = 2 * math.pi * k / NSEG
    sv.append(SC + V(math.cos(a) * RS, math.sin(a) * RS, 0.035)); sv.append(SC + V(math.cos(a) * RS, math.sin(a) * RS, -0.02))
for k in range(NSEG):
    a0, a1 = 2 + 2 * k, 2 + 2 * ((k + 1) % NSEG)
    sf.append((0, a0, a1)); suv.append([K.swatch_uv(S_SHIELD, (k + 0.5) / NSEG, 1.0), K.swatch_uv(S_SHIELD, k / NSEG, 0.0), K.swatch_uv(S_SHIELD, (k + 1) / NSEG, 0.0)])
    sf.append((1, a1 + 1, a0 + 1)); suv.append([K.swatch_uv(S_WOOD, 0.5, 0.5), K.swatch_uv(S_WOOD, 1, 1), K.swatch_uv(S_WOOD, 0, 1)])
shield.add(sv, sf, suv, SB)
tube(shield, S_IRON, [tuple(SC + V(RS * math.cos(2 * math.pi * k / NSEG), RS * math.sin(2 * math.pi * k / NSEG), 0.008)) for k in range(NSEG + 1)],
     [0.03] * (NSEG + 1), SB, sides=5)
ball(shield, S_IRON, tuple(SC + V(0, 0, 0.06)), (0.09, 0.09, 0.05), SB, rings=3, sides=8)
tube(shield, S_IRON, [tuple(SC + V(0, 0, 0.09)), tuple(SC + V(0, 0, 0.2))], [0.035, 0.0], SB, sides=6)
shield.build()

# ---- Hunched: spine and chest forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])
K.rest_pose_apply('Orc', {'spine': 12, 'chest': 12, 'head': -26})

K.export('Orc', OUT, 'orc')
